from dataclasses import dataclass, field


@dataclass(frozen=True)
class LabSummaryOut:
    id: str
    slug: str
    title: str
    difficulty: str
    runner_kind: str
    step_count: int


@dataclass(frozen=True)
class LabStepOut:
    id: str
    order_no: int
    instruction: str
    checker: dict[str, object] = field(default_factory=dict)


@dataclass(frozen=True)
class LabDetailOut:
    id: str
    slug: str
    title: str
    difficulty: str
    runner_kind: str
    steps: list[LabStepOut] = field(default_factory=list)


@dataclass(frozen=True)
class LabSubmissionOut:
    id: str
    lab_id: str
    step_id: str
    status: str
    passed: bool
    duration_ms: int | None = None
