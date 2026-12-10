from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Annotated, Literal

import yaml  # type: ignore[import-untyped]
from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator

from app.application.dto.content_import import (
    CatalogTranslation,
    GlossaryMetadata,
    LessonBundle,
    LessonMetadata,
    LessonTranslationMetadata,
    ModuleMetadata,
    PracticeTestMetadata,
    QuizOptionMetadata,
    QuizQuestionMetadata,
    TrackMetadata,
)

CONTENT_FILES = ("lesson.mdx", "scene.json", "quiz.yaml", "practice.py", "glossary.yaml")
TRANSLATION_LOCALES = ("ru", "en")
SLUG_PATTERN = r"^[a-z0-9]+(?:-[a-z0-9]+)*$"


class ContentImportError(ValueError):
    pass


class _ContentModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class _Analogy(_ContentModel):
    name: str = Field(min_length=1)
    limit: str = Field(min_length=1)


class _CatalogTranslation(_ContentModel):
    locale: Literal["ru", "en"]
    title: str = Field(min_length=1, max_length=200)
    summary: str


class TrackManifest(_ContentModel):
    slug: str = Field(pattern=SLUG_PATTERN)
    title: str = Field(min_length=1, max_length=200)
    summary: str
    order: int = Field(ge=0)
    icon: str | None = Field(default=None, max_length=64)
    status: Literal["draft", "published"]
    translations: list[_CatalogTranslation] = Field(default_factory=list)

    @field_validator("translations")
    @classmethod
    def translations_are_unique(
        cls, values: list[_CatalogTranslation]
    ) -> list[_CatalogTranslation]:
        if len({value.locale for value in values}) != len(values):
            raise ValueError("translation locales must be unique")
        return values


class ModuleManifest(_ContentModel):
    slug: str = Field(pattern=SLUG_PATTERN)
    title: str = Field(min_length=1, max_length=200)
    summary: str
    order: int = Field(ge=0)
    estimated_minutes: int | None = Field(default=None, alias="estimatedMinutes", ge=1)
    level: Literal["beginner", "intermediate", "advanced"] | None = None
    status: Literal["draft", "published"]
    translations: list[_CatalogTranslation] = Field(default_factory=list)

    @field_validator("translations")
    @classmethod
    def translations_are_unique(
        cls, values: list[_CatalogTranslation]
    ) -> list[_CatalogTranslation]:
        if len({value.locale for value in values}) != len(values):
            raise ValueError("translation locales must be unique")
        return values


class LessonFrontmatter(_ContentModel):
    slug: str = Field(pattern=SLUG_PATTERN)
    title: str = Field(min_length=1, max_length=200)
    track: str = Field(pattern=SLUG_PATTERN)
    module: str = Field(pattern=SLUG_PATTERN)
    order: int = Field(ge=0)
    estimated_minutes: int = Field(alias="estimatedMinutes", ge=5, le=10)
    prerequisites: list[Annotated[str, Field(pattern=SLUG_PATTERN)]]
    analogy: _Analogy

    @field_validator("prerequisites")
    @classmethod
    def prerequisites_are_unique(cls, values: list[str]) -> list[str]:
        if len(values) != len(set(values)):
            raise ValueError("prerequisite slugs must be unique")
        return values


class LessonTranslation(_ContentModel):
    title: str = Field(min_length=1, max_length=200)
    summary: str = ""


class GlossarySourceTerm(_ContentModel):
    slug: str = Field(pattern=SLUG_PATTERN, max_length=120)
    locale: Literal["uz", "ru", "en"]
    term: str = Field(min_length=1, max_length=200)
    kid_definition: str = Field(min_length=1)
    formal_definition: str = Field(min_length=1)


class GlossaryFile(_ContentModel):
    terms: list[GlossarySourceTerm] = Field(min_length=1)

    @field_validator("terms")
    @classmethod
    def term_keys_are_unique(cls, terms: list[GlossarySourceTerm]) -> list[GlossarySourceTerm]:
        keys = [(term.slug, term.locale) for term in terms]
        if len(keys) != len(set(keys)):
            raise ValueError("glossary slug and locale pairs must be unique")
        return terms


class QuizOptionSource(BaseModel):
    model_config = ConfigDict(extra="forbid")

    text: str = Field(min_length=1)
    correct: bool = False


class QuizQuestionSource(BaseModel):
    model_config = ConfigDict(extra="allow")

    type: Literal["single", "multiple", "true_false", "short_text"]
    prompt: str = Field(min_length=1)
    explanation: str = Field(min_length=1)
    options: list[QuizOptionSource] = Field(default_factory=list)


class QuizFile(_ContentModel):
    questions: list[QuizQuestionSource] = Field(min_length=3, max_length=3)


