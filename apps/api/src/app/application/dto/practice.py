from dataclasses import dataclass, field


@dataclass(frozen=True)
class PracticeTestOut:
    name: str
    code: str


@dataclass(frozen=True)
class PracticeTaskOut:
    id: str
    lesson_slug: str
    kind: str
    starter_code: str
    tests: list[PracticeTestOut] = field(default_factory=list)


@dataclass(frozen=True)
class PracticeCheckItem:
    name: str
    passed: bool


@dataclass(frozen=True)
class PracticeCheckOut:
    task_id: str
    passed: bool
    results: list[PracticeCheckItem] = field(default_factory=list)
