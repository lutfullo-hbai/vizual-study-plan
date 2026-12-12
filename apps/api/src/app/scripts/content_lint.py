import argparse
import ast
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path

import yaml  # type: ignore[import-untyped]
from jsonschema import Draft202012Validator  # type: ignore[import-untyped]
from jsonschema.exceptions import SchemaError  # type: ignore[import-untyped]

from app.scripts.content_source import (
    TRANSLATION_LOCALES,
    ContentImportError,
    _frontmatter,
)

TRANSLATION_SCHEMA = "lesson-translation.schema.json"
SCHEMA_FILES = {
    "track.yaml": "track.schema.json",
    "module.yaml": "module.schema.json",
    "lesson.mdx": "lesson-frontmatter.schema.json",
    "scene.json": "scene.schema.json",
    "quiz.yaml": "quiz.schema.json",
    "practice.yaml": "practice-tests.schema.json",
    "glossary.yaml": "glossary.schema.json",
}
SCHEMA_NAMES = tuple(sorted({*SCHEMA_FILES.values(), TRANSLATION_SCHEMA}))
PROHIBITED_PATTERNS = {
    "oddiy": re.compile(r"(?<!\w)oddiy\w*", re.IGNORECASE),
    "shunchaki": re.compile(r"(?<!\w)shunchaki\w*", re.IGNORECASE),
    "ravshanki": re.compile(r"(?<!\w)ravshanki\w*", re.IGNORECASE),
    "albatta, hamma biladi": re.compile(r"(?<!\w)albatta\s*,?\s*hamma\s+biladi", re.IGNORECASE),
}
WORD_PATTERN = re.compile(r"[^\W_]+(?:[’'-][^\W_]+)*", re.UNICODE)
COMPONENT_PATTERN = re.compile(r"<(Hook|Scene|Practice|Recall)\b")
GLOSSARY_TIP_PATTERN = re.compile(r"<GlossaryTip\b[^>]*\bterm=[\"']([^\"']+)[\"']")
CODE_BLOCK_PATTERN = re.compile(r"```.*?```", re.DOTALL)
INLINE_CODE_PATTERN = re.compile(r"`[^`]*`")
TAG_PATTERN = re.compile(r"<[^>]+>")
MANUAL_REVIEW_NOTE = (
    "Manual checklist remains: one-idea focus, child comprehension, keyboard usability, "
    "and pedagogical approval require human review."
)
TRANSLATION_REVIEW_NOTE = "Translations require native-speaker review before publishing."


@dataclass(frozen=True)
class LintIssue:
    path: Path
    message: str
    warning: bool = False


def _read_document(source: Path, as_json: bool) -> object:
    text = source.read_text(encoding="utf-8")
    return json.loads(text) if as_json else yaml.safe_load(text)


def _load_validators(schema_dir: Path, issues: list[LintIssue]) -> dict[str, Draft202012Validator]:
    validators: dict[str, Draft202012Validator] = {}
    for name in SCHEMA_NAMES:
        source = schema_dir / name
        try:
            schema = _read_document(source, as_json=True)
            if not isinstance(schema, dict) or not all(isinstance(key, str) for key in schema):
                raise ValueError("schema must be a JSON object with string keys")
            Draft202012Validator.check_schema(schema)
            validators[name] = Draft202012Validator(schema)
        except (OSError, UnicodeError, json.JSONDecodeError, SchemaError, ValueError) as error:
            issues.append(LintIssue(source, f"invalid schema: {error}"))
    return validators


def _validate_value(
    source: Path,
    value: object,
    schema_name: str,
    validators: dict[str, Draft202012Validator],
    issues: list[LintIssue],
) -> None:
    validator = validators.get(schema_name)
    if validator is None:
        return
    errors = sorted(
        validator.iter_errors(value),
        key=lambda error: tuple(str(part) for part in error.absolute_path),
    )
    for error in errors:
        location = "/" + "/".join(str(part) for part in error.absolute_path)
        issues.append(LintIssue(source, f"{location}: {error.message}"))


def _ready_file(source: Path, issues: list[LintIssue]) -> bool:
    if source.is_symlink():
        issues.append(LintIssue(source, "symlinks are not allowed in content"))
        return False
    if not source.is_file():
        issues.append(LintIssue(source, "required content file is missing"))
        return False
    return True


def _validated_file(
    source: Path,
    schema_name: str,
    validators: dict[str, Draft202012Validator],
    issues: list[LintIssue],
) -> object | None:
    if not _ready_file(source, issues):
        return None
    try:
        value = _read_document(source, as_json=source.suffix == ".json")
    except (OSError, UnicodeError, json.JSONDecodeError, yaml.YAMLError) as error:
        issues.append(LintIssue(source, f"cannot parse content: {error}"))
        return None
    _validate_value(source, value, schema_name, validators, issues)
    return value


