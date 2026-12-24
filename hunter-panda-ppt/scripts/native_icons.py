#!/usr/bin/env python3
"""
native_icons.py — 100% Native Editable PowerPoint Vector Icon Engine for Hunter Panda PPT.

Converts any of the 5,138 bundled `tabler-outline` (or 1,055 `tabler-filled`) SVG icons
directly into a SINGLE native PowerPoint DrawingML `<a:custGeom>` vector shape:
  - Zero PNG rasterization, zero HTML/CSS, infinitely crisp at 4K/8K projection
  - Natively selectable, recolorable, and resizable inside PowerPoint & Keynote
  - Uniform rounded line caps & joins (`cap="rnd"`, `<a:round/>`) matching Apple / Panda VI
  - Exposes `draw_icon`, `draw_icon_badge`, and `draw_icon_heading` for frameless PPT layouts
"""

from __future__ import annotations

import math
import sys
from functools import lru_cache
from pathlib import Path
from xml.etree import ElementTree as ET

from lxml import etree
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Cm, Pt

SKILL_ROOT = Path(__file__).resolve().parents[1]
ICONS_ROOT = SKILL_ROOT / "ppt-master" / "templates" / "icons"
SVG_TO_PPTX_DIR = SKILL_ROOT / "ppt-master" / "scripts"
if str(SVG_TO_PPTX_DIR) not in sys.path:
    sys.path.insert(0, str(SVG_TO_PPTX_DIR))

from svg_to_pptx.drawingml.paths import (  # noqa: E402
    normalize_path_commands,
    parse_svg_path,
    svg_path_to_absolute,
)

# High-frequency semantic aliases tailored to domestic service, SaaS, architecture & strategy decks
PANDA_ICON_ALIASES: dict[str, str] = {
    # Domestic service & consumer life
    "home": "home",
    "family": "home-heart",
    "home_shield": "home-shield",
    "cleaning": "home-spark",
    "wash": "wash",
    "baby": "baby-carriage",
    "elder": "old",
    "care": "heart-handshake",
    "medical": "stethoscope",
    "store": "building-store",
    "property": "building-skyscraper",
    "community": "building-community",
    "company": "building",
    # People & matching
    "users": "users",
    "group": "users-group",
    "user_check": "user-check",
    "user_shield": "user-shield",
    "user_star": "user-star",
    "headset": "headset",
    # Compliance, credit, contract, insurance, finance
    "shield": "shield-check",
    "security": "shield-lock",
    "lock": "lock",
    "key": "key",
    "contract": "writing-sign",
    "file_check": "file-check",
    "certificate": "file-certificate",
    "badge_cert": "certificate",
    "checklist": "clipboard-check",
    "law": "scale",
    "gavel": "gavel",
    "coins": "coins",
    "wallet": "wallet",
    "cash": "cash",
    "yen": "currency-yen",
    "receipt": "receipt",
    # Tech, SaaS, AI, OpenAPI, terminals
    "cloud": "cloud",
    "cloud_computing": "cloud-computing",
    "api": "api",
    "plug": "plug-connected",
    "ai": "sparkles",
    "brain": "brain",
    "robot": "robot",
    "cpu": "cpu",
    "database": "database",
    "server": "server",
    "layers": "stack-2",
    "layers_linked": "layers-linked",
    "network": "network",
    "topology": "topology-star-3",
    "hierarchy": "hierarchy-2",
    "desktop": "device-desktop",
    "mobile": "device-mobile",
    "laptop": "device-laptop",
    "video": "video",
    "mic": "microphone",
    "calendar": "calendar-check",
    "chat_ai": "message-chatbot",
    # Growth, marketing, training, strategy, ops
    "chart": "chart-bar",
    "trend": "trending-up",
    "line_chart": "chart-line",
    "pie": "chart-pie",
    "school": "school",
    "book": "book",
    "award": "award",
    "trophy": "trophy",
    "medal": "medal",
    "crown": "crown",
    "star": "star",
    "map": "map-pin",
    "map_network": "map-2",
    "world": "world",
    "compass": "compass",
    "target": "target-arrow",
    "rocket": "rocket",
    "bolt": "bolt",
    "flywheel": "refresh",
    "exchange": "arrows-exchange",
    "merge": "arrows-join-2",
    "relation": "circles-relation",
    "marketing": "speakerphone",
    "share": "share",
    "alert": "alert-triangle",
    "bulb": "bulb",
    "briefcase": "briefcase",
    "grid": "layout-grid",
    "tools": "tools",
    "check": "check",
}

COORD_MAX = 24000  # 1000x Tabler's 24x24 viewBox for razor-sharp integer DrawingML precision


