from tests.conftest import FakeResult, make_client


def test_roadmap_returns_typed_nodes_and_edges() -> None:
    with make_client(
        [
            FakeResult(rows=[("track-id", "ai", "AI", 1)]),
            FakeResult(rows=[("module-id", "intro", "ai", "Introduction", 1, 12)]),
            FakeResult(
                rows=[
                    ("lesson-1", "first", "intro", "ai", "First lesson", 1, 8),
                    ("lesson-2", "second", "intro", "ai", "Second lesson", 2, 10),
                ]
            ),
            FakeResult(rows=[("lesson-2", "lesson-1")]),
        ]
    ) as client:
        response = client.get("/api/v1/roadmap?locale=ru")

    assert response.status_code == 200
    body = response.json()
    assert [node["type"] for node in body["nodes"]] == [
        "track",
        "module",
        "lesson",
        "lesson",
    ]
    assert body["nodes"][2]["id"] == "lesson:ai/intro/first"
    assert body["edges"] == [
        {
            "source": "track:ai",
            "target": "module:ai/intro",
            "type": "contains",
        },
        {
            "source": "module:ai/intro",
            "target": "lesson:ai/intro/first",
            "type": "contains",
        },
        {
            "source": "module:ai/intro",
            "target": "lesson:ai/intro/second",
            "type": "contains",
        },
        {
            "source": "lesson:ai/intro/first",
            "target": "lesson:ai/intro/second",
            "type": "prerequisite",
        },
    ]


def test_roadmap_returns_empty_graph_when_catalog_is_empty() -> None:
    with make_client([FakeResult(rows=[]), FakeResult(rows=[]), FakeResult(rows=[])]) as client:
        response = client.get("/api/v1/roadmap")

    assert response.status_code == 200
    assert response.json() == {"nodes": [], "edges": []}