def _child_directories(parent: Path, issues: list[LintIssue]) -> list[Path]:
    try:
        children = sorted(parent.iterdir())
    except OSError as error:
        issues.append(LintIssue(parent, f"cannot read directory: {error}"))
        return []
    directories = []
    for child in children:
        if child.is_symlink():
            issues.append(LintIssue(child, "symlinks are not allowed in content"))
        elif child.is_dir():
            directories.append(child)
    return directories


def _mapping(value: object) -> dict[str, object] | None:
    if isinstance(value, dict) and all(isinstance(key, str) for key in value):
        return value
    return None


def _visible_text(body: str) -> str:
    body = CODE_BLOCK_PATTERN.sub("", body)
    body = INLINE_CODE_PATTERN.sub("", body)
    body = TAG_PATTERN.sub("", body)
    return re.sub(r"\[[^\]]*\]\([^)]+\)", "", body)


def _lint_lesson_text(source: Path, body: str, issues: list[LintIssue]) -> None:
    visible = _visible_text(body)
    components = COMPONENT_PATTERN.findall(CODE_BLOCK_PATTERN.sub("", body))
    if components != ["Hook", "Scene", "Practice", "Recall"]:
        issues.append(
            LintIssue(source, "lesson body must contain Hook, Scene, Practice, Recall in order")
        )
    for wording, pattern in PROHIBITED_PATTERNS.items():
        if pattern.search(visible):
            issues.append(LintIssue(source, f"prohibited wording found: {wording}"))
    for sentence in re.split(r"(?<=[.!?])\s+|\n+", visible):
        words = WORD_PATTERN.findall(sentence)
        if len(words) > 15:
            issues.append(LintIssue(source, f"sentence has {len(words)} words; maximum is 15"))


def _lint_practice(source: Path, issues: list[LintIssue]) -> None:
    if not _ready_file(source, issues):
        return
    try:
        ast.parse(source.read_text(encoding="utf-8"), filename=str(source))
    except (OSError, UnicodeError, SyntaxError) as error:
        issues.append(LintIssue(source, f"practice code has invalid Python syntax: {error}"))


def _lint_catalog_translations(source: Path, value: object, issues: list[LintIssue]) -> None:
    mapping = _mapping(value)
    translations = mapping.get("translations") if mapping is not None else None
    if not isinstance(translations, list):
        return
    locales = [
        item["locale"] for item in translations if isinstance(item, dict) and "locale" in item
    ]
    if len(locales) != len(set(locales)):
        issues.append(LintIssue(source, "translation locales must be unique"))


def _lint_lesson_translations(
    lesson_dir: Path,
    glossary: object | None,
    validators: dict[str, Draft202012Validator],
    issues: list[LintIssue],
) -> None:
    directory = lesson_dir / "translations"
    if directory.is_symlink():
        issues.append(LintIssue(directory, "symlinks are not allowed in content"))
        return
    if not directory.is_dir():
        issues.append(LintIssue(directory, "required translation directory is missing"))
        return
    for locale in TRANSLATION_LOCALES:
        source = directory / f"{locale}.mdx"
        if not _ready_file(source, issues):
            continue
        metadata: dict[str, object] | None = None
        body = ""
        try:
            raw_metadata, body = _frontmatter(source)
            metadata = raw_metadata
            _validate_value(source, metadata, TRANSLATION_SCHEMA, validators, issues)
        except (ContentImportError, OSError, UnicodeError, yaml.YAMLError) as error:
            issues.append(LintIssue(source, f"cannot parse frontmatter: {error}"))
        if metadata is None:
            continue
        if not body.strip():
            issues.append(LintIssue(source, "translated lesson body is empty"))
        _lint_lesson_text(source, body, issues)
        if glossary is not None:
            _lint_glossary_references(source, body, glossary, issues)


def _lint_glossary_references(
    source: Path, body: str, glossary: object, issues: list[LintIssue]
) -> None:
    mapping = _mapping(glossary)
    terms = mapping.get("terms") if mapping is not None else None
    if not isinstance(terms, list):
        return
    slugs = {
        term["slug"]
        for term in terms
        if isinstance(term, dict) and isinstance(term.get("slug"), str)
    }
    references = set(GLOSSARY_TIP_PATTERN.findall(body))
    for slug in sorted(references - slugs):
        issues.append(LintIssue(source, f"GlossaryTip references unknown glossary slug {slug!r}"))
    for slug in sorted(slugs - references):
        issues.append(LintIssue(source, f"glossary term {slug!r} needs a GlossaryTip reference"))


