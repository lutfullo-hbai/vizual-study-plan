from tests.conftest import FakeResult, make_client


def test_list_tracks_returns_cursor_page() -> None:
    with make_client(
        [
            FakeResult(
                rows=[
                    ("foundations", "Foundations", "Basics", 1),
                    ("ai-engineering", "AI Engineering", "Build AI", 2),
                ]
            )
        ]
    ) as client:
        response = client.get("/api/v1/tracks?limit=1")

    assert response.status_code == 200
    assert response.json() == {
        "items": [
            {
                "slug": "foundations",
                "title": "Foundations",
                "description": "Basics",
                "order_no": 1,
            }
        ],
        "next_cursor": "1:foundations",
    }


def test_list_tracks_rejects_malformed_cursor() -> None:
    with make_client([]) as client:
        response = client.get("/api/v1/tracks?cursor=not-a-cursor")

    assert response.status_code == 422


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


def test_list_lessons_returns_cursor_page() -> None:
    with make_client(
        [
            FakeResult(rows=[], scalar="module-id"),
            FakeResult(
                rows=[
                    ("first-lesson", "intro", "Birinchi dars", "Kirish", 1, 8),
                    ("next-lesson", "intro", "Keyingi dars", "Davomi", 2, 8),
                ]
            ),
        ]
    ) as client:
        response = client.get("/api/v1/modules/intro/lessons?limit=1")

    assert response.status_code == 200
    assert response.json()["items"][0]["slug"] == "first-lesson"
    assert response.json()["next_cursor"] == "1:first-lesson"
