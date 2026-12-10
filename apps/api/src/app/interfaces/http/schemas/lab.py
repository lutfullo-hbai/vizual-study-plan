from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class LabSummaryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    slug: str
    title: str
    difficulty: str
    runner_kind: str
    step_count: int


class LabStepOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    order_no: int
    instruction: str
    checker: dict[str, Any]


class LabDetailOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    slug: str
    title: str
    difficulty: str
    runner_kind: str
    steps: list[LabStepOut]


class LabStepCheckRequest(BaseModel):
    code: str | None = None
    results: dict[str, bool] = Field(default_factory=dict)
    duration_ms: int | None = Field(default=None, ge=0)


class LabSubmissionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    lab_id: str
    step_id: str
    status: str
    passed: bool
    duration_ms: int | None = None
