from dataclasses import dataclass, field


@dataclass(frozen=True)
class QuizOptionOut:
    id: str
    text: str


@dataclass(frozen=True)
class QuizQuestionOut:
    id: str
    type: str
    prompt: str
    options: list[QuizOptionOut] = field(default_factory=list)


@dataclass(frozen=True)
class QuizDetail:
    id: str
    lesson_slug: str
    pass_score: int
    questions: list[QuizQuestionOut] = field(default_factory=list)


@dataclass(frozen=True)
class QuizAttemptResultItem:
    question_id: str
    correct: bool
    correct_option_ids: list[str]
    explanation: str


@dataclass(frozen=True)
class QuizAttemptOut:
    id: str
    quiz_id: str
    user_id: str
    score: int
    correct_count: int
    total_count: int
    passed: bool
    results: list[QuizAttemptResultItem] = field(default_factory=list)