class PracticeTestSource(_ContentModel):
    name: str = Field(min_length=1)
    code: str = Field(min_length=1)


class PracticeTestsFile(_ContentModel):
    tests: list[PracticeTestSource] = Field(min_length=1)


@dataclass(frozen=True)
class ParsedLesson:
    frontmatter: LessonMetadata
    body: str
    scene_key: str
    glossary_terms: list[GlossaryMetadata]
    files: list[Path]
    translations: list[LessonTranslationMetadata]
    scene_config: dict[str, object]
    quiz: list[QuizQuestionMetadata]
    starter_code: str
    practice_tests: list[PracticeTestMetadata]


def _mapping(value: object, source: Path) -> dict[str, object]:
    if not isinstance(value, dict) or not all(isinstance(key, str) for key in value):
        raise ContentImportError(f"{source}: expected an object with string keys")
    return value


def _read_text(source: Path) -> str:
    if source.is_symlink():
        raise ContentImportError(f"{source}: symlinks are not allowed in content")
    return source.read_text(encoding="utf-8")


def _load_yaml(source: Path) -> dict[str, object]:
    return _mapping(yaml.safe_load(_read_text(source)), source)


def _load_json(source: Path) -> dict[str, object]:
    return _mapping(json.loads(_read_text(source)), source)


def _validate[ContentModel: BaseModel](
    model: type[ContentModel], value: dict[str, object], source: Path
) -> ContentModel:
    try:
        return model.model_validate(value)
    except ValidationError as error:
        raise ContentImportError(f"{source}: {error}") from error


def _frontmatter(source: Path) -> tuple[dict[str, object], str]:
    lines = _read_text(source).splitlines(keepends=True)
    if not lines or lines[0].strip() != "---":
        raise ContentImportError(f"{source}: missing YAML frontmatter")
    end = next((i for i, line in enumerate(lines[1:], 1) if line.strip() == "---"), None)
    if end is None:
        raise ContentImportError(f"{source}: unterminated YAML frontmatter")
    metadata = _mapping(yaml.safe_load("".join(lines[1:end])), source)
    return metadata, "".join(lines[end + 1 :]).lstrip()


def _hash_lesson(files: list[Path], root: Path) -> str:
    digest = hashlib.sha256()
    for source in sorted(files):
        relative = source.relative_to(root).as_posix().encode()
        contents = _read_text(source).encode()
        digest.update(len(relative).to_bytes(4, "big"))
        digest.update(relative)
        digest.update(len(contents).to_bytes(8, "big"))
        digest.update(contents)
    return digest.hexdigest()


def _directories(parent: Path) -> list[Path]:
    directories = []
    for path in sorted(parent.iterdir()):
        if path.is_symlink():
            raise ContentImportError(f"{path}: symlinks are not allowed in content")
        if path.is_dir():
            directories.append(path)
    return directories


def _read_lesson(lesson_dir: Path) -> ParsedLesson:
    files = [lesson_dir / name for name in CONTENT_FILES]
    missing = [source.name for source in files if not source.is_file()]
    if missing:
        raise ContentImportError(f"{lesson_dir}: missing {', '.join(missing)}")
    translation_dir = lesson_dir / "translations"
    if translation_dir.is_symlink() or not translation_dir.is_dir():
        raise ContentImportError(f"{translation_dir}: required translation directory is missing")
    translation_files = [translation_dir / f"{locale}.mdx" for locale in TRANSLATION_LOCALES]
    missing_translations = [source.name for source in translation_files if not source.is_file()]
    if missing_translations:
        raise ContentImportError(f"{translation_dir}: missing {', '.join(missing_translations)}")
    for source in [*files, *translation_files]:
        if source.is_symlink():
            raise ContentImportError(f"{source}: symlinks are not allowed in content")
    lesson_file = files[0]
    metadata, body = _frontmatter(lesson_file)
    parsed = _validate(LessonFrontmatter, metadata, lesson_file)
    scene = _load_json(files[1])
    if not isinstance(scene.get("id"), str):
        raise ContentImportError(f"{files[1]}: scene id must be a string")
    glossary = _validate(GlossaryFile, _load_yaml(files[4]), files[4])
    quiz_file = _validate(QuizFile, _load_yaml(files[2]), files[2])
    starter_code = _read_text(files[3])
    practice_tests: list[PracticeTestMetadata] = []
    practice_tests_file = lesson_dir / "practice.yaml"
    if practice_tests_file.is_file():
        parsed_tests = _validate(
            PracticeTestsFile, _load_yaml(practice_tests_file), practice_tests_file
        )
        practice_tests = [PracticeTestMetadata(item.name, item.code) for item in parsed_tests.tests]
    frontmatter = LessonMetadata(
        slug=parsed.slug,
        title=parsed.title,
        track=parsed.track,
        module=parsed.module,
        order=parsed.order,
        estimated_minutes=parsed.estimated_minutes,
        prerequisites=parsed.prerequisites,
    )
    glossary_terms = [
        GlossaryMetadata(
            slug=term.slug,
            locale=term.locale,
            term=term.term,
            kid_definition=term.kid_definition,
            formal_definition=term.formal_definition,
        )
        for term in glossary.terms
    ]
    translations = []
    for locale, source in zip(TRANSLATION_LOCALES, translation_files, strict=True):
        metadata, translated_body = _frontmatter(source)
        translated = _validate(LessonTranslation, metadata, source)
        translations.append(
            LessonTranslationMetadata(locale, translated.title, translated.summary, translated_body)
        )
    quiz = [
        QuizQuestionMetadata(
            type=item.type,
            prompt=item.prompt,
            explanation=item.explanation,
            options=[QuizOptionMetadata(option.text, option.correct) for option in item.options],
            payload=dict(item.model_extra or {}),
        )
        for item in quiz_file.questions
    ]
    return ParsedLesson(
        frontmatter,
        body,
        str(scene["id"]),
        glossary_terms,
        [*files, *translation_files],
        translations,
        scene,
        quiz,
        starter_code,
        practice_tests,
    )


