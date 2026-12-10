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
        response = client.get("/api/v1/tracks?limit=1&locale=ru")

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


def test_list_tracks_rejects_unsupported_locale() -> None:
    with make_client([]) as client:
        response = client.get("/api/v1/tracks?locale=fr")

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
            FakeResult(rows=[("module-id",)]),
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


def test_track_scoped_lesson_list_uses_parent_track() -> None:
    with make_client(
        [
            FakeResult(rows=[("module-id",)]),
            FakeResult(rows=[("first-lesson", "intro", "Birinchi dars", "Kirish", 1, 8)]),
        ]
    ) as client:
        response = client.get("/api/v1/tracks/foundations/modules/intro/lessons")

    assert response.status_code == 200
    assert response.json()["items"][0]["slug"] == "first-lesson"


def test_legacy_lesson_list_reports_ambiguous_module_slug() -> None:
    with make_client([FakeResult(rows=[("module-a",), ("module-b",)])]) as client:
        response = client.get("/api/v1/modules/intro/lessons")

    assert response.status_code == 409
    assert response.headers["content-type"].startswith("application/problem+json")
    assert response.json()["code"] == "resource_ambiguous"


def test_detail_routes_return_nested_catalog_content() -> None:
    lesson_row = (
        "first-lesson",
        "intro",
        "Birinchi dars",
        "Kirish",
        1,
        8,
        "Dars matni.",
        "intro-scene",
        {"id": "intro-scene", "actors": [], "steps": [], "controls": []},
    )
    with make_client([FakeResult(rows=[("foundations", "Foundations", "Asoslar", 1)])]) as client:
        track_response = client.get("/api/v1/tracks/foundations?locale=ru")
    with make_client(
        [FakeResult(rows=[("intro", "foundations", "Kirish", "Boshlanish", 1)])]
    ) as client:
        module_response = client.get("/api/v1/tracks/foundations/modules/intro?locale=ru")
    with make_client([FakeResult(rows=[lesson_row])]) as client:
        lesson_response = client.get(
            "/api/v1/tracks/foundations/modules/intro/lessons/first-lesson?locale=ru"
        )

    assert track_response.status_code == 200, track_response.text
    assert module_response.status_code == 200, module_response.text
    assert lesson_response.status_code == 200, lesson_response.text
    assert track_response.json()["slug"] == "foundations"
    assert track_response.json()["title"] == "Foundations"
    assert module_response.json()["track_slug"] == "foundations"
    assert lesson_response.json()["body_mdx"] == "Dars matni."
    assert lesson_response.json()["scene_key"] == "intro-scene"
    assert lesson_response.json()["scene"]["id"] == "intro-scene"
