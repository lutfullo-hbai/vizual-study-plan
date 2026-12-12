from dataclasses import dataclass


@dataclass(frozen=True)
class AnswerKey:
    question_id: str
    type: str
    correct_option_ids: tuple[str, ...] = ()
    acceptable_answers: tuple[str, ...] = ()


@dataclass(frozen=True)
class QuestionScore:
    question_id: str
    correct: bool
    correct_option_ids: tuple[str, ...]


def _normalize_text(value: str) -> str:
    return value.strip().lower()


def _is_correct(key: AnswerKey, given: object) -> bool:
    if key.type in {"single", "true_false"}:
        return isinstance(given, str) and given in key.correct_option_ids
    if key.type == "multiple":
        return (
            isinstance(given, list)
            and all(isinstance(item, str) for item in given)
            and set(given) == set(key.correct_option_ids)
        )
    if key.type == "short_text":
        return isinstance(given, str) and _normalize_text(given) in {
            _normalize_text(item) for item in key.acceptable_answers
        }
    return False


def score_answers(
    keys: list[AnswerKey], answers: dict[str, object]
) -> tuple[int, list[QuestionScore]]:
    results: list[QuestionScore] = []
    correct_count = 0
    for key in keys:
        correct = _is_correct(key, answers.get(key.question_id))
        if correct:
            correct_count += 1
        results.append(
            QuestionScore(
                question_id=key.question_id,
                correct=correct,
                correct_option_ids=key.correct_option_ids,
            )
        )
    return correct_count, results
