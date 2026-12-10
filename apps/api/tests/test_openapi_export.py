import json
from pathlib import Path

from app.scripts.export_openapi import main


def test_export_openapi_writes_schema(tmp_path: Path, monkeypatch) -> None:
    output = tmp_path / "openapi.json"
    monkeypatch.setattr("sys.argv", ["export_openapi", "--output", str(output)])

    main()

    payload = json.loads(output.read_text(encoding="utf-8"))
    assert payload["openapi"].startswith("3.")
    assert "/api/v1/roadmap" in payload["paths"]
    assert "/api/v1/tracks" in payload["paths"]
    assert "components" in payload