def _lesson_bundle(
    lesson_dir: Path,
    track: TrackMetadata,
    module: ModuleMetadata,
    root: Path,
    parsed: ParsedLesson,
) -> LessonBundle:
    frontmatter = parsed.frontmatter
    if frontmatter.slug != lesson_dir.name or frontmatter.track != track.slug:
        raise ContentImportError(f"{lesson_dir}: slugs must match the folder path")
    if frontmatter.module != module.slug:
        raise ContentImportError(f"{lesson_dir}: slugs must match the folder path")
    return LessonBundle(
        track=track,
        module=module,
        frontmatter=frontmatter,
        body_mdx=parsed.body,
        scene_key=parsed.scene_key,
        glossary_terms=parsed.glossary_terms,
        content_path=lesson_dir.relative_to(root).as_posix(),
        content_hash=_hash_lesson(parsed.files, root),
        translations=parsed.translations,
        scene=parsed.scene_config,
        quiz=parsed.quiz,
        starter_code=parsed.starter_code,
        practice_tests=parsed.practice_tests,
    )


def _load_track(track_dir: Path) -> TrackMetadata:
    source = track_dir / "track.yaml"
    manifest = _validate(TrackManifest, _load_yaml(source), source)
    if manifest.slug != track_dir.name:
        raise ContentImportError(f"{source}: slug must match its directory")
    return TrackMetadata(
        manifest.slug,
        manifest.title,
        manifest.summary,
        manifest.order,
        manifest.icon,
        manifest.status,
        [
            CatalogTranslation(item.locale, item.title, item.summary)
            for item in manifest.translations
        ],
    )


def _load_module(module_dir: Path) -> ModuleMetadata:
    source = module_dir / "module.yaml"
    manifest = _validate(ModuleManifest, _load_yaml(source), source)
    if manifest.slug != module_dir.name:
        raise ContentImportError(f"{source}: slug must match its directory")
    return ModuleMetadata(
        manifest.slug,
        manifest.title,
        manifest.summary,
        manifest.order,
        manifest.estimated_minutes,
        manifest.level,
        manifest.status,
        [
            CatalogTranslation(item.locale, item.title, item.summary)
            for item in manifest.translations
        ],
    )


def load_content(root: Path) -> list[LessonBundle]:
    if not root.is_dir():
        raise ContentImportError(f"{root}: content directory does not exist")
    bundles: list[LessonBundle] = []
    seen_slugs: set[str] = set()
    glossary_by_key: dict[tuple[str, str], GlossaryMetadata] = {}
    for track_dir in _directories(root):
        track = _load_track(track_dir)
        for module_dir in _directories(track_dir):
            module = _load_module(module_dir)
            for lesson_dir in _directories(module_dir):
                parsed = _read_lesson(lesson_dir)
                slug = parsed.frontmatter.slug
                if slug in seen_slugs:
                    raise ContentImportError(f"{lesson_dir}: duplicate lesson slug {slug!r}")
                seen_slugs.add(slug)
                for term in parsed.glossary_terms:
                    key = (term.slug, term.locale)
                    existing = glossary_by_key.get(key)
                    if existing is not None and existing != term:
                        raise ContentImportError(
                            f"{lesson_dir / 'glossary.yaml'}: conflicting definition for "
                            f"{term.slug!r} ({term.locale})"
                        )
                    glossary_by_key[key] = term
                bundles.append(_lesson_bundle(lesson_dir, track, module, root, parsed))
    return bundles
