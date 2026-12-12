from app.application.dto.glossary import GlossaryEntry
from tests.conftest import FakeResult, make_client


def test_glossary_list_returns_locale_scoped_cursor_page() -> None:
    with make_client(
        [
            FakeResult(
                rows=[
                    ("agent", "uz", "Agent", "Yordamchi", "Vazifani bajaruvchi dastur"),
                    ("model", "uz", "Model", "Namuna", "Ma'lumotdan o'rgangan tizim"),
                ]
            )
        ]
    ) as client:
        response = client.get("/api/v1/glossary?locale=uz&limit=1")

    assert response.status_code == 200
    assert response.json() == {
        "items": [
            {
                "slug": "agent",
                "locale": "uz",
                "term": "Agent",
                "kid_definition": "Yordamchi",
                "formal_definition": "Vazifani bajaruvchi dastur",
            }
        ],
        "next_cursor": "agent",
    }


def test_glossary_list_rejects_invalid_cursor_and_locale() -> None:
    with make_client([]) as client:
        assert client.get("/api/v1/glossary?cursor=bad_cursor").status_code == 422
        assert client.get("/api/v1/glossary?locale=fr").status_code == 422


def test_glossary_detail_returns_term() -> None:
    term = GlossaryEntry(
        slug="variable",
        locale="uz",
        term="O'zgaruvchi",
        kid_definition="Nomli quti",
        formal_definition="Qiymat saqlovchi nomlangan joy",
    )
    with make_client(
        [
            FakeResult(
                rows=[
                    (
                        term.slug,
                        term.locale,
                        term.term,
                        term.kid_definition,
                        term.formal_definition,
                    )
                ]
            )
        ]
    ) as client:
        response = client.get("/api/v1/glossary/variable?locale=uz")

    assert response.status_code == 200
    assert response.json()["slug"] == "variable"
    assert response.json()["kid_definition"] == "Nomli quti"


def test_glossary_detail_returns_problem_for_missing_term() -> None:
    with make_client([FakeResult(rows=[], scalar=None)]) as client:
        response = client.get("/api/v1/glossary/missing")

    assert response.status_code == 404
    assert response.headers["content-type"].startswith("application/problem+json")
    assert response.json()["detail"] == "glossary term not found: missing"