def _rgb(hex_color: str) -> RGBColor:
    h = hex_color.lstrip("#")
    return RGBColor(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def resolve_icon_path(name: str, variant: str = "outline") -> Path:
    """Resolve an icon alias or Tabler icon stem to its bundled SVG file."""
    stem = PANDA_ICON_ALIASES.get(name, name).removesuffix(".svg")
    folder = "tabler-filled" if variant == "filled" else "tabler-outline"
    path = ICONS_ROOT / folder / f"{stem}.svg"
    if not path.is_file() and variant == "filled":
        path = ICONS_ROOT / "tabler-outline" / f"{stem}.svg"
    if not path.is_file():
        raise FileNotFoundError(
            f"Icon '{name}' (resolved '{stem}') not found in {ICONS_ROOT / folder}. "
            f"Use search_icons(keyword) to browse bundled Tabler icons."
        )
    return path


def search_icons(keyword: str, variant: str = "outline", limit: int = 30) -> list[str]:
    """Search bundled Tabler icons by substring."""
    folder = "tabler-filled" if variant == "filled" else "tabler-outline"
    kw = keyword.lower().strip()
    matches = sorted(
        p.stem for p in (ICONS_ROOT / folder).glob("*.svg") if kw in p.stem.lower()
    )
    return matches[:limit]


def _shape_elem_to_d(elem: ET.Element) -> str | None:
    """Convert basic SVG geometry primitives (<path>, <circle>, <rect>, <line>, <polyline>, <polygon>) to path d."""
    tag = elem.tag.split("}")[-1]
    if tag == "path":
        d = (elem.attrib.get("d") or "").strip()
        # Skip Tabler's invisible 24x24 bounding box helper path
        if not d or d.replace(" ", "") in ("M00h24v24H0z", "M0,0h24v24H0z"):
            return None
        if elem.attrib.get("stroke") == "none" and elem.attrib.get("fill") == "none":
            return None
        return d
    if tag == "circle":
        cx = float(elem.attrib.get("cx", "0"))
        cy = float(elem.attrib.get("cy", "0"))
        r = float(elem.attrib.get("r", "0"))
        if r <= 0:
            return None
        return f"M {cx - r} {cy} a {r} {r} 0 1 0 {2 * r} 0 a {r} {r} 0 1 0 {-2 * r} 0"
    if tag == "line":
        x1, y1 = float(elem.attrib.get("x1", "0")), float(elem.attrib.get("y1", "0"))
        x2, y2 = float(elem.attrib.get("x2", "0")), float(elem.attrib.get("y2", "0"))
        return f"M {x1} {y1} L {x2} {y2}"
    if tag == "rect":
        x, y = float(elem.attrib.get("x", "0")), float(elem.attrib.get("y", "0"))
        w, h = float(elem.attrib.get("width", "0")), float(elem.attrib.get("height", "0"))
        rx = min(float(elem.attrib.get("rx", "0")), w / 2.0)
        ry = min(float(elem.attrib.get("ry", str(rx))), h / 2.0)
        if w <= 0 or h <= 0:
            return None
        if rx <= 0:
            return f"M {x} {y} H {x + w} V {y + h} H {x} Z"
        return (
            f"M {x + rx} {y} H {x + w - rx} A {rx} {ry} 0 0 1 {x + w} {y + ry} "
            f"V {y + h - ry} A {rx} {ry} 0 0 1 {x + w - rx} {y + h} "
            f"H {x + rx} A {rx} {ry} 0 0 1 {x} {y + h - ry} "
            f"V {y + ry} A {rx} {ry} 0 0 1 {x + rx} {y} Z"
        )
    if tag in ("polyline", "polygon"):
        pts = [p for p in (elem.attrib.get("points") or "").replace(",", " ").split() if p]
        if len(pts) < 4:
            return None
        segs = [f"M {pts[0]} {pts[1]}"]
        for i in range(2, len(pts) - 1, 2):
            segs.append(f"L {pts[i]} {pts[i + 1]}")
        if tag == "polygon":
            segs.append("Z")
        return " ".join(segs)
    return None


@lru_cache(maxsize=512)
def _load_icon_paths(svg_path_str: str) -> tuple[tuple[tuple[str, tuple[int, ...]], ...], ...]:
    """Parse an SVG icon once and cache normalized DrawingML commands on a 24000x24000 integer grid."""
    root = ET.parse(svg_path_str).getroot()
    vb = (root.attrib.get("viewBox") or "0 0 24 24").replace(",", " ").split()
    vb_x, vb_y, vb_w, vb_h = (float(vb[0]), float(vb[1]), float(vb[2]), float(vb[3])) if len(vb) == 4 else (0.0, 0.0, 24.0, 24.0)
    sx = COORD_MAX / max(vb_w, 1e-6)
    sy = COORD_MAX / max(vb_h, 1e-6)

    def _ix(v: float) -> int:
        return int(round((v - vb_x) * sx))

    def _iy(v: float) -> int:
        return int(round((v - vb_y) * sy))

    paths_out = []
    for elem in root.iter():
        d = _shape_elem_to_d(elem)
        if not d:
            continue
        raw = parse_svg_path(d)
        abs_cmds = svg_path_to_absolute(raw)
        norm = normalize_path_commands(abs_cmds)
        seq = []
        for c in norm:
            if c.cmd in ("M", "L"):
                seq.append((c.cmd, (_ix(c.args[0]), _iy(c.args[1]))))
            elif c.cmd == "C":
                seq.append((
                    "C",
                    (
                        _ix(c.args[0]), _iy(c.args[1]),
                        _ix(c.args[2]), _iy(c.args[3]),
                        _ix(c.args[4]), _iy(c.args[5]),
                    ),
                ))
            elif c.cmd == "Z":
                seq.append(("Z", ()))
        if seq:
            paths_out.append(tuple(seq))
    return tuple(paths_out)


def draw_icon(
    slide,
    name: str,
    x_cm: float,
    y_cm: float,
    size_cm: float = 0.72,
    color: str = "00823E",
    stroke_pt: float = 1.75,
    variant: str = "outline",
):
    """
    Draw any bundled Tabler icon as a SINGLE 100% native editable DrawingML `<a:custGeom>` vector shape.
    Position `(x_cm, y_cm)` is top-left in centimeters; `size_cm` is icon square width & height.
    """
    svg_path = resolve_icon_path(name, variant=variant)
    is_filled = variant == "filled" and svg_path.parent.name == "tabler-filled"
    subpaths = _load_icon_paths(str(svg_path))

    sh = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Cm(x_cm), Cm(y_cm), Cm(size_cm), Cm(size_cm))
    sh.name = f"Icon:{svg_path.stem}"
    spPr = sh._element.spPr

    # Replace preset rectangle geometry with native DrawingML custGeom
    prst = spPr.find(qn("a:prstGeom"))
    cust = etree.Element(qn("a:custGeom"))
    for tag in ("a:avLst", "a:gdLst", "a:ahLst", "a:cxnLst"):
        etree.SubElement(cust, qn(tag))
    rect = etree.SubElement(cust, qn("a:rect"))
    rect.set("l", "l")
    rect.set("t", "t")
    rect.set("r", "r")
    rect.set("b", "b")
    path_lst = etree.SubElement(cust, qn("a:pathLst"))

    for seq in subpaths:
        p_el = etree.SubElement(path_lst, qn("a:path"))
        p_el.set("w", str(COORD_MAX))
        p_el.set("h", str(COORD_MAX))
        p_el.set("fill", "norm" if is_filled else "none")
        p_el.set("stroke", "0" if is_filled else "1")
        for cmd, args in seq:
            if cmd == "M":
                m = etree.SubElement(p_el, qn("a:moveTo"))
                pt = etree.SubElement(m, qn("a:pt"))
                pt.set("x", str(args[0]))
                pt.set("y", str(args[1]))
            elif cmd == "L":
                ln = etree.SubElement(p_el, qn("a:lnTo"))
                pt = etree.SubElement(ln, qn("a:pt"))
                pt.set("x", str(args[0]))
                pt.set("y", str(args[1]))
            elif cmd == "C":
                cb = etree.SubElement(p_el, qn("a:cubicBezTo"))
                for j in (0, 2, 4):
                    pt = etree.SubElement(cb, qn("a:pt"))
                    pt.set("x", str(args[j]))
                    pt.set("y", str(args[j + 1]))
            elif cmd == "Z":
                etree.SubElement(p_el, qn("a:close"))

    if prst is not None:
        spPr.replace(prst, cust)
    else:
        spPr.append(cust)

    # Clear theme style override & apply crisp fill / rounded stroke
    style = sh._element.find(qn("p:style"))
    if style is not None:
        sh._element.remove(style)

    hex_c = color.lstrip("#").upper()
    if is_filled:
        sh.fill.solid()
        sh.fill.fore_color.rgb = _rgb(hex_c)
        sh.line.fill.background()
    else:
        sh.fill.background()
        sh.line.color.rgb = _rgb(hex_c)
        sh.line.width = Pt(stroke_pt)
        ln_el = sh.line._get_or_add_ln()
        ln_el.set("cap", "rnd")
        # Ensure round join exists
        if ln_el.find(qn("a:round")) is None:
            etree.SubElement(ln_el, qn("a:round"))

    return sh


