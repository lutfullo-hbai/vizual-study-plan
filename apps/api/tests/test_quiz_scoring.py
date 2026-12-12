from app.application.use_cases.quiz_scoring import AnswerKey, score_answers


def _keys() -> list[AnswerKey]:
    return [
        AnswerKey("q1", "single", ("o1",)),
        AnswerKey("q2", "true_false", ("o3",)),
        AnswerKey("q3", "multiple", ("o5", "o6")),
        AnswerKey("q4", "short_text", (), ("O'zgaruvchi",)),
    ]


def test_score_answers_all_correct() -> None:
    correct, results = score_answers(
        _keys(),
        {"q1": "o1", "q2": "o3", "q3": ["o6", "o5"], "q4": "  o'zgaruvchi "},
    )

    assert correct == 4
    assert [item.correct for item in results] == [True, True, True, True]


def test_score_answers_partial_and_missing() -> None:
    correct, results = score_answers(_keys(), {"q1": "o2", "q3": ["o5"]})

    assert correct == 0
    assert [item.correct for item in results] == [False, False, False, False]
    assert results[2].correct_option_ids == ("o5", "o6")


def test_score_answers_ignores_unknown_questions() -> None:
    correct, _ = score_answers(_keys(), {"unknown": "o1"})

    assert correct == 0
