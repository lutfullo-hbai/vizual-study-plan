from dataclasses import dataclass


@dataclass(frozen=True)
class AchievementDefinition:
    code: str
    title: str
    condition: dict[str, object]


ACHIEVEMENT_DEFINITIONS: tuple[AchievementDefinition, ...] = (
    AchievementDefinition(
        code="first-lesson",
        title="Birinchi dars",
        condition={"type": "lessons_completed", "count": 1},
    ),
    AchievementDefinition(
        code="lessons-5",
        title="Besh dars tugatindi",
        condition={"type": "lessons_completed", "count": 5},
    ),
    AchievementDefinition(
        code="quiz-pass",
        title="Birinchi quizdan o‘tildi",
        condition={"type": "quiz_passed", "count": 1},
    ),
    AchievementDefinition(
        code="streak-3",
        title="3 kunlik ketma-ketlik",
        condition={"type": "streak_days", "count": 3},
    ),
    AchievementDefinition(
        code="streak-7",
        title="7 kunlik ketma-ketlik",
        condition={"type": "streak_days", "count": 7},
    ),
)


def earned_codes(
    *,
    completed_lessons: int,
    passed_quizzes: int,
    streak_current: int,
) -> list[str]:
    metrics = {
        "lessons_completed": completed_lessons,
        "quiz_passed": passed_quizzes,
        "streak_days": streak_current,
    }
    codes: list[str] = []
    for definition in ACHIEVEMENT_DEFINITIONS:
        metric = metrics.get(str(definition.condition.get("type")))
        required = definition.condition.get("count")
        if metric is not None and isinstance(required, int) and metric >= required:
            codes.append(definition.code)
    return codes
