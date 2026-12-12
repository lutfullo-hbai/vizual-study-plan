import json
from pathlib import Path

from app.scripts.content_lint import LintIssue, lint_content


def _schema_dir() -> Path:
    mounted = Path("/content-schemas")
    if mounted.is_dir():
        return mounted
    return Path(__file__).resolve().parents[3] / "packages" / "content-schema" / "schemas"


SCHEMA_DIR = _schema_dir()
LESSON_BODY = (
    "<Hook>\nSizningcha, quti ichiga nima solamiz?\n</Hook>\n"
    '<Scene id="intro-scene" />\n<Practice id="first-practice" />\n<Recall />\n'
    '<GlossaryTip term="variable">O‘zgaruvchi</GlossaryTip>\n'
)
TRANSLATED_BODY = (
    "<Hook>\nWhat do you think is inside the box?\n</Hook>\n"
    '<Scene id="intro-scene" />\n<Practice id="first-practice" />\n<Recall />\n'
    '<GlossaryTip term="variable">Variable</GlossaryTip>\n'
)


def _write_content(root: Path, body: str = LESSON_BODY) -> Path:
    lesson_dir = root / "ai-basics" / "intro" / "first-lesson"
    lesson_dir.mkdir(parents=True)
    (lesson_dir / "translations").mkdir()
    files = {
        root / "ai-basics" / "track.yaml": (
            "slug: ai-basics\ntitle: AI asoslari\nsummary: Kirish\norder: 0\nstatus: draft\n"
            "translations:\n"
            "  - {locale: ru, title: Osnovy AI, summary: Vvedenie}\n"
            "  - {locale: en, title: AI basics, summary: Introduction}\n"
        ),
        root / "ai-basics" / "intro" / "module.yaml": (
            "slug: intro\ntitle: Kirish\nsummary: Boshlanish\norder: 0\n"
            "estimatedMinutes: 8\nlevel: beginner\nstatus: draft\n"
            "translations:\n"
            "  - {locale: ru, title: Vvedenie, summary: Nachalo}\n"
            "  - {locale: en, title: Introduction, summary: Getting started}\n"
        ),
        lesson_dir / "lesson.mdx": (
            "---\nslug: first-lesson\ntitle: Birinchi dars\ntrack: ai-basics\n"
            "module: intro\norder: 0\nestimatedMinutes: 8\n"
            "prerequisites: []\nanalogy: {name: Quti, limit: Quti buyum saqlaydi.}\n"
            "---\n"
            f"{body}"
        ),
        lesson_dir / "scene.json": json.dumps(
            {
                "id": "intro-scene",
                "actors": [{"id": "box", "type": "node", "label": "Quti"}],
                "steps": [{"caption": "Quti tayyor.", "do": [{"type": "show", "actor": "box"}]}],
                "controls": [{"type": "predict", "question": "Nima bo‘ladi?"}],
            }
        ),
        lesson_dir / "quiz.yaml": (
            "questions:\n"
            "  - {type: single, prompt: Savol, explanation: Izoh, "
            "options: [{text: Ha, correct: true}, {text: Yo‘q}]}\n"
            "  - {type: true_false, prompt: Savol, explanation: Izoh, "
            "options: [{text: Ha, correct: true}, {text: Yo‘q, correct: false}]}\n"
            "  - {type: short_text, prompt: Savol, explanation: Izoh, answer: Javob}\n"
        ),
        lesson_dir / "practice.py": 'raise RuntimeError("content lint must not execute this")\n',
        lesson_dir / "glossary.yaml": (
            "terms: [{slug: variable, locale: uz, term: O‘zgaruvchi, "
            "kid_definition: Nomli quti, formal_definition: Qiymat saqlovchi nom}]\n"
        ),
        lesson_dir / "translations" / "ru.mdx": (
            "---\ntitle: Pervyy urok\n---\n" + TRANSLATED_BODY
        ),
        lesson_dir / "translations" / "en.mdx": (
            "---\ntitle: First lesson\n---\n" + TRANSLATED_BODY
        ),
    }
    for source, contents in files.items():
        source.write_text(contents, encoding="utf-8")
    return lesson_dir


def _errors(issues: list[LintIssue]) -> list[str]:
    return [issue.message for issue in issues if not issue.warning]


def test_lint_accepts_valid_content_without_running_practice(tmp_path: Path) -> None:
    _write_content(tmp_path)

    issues = lint_content(tmp_path, SCHEMA_DIR)

    assert _errors(issues) == []
    assert any("native-speaker" in issue.message and issue.warning for issue in issues)


def test_lint_requires_lesson_translations(tmp_path: Path) -> None:
    lesson_dir = _write_content(tmp_path)
    (lesson_dir / "translations" / "ru.mdx").unlink()

    issues = lint_content(tmp_path, SCHEMA_DIR)

    assert any(
        issue.path.name == "ru.mdx" and issue.message == "required content file is missing"
        for issue in issues
    )


def test_lint_reports_schema_and_authoring_violations(tmp_path: Path) -> None:
    lesson_dir = _write_content(
        tmp_path,
        LESSON_BODY + "Bu juda uzun jumla, unda ko‘plab so‘zlar bor va oddiy tarzda "
        "hamma narsani batafsil tushuntirib berishga urinamiz.\n",
    )
    scene_path = lesson_dir / "scene.json"
    scene = json.loads(scene_path.read_text(encoding="utf-8"))
    scene["steps"] = [{"caption": "Quti tayyor.", "do": [{"type": "show", "actor": "box"}]}] * 8
    scene_path.write_text(json.dumps(scene), encoding="utf-8")
    (lesson_dir / "quiz.yaml").write_text("questions: []\n", encoding="utf-8")

    errors = _errors(lint_content(tmp_path, SCHEMA_DIR))

    assert any("is too long" in error for error in errors)
    assert any("questions" in error for error in errors)
    assert any("prohibited wording" in error for error in errors)
    assert any("maximum is 15" in error for error in errors)
