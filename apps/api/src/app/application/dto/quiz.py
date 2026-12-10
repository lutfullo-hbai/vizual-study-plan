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
