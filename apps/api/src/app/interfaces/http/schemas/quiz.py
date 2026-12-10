from pydantic import BaseModel, ConfigDict


class QuizOptionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    text: str


class QuizQuestionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    type: str
    prompt: str
    options: list[QuizOptionOut]


class QuizOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    lesson_slug: str
    pass_score: int
    questions: list[QuizQuestionOut]


class QuizAttemptRequest(BaseModel):
    answers: dict[str, str | list[str]]


class QuizAttemptResultOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    question_id: str
    correct: bool
    correct_option_ids: list[str]
    explanation: str


class QuizAttemptOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    quiz_id: str
    user_id: str
    score: int
    correct_count: int
    total_count: int
    passed: bool
    results: list[QuizAttemptResultOut]
