from __future__ import annotations

from pathlib import Path

from tailrisk.run import replace_block


def test_replace_block_fills_and_refills(tmp_path: Path) -> None:
    doc = tmp_path / "doc.md"
    doc.write_text("a\n<!-- x:start -->\n<!-- x:end -->\nb\n", encoding="utf-8")
    assert replace_block(doc, "x", "first")
    assert doc.read_text(encoding="utf-8") == "a\n<!-- x:start -->\nfirst\n<!-- x:end -->\nb\n"
    assert replace_block(doc, "x", "second")
    assert doc.read_text(encoding="utf-8") == "a\n<!-- x:start -->\nsecond\n<!-- x:end -->\nb\n"
    assert not replace_block(doc, "missing", "z")
    assert not replace_block(tmp_path / "none.md", "x", "z")
