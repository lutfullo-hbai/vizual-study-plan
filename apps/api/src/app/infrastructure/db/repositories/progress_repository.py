from datetime import UTC, date, datetime
from typing import Any
from uuid import UUID

from sqlalchemy import Select, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.dto.progress import (
    AchievementOut,
    LessonProgressOut,
    StreakOut,
    UserProgressOut,
)
from app.application.use_cases.achievements import ACHIEVEMENT_DEFINITIONS, earned_codes
from app.application.use_cases.streak_logic import StreakState, next_streak
from app.domain.exceptions.catalog import CatalogNotFoundError
from app.infrastructure.db.models import (
    Achievement,
    Lesson,
    LessonProgress,
    Module,
    Quiz,
    QuizAttempt,
    Streak,
    Track,
    UserAchievement,
)
from app.infrastructure.db.repositories.achievement_awards import award_achievements


class SqlAlchemyProgressRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    def _published_lessons(
        self, user_id: UUID | None
    ) -> Select[Any, Any, Any, Any, Any, Any, Any, Any]:
        stmt = (
            select(
                Track.slug,
                Module.slug,
                Lesson.slug,
                LessonProgress.status,
                LessonProgress.time_spent_s,
                LessonProgress.started_at,
                LessonProgress.completed_at,
                LessonProgress.feynman_text,
            )
            .join(Module, Module.id == Lesson.module_id)
            .join(Track, Track.id == Module.track_id)
        )
        if user_id is not None:
            stmt = stmt.outerjoin(
                LessonProgress,
                (LessonProgress.user_id == user_id) & (LessonProgress.lesson_id == Lesson.id),
            )
        return stmt.where(
            Track.is_published.is_(True),
            Track.deleted_at.is_(None),
            Module.is_published.is_(True),
            Module.deleted_at.is_(None),
            Lesson.is_published.is_(True),
            Lesson.deleted_at.is_(None),
        ).order_by(
            Track.order_no,
            Track.slug,
            Module.order_no,
            Module.slug,
            Lesson.order_no,
            Lesson.slug,
        )

    async def get_user_progress(self, user_id: UUID) -> UserProgressOut:
        rows = (await self._session.execute(self._published_lessons(user_id))).all()
        lessons = [
            LessonProgressOut(
                track_slug=row[0],
                module_slug=row[1],
                lesson_slug=row[2],
                status=row[3] or "not_started",
                time_spent_s=row[4] or 0,
                started_at=row[5],
                completed_at=row[6],
                feynman_text=row[7],
            )
            for row in rows
        ]
        completed = sum(1 for lesson in lessons if lesson.status == "completed")
        total = len(lessons)
        percent = round(completed * 100 / total) if total else 0
        return UserProgressOut(
            completed_count=completed,
            total_count=total,
            percent=percent,
            lessons=lessons,
        )

    async def upsert_lesson_progress(
        self,
        user_id: UUID,
        track_slug: str,
        module_slug: str,
        lesson_slug: str,
        *,
        status: str | None,
        add_seconds: int,
        feynman_text: str | None = None,
    ) -> LessonProgressOut:
        lesson_id = await self._session.scalar(
            select(Lesson.id)
            .join(Module, Module.id == Lesson.module_id)
            .join(Track, Track.id == Module.track_id)
            .where(
                Track.slug == track_slug,
                Track.is_published.is_(True),
                Track.deleted_at.is_(None),
                Module.slug == module_slug,
                Module.is_published.is_(True),
                Module.deleted_at.is_(None),
                Lesson.slug == lesson_slug,
                Lesson.is_published.is_(True),
                Lesson.deleted_at.is_(None),
            )
        )
        if lesson_id is None:
            raise CatalogNotFoundError("lesson", lesson_slug)

        progress = await self._session.get(LessonProgress, (user_id, lesson_id))
        if progress is None:
            progress = LessonProgress(user_id=user_id, lesson_id=lesson_id)
            self._session.add(progress)

        now = datetime.now(UTC)
        if status is not None:
            progress.status = status
            if status in {"in_progress", "completed"} and progress.started_at is None:
                progress.started_at = now
            if status == "completed" and progress.completed_at is None:
                progress.completed_at = now
            if status != "completed":
                progress.completed_at = None
        elif add_seconds > 0 and progress.started_at is None:
            progress.started_at = now
        progress.time_spent_s = (progress.time_spent_s or 0) + add_seconds
        if feynman_text is not None:
            progress.feynman_text = feynman_text.strip() or None
        await self._session.flush()
        if status is not None or add_seconds > 0 or feynman_text is not None:
            await self._record_activity(user_id, now.date())

        return LessonProgressOut(
            track_slug=track_slug,
            module_slug=module_slug,
            lesson_slug=lesson_slug,
            status=progress.status,
            time_spent_s=progress.time_spent_s,
            started_at=progress.started_at,
            completed_at=progress.completed_at,
            feynman_text=progress.feynman_text,
        )

    async def _record_activity(self, user_id: UUID, today: date) -> StreakOut:
        streak = await self._session.get(Streak, user_id)
        if streak is None:
            streak = Streak(user_id=user_id)
            self._session.add(streak)
            await self._session.flush()
        current_state = StreakState(
            current=streak.current or 0,
            longest=streak.longest or 0,
            last_active_date=streak.last_active_date,
        )
        updated = next_streak(current_state, today)
        streak.current = updated.current
        streak.longest = updated.longest
        streak.last_active_date = updated.last_active_date
        await self._session.flush()

        completed_count = await self._session.scalar(
            select(func.count(LessonProgress.lesson_id)).where(
                LessonProgress.user_id == user_id,
                LessonProgress.status == "completed",
            )
        )
        passed_quizzes = await self._session.scalar(
            select(func.count(QuizAttempt.id))
            .join(Quiz, Quiz.id == QuizAttempt.quiz_id)
            .where(
                QuizAttempt.user_id == user_id,
                QuizAttempt.score >= Quiz.pass_score,
            )
        )
        await award_achievements(
            self._session,
            user_id,
            earned_codes(
                completed_lessons=int(completed_count or 0),
                passed_quizzes=int(passed_quizzes or 0),
                streak_current=updated.current,
            ),
        )
        return StreakOut(
            current=updated.current,
            longest=updated.longest,
            last_active_date=updated.last_active_date,
        )

    async def get_streak(self, user_id: UUID) -> StreakOut:
        streak = await self._session.get(Streak, user_id)
        if streak is None:
            return StreakOut(current=0, longest=0, last_active_date=None)
        return StreakOut(
            current=streak.current or 0,
            longest=streak.longest or 0,
            last_active_date=streak.last_active_date,
        )

    async def list_achievements(self, user_id: UUID) -> list[AchievementOut]:
        earned_rows = await self._session.execute(
            select(Achievement.code, UserAchievement.earned_at)
            .join(UserAchievement, UserAchievement.achievement_id == Achievement.id)
            .where(UserAchievement.user_id == user_id)
        )
        earned_by_code = {code: earned_at for code, earned_at in earned_rows.all()}
        return [
            AchievementOut(
                code=definition.code,
                title=definition.title,
                earned_at=earned_by_code.get(definition.code),
            )
            for definition in ACHIEVEMENT_DEFINITIONS
        ]
