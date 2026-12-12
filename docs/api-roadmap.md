# Roadmap graph API

`GET /api/v1/roadmap?locale=uz|ru|en` returns the published catalog as a flat
graph. `locale` defaults to `uz`; node titles use the requested translation and
fall back to the Uzbek source.

```json
{
  "nodes": [
    {
      "id": "track:ai",
      "type": "track",
      "slug": "ai",
      "title": "AI",
      "order_no": 1,
      "estimated_minutes": null
    }
  ],
  "edges": [
    {
      "source": "track:ai",
      "target": "module:ai/intro",
      "type": "contains"
    }
  ]
}
```

Node IDs use the hierarchy path to remain unique when module or lesson slugs
repeat under different parents. `contains` edges point from parent to child.
`prerequisite` edges point from the required lesson to the lesson that depends
on it. Unpublished, deleted, or untranslated lessons are omitted, along with
edges whose endpoints are not present in the graph.

Nodes are ordered by hierarchy and each level's `order_no`, then slug.
