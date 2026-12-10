from pydantic import BaseModel, ConfigDict, Field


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


class PracticeCheckAsyncRequest(BaseModel):
    code: str = Field(min_length=1, max_length=100_000)


class PracticeCheckJobOut(BaseModel):
    job_id: str
    task_id: str
    status: str


class PracticeCheckJobStatusOut(BaseModel):
    job_id: str
    task_id: str
    status: str
    passed: bool | None = None
    results: dict[str, bool] = Field(default_factory=dict)
    error: str | None = None
    timed_out: bool = False
