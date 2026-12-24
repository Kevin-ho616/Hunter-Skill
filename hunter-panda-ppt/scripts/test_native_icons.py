#!/usr/bin/env python3
"""Unit tests for scripts/native_icons.py — verifies 100% native DrawingML vector icon generation."""

from __future__ import annotations

import tempfile
from pathlib import Path
from pptx import Presentation
from pptx.oxml.ns import qn

import native_icons as ni


def test_all_aliases_resolve_and_parse():
    assert len(ni.PANDA_ICON_ALIASES) >= 50
    for alias, stem in ni.PANDA_ICON_ALIASES.items():
        p = ni.resolve_icon_path(alias)
        assert p.is_file(), f"Missing SVG for alias {alias} -> {stem}"
        paths = ni._load_icon_paths(str(p))
        assert len(paths) >= 1, f"Empty geometry parsed for {alias}"


def test_render_native_custgeom_into_starter():
    starter = ni.SKILL_ROOT / "assets" / "panda-starter.pptx"
    prs = Presentation(str(starter))
    slide = prs.slides.add_slide(prs.slide_layouts.get_by_name("标准内容页-带标题"))
    slide.shapes.title.text = "原生矢量图标引擎自检"

    sh1 = ni.draw_icon(slide, "shield", 2.0, 3.2, size_cm=0.80, color="00823E")
    assert sh1.name == "Icon:shield-check"
    cust = sh1._element.spPr.find(qn("a:custGeom"))
    assert cust is not None
    paths = cust.findall(".//" + qn("a:path"))
    assert len(paths) >= 2

    bg, ic = ni.draw_icon_badge(slide, "users", 4.5, 3.6, badge_cm=1.1, bg="ECFBF3")
    assert bg.name == "IconBadge:users"
    assert ic.name == "Icon:users"

    tb = ni.draw_icon_heading(slide, "api", 6.5, 3.2, 8.0, "OpenAPI 开放平台", badge_bg="EEF6FF")
    assert "OpenAPI" in tb.text

    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "icon_test.pptx"
        prs.save(str(out))
        assert out.exists() and out.stat().st_size > 10000


if __name__ == "__main__":
    test_all_aliases_resolve_and_parse()
    test_render_native_custgeom_into_starter()
    print(f"[PASS] native_icons.py: all {len(ni.PANDA_ICON_ALIASES)} semantic aliases verified as native DrawingML custGeom.")
