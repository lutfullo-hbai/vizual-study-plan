from pydantic import BaseModel, ConfigDict


class PracticeTestOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    name: str
    code: str


class PracticeTaskOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    lesson_slug: str
    kind: str
    starter_code: str
    tests: list[PracticeTestOut]


class PracticeCheckRequest(BaseModel):
    code: str
    results: dict[str, bool]


class PracticeCheckItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    name: str
    passed: bool


class PracticeCheckOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    task_id: str
    passed: bool
    results: list[PracticeCheckItemOut]
