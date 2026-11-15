"""联想/联系型知识点 leaf 图谱：不继承上一站背景 ghost。

2026-11-15 人的裁决（BACKGROUND-STACK §12）：
- 点击联想知识点进入它自身图谱时，只保留关联桥节点（示例知识点）用于返回；
- 不保留上一站整张背景图 / L0_1 ghost；
- 点击桥节点 = 返回上一站，不打开文件预览。

本测试钉住 app.js 的接线；真实多级图行为由 dev CDP 验证。
"""

from __future__ import annotations

from pathlib import Path

APP = Path(__file__).resolve().parents[1] / "src" / "memoria" / "ui" / "static" / "app" / "js" / "app.js"


def _src() -> str:
    return APP.read_text(encoding="utf-8")


def test_association_leaf_drops_background_ghost() -> None:
    src = _src()
    assert "const isAssociationLeaf = edges.length > 0 && neighborIds.size > 0;" in src
    assert "returnViaBridge" in src
    assert "backgroundGhost = null; // 不保留上一站 L0_1 ghost" in src


def test_bridge_node_click_returns_before_file_preview() -> None:
    src = _src()
    # 顺序必须是：先判断桥节点返回，再 openGraphEditorJumpPreview
    bridge_pos = src.index("curEntry.returnViaBridge")
    preview_pos = src.index("openGraphEditorJumpPreview(node_id);", bridge_pos)
    assert bridge_pos < preview_pos
    assert "backMultilevelView();" in src[bridge_pos:preview_pos]
