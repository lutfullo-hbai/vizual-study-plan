from datetime import UTC, datetime
from pathlib import Path
from uuid import UUID, uuid4

import pytest

from app.application.dto.rag import ContentChunk
from app.application.dto.tutor import (
    TutorConversationDetailOut,
    TutorConversationOut,
    TutorMessageOut,
)
from app.application.ports.llm import LlmCompletion, LlmMessage
from app.application.prompts import (
    TUTOR_PROMPT_VERSION,
    TUTOR_SYSTEM_PROMPT_V1,
    build_tutor_messages,
    help_level_for_attempts,
    learner_level,
)
from app.application.use_cases.indexing import SearchContent
from app.application.use_cases.tutor import SendTutorMessage
from app.infrastructure.embeddings import FakeEmbeddings


def _docs_prompt() -> str:
    docs = (Path(__file__).resolve().parents[3] / "docs" / "tutor-system-prompt.md").read_text(
        encoding="utf-8"
    )
    start = docs.index("```text\n") + len("```text\n")
    end = docs.index("\n```", start)
    return docs[start:end].strip()


def test_system_prompt_matches_docs_and_version() -> None:
    assert TUTOR_SYSTEM_PROMPT_V1.strip() == _docs_prompt()
    assert TUTOR_PROMPT_VERSION == "v1.0.0"


def test_learner_level_thresholds() -> None:
    assert learner_level(0) == "beginner"
    assert learner_level(1) == "intermediate"
    assert learner_level(4) == "intermediate"
    assert learner_level(5) == "advanced"


def test_help_level_ladder() -> None:
    assert help_level_for_attempts(0) == 1
    assert help_level_for_attempts(1) == 1
    assert help_level_for_attempts(2) == 2
    assert help_level_for_attempts(3) == 3
    assert help_level_for_attempts(10) == 3


def test_build_tutor_messages_substitutes_placeholders() -> None:
    messages = build_tutor_messages(
        history=[LlmMessage(role="user", content="Salom")],
        context_chunks=[
            ContentChunk(lesson_id="l1", locale="uz", chunk_index=0, content="Dars matni shu.")
        ],
        completed_lessons=0,
        locale="uz",
        help_level=2,
    )

    assert messages[0].role == "system"
    assert "Dars matni shu." in messages[0].content
    assert "beginner" in messages[0].content
    assert "{lesson_context}" not in messages[0].content
    assert messages[1].content == "Salom"


class _FakeTutorRepository:
    def __init__(self) -> None:
        self.messages: list[TutorMessageOut] = []
        self.today_tokens = 0
        self.conversation = TutorConversationOut(
            id=uuid4(), lesson_id=uuid4(), created_at=datetime.now(UTC)
        )

    async def get_conversation(self, conversation_id, user_id):
        return TutorConversationDetailOut(
            conversation=self.conversation, messages=list(self.messages)
        )

    async def add_message(
        self, conversation_id, *, role: str, content: str, tokens_used: int = 0, prompt_version=None
    ):
        message = TutorMessageOut(
            id=uuid4(),
            conversation_id=conversation_id,
            role=role,
            content=content,
            tokens_used=tokens_used,
            prompt_version=prompt_version,
            created_at=datetime.now(UTC),
        )
        self.messages.append(message)
        return message

    async def count_completed_lessons(self, user_id) -> int:
        return 0

    async def sum_today_tokens(self, user_id, since) -> int:
        return self.today_tokens


class _FakeIndexRepository:
    async def search(self, query_embedding, *, locale: str, limit: int = 5):
        return [
            ContentChunk(
                lesson_id="lesson-1",
                locale=locale,
                chunk_index=0,
                content="O'zgaruvchi qiymat saqlaydi.",
            )
        ]

    async def replace_lesson_chunks(self, lesson_id, locale: str, chunks) -> None:
        raise AssertionError("not used")


class _FakeLlm:
    def __init__(self) -> None:
        self.seen: list[LlmMessage] = []

    async def complete(self, messages, *, max_tokens: int = 800) -> LlmCompletion:
        self.seen = messages
        return LlmCompletion(
            text="Javob matni",
            prompt_tokens=10,
            completion_tokens=5,
            total_tokens=15,
            model="fake-llm",
            latency_ms=1.0,
        )


@pytest.mark.asyncio
async def test_send_tutor_message_saves_exchange_with_context() -> None:
    repository = _FakeTutorRepository()
    llm = _FakeLlm()
    search = SearchContent(_FakeIndexRepository(), FakeEmbeddings())  # type: ignore[arg-type]
    use_case = SendTutorMessage(repository, llm, search)  # type: ignore[arg-type]

    result = await use_case.execute(
        uuid4(), repository.conversation.id, "O'zgaruvchi nima?", locale="uz"
    )

    assert result.role == "assistant"
    assert result.tokens_used == 15
    assert result.prompt_version == TUTOR_PROMPT_VERSION
    assert [message.role for message in repository.messages] == ["user", "assistant"]
    assert "O'zgaruvchi qiymat saqlaydi." in llm.seen[0].content
    assert UUID(str(repository.conversation.id)) == repository.conversation.id


@pytest.mark.asyncio
async def test_daily_token_limit_blocks_before_llm_call() -> None:
    from app.domain.exceptions.llm import DailyTokenLimitError

    repository = _FakeTutorRepository()
    repository.today_tokens = 100
    llm = _FakeLlm()
    search = SearchContent(_FakeIndexRepository(), FakeEmbeddings())  # type: ignore[arg-type]
    use_case = SendTutorMessage(repository, llm, search, daily_token_limit=100)  # type: ignore[arg-type]

    with pytest.raises(DailyTokenLimitError):
        await use_case.execute(uuid4(), repository.conversation.id, "Savol", locale="uz")

    assert llm.seen == []
    assert repository.messages == []
