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
