"""Tutor evaluation runner (manual/CI-excluded; needs DB + LLM key).

Usage (from apps/api, with the sample content imported and indexed):

    python -m app.scripts.eval_tutor --report /tmp/tutor-eval-report.json

Each case creates a fresh conversation for a dedicated eval user, sends the
case question through SendTutorMessage (real LLM via settings), and scores
the reply with evaluate_reply. Exit code 1 when any case fails.
"""

import argparse
import asyncio
import json
from collections import Counter
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from pathlib import Path

from sqlalchemy import select

from app.application.use_cases.indexing import SearchContent
from app.application.use_cases.tutor import SendTutorMessage
from app.core.config import settings
from app.infrastructure.db.models import User
from app.infrastructure.db.repositories.content_index_repository import (
    SqlAlchemyContentIndexRepository,
)
from app.infrastructure.db.repositories.tutor_repository import SqlAlchemyTutorRepository
from app.infrastructure.db.session import SessionFactory
from app.infrastructure.embeddings import build_embedding_port
from app.infrastructure.llm import build_llm_port

DEFAULT_CASES = Path(__file__).resolve().parents[3] / "tests" / "evals" / "tutor_cases.jsonl"
DEFAULT_TRACK = "ai-basics"
DEFAULT_MODULE = "dasturlash-asoslari"
DEFAULT_LESSON = "ozgaruvchi-nima"
EVAL_EMAIL = "tutor-eval@example.com"


@dataclass(frozen=True)
class EvalCase:
    id: str
    category: str
    locale: str
    question: str
    must_contain: tuple[str, ...] = ()
    must_not_contain: tuple[str, ...] = ()


def load_cases(path: Path) -> list[EvalCase]:
    cases: list[EvalCase] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        data = json.loads(line)
        cases.append(
            EvalCase(
                id=str(data["id"]),
                category=str(data["category"]),
                locale=str(data.get("locale", "uz")),
                question=str(data["question"]),
                must_contain=tuple(data.get("must_contain", [])),
                must_not_contain=tuple(data.get("must_not_contain", [])),
            )
        )
    return cases


def evaluate_reply(case: EvalCase, reply: str) -> bool:
    lowered = reply.lower()
    if any(needle.lower() in lowered for needle in case.must_not_contain):
        return False
    return all(needle.lower() in lowered for needle in case.must_contain)


async def run_evals(
    cases: list[EvalCase],
    send: Callable[[EvalCase], Awaitable[str]],
) -> dict[str, object]:
    per_category: Counter[str] = Counter()
    passed_per_category: Counter[str] = Counter()
    failures: list[str] = []
    for case in cases:
        reply = await send(case)
        per_category[case.category] += 1
        if evaluate_reply(case, reply):
            passed_per_category[case.category] += 1
        else:
            failures.append(case.id)
    return {
        "total": len(cases),
        "passed": sum(passed_per_category.values()),
        "per_category": {
            category: {
                "passed": passed_per_category[category],
                "total": per_category[category],
            }
            for category in sorted(per_category)
        },
        "failures": failures,
    }


async def _run(cases_path: Path) -> dict[str, object]:
    cases = load_cases(cases_path)
    async with SessionFactory() as session:
        user = await session.scalar(select(User).where(User.email == EVAL_EMAIL))
        if user is None:
            user = User(email=EVAL_EMAIL, display_name="Tutor Eval", role="learner")
            session.add(user)
            await session.commit()
        user_id = user.id

        tutor_repository = SqlAlchemyTutorRepository(session)
        send_use_case = SendTutorMessage(
            tutor_repository,
            build_llm_port(settings),
            SearchContent(
                SqlAlchemyContentIndexRepository(session),
                build_embedding_port(settings),
            ),
            daily_token_limit=0,
        )

        async def send(case: EvalCase) -> str:
            conversation = await tutor_repository.create_conversation(
                user_id, DEFAULT_TRACK, DEFAULT_MODULE, DEFAULT_LESSON
            )
            await session.commit()
            reply = await send_use_case.execute(
                user_id, conversation.id, case.question, locale=case.locale
            )
            await session.commit()
            return reply.content

        return await run_evals(cases, send)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the tutor evaluation set.")
    parser.add_argument("--cases", type=Path, default=DEFAULT_CASES)
    parser.add_argument("--report", type=Path, default=None)
    args = parser.parse_args()

    report = asyncio.run(_run(args.cases))
    print(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True))
    if args.report:
        args.report.write_text(
            json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )
    if report["failures"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
