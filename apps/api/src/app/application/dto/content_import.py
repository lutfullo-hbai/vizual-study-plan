from dataclasses import dataclass


@dataclass(frozen=True)
class TrackMetadata:
    slug: str
    title: str
    summary: str
    order: int
    icon: str | None
    status: str


@dataclass(frozen=True)
class ModuleMetadata:
    slug: str
    title: str
    summary: str
    order: int
    estimated_minutes: int | None
    level: str | None
    status: str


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
class LessonBundle:
    track: TrackMetadata
    module: ModuleMetadata
    frontmatter: LessonMetadata
    body_mdx: str
    scene_key: str
    glossary_terms: list[GlossaryMetadata]
    content_path: str
    content_hash: str
