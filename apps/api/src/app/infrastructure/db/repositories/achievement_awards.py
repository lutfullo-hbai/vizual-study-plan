from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.use_cases.achievements import ACHIEVEMENT_DEFINITIONS
from app.infrastructure.db.models import Achievement, UserAchievement

_DEFINITIONS_BY_CODE = {item.code: item for item in ACHIEVEMENT_DEFINITIONS}


async def award_achievements(session: AsyncSession, user_id: UUID, codes: list[str]) -> list[str]:
    """Ensures definition rows exist and grants any not-yet-earned codes."""
    granted: list[str] = []
    for code in codes:
        definition = _DEFINITIONS_BY_CODE.get(code)
        if definition is None:
            continue
        achievement = await session.scalar(select(Achievement).where(Achievement.code == code))
        if achievement is None:
            achievement = Achievement(
                code=definition.code,
                title=definition.title,
                condition=dict(definition.condition),
            )
            session.add(achievement)
            await session.flush()
        existing = await session.scalar(
            select(UserAchievement).where(
                UserAchievement.user_id == user_id,
                UserAchievement.achievement_id == achievement.id,
            )
        )
        if existing is None:
            session.add(UserAchievement(user_id=user_id, achievement_id=achievement.id))
            granted.append(code)
    if granted:
        await session.flush()
    return granted
