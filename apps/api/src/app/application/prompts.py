from pathlib import Path

from app.application.dto.rag import ContentChunk
from app.application.ports.llm import LlmMessage

TUTOR_PROMPT_VERSION = "v1.0.0"

_PROMPT_PATH = Path(__file__).with_name("prompts") / "tutor_system_prompt_v1.txt"
TUTOR_SYSTEM_PROMPT_V1 = _PROMPT_PATH.read_text(encoding="utf-8").strip()


def learner_level(completed_lessons: int) -> str:
    if completed_lessons <= 0:
        return "beginner"
    if completed_lessons < 5:
        return "intermediate"
    return "advanced"


def help_level_for_attempts(attempts: int) -> int:
    """Three-level hint ladder: 1st attempt hints, 2nd partial path, 3rd+ full solution."""
    return min(3, max(1, attempts))


def build_tutor_messages(
    *,
    history: list[LlmMessage],
    context_chunks: list[ContentChunk],
    completed_lessons: int,
    locale: str,
    help_level: int = 1,
) -> list[LlmMessage]:
    context = "\n\n".join(chunk.content for chunk in context_chunks) or "(dars konteksti topilmadi)"
    system = (
        TUTOR_SYSTEM_PROMPT_V1.replace("{lesson_context}", context)
        .replace("{learner_level}", learner_level(completed_lessons))
        .replace("{locale}", locale)
        .replace("{help_level}", str(help_level))
    )
    return [LlmMessage(role="system", content=system), *history]