def draw_icon_badge(
    slide,
    name: str,
    cx_cm: float,
    cy_cm: float,
    badge_cm: float = 1.12,
    icon_ratio: float = 0.56,
    bg: str = "ECFBF3",
    border: str | None = None,
    border_pt: float = 0.85,
    color: str = "00823E",
    stroke_pt: float = 1.75,
    shape: str = "circle",
    variant: str = "outline",
):
    """
    Draw a clean, frameless-friendly native icon medallion (circle or soft square) centered at (cx_cm, cy_cm)
    with a native editable vector icon centered inside.
    """
    mso = MSO_SHAPE.OVAL if shape == "circle" else MSO_SHAPE.ROUNDED_RECTANGLE
    bx = cx_cm - badge_cm / 2.0
    by = cy_cm - badge_cm / 2.0
    bg_sh = slide.shapes.add_shape(mso, Cm(bx), Cm(by), Cm(badge_cm), Cm(badge_cm))
    bg_sh.name = f"IconBadge:{name}"
    if shape != "circle":
        bg_sh.adjustments[0] = 0.24
    bg_sh.fill.solid()
    bg_sh.fill.fore_color.rgb = _rgb(bg)
    if border:
        bg_sh.line.color.rgb = _rgb(border)
        bg_sh.line.width = Pt(border_pt)
    else:
        bg_sh.line.fill.background()
    style = bg_sh._element.find(qn("p:style"))
    if style is not None:
        bg_sh._element.remove(style)

    ic_sz = badge_cm * icon_ratio
    ic_sh = draw_icon(
        slide, name,
        x_cm=cx_cm - ic_sz / 2.0,
        y_cm=cy_cm - ic_sz / 2.0,
        size_cm=ic_sz,
        color=color,
        stroke_pt=stroke_pt,
        variant=variant,
    )
    return bg_sh, ic_sh


