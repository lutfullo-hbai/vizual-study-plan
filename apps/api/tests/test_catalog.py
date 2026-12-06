from tests.conftest import FakeResult, make_client


def test_list_tracks_returns_published_tracks() -> None:
    with make_client(
        [FakeResult(rows=[("foundations", "Foundations", "Basics", 1)])]
    ) as client:
        response = client.get("/api/v1/tracks")

    assert response.status_code == 200
    assert response.json() == [
        {
            "slug": "foundations",
            "title": "Foundations",
            "description": "Basics",
            "order_no": 1,
        }
    ]


def test_list_modules_returns_404_problem_for_unknown_track() -> None:
    with make_client([FakeResult(rows=[], scalar=None)]) as client:
        response = client.get("/api/v1/tracks/missing/modules")

    assert response.status_code == 404
    assert response.headers["content-type"].startswith("application/problem+json")
    body = response.json()
    assert body["title"] == "Resource not found"
    assert body["detail"] == "track not found: missing"
    assert body["status"] == 404
    assert "request_id" in body


def test_list_lessons_returns_module_lessons() -> None:
    with make_client(
        [
            FakeResult(rows=[], scalar="module-id"),
            FakeResult(rows=[("what-is-ai", "intro", "AI nima?", "Kirish", 1, 8)]),
        ]
    ) as client:
        response = client.get("/api/v1/modules/intro/lessons")

    assert response.status_code == 200
    assert response.json()[0]["slug"] == "what-is-ai"
    assert response.json()[0]["estimated_minutes"] == 8
