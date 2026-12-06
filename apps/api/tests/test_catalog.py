from app.main import app
from tests.conftest import FakeResult, make_client


def test_list_tracks_returns_published_tracks() -> None:
    client = make_client(
        [FakeResult(rows=[("foundations", "Foundations", "Basics", 1)])]
    )
    response = client.get("/api/v1/tracks")
    app.dependency_overrides.clear()

    assert response.status_code == 200
    assert response.json() == [
        {
            "slug": "foundations",
            "title": "Foundations",
            "description": "Basics",
            "order_no": 1,
        }
    ]


def test_list_modules_returns_404_for_unknown_track() -> None:
    client = make_client([FakeResult(rows=[], scalar=None)])
    response = client.get("/api/v1/tracks/missing/modules")
    app.dependency_overrides.clear()

    assert response.status_code == 404
    assert response.json()["detail"] == "track not found: missing"


def test_list_lessons_returns_module_lessons() -> None:
    client = make_client(
        [
            FakeResult(rows=[], scalar="module-id"),
            FakeResult(
                rows=[
                    (
                        "what-is-ai",
                        "intro",
                        "AI nima?",
                        "Kirish",
                        1,
                        8,
                    )
                ]
            ),
        ]
    )
    response = client.get("/api/v1/modules/intro/lessons")
    app.dependency_overrides.clear()

    assert response.status_code == 200
    assert response.json()[0]["slug"] == "what-is-ai"
    assert response.json()[0]["estimated_minutes"] == 8