def _lint_lesson(
    lesson_dir: Path,
    track_slug: str | None,
    module_slug: str | None,
    validators: dict[str, Draft202012Validator],
    issues: list[LintIssue],
) -> None:
    lesson_file = lesson_dir / "lesson.mdx"
    metadata: dict[str, object] | None = None
    body = ""
    if _ready_file(lesson_file, issues):
        try:
            raw_metadata, body = _frontmatter(lesson_file)
            metadata = raw_metadata
            _validate_value(lesson_file, metadata, SCHEMA_FILES["lesson.mdx"], validators, issues)
        except (ContentImportError, OSError, UnicodeError, yaml.YAMLError) as error:
            issues.append(LintIssue(lesson_file, f"cannot parse frontmatter: {error}"))
    if metadata is not None:
        slug = metadata.get("slug")
        if isinstance(slug, str) and slug != lesson_dir.name:
            issues.append(LintIssue(lesson_file, "slug must match the lesson directory"))
        if metadata.get("track") != track_slug:
            issues.append(LintIssue(lesson_file, "track must match the track directory"))
        if metadata.get("module") != module_slug:
            issues.append(LintIssue(lesson_file, "module must match the module directory"))

    if metadata is not None:
        _lint_lesson_text(lesson_file, body, issues)
    _validated_file(lesson_dir / "scene.json", SCHEMA_FILES["scene.json"], validators, issues)
    _validated_file(lesson_dir / "quiz.yaml", SCHEMA_FILES["quiz.yaml"], validators, issues)
    glossary = _validated_file(
        lesson_dir / "glossary.yaml", SCHEMA_FILES["glossary.yaml"], validators, issues
    )
    _lint_practice(lesson_dir / "practice.py", issues)
    practice_tests_path = lesson_dir / "practice.yaml"
    if practice_tests_path.exists() or practice_tests_path.is_symlink():
        practice_tests = _validated_file(
            practice_tests_path, SCHEMA_FILES["practice.yaml"], validators, issues
        )
        tests_mapping = _mapping(practice_tests)
        tests_value = tests_mapping.get("tests") if tests_mapping is not None else None
        if isinstance(tests_value, list):
            for item in tests_value:
                if not isinstance(item, dict):
                    continue
                code = item.get("code")
                if not isinstance(code, str):
                    continue
                try:
                    ast.parse(code, filename=str(practice_tests_path))
                except SyntaxError as error:
                    issues.append(
                        LintIssue(
                            practice_tests_path,
                            f"practice test code has invalid Python syntax: {error}",
                        )
                    )
    if metadata is not None and glossary is not None:
        _lint_glossary_references(lesson_file, body, glossary, issues)
    _lint_lesson_translations(lesson_dir, glossary, validators, issues)


def lint_content(root: Path, schema_dir: Path) -> list[LintIssue]:
    issues: list[LintIssue] = []
    if root.is_symlink():
        return [LintIssue(root, "content directory cannot be a symlink")]
    if not root.is_dir():
        return [LintIssue(root, "content directory does not exist")]
    validators = _load_validators(schema_dir, issues)
    for track_dir in _child_directories(root, issues):
        track = _validated_file(
            track_dir / "track.yaml", SCHEMA_FILES["track.yaml"], validators, issues
        )
        _lint_catalog_translations(track_dir / "track.yaml", track, issues)
        track_mapping = _mapping(track)
        track_slug = track_mapping.get("slug") if track_mapping is not None else None
        if isinstance(track_slug, str) and track_slug != track_dir.name:
            issues.append(
                LintIssue(track_dir / "track.yaml", "slug must match the track directory")
            )
        for module_dir in _child_directories(track_dir, issues):
            module = _validated_file(
                module_dir / "module.yaml", SCHEMA_FILES["module.yaml"], validators, issues
            )
            _lint_catalog_translations(module_dir / "module.yaml", module, issues)
            module_mapping = _mapping(module)
            module_slug = module_mapping.get("slug") if module_mapping is not None else None
            if isinstance(module_slug, str) and module_slug != module_dir.name:
                issues.append(
                    LintIssue(module_dir / "module.yaml", "slug must match the module directory")
                )
            for lesson_dir in _child_directories(module_dir, issues):
                _lint_lesson(
                    lesson_dir,
                    track_slug if isinstance(track_slug, str) else None,
                    module_slug if isinstance(module_slug, str) else None,
                    validators,
                    issues,
                )

    issues.extend(
        [
            LintIssue(root, MANUAL_REVIEW_NOTE, warning=True),
            LintIssue(root, TRANSLATION_REVIEW_NOTE, warning=True),
        ]
    )
    return sorted(issues, key=lambda issue: (str(issue.path), issue.warning, issue.message))


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate Visual Academy lesson content.")
    parser.add_argument("--content-dir", type=Path, default=Path("/content"))
    parser.add_argument("--schema-dir", type=Path, default=Path("/content-schemas"))
    args = parser.parse_args()
    issues = lint_content(args.content_dir, args.schema_dir)
    for issue in issues:
        level = "warning" if issue.warning else "error"
        stream = sys.stdout if issue.warning else sys.stderr
        print(f"{level}: {issue.path}: {issue.message}", file=stream)
    if any(not issue.warning for issue in issues):
        sys.exit(1)


if __name__ == "__main__":
    main()
