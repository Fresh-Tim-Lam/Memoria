"""dev-annotator 后端读写回归：批注直接写入 KB/.memoria/dev-annotations.jsonl。"""

from __future__ import annotations

from memoria.presentation.api.ui import UIAPI


def test_dev_annotation_backend_roundtrip(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("MEMORIA_MODE", "dev")
    api = UIAPI(kb_path=str(tmp_path))

    result = api.dev_annotation_write([
        {"id": "ann-1", "type": "point", "note": "点选"},
        {"id": "ann-2", "type": "trajectory", "points": [{"selector": "canvas"}], "note": "轨迹"},
    ])
    assert result["status"] == "ok"
    assert result["written"] == 2

    rows = api.dev_annotation_load()
    assert [r["id"] for r in rows] == ["ann-1", "ann-2"]
    assert rows[1]["type"] == "trajectory"
    assert rows[1]["points"][0]["selector"] == "canvas"