def draw_icon_heading(
    slide,
    name: str,
    x_cm: float,
    y_cm: float,
    w_cm: float,
    title: str,
    font_pt: float = 15.0,
    color: str = "1A1A1A",
    icon_color: str = "00823E",
    icon_cm: float = 0.68,
    badge_bg: str | None = None,
    stroke_pt: float = 1.75,
    gap_cm: float = 0.24,
):
    """
    Draw a signature Apple / Panda frameless section heading: crisp native vector icon
    (raw outline or soft circle badge) horizontally aligned with bold Microsoft YaHei title.
    """
    row_h = max(icon_cm + 0.14, (font_pt / 72.0) * 2.54 * 1.45)
    cy = y_cm + row_h / 2.0
    if badge_bg:
        b_sz = max(icon_cm * 1.48, 0.94)
        draw_icon_badge(
            slide, name, x_cm + b_sz / 2.0, cy,
            badge_cm=b_sz, icon_ratio=0.58, bg=badge_bg, color=icon_color, stroke_pt=stroke_pt,
        )
        text_x = x_cm + b_sz + gap_cm
    else:
        draw_icon(
            slide, name, x_cm, cy - icon_cm / 2.0,
            size_cm=icon_cm, color=icon_color, stroke_pt=stroke_pt,
        )
        text_x = x_cm + icon_cm + gap_cm

    tb = slide.shapes.add_textbox(Cm(text_x), Cm(y_cm), Cm(max(1.0, w_cm - (text_x - x_cm))), Cm(row_h))
    tf = tb.text_frame
    tf.clear()
    tf.word_wrap = False
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = tf.margin_right = Cm(0.02)
    tf.margin_top = tf.margin_bottom = Cm(0.02)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.LEFT
    p.line_spacing = 1.18
    r = p.add_run()
    r.text = title
    r.font.size = Pt(font_pt)
    r.font.bold = True
    r.font.color.rgb = _rgb(color)
    r.font.name = "Microsoft YaHei"
    rPr = r._r.get_or_add_rPr()
    for tag, face in (("a:latin", "Arial"), ("a:ea", "Microsoft YaHei"), ("a:cs", "Arial")):
        el = rPr.find(qn(tag))
        if el is None:
            el = etree.SubElement(rPr, qn(tag))
        el.set("typeface", face)
    return tb


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Search bundled Tabler icons for Hunter Panda PPT.")
    ap.add_argument("query", nargs="?", default="", help="Substring to search (empty lists aliases)")
    args = ap.parse_args()
    if not args.query:
        for k, v in sorted(PANDA_ICON_ALIASES.items()):
            print(f"  {k:<18} -> {v}")
    else:
        for stem in search_icons(args.query):
            print(f"  {stem}")
