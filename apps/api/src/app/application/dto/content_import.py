from dataclasses import dataclass, field


@dataclass(frozen=True)
class CatalogTranslation:
    locale: str
    title: str
    summary: str


@dataclass(frozen=True)
class TrackMetadata:
    slug: str
    title: str
    summary: str
    order: int
    icon: str | None
    status: str
    translations: list[CatalogTranslation] = field(default_factory=list)


@dataclass(frozen=True)
class ModuleMetadata:
    slug: str
    title: str
    summary: str
    order: int
    estimated_minutes: int | None
    level: str | None
    status: str
    translations: list[CatalogTranslation] = field(default_factory=list)


@dataclass(frozen=True)
class LessonMetadata:
    slug: str
    title: str
    track: str
    module: str
    order: int
    estimated_minutes: int
    prerequisites: list[str]


@dataclass(frozen=True)
class GlossaryMetadata:
    slug: str
    locale: str
    term: str
    kid_definition: str
    formal_definition: str


@dataclass(frozen=True)
class LessonTranslationMetadata:
    locale: str
    title: str
    summary: str
    body_mdx: str


@dataclass(frozen=True)
class QuizOptionMetadata:
    text: str
    is_correct: bool


@dataclass(frozen=True)
class QuizQuestionMetadata:
    type: str
    prompt: str
    explanation: str
    options: list[QuizOptionMetadata]
    payload: dict[str, object]


@dataclass(frozen=True)
class PracticeTestMetadata:
    name: str
    code: str


@dataclass(frozen=True)
class LessonBundle:
    track: TrackMetadata
    module: ModuleMetadata
    frontmatter: LessonMetadata
    body_mdx: str
    scene_key: str
    glossary_terms: list[GlossaryMetadata]
    content_path: str
    content_hash: str
    translations: list[LessonTranslationMetadata] = field(default_factory=list)
    scene: dict[str, object] = field(default_factory=dict)
    quiz: list[QuizQuestionMetadata] = field(default_factory=list)
    starter_code: str = ""
    practice_tests: list[PracticeTestMetadata] = field(default_factory=list)
