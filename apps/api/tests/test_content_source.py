from pathlib import Path

import pytest
from pydantic import ValidationError

from app.scripts.content_source import (
    GlossaryFile,
    LessonFrontmatter,
    LessonTranslation,
    TrackManifest,
)
from app.scripts.content_source import _frontmatter as parse_frontmatter


def _frontmatter() -> dict[str, object]:
    return {
        "slug": "first-lesson",
        "title": "Birinchi dars",
        "track": "ai-basics",
        "module": "intro",
        "order": 0,
        "estimatedMinutes": 8,
        "prerequisites": ["setup"],
        "analogy": {"name": "Quti", "limit": "Faqat bitta narsa"},
    }


def test_frontmatter_accepts_schema_aliases() -> None:
    parsed = LessonFrontmatter.model_validate(_frontmatter())

    assert parsed.estimated_minutes == 8
    assert parsed.prerequisites == ["setup"]


def test_frontmatter_parser_returns_body_without_metadata(tmp_path: Path) -> None:
    source = tmp_path / "lesson.mdx"
    source.write_text("---\nslug: first-lesson\n---\nDars matni.\n", encoding="utf-8")

    metadata, body = parse_frontmatter(source)

    assert metadata == {"slug": "first-lesson"}
    assert body == "Dars matni.\n"


@pytest.mark.parametrize(
    ("field", "value"),
    [("estimatedMinutes", 11), ("prerequisites", ["setup", "setup"])],
)
def test_frontmatter_rejects_invalid_values(field: str, value: object) -> None:
    data = _frontmatter()
    data[field] = value

    with pytest.raises(ValidationError):
        LessonFrontmatter.model_validate(data)


def test_track_manifest_rejects_duplicate_translation_locales() -> None:
    translation = {"locale": "ru", "title": "Osnovy", "summary": "Vvedenie"}

    with pytest.raises(ValidationError, match="translation locales must be unique"):
        TrackManifest.model_validate(
            {
                "slug": "ai-basics",
                "title": "AI asoslari",
                "summary": "Kirish",
                "order": 0,
                "status": "draft",
                "translations": [translation, translation],
            }
        )


def test_track_manifest_rejects_uzbek_translation_entry() -> None:
    with pytest.raises(ValidationError):
        TrackManifest.model_validate(
            {
                "slug": "ai-basics",
                "title": "AI asoslari",
                "summary": "Kirish",
                "order": 0,
                "status": "draft",
                "translations": [{"locale": "uz", "title": "AI asoslari", "summary": "Kirish"}],
            }
        )


def test_lesson_translation_summary_defaults_to_empty() -> None:
    parsed = LessonTranslation.model_validate({"title": "First lesson"})

    assert parsed.summary == ""


def test_glossary_file_rejects_duplicate_locale_keys() -> None:
    term = {
        "slug": "variable",
        "locale": "uz",
        "term": "O'zgaruvchi",
        "kid_definition": "Nomli quti",
        "formal_definition": "Qiymat saqlovchi nomlangan joy",
    }

    with pytest.raises(ValidationError, match="slug and locale pairs must be unique"):
        GlossaryFile.model_validate({"terms": [term, term]})
