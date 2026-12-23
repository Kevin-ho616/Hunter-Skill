#!/usr/bin/env python3
"""
ppt_diagram_kit.py — Reusable 100% Native Editable PowerPoint OOXML Visual Engine.

Zero embedded images. Implements the high-craft lighting, gradient, specular rim,
shadow stratification, Fresnel glass, and 30-deg isometric materiality recipes
synthesized from 303 enterprise architecture & logic diagrams.
"""

import math
from contextlib import contextmanager
from lxml import etree
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn

SLIDE_W = 13.333
SLIDE_H = 7.5
DEFAULT_FONT = "Microsoft YaHei"
TABULAR_FONT = "DIN Alternate"   # Verified uniform 0-9 advance width on macOS for aligned KPIs/metrics
MONO_FONT = "Menlo"              # Strict monospace fallback for tabular latency/engineering tables

# ---------------------------------------------------------------------------
# Multi-Aspect-Ratio Canvas Presets (Default: '16:9')
# Sized to ~90-100 sq.in. so 6-tier typography & 150-300 DPI exports stay crisp
# across Landscape (16:9, 3:2, 4:3), Square (1:1), and Portrait (3:4, 2:3, 9:16).
# ---------------------------------------------------------------------------
ASPECT_PRESETS = {
    "16:9": (13.333, 7.500),   # Default widescreen keynote / PPT (2000x1125 @150dpi)
    "3:2":  (12.000, 8.000),   # Editorial report / wide article card (1800x1200)
    "4:3":  (10.667, 8.000),   # Classic projector / iPad / print deck (1600x1200)
    "1:1":  (9.500,  9.500),   # Square social / WeChat / X card (1425x1425)
    "3:4":  (8.250,  11.000),  # RedNote (Xiaohongshu) / portrait card (1238x1650)
    "2:3":  (8.000,  12.000),  # Poster / vertical editorial illustration (1200x1800)
    "9:16": (7.500,  13.333),  # Mobile fullscreen / vertical keynote poster (1125x2000)
}
EMU_PER_IN = 914400.0


def resolve_aspect(aspect="16:9"):
    """Resolve preset name ('16:9', '16-9', '4-3', '3:4', '9:16', etc.) or (w, h) tuple -> (w_in, h_in, canonical_label)."""
    if isinstance(aspect, (tuple, list)) and len(aspect) == 2:
        w, h = float(aspect[0]), float(aspect[1])
        return (w, h, f"{w:.2f}x{h:.2f}")
    key = str(aspect or "16:9").strip().replace("-", ":").replace("/", ":").replace("×", ":").replace("x", ":")
    if key in ASPECT_PRESETS:
        w, h = ASPECT_PRESETS[key]
        return (w, h, key)
    # Try parsing arbitrary numeric W:H ratio scaled to ~100 sq.in.
    parts = key.split(":")
    if len(parts) == 2:
        try:
            rw, rh = float(parts[0]), float(parts[1])
            if rw > 0 and rh > 0:
                area = 100.0
                h = math.sqrt(area * rh / rw)
                w = h * rw / rh
                return (round(w, 3), round(h, 3), f"{parts[0]}:{parts[1]}")
        except ValueError:
            pass
    w, h = ASPECT_PRESETS["16:9"]
    return (w, h, "16:9")


def get_slide_size(slide):
    """Read real (width_in, height_in) from the slide's parent presentation (works for all aspect ratios)."""
    try:
        prs = slide.part.package.presentation_part.presentation
        return (prs.slide_width / EMU_PER_IN, prs.slide_height / EMU_PER_IN)
    except Exception:
        return (SLIDE_W, SLIDE_H)


def get_canvas_layout(slide_or_aspect="16:9"):
    """
    Return aspect-aware safe canvas bounds, orientation ('landscape'|'square'|'portrait'),
    recommended flow direction, and max column budget for clean multi-ratio diagram layouts.
    """
    if hasattr(slide_or_aspect, "part"):
        sw, sh = get_slide_size(slide_or_aspect)
        label = f"{sw:.2f}x{sh:.2f}"
        for k, (pw, ph) in ASPECT_PRESETS.items():
            if abs(sw - pw) < 0.08 and abs(sh - ph) < 0.08:
                label = k
                break
    else:
        sw, sh, label = resolve_aspect(slide_or_aspect)

    ratio = sw / max(sh, 0.01)
    if ratio >= 1.15:
        orient = "landscape"
        mx, mt, mb = 0.48, 0.22, 0.36
        header_h = 1.04
        max_cols = 5 if ratio >= 1.6 else 4
        flow = "horizontal"
    elif ratio <= 0.87:
        orient = "portrait"
        mx, mt, mb = 0.42, 0.28, 0.40
        header_h = 1.18
        max_cols = 2
        flow = "vertical"
    else:
        orient = "square"
        mx, mt, mb = 0.44, 0.24, 0.38
        header_h = 1.08
        max_cols = 3
        flow = "radial"

    body_x = mx
    body_y = mt + header_h
    body_w = sw - mx * 2.0
    body_h = sh - body_y - mb
    return {
        "w": sw,
        "h": sh,
        "aspect": label,
        "ratio": round(ratio, 3),
        "orientation": orient,
        "margin_x": mx,
        "margin_top": mt,
        "margin_bot": mb,
        "header_h": header_h,
        "body_x": body_x,
        "body_y": body_y,
        "body_w": body_w,
        "body_h": body_h,
        "body_cx": sw / 2.0,
        "body_cy": body_y + body_h / 2.0,
        "recommended_flow": flow,
        "max_cols": max_cols,
    }


# ---------------------------------------------------------------------------
# Modular 8-Unit PPT Spatial Scale & Deterministic 12-Column Grid Engine
# Enforces clean multiples (0.06" base unit) & Gestalt Proximity (>= 2x gap).
# ---------------------------------------------------------------------------
SPACE_SCALE = {
    "xs":  0.06,  # ~4.3pt  — tight sublabel / hairline clearance
    "sm":  0.12,  # ~8.6pt  — intra-group spacing (items inside one card/group)
    "md":  0.18,  # ~13.0pt — standard card inner padding / header-to-body gap
    "lg":  0.24,  # ~17.3pt — inter-card gutter (2.0x sm, Gestalt proximity floor)
    "xl":  0.36,  # ~25.9pt — inter-zone separation (3.0x sm)
    "xxl": 0.48,  # ~34.6pt — outer horizontal margin / focal monolith buffer
}


def get_space_scale(slide_or_aspect="16:9"):
    """Return modular spacing scale tuned gently for narrow portrait widths while keeping lg == 2*sm, xl == 3*sm."""
    lay = get_canvas_layout(slide_or_aspect)
    if lay["orientation"] == "portrait":
        return {"xs": 0.05, "sm": 0.10, "md": 0.16, "lg": 0.20, "xl": 0.30, "xxl": 0.42}
    return dict(SPACE_SCALE)


class Grid12:
    """Deterministic 12-column architectural grid snapping card widths to clean spans (3, 4, 6, 8, 12 cols)."""

    def __init__(self, x, w, cols=12, gutter=0.18):
        self.x = float(x)
        self.w = float(w)
        self.cols = int(cols)
        self.gutter = float(gutter)
        self.col_w = (self.w - self.gutter * (self.cols - 1)) / self.cols

    def span(self, start_col, span_cols):
        """Return (x, w) for 0-indexed start_col spanning span_cols columns."""
        cx = self.x + start_col * (self.col_w + self.gutter)
        cw = span_cols * self.col_w + max(0, span_cols - 1) * self.gutter
        return (cx, cw)

    def split(self, spans):
        """Split the 12-col grid sequentially for column spans (e.g. (3, 6, 3), (4, 4, 4), (4, 8), (6, 6))."""
        rects = []
        cur = 0
        for sp in spans:
            rects.append(self.span(cur, sp))
            cur += sp
        return rects

    def equal(self, n):
        """Return n equal columns snapped cleanly across the 12-column grid."""
        if n <= 0:
            return []
        if self.cols % n == 0:
            return self.split((self.cols // n,) * n)
        cw = (self.w - self.gutter * (n - 1)) / n
        return [(self.x + i * (cw + self.gutter), cw) for i in range(n)]


def make_12col_grid(slide_or_aspect="16:9", gutter=None, x=None, w=None, cols=12):
    """Build a deterministic 12-column grid aligned to the slide's safe body canvas bounds."""
    lay = get_canvas_layout(slide_or_aspect)
    sp = get_space_scale(slide_or_aspect)
    gx = lay["body_x"] if x is None else x
    gw = lay["body_w"] if w is None else w
    gg = sp["md"] if gutter is None else gutter
    return Grid12(gx, gw, cols=cols, gutter=gg)

COS30 = math.cos(math.radians(30))
SIN30 = math.sin(math.radians(30))

# ---------------------------------------------------------------------------
# 6-Tier Executive Typographic Scale Ladder (16:9 13.333" x 7.5" Canvas)
# Includes dedicated oversized 'focal' (Core Visual Centerpiece) & 'kpi' tiers
# plus geometric ~1.45x-1.57x steps across H2 >> H3 >> Body > Micro.
# ---------------------------------------------------------------------------
TYPE_SCALES = {
    "standard": {
        "kpi": 36.0,     # Hero Floating Impact Metric (32-42pt Bold, focal color)
        "h1": 32.0,      # Slide Hero Title (Bold, 100% pure title color)
        "focal": 26.0,   # Single Visual Centerpiece / Core Hub / Hero Layer (24-30pt Bold, focal_text)
        "h2": 22.0,      # Eye-Catching Zone / Tier Spine / Supporting Pillar Header (Bold, 100%)
        "h3": 14.0,      # Module / Card / Sub-Group Title (Bold, dedicated text_h3 tint)
        "body": 9.5,     # Capabilities / Atomic Chips / [ Tags ] / Specs (Regular, receded text_body)
        "micro": 6.2,    # Footnotes / Indices / Optional Below-CN Auxiliary EN (Regular, muted text_en)
    },
    "high_density": {
        "kpi": 32.0,     # Hero Floating Impact Metric (28-36pt Bold, focal color)
        "h1": 30.0,      # Slide Hero Title (Bold, 100%)
        "focal": 24.0,   # Single Visual Centerpiece / Core Breakthrough Band (22-26pt Bold, focal_text)
        "h2": 20.0,      # Eye-Catching Tier Spine / Zone Header (Bold, 100%)
        "h3": 13.2,      # Module / Card / Sub-Group Title (Bold, dedicated text_h3 tint)
        "body": 8.5,     # Capabilities / Atomic Chips / [ Tags ] / Specs (Regular, receded text_body)
        "micro": 6.0,    # Footnotes / Indices / Optional Below-CN Auxiliary EN (Regular, muted text_en)
    },
}
TYPE_SCALE = TYPE_SCALES["standard"]


def get_type_scale(density="standard", aspect="16:9"):
    """
    Return a copy of the calibrated 6-tier font size ladder ('standard' or 'high_density'),
    optionally tuned for narrow portrait aspect ratios ('3:4', '2:3', '9:16') so titles never clip
    while preserving strict geometric tier separation.
    """
    sc = dict(TYPE_SCALES.get(density, TYPE_SCALES["standard"]))
    sw, sh, _ = resolve_aspect(aspect) if not hasattr(aspect, "part") else (*get_slide_size(aspect), "")
    if sw <= 8.3:
        # Gently tune H1/Focal/H2 for narrow portrait widths (7.5"-8.25") while keeping >=4pt focal step & >=1.45x H2/H3
        sc["h1"] = min(sc["h1"], 29.0 if density == "standard" else 28.0)
        sc["focal"] = min(sc["focal"], 24.0 if density == "standard" else 23.0)
        sc["h2"] = min(sc["h2"], 20.0 if density == "standard" else 19.0)
        sc["kpi"] = min(sc["kpi"], 34.0 if density == "standard" else 30.0)
    return sc

# ---------------------------------------------------------------------------
# 6 Empirically Sampled Executive Theme Palettes (85/10/5 Restraint)
# ---------------------------------------------------------------------------
THEMES = {
    "panda_bamboo": {
        "mode": "light",
        "bg_stops": [(0.0, "FFFFFF", 1.0), (0.58, "FAFDFB", 1.0), (0.86, "F2FAF6", 1.0), (1.0, "E6F7EE", 1.0)],
        "grid_color": "B7DEC8",
        "grid_alpha": 0.14,
        "text_title": "1A1A1A",
        "text_h3": "24292E",
        "text_body": "5E5E66",
        "text_muted": "71737D",
        "text_en": "71737D",
        "primary": "00C560",
        "primary_bright": "6CE8A4",
        "primary_deep": "00823E",
        "rim_bright": "FFFFFF",
        "rim_mid": "5CD996",
        "rim_rear": "B9EBCF",
        "accent": "1890FF",
        "accent_bright": "8CC8FF",
        "accent_deep": "0B5CAB",
        "focal_hi": "2EE082",
        "focal_mid": "00A850",
        "focal_deep": "006B32",
        "focal_glow": "00C560",
        "focal_rim": "C6F7DC",
        "focal_text": "FFFFFF",
        "surface_top": "FFFFFF",
        "surface_mid": "F5FBF8",
        "surface_bot": "E3F5EC",
        "shadow": "94C2AA",
        "line": "7AC99F",
    },
    "porcelain_azure": {
        "mode": "light",
        "bg_stops": [(0.0, "FFFFFF", 1.0), (0.48, "F5F9FF", 1.0), (0.80, "EAF2FD", 1.0), (1.0, "DCE9FA", 1.0)],
        "grid_color": "9AB8E0",
        "grid_alpha": 0.14,
        "text_title": "0F2752",
        "text_h3": "234E8C",
        "text_body": "435B7B",
        "text_muted": "4E6787",
        "text_en": "647FA4",
        "primary": "2B67D9",
        "primary_bright": "65AEFA",
        "primary_deep": "19459E",
        "rim_bright": "FFFFFF",
        "rim_mid": "74ABF2",
        "rim_rear": "A8C8F2",
        "accent": "C28A52",
        "accent_bright": "EACBA3",
        "accent_deep": "784E27",
        "focal_hi": "4DA3FF",
        "focal_mid": "1D5BE0",
        "focal_deep": "0C2D7A",
        "focal_glow": "3B82F6",
        "focal_rim": "B8DCFF",
        "focal_text": "FFFFFF",
        "surface_top": "FFFFFF",
        "surface_mid": "EDF4FE",
        "surface_bot": "D4E5FC",
        "shadow": "7FA2D1",
        "line": "7DA8E4",
    },
    "alabaster_amber": {
        "mode": "light",
        "bg_stops": [(0.0, "FAFBFD", 1.0), (0.55, "F4F5F9", 1.0), (1.0, "ECEEF4", 1.0)],
        "grid_color": "C4CCD8",
        "grid_alpha": 0.24,
        "text_title": "1C1715",
        "text_h3": "463932",
        "text_body": "645852",
        "text_muted": "756860",
        "text_en": "7F7168",
        "primary": "F16709",
        "primary_bright": "FEB17D",
        "primary_deep": "B84400",
        "rim_bright": "FFFFFF",
        "rim_mid": "FA944B",
        "rim_rear": "F0C6A8",
        "accent": "3E4A5C",
        "accent_bright": "8C9BB0",
        "accent_deep": "202836",
        "focal_hi": "FF9233",
        "focal_mid": "C94300",
        "focal_deep": "8A2500",
        "focal_glow": "FF7A1A",
        "focal_rim": "FFE2C4",
        "focal_text": "FFFFFF",
        "surface_top": "FFFFFF",
        "surface_mid": "FAF4EF",
        "surface_bot": "ECE2D9",
        "shadow": "C9B9AA",
        "line": "9A8F88",
    },
    "midnight_cyan": {
        "mode": "dark",
        "bg_stops": [(0.0, "0B2054", 1.0), (0.45, "061338", 1.0), (0.80, "040C26", 1.0), (1.0, "020616", 1.0)],
        "grid_color": "4E86D8",
        "grid_alpha": 0.11,
        "text_title": "FFFFFF",
        "text_h3": "B8E7FF",
        "text_body": "92B4DA",
        "text_muted": "799AC8",
        "text_en": "789AC9",
        "primary": "26DAC7",
        "primary_bright": "D4FBFF",
        "primary_deep": "0C5C96",
        "rim_bright": "C8F6FF",
        "rim_mid": "28B8E8",
        "rim_rear": "14387A",
        "accent": "FFAE15",
        "accent_bright": "FFE29E",
        "accent_deep": "C95C00",
        "focal_hi": "FFD45C",
        "focal_mid": "C45100",
        "focal_deep": "7E2800",
        "focal_glow": "FF9E1B",
        "focal_rim": "FFF0C2",
        "focal_text": "FFFFFF",
        "surface_top": "183166",
        "surface_mid": "10234F",
        "surface_bot": "081536",
        "shadow": "01040F",
        "line": "3682D8",
    },
    "obsidian_amber": {
        "mode": "dark",
        "bg_stops": [(0.0, "232221", 1.0), (0.50, "171617", 1.0), (1.0, "0E0E10", 1.0)],
        "grid_color": "8E7E70",
        "grid_alpha": 0.08,
        "text_title": "FFFFFF",
        "text_h3": "F5DEC4",
        "text_body": "B4A89E",
        "text_muted": "978D85",
        "text_en": "A28C77",
        "primary": "EA5F0C",
        "primary_bright": "FFE0C0",
        "primary_deep": "7A2E0A",
        "rim_bright": "FFB84D",
        "rim_mid": "E86A14",
        "rim_rear": "382214",
        "accent": "FEA606",
        "accent_bright": "FFF0D4",
        "accent_deep": "6B2806",
        "focal_hi": "FFC45E",
        "focal_mid": "C64300",
        "focal_deep": "7A1F04",
        "focal_glow": "FF8A1E",
        "focal_rim": "FFE8C8",
        "focal_text": "FFFFFF",
        "surface_top": "3C332C",
        "surface_mid": "282422",
        "surface_bot": "1A1818",
        "shadow": "050404",
        "line": "9C6640",
    },
    "abyssal_teal": {
        "mode": "dark",
        "bg_stops": [(0.0, "062832", 1.0), (0.52, "031920", 1.0), (1.0, "020A0D", 1.0)],
        "grid_color": "3B8894",
        "grid_alpha": 0.09,
        "text_title": "FFFFFF",
        "text_h3": "B5EEF4",
        "text_body": "86B8C0",
        "text_muted": "6E9DA5",
        "text_en": "6B9EA6",
        "primary": "50B5C1",
        "primary_bright": "D8FFFF",
        "primary_deep": "144D57",
        "rim_bright": "DCFFFF",
        "rim_mid": "4CA7B2",
        "rim_rear": "0A2C33",
        "accent": "64F0C8",
        "accent_bright": "D6FFF2",
        "accent_deep": "106B58",
        "focal_hi": "24D6C0",
        "focal_mid": "077872",
        "focal_deep": "043E44",
        "focal_glow": "3BF5D0",
        "focal_rim": "DCFFF8",
        "focal_text": "FFFFFF",
        "surface_top": "0E343D",
        "surface_mid": "08242B",
        "surface_bot": "04161B",
        "shadow": "010506",
        "line": "388C96",
    },
    "obsidian_violet": {
        "mode": "dark",
        "bg_stops": [(0.0, "201E28", 1.0), (0.52, "161619", 1.0), (1.0, "0F0F12", 1.0)],
        "grid_color": "756A9E",
        "grid_alpha": 0.09,
        "text_title": "FFFFFF",
        "text_h3": "DDD2FF",
        "text_body": "A6A0C2",
        "text_muted": "908AAD",
        "text_en": "9886C9",
        "primary": "9B6BFF",
        "primary_bright": "E8CEFF",
        "primary_deep": "3F2C8A",
        "rim_bright": "D8B8FF",
        "rim_mid": "8F64F0",
        "rim_rear": "2B2654",
        "accent": "EE8EF9",
        "accent_bright": "FAD8FF",
        "accent_deep": "525BE2",
        "focal_hi": "F48BF8",
        "focal_mid": "7B35EA",
        "focal_deep": "3622A8",
        "focal_glow": "C66BFF",
        "focal_rim": "F7D4FF",
        "focal_text": "FFFFFF",
        "surface_top": "332F4F",
        "surface_mid": "242338",
        "surface_bot": "191926",
        "shadow": "040407",
        "line": "7865B8",
    },
}

# ---------------------------------------------------------------------------
# Strict ECMA-376 OOXML Schema Ordering Helpers
# ---------------------------------------------------------------------------
SPPR_ORDER = [
    qn("a:xfrm"),
    qn("a:custGeom"),
    qn("a:prstGeom"),
    qn("a:noFill"),
    qn("a:solidFill"),
    qn("a:gradFill"),
    qn("a:blipFill"),
    qn("a:pattFill"),
    qn("a:grpFill"),
    qn("a:ln"),
    qn("a:effectLst"),
    qn("a:effectDag"),
    qn("a:scene3d"),
    qn("a:sp3d"),
    qn("a:extLst"),
]
FILL_TAGS = {qn("a:noFill"), qn("a:solidFill"), qn("a:gradFill"), qn("a:blipFill"), qn("a:pattFill"), qn("a:grpFill")}
GEOM_TAGS = {qn("a:custGeom"), qn("a:prstGeom")}
EFFECT_TAGS = {qn("a:effectLst"), qn("a:effectDag")}


def new_presentation(aspect="16:9"):
    """Create a presentation sized to the requested aspect ratio preset (default '16:9') or (w_in, h_in) tuple."""
    sw, sh, _ = resolve_aspect(aspect)
    prs = Presentation()
    prs.slide_width = Inches(sw)
    prs.slide_height = Inches(sh)
    return prs


def add_blank_slide(prs):
    return prs.slides.add_slide(prs.slide_layouts[6])


def _insert_spPr_child(spPr, el):
    tag = el.tag
    target_idx = SPPR_ORDER.index(tag) if tag in SPPR_ORDER else len(SPPR_ORDER)
    for i, child in enumerate(list(spPr)):
        c_idx = SPPR_ORDER.index(child.tag) if child.tag in SPPR_ORDER else len(SPPR_ORDER)
        if c_idx > target_idx:
            spPr.insert(i, el)
            return
    spPr.append(el)


def _clear_tags(parent, tags):
    for child in list(parent):
        if child.tag in tags:
            parent.remove(child)


def _make_srgb(hex_color, alpha=1.0):
    el = etree.Element(qn("a:srgbClr"), val=hex_color.lstrip("#").upper())
    if alpha < 0.999:
        a_val = max(0, min(100000, int(round(alpha * 100000))))
        etree.SubElement(el, qn("a:alpha"), val=str(a_val))
    return el


def set_no_fill(shape):
    spPr = shape._element.spPr
    _clear_tags(spPr, FILL_TAGS)
    _insert_spPr_child(spPr, etree.Element(qn("a:noFill")))


def set_solid_fill(shape, hex_color, alpha=1.0):
    spPr = shape._element.spPr
    _clear_tags(spPr, FILL_TAGS)
    sf = etree.Element(qn("a:solidFill"))
    sf.append(_make_srgb(hex_color, alpha))
    _insert_spPr_child(spPr, sf)


def set_linear_gradient(shape, stops, angle_deg=90.0):
    spPr = shape._element.spPr
    _clear_tags(spPr, FILL_TAGS)
    gf = etree.Element(qn("a:gradFill"), rotWithShape="1")
    gsLst = etree.SubElement(gf, qn("a:gsLst"))
    for pos, col, alpha in stops:
        gs = etree.SubElement(gsLst, qn("a:gs"), pos=str(int(round(pos * 100000))))
        gs.append(_make_srgb(col, alpha))
    etree.SubElement(gf, qn("a:lin"), ang=str(int(round((angle_deg % 360) * 60000))), scaled="1")
    _insert_spPr_child(spPr, gf)


def set_radial_gradient(shape, stops, cx=0.5, cy=0.5, path_type="circle"):
    spPr = shape._element.spPr
    _clear_tags(spPr, FILL_TAGS)
    gf = etree.Element(qn("a:gradFill"), rotWithShape="1")
    gsLst = etree.SubElement(gf, qn("a:gsLst"))
    for pos, col, alpha in stops:
        gs = etree.SubElement(gsLst, qn("a:gs"), pos=str(int(round(pos * 100000))))
        gs.append(_make_srgb(col, alpha))
    path = etree.SubElement(gf, qn("a:path"), path=path_type)
    l = int(round(cx * 100000))
    t = int(round(cy * 100000))
    etree.SubElement(path, qn("a:fillToRect"), l=str(l), t=str(t), r=str(100000 - l), b=str(100000 - t))
    _insert_spPr_child(spPr, gf)


def set_line(shape, hex_color=None, width_pt=1.0, alpha=1.0, dash=None, grad_stops=None, grad_angle=90.0):
    spPr = shape._element.spPr
    _clear_tags(spPr, {qn("a:ln")})
    if hex_color is None and grad_stops is None:
        ln = etree.Element(qn("a:ln"))
        etree.SubElement(ln, qn("a:noFill"))
        _insert_spPr_child(spPr, ln)
        return
    ln = etree.Element(qn("a:ln"), w=str(int(round(width_pt * 12700))), cap="rnd")
    if grad_stops is not None:
        gf = etree.SubElement(ln, qn("a:gradFill"), rotWithShape="1")
        gsLst = etree.SubElement(gf, qn("a:gsLst"))
        for pos, col, a in grad_stops:
            gs = etree.SubElement(gsLst, qn("a:gs"), pos=str(int(round(pos * 100000))))
            gs.append(_make_srgb(col, a))
        etree.SubElement(gf, qn("a:lin"), ang=str(int(round((grad_angle % 360) * 60000))), scaled="1")
    else:
        sf = etree.SubElement(ln, qn("a:solidFill"))
        sf.append(_make_srgb(hex_color, alpha))
    if dash:
        etree.SubElement(ln, qn("a:prstDash"), val=dash)
    etree.SubElement(ln, qn("a:round"))
    _insert_spPr_child(spPr, ln)


def set_shadow(shape, hex_color="3A6BB5", alpha=0.15, blur_pt=14, dist_pt=4, dir_deg=90):
    spPr = shape._element.spPr
    _clear_tags(spPr, EFFECT_TAGS)
    eff = etree.Element(qn("a:effectLst"))
    shdw = etree.SubElement(
        eff,
        qn("a:outerShdw"),
        blurRad=str(int(round(blur_pt * 12700))),
        dist=str(int(round(dist_pt * 12700))),
        dir=str(int(round(dir_deg * 60000))),
        algn="ctr",
        rotWithShape="0",
    )
    shdw.append(_make_srgb(hex_color, alpha))
    _insert_spPr_child(spPr, eff)


def set_inner_shadow(shape, hex_color="C8CDD6", alpha=0.55, blur_pt=6, dist_pt=2, dir_deg=45):
    spPr = shape._element.spPr
    _clear_tags(spPr, EFFECT_TAGS)
    eff = etree.Element(qn("a:effectLst"))
    shdw = etree.SubElement(
        eff,
        qn("a:innerShdw"),
        blurRad=str(int(round(blur_pt * 12700))),
        dist=str(int(round(dist_pt * 12700))),
        dir=str(int(round(dir_deg * 60000))),
    )
    shdw.append(_make_srgb(hex_color, alpha))
    _insert_spPr_child(spPr, eff)


def set_soft_edge(shape, rad_pt=10):
    spPr = shape._element.spPr
    _clear_tags(spPr, EFFECT_TAGS)
    eff = etree.Element(qn("a:effectLst"))
    etree.SubElement(eff, qn("a:softEdge"), rad=str(int(round(rad_pt * 12700))))
    _insert_spPr_child(spPr, eff)


def set_slide_radial_bg(slide, stops, cx=0.5, cy=0.45):
    cSld = slide._element.cSld
    bg_el = cSld.find(qn("p:bg"))
    if bg_el is not None:
        cSld.remove(bg_el)
    bg_el = etree.Element(qn("p:bg"))
    bgPr = etree.SubElement(bg_el, qn("p:bgPr"))
    gf = etree.SubElement(bgPr, qn("a:gradFill"), rotWithShape="1")
    gsLst = etree.SubElement(gf, qn("a:gsLst"))
    for pos, col, alpha in stops:
        gs = etree.SubElement(gsLst, qn("a:gs"), pos=str(int(round(pos * 100000))))
        gs.append(_make_srgb(col, alpha))
    path = etree.SubElement(gf, qn("a:path"), path="circle")
    l = int(round(cx * 100000))
    t = int(round(cy * 100000))
    etree.SubElement(path, qn("a:fillToRect"), l=str(l), t=str(t), r=str(100000 - l), b=str(100000 - t))
    etree.SubElement(bgPr, qn("a:effectLst"))
    cSld.insert(0, bg_el)


# ---------------------------------------------------------------------------
# Primitive Geometry Builders
# ---------------------------------------------------------------------------
def _native_shape(slide, kind, *box):
    # The default theme adds a drop shadow even to hairlines and adjacent cells.
    sh = slide.shapes.add_shape(kind, *box)
    effect = sh._element.find(qn("p:style") + "/" + qn("a:effectRef"))
    if effect is not None:
        effect.set("idx", "0")
    return sh


def add_oval(slide, cx, cy, w, h):
    sh = _native_shape(slide, MSO_SHAPE.OVAL, Inches(cx - w / 2), Inches(cy - h / 2), Inches(w), Inches(h))
    set_line(sh, None)
    return sh


def cap_corner_radius(w, h, radius=0.14, max_in=0.15):
    """
    Convert relative PowerPoint ROUNDED_RECTANGLE adjustment into a consistent physical
    corner radius (<= max_in inches) so tall cards and short cards share identical architectural corners.
    Intentional full-stadium pills (radius >= 0.42) pass through unchanged.
    """
    if radius >= 0.42:
        return radius
    short_side = max(min(float(w), float(h)), 0.10)
    return min(float(radius), float(max_in) / short_side)


def add_round_rect(slide, cx, cy, w, h, radius=0.45):
    sh = _native_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, Inches(cx - w / 2), Inches(cy - h / 2), Inches(w), Inches(h))
    sh.adjustments[0] = radius
    set_line(sh, None)
    return sh


def add_rect(slide, x, y, w, h):
    sh = _native_shape(slide, MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    set_line(sh, None)
    return sh


def add_cust_geom(slide, x, y, w, h, commands, closed=True, fill_mode="norm"):
    sh = _native_shape(slide, MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    spPr = sh._element.spPr
    _clear_tags(spPr, GEOM_TAGS)

    SCALE = 100000
    cg = etree.Element(qn("a:custGeom"))
    etree.SubElement(cg, qn("a:avLst"))
    etree.SubElement(cg, qn("a:gdLst"))
    etree.SubElement(cg, qn("a:ahLst"))
    etree.SubElement(cg, qn("a:cxnLst"))
    etree.SubElement(cg, qn("a:rect"), l="0", t="0", r=str(SCALE), b=str(SCALE))
    pathLst = etree.SubElement(cg, qn("a:pathLst"))
    p_attrs = {"w": str(SCALE), "h": str(SCALE)}
    if fill_mode == "none":
        p_attrs["fill"] = "none"
    path = etree.SubElement(pathLst, qn("a:path"), **p_attrs)

    def pt_el(parent, nx, ny):
        etree.SubElement(parent, qn("a:pt"), x=str(int(round(nx * SCALE))), y=str(int(round(ny * SCALE))))

    for cmd in commands:
        op = cmd[0]
        if op == "M":
            pt_el(etree.SubElement(path, qn("a:moveTo")), cmd[1], cmd[2])
        elif op == "L":
            pt_el(etree.SubElement(path, qn("a:lnTo")), cmd[1], cmd[2])
        elif op == "C":
            c = etree.SubElement(path, qn("a:cubicBezTo"))
            pt_el(c, cmd[1], cmd[2])
            pt_el(c, cmd[3], cmd[4])
            pt_el(c, cmd[5], cmd[6])
        elif op == "Z":
            etree.SubElement(path, qn("a:close"))
    if closed and (not commands or commands[-1][0] != "Z"):
        etree.SubElement(path, qn("a:close"))

    _insert_spPr_child(spPr, cg)
    if fill_mode == "none":
        set_no_fill(sh)
    set_line(sh, None)
    return sh


def add_polygon(slide, pts, fill_color=None, fill_alpha=1.0, fill_grad=None, fill_angle=90.0, stroke_color=None, stroke_w=0.75, stroke_alpha=1.0, stroke_grad=None, stroke_angle=0.0):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)
    w = max(max_x - min_x, 0.01)
    h = max(max_y - min_y, 0.01)
    cmds = [("M", (pts[0][0] - min_x) / w, (pts[0][1] - min_y) / h)]
    for p in pts[1:]:
        cmds.append(("L", (p[0] - min_x) / w, (p[1] - min_y) / h))
    cmds.append(("Z",))
    sh = add_cust_geom(slide, min_x, min_y, w, h, cmds, closed=True)
    if fill_grad is not None:
        set_linear_gradient(sh, fill_grad, fill_angle)
    elif fill_color is not None:
        set_solid_fill(sh, fill_color, fill_alpha)
    else:
        set_no_fill(sh)
    if stroke_grad is not None:
        set_line(sh, width_pt=stroke_w, grad_stops=stroke_grad, grad_angle=stroke_angle)
    elif stroke_color is not None:
        set_line(sh, stroke_color, stroke_w, stroke_alpha)
    return sh


def add_polyline(slide, pts, stroke_color=None, width_pt=1.0, alpha=1.0, dash=None, smooth=False, grad_stroke=None, grad_angle=0.0):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)
    w = max(max_x - min_x, 0.02)
    h = max(max_y - min_y, 0.02)

    def norm(p):
        return ((p[0] - min_x) / w, (p[1] - min_y) / h)

    cmds = [("M", *norm(pts[0]))]
    if not smooth or len(pts) == 2:
        for p in pts[1:]:
            cmds.append(("L", *norm(p)))
    else:
        n = len(pts)
        for i in range(n - 1):
            p0 = pts[max(0, i - 1)]
            p1 = pts[i]
            p2 = pts[i + 1]
            p3 = pts[min(n - 1, i + 2)]
            c1 = (p1[0] + (p2[0] - p0[0]) / 6.0, p1[1] + (p2[1] - p0[1]) / 6.0)
            c2 = (p2[0] - (p3[0] - p1[0]) / 6.0, p2[1] - (p3[1] - p1[1]) / 6.0)
            cmds.append(("C", *norm(c1), *norm(c2), *norm(p2)))

    sh = add_cust_geom(slide, min_x, min_y, w, h, cmds, closed=False, fill_mode="none")
    if grad_stroke is not None:
        set_line(sh, width_pt=width_pt, dash=dash, grad_stops=grad_stroke, grad_angle=grad_angle)
    elif stroke_color is not None:
        set_line(sh, stroke_color, width_pt, alpha, dash=dash)
    return sh


def add_ellipse_arc(slide, cx, cy, rx, ry, deg_start, deg_end, color=None, width_pt=1.0, alpha=0.85, steps=36, dash=None, grad_stroke=None, grad_angle=0.0):
    pts = []
    for i in range(steps + 1):
        t = math.radians(deg_start + (deg_end - deg_start) * i / steps)
        pts.append((cx + rx * math.cos(t), cy + ry * math.sin(t)))
    return add_polyline(slide, pts, stroke_color=color, width_pt=width_pt, alpha=alpha, dash=dash, smooth=True, grad_stroke=grad_stroke, grad_angle=grad_angle)


# ---------------------------------------------------------------------------
# Typography Helpers (Explicit Latin + East Asian Font Binding)
# ---------------------------------------------------------------------------
def add_textbox(
    slide, cx, cy, w, h, text,
    font_size=10.5, color="1A396B", bold=False,
    align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE,
    font_name=DEFAULT_FONT, word_wrap=False, line_spacing=1.12,
    anchor_left=False, anchor_right=False, letter_spacing=0, alpha=1.0,
    ea_font_name=None,
):
    if anchor_left:
        left = cx
    elif anchor_right:
        left = cx - w
    else:
        left = cx - w / 2
    tb = slide.shapes.add_textbox(Inches(left), Inches(cy - h / 2), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = word_wrap
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = valign
    ea_face = ea_font_name or (DEFAULT_FONT if font_name in (TABULAR_FONT, MONO_FONT, "Arial", "Helvetica") else font_name)

    for idx, line in enumerate(text.split("\n")):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line_spacing
        run = p.add_run()
        run.text = line
        run.font.name = font_name
        run.font.size = Pt(font_size)
        run.font.bold = bold
        rPr = run._r.get_or_add_rPr()
        if letter_spacing:
            rPr.set("spc", str(int(letter_spacing)))
        # Set fill with optional alpha cleanly
        _clear_tags(rPr, FILL_TAGS)
        sf = etree.Element(qn("a:solidFill"))
        sf.append(_make_srgb(color, alpha))
        rPr.insert(0, sf)
        # Explicit East Asian typeface
        for old_ea in rPr.findall(qn("a:ea")):
            rPr.remove(old_ea)
        etree.SubElement(rPr, qn("a:ea"), typeface=ea_face)
    return tb


def add_two_line_label(
    slide, cx, cy, w, h, cn_text, en_text="",
    cn_size=12.0, en_size=6.2, cn_color="1A396B", en_color="6C84A6",
    cn_bold=True, align=PP_ALIGN.CENTER, en_spacing=60,
):
    tb = slide.shapes.add_textbox(Inches(cx - w / 2), Inches(cy - h / 2), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = False
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE

    p1 = tf.paragraphs[0]
    p1.alignment = align
    r1 = p1.add_run()
    r1.text = cn_text
    r1.font.name = DEFAULT_FONT
    r1.font.size = Pt(cn_size)
    r1.font.bold = cn_bold
    r1.font.color.rgb = RGBColor.from_string(cn_color.lstrip("#"))
    etree.SubElement(r1._r.get_or_add_rPr(), qn("a:ea"), typeface=DEFAULT_FONT)

    if en_text:
        p2 = tf.add_paragraph()
        p2.alignment = align
        r2 = p2.add_run()
        r2.text = en_text
        r2.font.name = DEFAULT_FONT
        r2.font.size = Pt(en_size)
        r2.font.bold = False
        rPr2 = r2._r.get_or_add_rPr()
        _clear_tags(rPr2, FILL_TAGS)
        sf2 = etree.Element(qn("a:solidFill"))
        sf2.append(_make_srgb(en_color, 0.72))
        rPr2.insert(0, sf2)
        if en_spacing:
            rPr2.set("spc", str(int(en_spacing)))
        etree.SubElement(rPr2, qn("a:ea"), typeface=DEFAULT_FONT)
    return tb


def add_tiered_text(
    slide, cx, cy, w, h, text, theme,
    level="body", density="standard",
    color=None, bold=None, align=PP_ALIGN.CENTER,
    anchor_left=False, anchor_right=False,
    letter_spacing=None, alpha=None, line_spacing=None, word_wrap=False,
    tabular=False,
):
    """
    Semantic typography helper bound to the 6-tier TYPE_SCALES ladder ('kpi'|'h1'|'focal'|'h2'|'h3'|'body'|'micro').
    Separates every tier by geometric size, strict two-weight discipline, comfortable multi-line leading,
    AND 4-step WCAG-AA luminance/color:
    - kpi / focal: vivid theme focal accent on canvas (pass color=theme['focal_text'] when inside saturated focal fills)
    - h1 / h2:     pure theme['text_title'] (100% alpha, Bold)
    - h3:          dedicated theme['text_h3'] (96% alpha, Bold — unmistakably 1 notch softer than H2)
    - body:        receded theme['text_body'] (92-94% alpha on calm slate color, Regular — 1.32x leading when wrapped)
    - micro:       muted theme['text_en'] (80% alpha, Regular)
    """
    scale = TYPE_SCALES.get(density, TYPE_SCALES["standard"])
    size = scale.get(level, scale["body"])
    is_heading = level in ("kpi", "h1", "focal", "h2", "h3")
    use_bold = is_heading if bold is None else bold
    if color is None:
        if level in ("kpi", "focal"):
            color = theme.get("focal_hi", theme["accent_bright"]) if theme["mode"] == "dark" else theme.get("focal_mid", theme["primary"])
        elif level in ("h1", "h2"):
            color = theme["text_title"]
        elif level == "h3":
            color = theme.get("text_h3", theme["text_title"])
        elif level == "micro":
            color = theme["text_en"]
        else:
            color = theme["text_body"]
    if alpha is None:
        if level == "h3":
            alpha = 0.96
        elif level == "body":
            alpha = 0.92 if theme["mode"] == "dark" else 0.94
        elif level == "micro":
            alpha = 0.80
        else:
            alpha = 1.0
    if letter_spacing is None:
        letter_spacing = 80 if level == "micro" else 0
    if line_spacing is None:
        is_multiline_body = (level == "body") and (word_wrap or ("\n" in text))
        line_spacing = 1.32 if is_multiline_body else 1.14
    fname = TABULAR_FONT if (tabular or level == "kpi") else DEFAULT_FONT
    return add_textbox(
        slide, cx, cy, w, h, text,
        font_size=size, color=color, bold=use_bold,
        align=align, anchor_left=anchor_left, anchor_right=anchor_right,
        font_name=fname, ea_font_name=DEFAULT_FONT,
        letter_spacing=letter_spacing, alpha=alpha,
        line_spacing=line_spacing, word_wrap=word_wrap,
    )


def draw_h2_zone_header(
    slide, x, y, w, cn_title, en_eyebrow="", theme=None,
    density="standard", align="left", accent=False,
    badge=None, underline=False, size_override=None, focal=False,
):
    """
    Eye-catching H2 / Focal architectural zone/pillar/panel header (20-26pt Bold) with visual anchoring:
    - Pure Chinese by default (pass en_eyebrow="" or omit it via draw_h2_zone_header(s, x, y, w, title, theme))
    - Vertical glowing accent bar (left/right) or centered accent rule so H2 commands immediate attention
    - Set focal=True to elevate to the oversized 'focal' tier (24-26pt Bold) + vibrant focal color anchor
    - Optional auxiliary English (ONLY when user requests bilingual): tucked subtly BELOW Chinese in 6.0pt muted text_en
    Returns bottom Y coordinate for placing H3 modules below with clear breathing room.
    """
    if isinstance(en_eyebrow, dict) and theme is None:
        theme = en_eyebrow
        en_eyebrow = ""
    scale = TYPE_SCALES.get(density, TYPE_SCALES["standard"])
    default_pt = scale["focal"] if focal else scale["h2"]
    h2_pt = size_override if size_override is not None else default_pt
    m_pt = min(6.2, scale["micro"])
    is_dark = theme["mode"] == "dark"
    if focal:
        bar_c = theme.get("focal_mid", theme["accent"])
        bar_hi = theme.get("focal_hi", theme["accent_bright"])
        title_c = theme.get("focal_hi", theme["accent_bright"]) if is_dark else theme.get("focal_mid", theme["primary"])
    else:
        bar_c = theme["accent"] if accent else theme["primary"]
        bar_hi = theme["accent_bright"] if accent else theme["primary_bright"]
        title_c = (theme["accent_bright"] if is_dark else theme["primary"]) if accent else theme["text_title"]
    h2_h = max(0.32, (h2_pt / 72.0) * 1.26)

    if align == "center":
        cx = x + w / 2.0
        cur_y = y
        if badge:
            bw = max(0.68, len(badge) * 0.088 + 0.24)
            pill = add_round_rect(slide, cx, cur_y + 0.10, bw, 0.20, radius=0.48)
            set_solid_fill(pill, bar_c, 0.22 if is_dark else 0.12)
            set_line(pill, bar_hi if is_dark else bar_c, 0.65, 0.65)
            add_textbox(
                slide, cx, cur_y + 0.10, bw - 0.06, 0.18, badge,
                font_size=m_pt, color=bar_hi if is_dark else bar_c, bold=True, letter_spacing=60,
            )
            cur_y += 0.25
        cn_cy = cur_y + h2_h / 2.0
        add_textbox(
            slide, cx, cn_cy, w, h2_h, cn_title,
            font_size=h2_pt, color=title_c, bold=True, align=PP_ALIGN.CENTER,
        )
        bot_y = cn_cy + h2_h / 2.0
        if en_eyebrow:
            en_cy = bot_y + 0.055
            add_textbox(
                slide, cx, en_cy, w, 0.13, en_eyebrow,
                font_size=m_pt, color=theme["text_en"], bold=False,
                align=PP_ALIGN.CENTER, letter_spacing=65, alpha=0.70,
            )
            bot_y = en_cy + 0.08
        if underline:
            ul_y = bot_y + 0.05
            add_polyline(
                slide, [(cx - min(w * 0.36, 0.72), ul_y), (cx + min(w * 0.36, 0.72), ul_y)],
                width_pt=1.35,
                grad_stroke=[(0.0, bar_c, 0.0), (0.5, bar_hi if is_dark else bar_c, 0.95), (1.0, bar_c, 0.0)],
                grad_angle=0,
            )
            bot_y = ul_y + 0.06
        return bot_y

    # Left or Right anchored zone header with crisp vertical accent bar
    bar_w = 0.082 if focal else 0.055
    total_h = h2_h + (0.13 if en_eyebrow else 0.0)
    if align == "right":
        bar = add_round_rect(slide, x + w - bar_w / 2.0, y + total_h / 2.0, bar_w, total_h * 0.86, radius=0.45)
        set_linear_gradient(bar, [(0.0, bar_hi, 1.0), (1.0, bar_c, 1.0)], 90)
        tx = x + w - bar_w - 0.10
        cn_cy = y + h2_h / 2.0
        add_textbox(
            slide, tx, cn_cy, w - bar_w - 0.10, h2_h, cn_title,
            font_size=h2_pt, color=title_c, bold=True, align=PP_ALIGN.RIGHT, anchor_right=True,
        )
        bot_y = cn_cy + h2_h / 2.0
        if en_eyebrow:
            en_cy = bot_y + 0.05
            add_textbox(
                slide, tx, en_cy, w - bar_w - 0.10, 0.13, en_eyebrow,
                font_size=m_pt, color=theme["text_en"], bold=False,
                align=PP_ALIGN.RIGHT, anchor_right=True, letter_spacing=65, alpha=0.70,
            )
            bot_y = en_cy + 0.075
    else:
        bar = add_round_rect(slide, x + bar_w / 2.0, y + total_h / 2.0, bar_w, total_h * 0.86, radius=0.45)
        set_linear_gradient(bar, [(0.0, bar_hi, 1.0), (1.0, bar_c, 1.0)], 90)
        tx = x + bar_w + 0.10
        cn_cy = y + h2_h / 2.0
        add_textbox(
            slide, tx, cn_cy, w - bar_w - 0.10, h2_h, cn_title,
            font_size=h2_pt, color=title_c, bold=True, align=PP_ALIGN.LEFT, anchor_left=True,
        )
        bot_y = cn_cy + h2_h / 2.0
        if en_eyebrow:
            en_cy = bot_y + 0.05
            add_textbox(
                slide, tx, en_cy, w - bar_w - 0.10, 0.13, en_eyebrow,
                font_size=m_pt, color=theme["text_en"], bold=False,
                align=PP_ALIGN.LEFT, anchor_left=True, letter_spacing=65, alpha=0.70,
            )
            bot_y = en_cy + 0.075
    if underline:
        ul_y = bot_y + 0.05
        add_polyline(
            slide, [(x, ul_y), (x + w, ul_y)],
            width_pt=0.85,
            grad_stroke=[(0.0, bar_hi if is_dark else bar_c, 0.72), (1.0, bar_c, 0.05)],
            grad_angle=0 if align == "left" else 180,
        )
        bot_y = ul_y + 0.05
    return bot_y


def add_card_header(
    slide, x, y, w, cn_title, en_eyebrow="", theme=None,
    level="h3", density="standard", layout="stacked",
    title_color=None, divider=True, divider_color=None,
):
    """
    Consistent executive card header with H2/H3 Chinese title + optional divider (Pure Chinese by default).
    - Pass add_card_header(s, x, y, w, title, theme) or en_eyebrow="" for clean pure-Chinese cards.
    - When user explicitly requests bilingual, pass en_eyebrow=... -> rendered strictly BELOW Chinese in 6.0pt muted text_en.
    Returns the Y coordinate of the bottom divider (or header bottom) for aligning body content below.
    """
    if isinstance(en_eyebrow, dict) and theme is None:
        theme = en_eyebrow
        en_eyebrow = ""
    scale = TYPE_SCALES.get(density, TYPE_SCALES["standard"])
    h_pt = scale.get(level, scale["h3"])
    m_pt = min(6.0, scale["micro"])
    default_tc = theme.get("text_h3", theme["text_title"]) if level == "h3" else theme["text_title"]
    tc = title_color or default_tc
    en_c = theme["text_en"]
    row_h = max(0.24, (h_pt / 72.0) * 1.28)

    cn_cy = y + row_h * 0.52
    add_textbox(
        slide, x, cn_cy, w, row_h, cn_title,
        font_size=h_pt, color=tc, bold=True, align=PP_ALIGN.LEFT, anchor_left=True,
    )
    if en_eyebrow:
        en_cy = cn_cy + (h_pt / 72.0) * 0.65 + 0.06
        add_textbox(
            slide, x, en_cy, w, 0.13, en_eyebrow,
            font_size=m_pt, color=en_c, bold=False, align=PP_ALIGN.LEFT, anchor_left=True,
            letter_spacing=55, alpha=0.70,
        )
        div_y = en_cy + 0.095
    else:
        div_y = cn_cy + row_h * 0.55 + 0.05

    if divider:
        add_polyline(
            slide, [(x, div_y), (x + w, div_y)],
            stroke_color=divider_color or theme["rim_mid"], width_pt=0.50, alpha=0.28,
        )
    return div_y


# ---------------------------------------------------------------------------
# Canvas & Atmospheric Micro-Textures (Strict <= 8% Contrast)
# ---------------------------------------------------------------------------
def apply_theme_canvas(slide, theme_name="porcelain_azure", grid=None, spotlight_center=None):
    """Apply seamless radial studio background + optional single-shape architectural micro-grid (auto-adapts to any aspect ratio)."""
    th = THEMES[theme_name]
    sw, sh = get_slide_size(slide)
    if spotlight_center is None:
        spotlight_center = (0.50, 0.45) if sw >= sh else (0.50, 0.48)
    set_slide_radial_bg(slide, th["bg_stops"], cx=spotlight_center[0], cy=spotlight_center[1])

    if grid == "crosshair":
        # Unified single-shape '+' crosshair drafting grid (#260 / #117 style) scaled to real slide bounds
        cmds = []
        step = 0.95
        arm = 0.045
        nx = max(4, int((sw - 0.6) / step) + 1)
        ny = max(4, int((sh - 0.5) / step) + 1)
        for gx in [0.6 + i * step for i in range(nx)]:
            if gx > sw - 0.3:
                continue
            for gy in [0.55 + j * step for j in range(ny)]:
                if gy > sh - 0.3:
                    continue
                cmds.append(("M", (gx - arm) / sw, gy / sh))
                cmds.append(("L", (gx + arm) / sw, gy / sh))
                cmds.append(("M", gx / sw, (gy - arm) / sh))
                cmds.append(("L", gx / sw, (gy + arm) / sh))
        g_sh = add_cust_geom(slide, 0.0, 0.0, sw, sh, cmds, closed=False, fill_mode="none")
        set_line(g_sh, th["grid_color"], 0.45, th["grid_alpha"])
    elif grid == "isometric":
        # Unified single-shape 30-deg isometric architectural guide lines (#086 / #228) covering full WxH
        cmds = []
        dx = sh / math.tan(math.radians(30))
        min_off = int(-dx / 1.25) - 2
        max_off = int((sw + dx) / 1.25) + 2
        for offset in range(min_off, max_off):
            x0 = offset * 1.25
            for (ax, ay, bx, by) in [(x0, 0.0, x0 + dx, sh), (x0, sh, x0 + dx, 0.0)]:
                t0, t1 = 0.0, 1.0
                if bx != ax:
                    ta, tb = (0.0 - ax) / (bx - ax), (sw - ax) / (bx - ax)
                    t0, t1 = max(t0, min(ta, tb)), min(t1, max(ta, tb))
                if t1 > t0:
                    sx, sy = ax + (bx - ax) * t0, ay + (by - ay) * t0
                    ex, ey = ax + (bx - ax) * t1, ay + (by - ay) * t1
                    cmds.append(("M", sx / sw, sy / sh))
                    cmds.append(("L", ex / sw, ey / sh))
        g_sh = add_cust_geom(slide, 0.0, 0.0, sw, sh, cmds, closed=False, fill_mode="none")
        set_line(g_sh, th["grid_color"], 0.40, th["grid_alpha"] * 0.72)
    elif grid == "dots":
        # Unified single-shape subtle micro-dash dot matrix (1 native shape!) covering full WxH
        cmds = []
        step = 0.90
        nx = max(4, int((sw - 0.7) / step) + 1)
        ny = max(4, int((sh - 0.6) / step) + 1)
        for gx in [0.7 + i * step for i in range(nx)]:
            if gx > sw - 0.35:
                continue
            for gy in [0.6 + j * step for j in range(ny)]:
                if gy > sh - 0.35:
                    continue
                cmds.append(("M", (gx - 0.012) / sw, gy / sh))
                cmds.append(("L", (gx + 0.012) / sw, gy / sh))
        g_sh = add_cust_geom(slide, 0.0, 0.0, sw, sh, cmds, closed=False, fill_mode="none")
        set_line(g_sh, th["grid_color"], 1.35, th["grid_alpha"])
    return th


def draw_decoupled_bloom(slide, cx, cy, w, h, color, peak_alpha=0.28):
    """Decoupled behind-layer soft radial bloom (replaces ugly PowerPoint a:glow)."""
    b = add_oval(slide, cx, cy, w, h)
    set_radial_gradient(
        b,
        [
            (0.00, color, peak_alpha),
            (0.45, color, peak_alpha * 0.42),
            (0.78, color, peak_alpha * 0.12),
            (1.00, color, 0.0),
        ],
    )
    return b


def draw_corner_brand_header(slide, theme, en_title="", cn_title="人工智能架构", x=None, y=None, scale=1.0, title_size=None, align="left"):
    """
    Aspect-aware brand slide header (Pure Chinese by default!):
    - Default en_title="" renders ONLY the crisp Chinese H1 headline + strictly vertical rounded accent bar.
    - When bilingual is explicitly requested (en_title non-empty), auxiliary English renders STRICTLY BELOW
      the Chinese H1 title in whisper-small 6.5pt muted text_en without altering layout geometry.
    """
    sw, sh = get_slide_size(slide)
    is_narrow = sw <= 8.5
    if x is None:
        x = 0.44 if is_narrow else 0.48
    if y is None:
        y = 0.28 if is_narrow else 0.20
    default_h1 = (28.5 if is_narrow else 31.0) * scale
    h1_pt = title_size if title_size is not None else default_h1

    if align == "center":
        cx = sw / 2.0
        usable_w = sw - 0.84
        add_textbox(
            slide, cx, y + 0.34 * scale, usable_w, 0.54 * scale,
            cn_title, font_size=h1_pt, color=theme["text_title"],
            bold=True, align=PP_ALIGN.CENTER,
        )
        if en_title:
            add_textbox(
                slide, cx, y + 0.69 * scale, usable_w, 0.16 * scale,
                en_title, font_size=6.8 * scale, color=theme["text_en"],
                bold=False, align=PP_ALIGN.CENTER, letter_spacing=90, alpha=0.70,
            )
        ul_y = y + (0.84 if en_title else 0.72) * scale
        add_polyline(
            slide, [(cx - 0.85 * scale, ul_y), (cx + 0.85 * scale, ul_y)], width_pt=2.0,
            grad_stroke=[(0.0, theme["primary"], 0.0), (0.5, theme["primary_bright"] if theme["mode"] == "dark" else theme["primary"], 0.98), (1.0, theme["primary"], 0.0)],
            grad_angle=0,
        )
        return

    max_w = max(3.5, sw - x - 0.52)
    en_w = min(7.2 * scale, max_w)
    cn_w = min(9.6 * scale, max_w)
    # Strictly vertical 90-deg rounded accent bar locked flush onto outer grid margin x (matching H2 vertical bar below)
    bar_w = 0.068 * scale
    bar_h = (0.58 if en_title else 0.42) * scale
    bar_cy = y + (0.36 if not en_title else 0.44) * scale
    acc = add_round_rect(slide, x + bar_w / 2.0, bar_cy, bar_w, bar_h, radius=0.45)
    set_linear_gradient(acc, [(0.0, theme["primary_bright"], 1.0), (1.0, theme["primary"], 1.0)], 90)
    tx = x + bar_w + 0.105 * scale
    add_textbox(
        slide, tx, y + 0.36 * scale, cn_w, 0.54 * scale,
        cn_title, font_size=h1_pt, color=theme["text_title"],
        bold=True, align=PP_ALIGN.LEFT, anchor_left=True,
    )
    if en_title:
        add_textbox(
            slide, tx, y + 0.71 * scale, en_w, 0.15 * scale,
            en_title, font_size=6.8 * scale, color=theme["text_en"],
            bold=False, align=PP_ALIGN.LEFT, anchor_left=True, letter_spacing=90, alpha=0.70,
        )


def draw_corner_reg_marks(slide, theme, margin=0.16):
    """Subtle 2x2 architectural registration micro-dots neatly tucked into extreme corners (#103, auto-adapts to any aspect ratio)."""
    sw, sh = get_slide_size(slide)
    col = theme["line"]
    a = 0.28 if theme["mode"] == "light" else 0.20
    for bx in (margin, sw - margin - 0.06):
        for by in (margin, sh - margin - 0.06):
            for dx in (0, 0.055):
                for dy in (0, 0.055):
                    d = add_oval(slide, bx + dx, by + dy, 0.022, 0.022)
                    set_solid_fill(d, col, a)


def draw_left_tier_spine(slide, x, y_top, y_bot, labels, theme, active_indices=(), font_size=20.0):
    """Architectural left vertical tier spine with tick marks and eye-catching 20-22pt H2 tier nodes."""
    add_polyline(slide, [(x, y_top), (x, y_bot)], theme["line"], 0.90, 0.68)
    n = len(labels)
    for i, lbl in enumerate(labels):
        ry = y_top + i * ((y_bot - y_top) / max(n - 1, 1))
        active = i in active_indices
        add_polyline(slide, [(x - 0.15, ry), (x, ry)], theme["primary"] if active else theme["line"], 1.0 if active else 0.85, 0.92 if active else 0.58)
        draw_glow_dot(slide, x, ry, size=0.095 if active else 0.068, color=theme["primary"] if active else theme["line"], halo=active)
        add_textbox(
            slide, x - 0.22, ry, 2.05, 0.42, lbl,
            font_size=font_size + (1.5 if active else 0.0),
            color=(theme["accent_bright"] if theme["mode"] == "dark" else theme["primary"]) if active else theme["text_title"],
            bold=True, align=PP_ALIGN.RIGHT, anchor_right=True,
        )


# ---------------------------------------------------------------------------
# Master Lighting & Material Primitives (The Crown Jewels)
# ---------------------------------------------------------------------------
def draw_glow_dot(slide, cx, cy, size=0.075, color="3E80E4", halo=True):
    if halo:
        h = add_oval(slide, cx, cy, size * 2.8, size * 2.8)
        set_radial_gradient(h, [(0.0, color, 0.42), (0.6, color, 0.12), (1.0, color, 0.0)])
    d = add_oval(slide, cx, cy, size, size)
    set_radial_gradient(d, [(0.0, "FFFFFF", 0.98), (0.45, color, 1.0), (1.0, color, 0.90)], cx=0.35, cy=0.32)
    return d


def draw_horizon_fading_disc(
    slide, cx, cy, w, h, theme,
    thickness_ratio=0.032, style="primary",
    shadow=True, front_lip_glow=True,
):
    """
    Signature 3D perspective glass disc (#018, #058, #079, #086, #096, #174, #198):
    - Enforces wafer-thin front wall (thickness_ratio ~ 0.025-0.040 of width)
    - Decoupled hue-tinted ambient shadow (light) OR colored under-lip bloom (dark)
    - Cross-surface directional translucent glass fill
    - 90-deg HORIZON-FADING SPECULAR RIM STROKE (10% alpha rear -> 100% bright front lip!)
    """
    is_dark = theme["mode"] == "dark"
    thickness = w * thickness_ratio

    # 1. Stratified Floor Shadow / Under-Lip Bloom
    if shadow:
        if is_dark:
            bloom_col = theme.get("focal_glow", theme["accent"]) if style == "focal" else (theme["accent"] if style == "accent" else theme["primary"])
            b_alpha = 0.36 if style == "focal" else 0.22
            b_scale_w = 1.16 if style == "focal" else 1.06
            b_scale_h = 1.12 if style == "focal" else 0.95
            draw_decoupled_bloom(slide, cx, cy + thickness + h * 0.16, w * b_scale_w, h * b_scale_h, bloom_col, peak_alpha=b_alpha)
        else:
            sh = add_oval(slide, cx, cy + thickness + h * 0.16, w * (1.08 if style == "focal" else 1.02), h * (0.94 if style == "focal" else 0.88))
            sh_col = theme.get("focal_glow", theme["primary"]) if style == "focal" else ("CBB8A0" if style == "gold" else theme["shadow"])
            set_solid_fill(sh, sh_col, 0.24 if style == "focal" else (0.22 if style != "gold" else 0.14))
            set_soft_edge(sh, rad_pt=16 if style == "focal" else 14)

    # 2. Wafer-Thin Extruded Front Cylinder Wall (cylindrical horizontal shading)
    if thickness > 0.01:
        wall = add_oval(slide, cx, cy + thickness, w, h)
        if style == "focal":
            fh, fm, fd = theme["focal_hi"], theme["focal_mid"], theme["focal_deep"]
            set_linear_gradient(wall, [(0.0, fd, 0.94), (0.30, fm, 0.96), (0.50, fh, 0.98), (0.70, fm, 0.96), (1.0, fd, 0.94)], 0)
        elif is_dark:
            if style == "accent":
                set_linear_gradient(wall, [(0.0, "3A1806", 0.78), (0.35, "8E3B0E", 0.86), (0.52, "D66E1E", 0.92), (0.72, "7C310A", 0.86), (1.0, "2E1205", 0.78)], 0)
            else:
                set_linear_gradient(wall, [(0.0, theme["surface_bot"], 0.72), (0.35, theme["surface_top"], 0.82), (0.50, theme["rim_mid"], 0.65), (0.68, theme["surface_top"], 0.82), (1.0, theme["surface_bot"], 0.72)], 0)
        else:
            if style == "gold":
                set_linear_gradient(wall, [(0.0, "D9C3A3", 0.45), (0.32, "EFE1CC", 0.56), (0.52, "FFFDF8", 0.64), (0.74, "E8D5B9", 0.56), (1.0, "D2B895", 0.45)], 0)
            else:
                set_linear_gradient(wall, [(0.0, "93B8EA", 0.55), (0.30, "D1E4FC", 0.78), (0.50, "FFFFFF", 0.92), (0.72, "C8E0FB", 0.78), (1.0, "83ACE5", 0.55)], 0)

    # 3. Top Translucent Glass Face (Directional light sweep + front-rich alpha)
    top = add_oval(slide, cx, cy, w, h)
    if style == "focal":
        fh, fm, fd, fr = theme["focal_hi"], theme["focal_mid"], theme["focal_deep"], theme["focal_rim"]
        set_linear_gradient(top, [(0.0, fh, 0.92), (0.48, fm, 0.96), (1.0, fd, 0.98)], 90)
        rim_stops = [(0.0, fm, 0.25), (0.55, fh, 0.85), (1.0, fr, 1.0)]
        set_line(top, width_pt=1.75, grad_stops=rim_stops, grad_angle=90)
    elif is_dark:
        if style == "accent":
            set_linear_gradient(top, [(0.0, theme["surface_bot"], 0.25), (0.48, "4D2812", 0.55), (1.0, "8E4314", 0.78)], 90)
            rim_stops = [(0.0, theme["rim_rear"], 0.12), (0.58, theme["accent"], 0.68), (1.0, theme["accent_bright"], 1.0)]
        else:
            set_linear_gradient(top, [(0.0, theme["surface_bot"], 0.14), (0.52, theme["surface_mid"], 0.46), (1.0, theme["surface_top"], 0.76)], 90)
            rim_stops = [(0.0, theme["rim_rear"], 0.10), (0.56, theme["rim_mid"], 0.62), (1.0, theme["rim_bright"], 0.98)]
        set_line(top, width_pt=1.25 if front_lip_glow else 0.85, grad_stops=rim_stops, grad_angle=90)
    else:
        if style == "gold":
            set_linear_gradient(top, [(0.0, "FFFFFF", 0.45), (0.55, "FCF8F1", 0.62), (1.0, "EFE0C8", 0.78)], 90)
            rim_stops = [(0.0, "FFFFFF", 0.20), (0.55, "E6D1B1", 0.62), (1.0, "C9A576", 0.92)]
        else:
            set_linear_gradient(top, [(0.0, "FFFFFF", 0.62), (0.52, "F4F9FF", 0.84), (1.0, "D2E5FC", 0.94)], 90)
            rim_stops = [(0.0, "FFFFFF", 0.25), (0.55, "A4C7F4", 0.65), (1.0, "4D8BE5", 0.92)]
        set_line(top, width_pt=1.15, grad_stops=rim_stops, grad_angle=90)

    # 4. Crisp front-center specular catchlight arc (elevates glass realism dramatically!)
    if front_lip_glow:
        spec_col = theme["focal_rim"] if style == "focal" else (theme["rim_bright"] if is_dark else "FFFFFF")
        add_ellipse_arc(
            slide, cx, cy, w / 2, h / 2, 40, 140,
            width_pt=2.0 if style == "focal" else (1.55 if is_dark else 1.25),
            grad_stroke=[(0.0, spec_col, 0.0), (0.5, "FFFFFF" if style == "focal" else spec_col, 0.98), (1.0, spec_col, 0.0)],
            grad_angle=0,
        )
    return top


def draw_fading_border_glass_card(slide, cx, cy, w, h, theme, style="top_lit", radius=0.14):
    """
    High-craft glass card replacing boxy uniform-border rectangles:
    - 'top_lit' (#243): Top specular bright border fading to 0% alpha at bottom
    - 'bottom_led' (#183): Matte louver slab + glowing recessed bottom LED hairline strip
    - 'corner_brackets' (#122): Frosted glass plate + crisp white L-corner ticks
    - 'light_elevated' (#031/#196): Borderless pure white card with airy hue-tinted elevation shadow
    - 'focal_hero': High-saturation visual-gravity hero card with spotlight bloom & 1.65pt specular rim
    """
    is_dark = theme["mode"] == "dark"
    radius = cap_corner_radius(w, h, radius, max_in=0.15)
    if style == "focal_hero":
        fg = theme["focal_glow"]
        if is_dark:
            draw_decoupled_bloom(slide, cx, cy, w * 1.26, h * 1.32, fg, peak_alpha=0.34)
        else:
            sh = add_round_rect(slide, cx, cy + 0.08, w * 0.98, h * 0.96, radius=radius)
            set_solid_fill(sh, fg, 0.22)
            set_soft_edge(sh, rad_pt=16)
        card = add_round_rect(slide, cx, cy, w, h, radius=radius)
        set_linear_gradient(
            card,
            [(0.0, theme["focal_hi"], 0.98), (0.45, theme["focal_mid"], 0.99), (1.0, theme["focal_deep"], 1.0)],
            135,
        )
        set_line(
            card, width_pt=1.65,
            grad_stops=[(0.0, "FFFFFF", 0.98), (0.35, theme["focal_rim"], 0.85), (1.0, theme["focal_mid"], 0.30)],
            grad_angle=90,
        )
        # Radiant top specular catchlight hairline
        add_polyline(
            slide,
            [(cx - w * 0.40, cy - h / 2), (cx + w * 0.40, cy - h / 2)],
            width_pt=1.85,
            grad_stroke=[(0.0, theme["focal_rim"], 0.0), (0.5, "FFFFFF", 0.98), (1.0, theme["focal_rim"], 0.0)],
            grad_angle=0,
        )
        return card

    if style == "light_elevated":
        sh = add_round_rect(slide, cx, cy + 0.045, w * 0.96, h * 0.92, radius=radius)
        set_solid_fill(sh, theme["shadow"], 0.12)
        set_soft_edge(sh, rad_pt=14)
        card = add_round_rect(slide, cx, cy, w, h, radius=radius)
        set_linear_gradient(card, [(0.0, "FFFFFF", 0.99), (1.0, theme["surface_mid"], 0.95)], 135)
        set_line(card, width_pt=0.85, grad_stops=[(0.0, "FFFFFF", 0.95), (1.0, theme["rim_mid"], 0.40)], grad_angle=135)
        return card

    card = add_round_rect(slide, cx, cy, w, h, radius=radius)

    if style == "top_lit":
        if is_dark:
            set_linear_gradient(card, [(0.0, theme["surface_top"], 0.62), (0.6, theme["surface_mid"], 0.36), (1.0, theme["surface_bot"], 0.08)], 90)
            set_line(card, width_pt=1.15, grad_stops=[(0.0, theme["rim_bright"], 0.98), (0.45, theme["rim_mid"], 0.42), (1.0, theme["surface_bot"], 0.0)], grad_angle=90)
        else:
            set_linear_gradient(card, [(0.0, "FFFFFF", 0.95), (1.0, theme["surface_mid"], 0.78)], 90)
            set_line(card, width_pt=1.1, grad_stops=[(0.0, "FFFFFF", 0.95), (0.6, theme["rim_mid"], 0.45), (1.0, theme["surface_bot"], 0.08)], grad_angle=90)
    elif style == "bottom_led":
        set_linear_gradient(card, [(0.0, theme["surface_bot"], 0.92), (1.0, theme["surface_top"], 0.95)], 90)
        set_line(card, "FFFFFF", 0.45, 0.09)
        # Recessed glowing LED hairline along bottom edge (#183 signature!)
        add_polyline(
            slide,
            [(cx - w * 0.45, cy + h / 2), (cx + w * 0.45, cy + h / 2)],
            width_pt=1.35,
            grad_stroke=[(0.0, theme["primary"], 0.0), (0.5, theme["primary_bright"], 0.92), (1.0, theme["primary"], 0.0)],
            grad_angle=0,
        )
    elif style == "corner_brackets":
        set_solid_fill(card, "FFFFFF" if not is_dark else theme["surface_top"], 0.22 if is_dark else 0.78)
        set_line(card, theme["rim_mid"], 0.65, 0.32)
        c_len = min(w, h) * 0.16
        x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - h / 2, cy + h / 2
        bc = "FFFFFF" if is_dark else theme["primary"]
        for (px, py, dx, dy) in [(x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)]:
            add_polyline(slide, [(px + dx * c_len, py), (px, py), (px, py + dy * c_len)], bc, 1.5, 0.92)
    return card


def iso_project(ox, oy, u, v, z=0.0, scale=1.0):
    """Project 3D world point (u down-right, v down-left, z up) onto 30-deg isometric slide inches."""
    return (ox + (u - v) * COS30 * scale, oy + (u + v) * SIN30 * scale - z * scale)


def draw_isometric_slab(
    slide, ox, oy, du, dv, dz, scale, theme,
    variant="glass", shadow_mode="auto", rim_highlight=True,
):
    """
    Wafer-thin 30-deg isometric slab constructed from 3 snapped native custGeom polygons
    (ZERO PowerPoint sp3d plastic bevels!) + calibrated 3-face luminance + front-V specular ridge.
    - variant: 'porcelain', 'saturated', 'glass', 'accent', 'focal'
    - shadow_mode: 'auto', 'light_double', 'dark_bloom', 'infinite_plinth', 'none'
    """
    is_dark = theme["mode"] == "dark"
    if shadow_mode == "auto":
        shadow_mode = "dark_bloom" if is_dark else "light_double"

    p = lambda u, v, z=0.0: iso_project(ox, oy, u, v, z, scale)
    # Center the diamond footprint around (ox, oy)
    u0, u1 = -du / 2, du / 2
    v0, v1 = -dv / 2, dv / 2

    top_pts = [p(u0, v0, 0), p(u1, v0, 0), p(u1, v1, 0), p(u0, v1, 0)]
    left_pts = [p(u0, v1, 0), p(u1, v1, 0), p(u1, v1, -dz), p(u0, v1, -dz)]
    right_pts = [p(u1, v1, 0), p(u1, v0, 0), p(u1, v0, -dz), p(u1, v1, -dz)]

    # 1. Floor Shadow / Under-Lip Bloom / Infinite Fading Plinth
    if shadow_mode == "light_double":
        # Wide soft hue-tinted ambient shadow shifted downward (plus vivid bounce pool for focal variant)
        sh_pts = [(pt[0], pt[1] + dz * scale + 0.16) for pt in top_pts]
        sh_col = theme["focal_glow"] if variant == "focal" else theme["shadow"]
        sh = add_polygon(slide, sh_pts, fill_color=sh_col, fill_alpha=0.26 if variant == "focal" else 0.22)
        set_soft_edge(sh, rad_pt=15 if variant == "focal" else 12)
    elif shadow_mode == "dark_bloom":
        # Under-lip cyan/amber/focal bloom directly below the front corner (#154/#155)
        fc = p(u1, v1, -dz)
        b_col = theme["focal_glow"] if variant == "focal" else (theme["accent"] if variant == "accent" else theme["primary"])
        b_scale = 0.88 if variant == "focal" else 0.72
        draw_decoupled_bloom(
            slide, fc[0], fc[1] + 0.06,
            (du + dv) * scale * b_scale, (du + dv) * scale * (b_scale * 0.48),
            b_col, peak_alpha=0.38 if variant == "focal" else 0.28,
        )
    elif shadow_mode == "infinite_plinth":
        # Vertical walls dissolving cleanly into canvas floor (#154)
        plinth_d = dz * 5.0
        lp = [p(u0, v1, -dz), p(u1, v1, -dz), p(u1, v1, -dz - plinth_d), p(u0, v1, -dz - plinth_d)]
        rp = [p(u1, v1, -dz), p(u1, v0, -dz), p(u1, v0, -dz - plinth_d), p(u1, v1, -dz - plinth_d)]
        add_polygon(slide, lp, fill_grad=[(0.0, theme["surface_mid"], 0.70), (1.0, theme["surface_bot"], 0.0)], fill_angle=90)
        add_polygon(slide, rp, fill_grad=[(0.0, theme["surface_bot"], 0.80), (1.0, theme["surface_bot"], 0.0)], fill_angle=90)

    # 2. Calibrated 3-Face Shading
    if variant == "focal":
        add_polygon(slide, left_pts, fill_grad=[(0.0, theme["focal_mid"], 0.98), (1.0, theme["focal_deep"], 0.99)], fill_angle=90)
        add_polygon(slide, right_pts, fill_color=theme["focal_deep"], fill_alpha=0.99)
        top_sh = add_polygon(
            slide, top_pts,
            fill_grad=[(0.0, theme["focal_hi"], 0.98), (0.55, theme["focal_mid"], 0.99), (1.0, theme["focal_deep"], 0.99)],
            fill_angle=135,
        )
        ridge_stops = [(0.0, theme["focal_rim"], 0.35), (0.5, "FFFFFF", 1.0), (1.0, theme["focal_rim"], 0.35)]
    elif variant == "porcelain":
        add_polygon(slide, left_pts, fill_grad=[(0.0, "EAEFF6", 0.96), (1.0, "D5E0EE", 0.96)], fill_angle=90)
        add_polygon(slide, right_pts, fill_grad=[(0.0, "D4DFEE", 0.96), (1.0, "BCCBE0", 0.96)], fill_angle=90)
        top_sh = add_polygon(slide, top_pts, fill_grad=[(0.0, "FFFFFF", 0.98), (1.0, "EFF4FC", 0.96)], fill_angle=135)
        ridge_stops = [(0.0, "FFFFFF", 0.25), (0.5, "FFFFFF", 1.0), (1.0, "FFFFFF", 0.25)]
    elif variant == "saturated":
        add_polygon(slide, left_pts, fill_grad=[(0.0, theme["primary"], 0.96), (1.0, theme["primary_deep"], 0.96)], fill_angle=90)
        add_polygon(slide, right_pts, fill_color=theme["primary_deep"], fill_alpha=0.96)
        top_sh = add_polygon(slide, top_pts, fill_grad=[(0.0, theme["primary_bright"], 0.96), (1.0, theme["primary"], 0.96)], fill_angle=135)
        ridge_stops = [(0.0, theme["rim_bright"], 0.2), (0.5, theme["rim_bright"], 0.95), (1.0, theme["rim_bright"], 0.2)]
    elif variant == "accent":
        add_polygon(slide, left_pts, fill_grad=[(0.0, theme["accent"], 0.92), (1.0, theme["accent_deep"], 0.95)], fill_angle=90)
        add_polygon(slide, right_pts, fill_color=theme["accent_deep"], fill_alpha=0.95)
        top_sh = add_polygon(slide, top_pts, fill_grad=[(0.0, theme["accent_bright"], 0.90), (1.0, theme["accent"], 0.95)], fill_angle=135)
        ridge_stops = [(0.0, theme["accent_bright"], 0.25), (0.5, "FFFFFF", 0.98), (1.0, theme["accent_bright"], 0.25)]
    else:  # dark/light translucent glass slab
        if is_dark:
            add_polygon(slide, left_pts, fill_grad=[(0.0, theme["surface_top"], 0.78), (1.0, theme["surface_bot"], 0.85)], fill_angle=90)
            add_polygon(slide, right_pts, fill_grad=[(0.0, theme["surface_mid"], 0.82), (1.0, theme["surface_bot"], 0.90)], fill_angle=90)
            top_sh = add_polygon(slide, top_pts, fill_grad=[(0.0, theme["surface_top"], 0.62), (0.55, theme["surface_mid"], 0.56), (1.0, theme["primary_deep"], 0.68)], fill_angle=135, stroke_color=theme["rim_rear"], stroke_w=0.65, stroke_alpha=0.45)
            ridge_stops = [(0.0, theme["rim_mid"], 0.22), (0.5, theme["rim_bright"], 1.0), (1.0, theme["rim_mid"], 0.22)]
        else:
            add_polygon(slide, left_pts, fill_grad=[(0.0, "DCEBFC", 0.82), (1.0, "B7D3F8", 0.86)], fill_angle=90)
            add_polygon(slide, right_pts, fill_grad=[(0.0, "C4DDFB", 0.84), (1.0, "9BC0F2", 0.88)], fill_angle=90)
            top_sh = add_polygon(slide, top_pts, fill_grad=[(0.0, "FFFFFF", 0.88), (1.0, "DFEDFD", 0.82)], fill_angle=135, stroke_color="FFFFFF", stroke_w=0.75, stroke_alpha=0.80)
            ridge_stops = [(0.0, "FFFFFF", 0.35), (0.5, "FFFFFF", 1.0), (1.0, "FFFFFF", 0.35)]

    # 3. Razor-Sharp Front-V Specular Bevel Ridge
    if rim_highlight:
        rw = 1.85 if variant == "focal" else (1.35 if is_dark else 1.05)
        add_polyline(slide, [p(u0, v1, 0), p(u1, v1, 0), p(u1, v0, 0)], width_pt=rw, grad_stroke=ridge_stops, grad_angle=0)
    return top_sh, {"top": top_pts, "front": p(u1, v1, 0), "left": p(u0, v1, 0), "right": p(u1, v0, 0), "back": p(u0, v0, 0), "center": p(0, 0, 0)}


def draw_oblique_glass_cabinet(slide, x, y, w, h, dx=0.18, dy=0.13, theme=None):
    """
    0-deg unskewed orthographic front face + thin 45-deg upper-right translucent facets (#215/#260).
    Guarantees 100% crisp unskewed Chinese typography with genuine 2.5D depth.
    """
    is_dark = theme["mode"] == "dark"
    top_pts = [(x, y), (x + dx, y - dy), (x + w + dx, y - dy), (x + w, y)]
    right_pts = [(x + w, y), (x + w + dx, y - dy), (x + w + dx, y + h - dy), (x + w, y + h)]

    if is_dark:
        add_polygon(slide, top_pts, fill_grad=[(0.0, theme["rim_mid"], 0.42), (1.0, theme["surface_top"], 0.25)], fill_angle=0, stroke_color=theme["rim_mid"], stroke_w=0.65, stroke_alpha=0.45)
        add_polygon(slide, right_pts, fill_grad=[(0.0, theme["surface_top"], 0.58), (1.0, theme["surface_bot"], 0.80)], fill_angle=90, stroke_color=theme["rim_rear"], stroke_w=0.6, stroke_alpha=0.4)
        front = add_rect(slide, x, y, w, h)
        set_linear_gradient(front, [(0.0, theme["surface_top"], 0.66), (1.0, theme["surface_bot"], 0.48)], 90)
        set_line(front, width_pt=1.0, grad_stops=[(0.0, theme["rim_bright"], 0.92), (0.6, theme["rim_mid"], 0.48), (1.0, theme["rim_rear"], 0.22)], grad_angle=90)
    else:
        add_polygon(slide, top_pts, fill_grad=[(0.0, "FFFFFF", 0.90), (1.0, theme["surface_mid"], 0.85)], fill_angle=0, stroke_color="FFFFFF", stroke_w=0.7, stroke_alpha=0.8)
        add_polygon(slide, right_pts, fill_grad=[(0.0, theme["surface_bot"], 0.88), (1.0, theme["rim_rear"], 0.85)], fill_angle=90)
        front = add_rect(slide, x, y, w, h)
        set_linear_gradient(front, [(0.0, "FFFFFF", 0.94), (1.0, theme["surface_mid"], 0.90)], 90)
        set_line(front, theme["rim_mid"], 0.85, 0.55)
    return front


def draw_fresnel_glass_funnel(slide, cx, y_top, y_bot, w_top, w_waist, w_bot, theme, waist_frac=0.44):
    """
    Smooth curved glass hourglass/funnel with horizontal Fresnel optical shading:
    brighter curved grazing edges, clear translucent center (#018, #079, #226).
    """
    is_dark = theme["mode"] == "dark"
    mw = max(w_top, w_bot)
    fh = y_bot - y_top
    x0 = cx - mw / 2
    nt = w_top / mw
    nw = w_waist / mw
    nb = w_bot / mw
    tl, tr = 0.5 - nt / 2, 0.5 + nt / 2
    wl, wr = 0.5 - nw / 2, 0.5 + nw / 2
    bl, br = 0.5 - nb / 2, 0.5 + nb / 2

    cmds = [
        ("M", tl, 0.0),
        ("L", tr, 0.0),
        ("C", tr - (tr - wr) * 0.45, waist_frac * 0.35, wr + (tr - wr) * 0.12, waist_frac * 0.72, wr, waist_frac),
        ("C", wr - 0.01, waist_frac + (1 - waist_frac) * 0.32, br - (br - wr) * 0.45, waist_frac + (1 - waist_frac) * 0.76, br, 0.96),
        ("C", 0.78, 1.02, 0.22, 1.02, bl, 0.96),
        ("C", bl + (wl - bl) * 0.45, waist_frac + (1 - waist_frac) * 0.76, wl + 0.01, waist_frac + (1 - waist_frac) * 0.32, wl, waist_frac),
        ("C", wl - (wl - tl) * 0.12, waist_frac * 0.72, tl + (wl - tl) * 0.45, waist_frac * 0.35, tl, 0.0),
        ("Z",),
    ]
    sh = add_cust_geom(slide, x0, y_top, mw, fh, cmds)
    if is_dark:
        # True Fresnel: brighter & denser at grazing left/right edges, airy transparent core
        set_linear_gradient(
            sh,
            [
                (0.00, theme["rim_mid"], 0.62),
                (0.20, theme["surface_top"], 0.38),
                (0.50, theme["surface_bot"], 0.14),
                (0.80, theme["surface_top"], 0.38),
                (1.00, theme["rim_mid"], 0.62),
            ],
            angle_deg=0,
        )
        set_line(sh, theme["rim_bright"], 0.85, 0.52)
    else:
        # Light optical glass: theme-aware Fresnel (bamboo-mint vs warm amber vs cool sky-blue)
        prim = theme.get("primary", "").upper()
        is_warm = prim.startswith(("F", "E", "D", "C"))
        is_green = prim in ("00C560", "00823E")
        if is_green:
            c_edge, c_mid = "5FD999", "C4F2DA"
        elif is_warm:
            c_edge, c_mid = "E69C64", "F5D6B8"
        else:
            c_edge, c_mid = "76ADF4", "B5D4FA"
        set_linear_gradient(
            sh,
            [
                (0.00, c_edge, 0.50),
                (0.18, c_mid, 0.56),
                (0.50, "FFFFFF", 0.78),
                (0.82, c_mid, 0.56),
                (1.00, c_edge, 0.50),
            ],
            angle_deg=0,
        )
        set_line(sh, "FFFFFF", 0.9, 0.82)
    return sh


def draw_volumetric_light_cone(slide, x_top_l, x_top_r, y_top, x_bot_l, x_bot_r, y_bot, color, alpha_top=0.0, alpha_bot=0.30):
    """Expanding translucent volumetric spotlight cone fading smoothly to 0% alpha."""
    pts = [(x_top_l, y_top), (x_top_r, y_top), (x_bot_r, y_bot), (x_bot_l, y_bot)]
    return add_polygon(slide, pts, fill_grad=[(0.0, color, alpha_top), (1.0, color, alpha_bot)], fill_angle=90)


def draw_3d_ceramic_orb(
    slide, cx, cy, diameter, label, theme,
    variant="primary", socket_bezel=False, fresnel_invert=False, font_size=None, label_color="FFFFFF",
):
    """
    Tactile 3D ceramic / optical orb (#022, #120, #140, #168, #174, #196):
    - variant: 'primary', 'accent', or 'focal' (high-saturation visual centerpiece + boosted spotlight bloom)
    - Analogous hue-shifted off-center radial gradient (cx=0.28, cy=0.22) with rich saturated center for crisp text legibility
    - Auto-scales font_size generously for hero orbs when font_size is omitted
    - Soft-edged upper-left specular glint cleanly ABOVE centered text
    - Optional recessed machined double-bezel collar (#022) or inverted Fresnel rim (#041)
    """
    is_dark = theme["mode"] == "dark"
    if font_size is None:
        if variant == "focal":
            font_size = 24.0 if diameter >= 1.75 else max(18.0, round(diameter * 13.0, 1))
        else:
            font_size = max(13.0, min(22.0, round(diameter * 11.5, 1)))

    if variant == "focal":
        c_hi, c_mid, c_deep, c_rim = theme["focal_hi"], theme["focal_mid"], theme["focal_deep"], theme["focal_rim"]
        c_glow = theme["focal_glow"]
    elif variant == "accent":
        c_hi, c_mid, c_deep, c_rim = theme["accent_bright"], theme["accent"], theme["accent_deep"], theme["accent_bright"]
        c_glow = c_mid
    else:
        c_hi, c_mid, c_deep, c_rim = theme["primary_bright"], theme["primary"], theme["primary_deep"], theme["primary_bright"]
        c_glow = c_mid

    # Ambient bloom or ground shadow
    if is_dark:
        b_mult = 1.92 if variant == "focal" else 1.65
        b_alpha = 0.38 if variant == "focal" else 0.28
        draw_decoupled_bloom(slide, cx, cy, diameter * b_mult, diameter * b_mult, c_glow, peak_alpha=b_alpha)
    else:
        if variant == "focal":
            pool = add_oval(slide, cx, cy + diameter * 0.44, diameter * 1.12, diameter * 0.34)
            set_solid_fill(pool, c_glow, 0.24)
            set_soft_edge(pool, rad_pt=13)
        sh = add_oval(slide, cx, cy + diameter * 0.48, diameter * 0.88, diameter * 0.24)
        set_solid_fill(sh, c_deep, 0.24 if variant == "focal" else 0.22)
        set_soft_edge(sh, rad_pt=9)

    # Optional machined double-bezel socket collar (#022)
    if socket_bezel:
        collar = add_oval(slide, cx, cy, diameter * 1.18, diameter * 1.18)
        if is_dark:
            set_linear_gradient(collar, [(0.0, "3D3F46", 0.85), (1.0, "18191D", 0.92)], 135)
            set_line(collar, c_rim if variant == "focal" else "FFFFFF", 1.0 if variant == "focal" else 0.65, 0.45 if variant == "focal" else 0.16)
        else:
            set_solid_fill(collar, "FFFFFF", 0.88)
            set_line(collar, c_mid, 1.0 if variant == "focal" else 0.75, 0.50 if variant == "focal" else 0.35)

    body = add_oval(slide, cx, cy, diameter, diameter)
    if fresnel_invert:
        set_radial_gradient(body, [(0.0, c_deep, 1.0), (0.65, c_mid, 1.0), (0.92, c_hi, 1.0), (1.0, "FFFFFF", 0.95)], cx=0.5, cy=0.5)
    else:
        set_radial_gradient(
            body,
            [(0.00, "FFFFFF" if not is_dark else c_hi, 1.0), (0.16, c_hi, 1.0), (0.46, c_mid, 1.0), (0.84, c_deep, 1.0), (1.00, c_mid, 0.96)],
            cx=0.28, cy=0.22,
        )
        set_line(body, c_rim, 1.50 if variant == "focal" else 0.75, 0.88 if variant == "focal" else 0.50)

    # Soft-edged upper-left specular crescent cleanly above the center text zone
    hi_rad = max(2.2, min(7.5, diameter * 4.8))
    hi = add_oval(slide, cx - diameter * 0.16, cy - diameter * 0.31, diameter * 0.36, diameter * 0.16)
    set_solid_fill(hi, "FFFFFF", 0.34 if diameter >= 1.0 else 0.28)
    set_soft_edge(hi, rad_pt=hi_rad)

    # Bottom-right bounce light
    bounce = add_oval(slide, cx + diameter * 0.10, cy + diameter * 0.33, diameter * 0.42, diameter * 0.13)
    set_solid_fill(bounce, c_hi, 0.26 if diameter >= 1.0 else 0.20)
    set_soft_edge(bounce, rad_pt=max(2.0, hi_rad * 0.85))

    if label:
        add_textbox(slide, cx, cy + diameter * 0.04, diameter * 0.95, diameter * 0.44, label, font_size=font_size, color=label_color, bold=True)
    return body


# ---------------------------------------------------------------------------
# Flagship Visual Center of Gravity Builders (Tri-Axis Focal Amplification)
# ---------------------------------------------------------------------------
def draw_focal_core_hub(
    slide, cx, cy, diameter, title, theme,
    subtitle="", en_badge="", en_sub="", density="standard",
    shape="orb", rings=2, title_size=None, subtitle_size=None,
):
    """
    Flagship Visual Centerpiece Hub locking viewer attention within 1 second:
    - Combines behind-layer multi-tier spotlight bloom + concentric vernier/bezel rings
      + high-saturation focal_hi->focal_mid->focal_deep body + oversized 'focal' typography (24-28pt Bold)
    - shape: 'orb' (3D optical sphere), 'hex' (chamfered monolith hex), 'pill' (wide stadium core)
    - diameter: float (or (w, h) tuple for 'pill')
    """
    scale = TYPE_SCALES.get(density, TYPE_SCALES["standard"])
    t_pt = title_size if title_size is not None else scale["focal"]
    s_pt = subtitle_size if subtitle_size is not None else max(10.0, scale["body"] + 1.0)
    m_pt = scale["micro"]
    is_dark = theme["mode"] == "dark"
    fh, fm, fd = theme["focal_hi"], theme["focal_mid"], theme["focal_deep"]
    fg, fr, ft = theme["focal_glow"], theme["focal_rim"], theme["focal_text"]

    if isinstance(diameter, (tuple, list)):
        bw, bh = float(diameter[0]), float(diameter[1])
    elif shape == "pill":
        bw, bh = float(diameter) * 1.65, float(diameter) * 0.72
    else:
        bw = bh = float(diameter)

    # 1. Multi-tier spotlight bloom / tinted floor bounce pool
    if is_dark:
        draw_decoupled_bloom(slide, cx, cy, bw * 1.95, bh * 1.95, fg, peak_alpha=0.38)
        draw_decoupled_bloom(slide, cx, cy, bw * 1.38, bh * 1.38, fh, peak_alpha=0.22)
    else:
        pool = add_oval(slide, cx, cy + bh * 0.44, bw * 1.24, max(0.32, bh * 0.36))
        set_solid_fill(pool, fg, 0.26)
        set_soft_edge(pool, rad_pt=16)
        sh = add_oval(slide, cx, cy + bh * 0.48, bw * 0.90, max(0.22, bh * 0.24))
        set_solid_fill(sh, fd, 0.22)
        set_soft_edge(sh, rad_pt=9)

    # 2. Concentric precision vernier / specular energy rings
    if rings >= 2:
        if shape == "pill":
            r2 = add_round_rect(slide, cx, cy, bw + 0.44, bh + 0.40, radius=0.49)
        else:
            r2 = add_oval(slide, cx, cy, bw * 1.34, bh * 1.34)
        set_no_fill(r2)
        set_line(r2, fr if is_dark else fm, 0.80, 0.46 if is_dark else 0.32, dash="sysDot")

    if rings >= 1:
        if shape == "pill":
            r1 = add_round_rect(slide, cx, cy, bw + 0.20, bh + 0.18, radius=0.49)
        else:
            r1 = add_oval(slide, cx, cy, bw * 1.15, bh * 1.15)
        set_no_fill(r1)
        set_line(
            r1, width_pt=1.25,
            grad_stops=[(0.0, fr, 0.92), (0.5, fm, 0.38), (1.0, fr, 0.85)],
            grad_angle=135,
        )

    # 3. High-saturation focal centerpiece body + razor specular rim
    if shape == "hex":
        # Flat-top hexagon (0, 60, 120...) maximizes horizontal interior width for crisp centered text
        rx, ry = bw / 2.0, bh / 2.0
        pts = [
            (cx + rx * math.cos(math.radians(60 * k)), cy + ry * math.sin(math.radians(60 * k)))
            for k in range(6)
        ]
        body = add_polygon(
            slide, pts,
            fill_grad=[(0.0, fh, 0.98), (0.42, fm, 1.0), (1.0, fd, 1.0)],
            fill_angle=135,
            stroke_grad=[(0.0, "FFFFFF", 0.98), (0.5, fr, 0.85), (1.0, fm, 0.45)],
            stroke_w=1.85, stroke_angle=135,
        )
    elif shape == "pill":
        body = add_round_rect(slide, cx, cy, bw, bh, radius=0.48)
        set_linear_gradient(body, [(0.0, fh, 0.98), (0.45, fm, 1.0), (1.0, fd, 1.0)], 135)
        set_line(
            body, width_pt=1.80,
            grad_stops=[(0.0, "FFFFFF", 0.98), (0.45, fr, 0.85), (1.0, fm, 0.40)],
            grad_angle=90,
        )
    else:
        body = add_oval(slide, cx, cy, bw, bh)
        set_radial_gradient(
            body,
            [(0.00, "FFFFFF" if not is_dark else fh, 1.0), (0.15, fh, 1.0), (0.48, fm, 1.0), (0.85, fd, 1.0), (1.00, fm, 0.96)],
            cx=0.28, cy=0.20,
        )
        set_line(
            body, width_pt=1.80,
            grad_stops=[(0.0, "FFFFFF", 0.98), (0.50, fr, 0.85), (1.0, fm, 0.45)],
            grad_angle=135,
        )

    # 4. Soft upper specular sheen cleanly above text zone
    hi_rad = max(2.5, min(8.0, min(bw, bh) * 4.5))
    sheen = add_oval(slide, cx - bw * 0.12, cy - bh * 0.32, bw * 0.38, bh * 0.15)
    set_solid_fill(sheen, "FFFFFF", 0.30)
    set_soft_edge(sheen, rad_pt=hi_rad)

    # 5. Cleanly stacked high-contrast focal typography (auto-fits width to prevent rim touching/overflow)
    max_inner_w = bw * (0.82 if shape in ("orb", "hex") else 0.88)
    longest_line = max(title.split("\n"), key=lambda ln: sum(1.04 if ord(c) > 127 else 0.60 for c in ln))
    est_em = sum(1.04 if ord(c) > 127 else 0.60 for c in longest_line)
    if est_em > 0 and title_size is None:
        max_fit_pt = (max_inner_w * 72.0) / est_em
        if t_pt > max_fit_pt:
            t_pt = max(19.0, round(max_fit_pt, 1))

    t_lines = max(1, len(title.split("\n")))
    t_h = max(0.36, t_lines * (t_pt / 72.0) * 1.24)
    b_h = 0.21 if en_badge else 0.0
    s_h = (max(0.22, len(subtitle.split("\n")) * (s_pt / 72.0) * 1.26) if subtitle else 0.0)
    e_h = 0.14 if en_sub else 0.0
    gap_bt = 0.06 if en_badge else 0.0
    gap_ts = 0.05 if subtitle else 0.0
    gap_se = 0.03 if en_sub else 0.0
    total_h = b_h + gap_bt + t_h + gap_ts + s_h + gap_se + e_h
    cur_y = cy - total_h / 2.0 + (0.03 if shape == "orb" else 0.0)

    if en_badge:
        pill_w = min(bw * 0.78, max(0.86, len(en_badge) * 0.088 + 0.28))
        bp = add_round_rect(slide, cx, cur_y + b_h / 2.0, pill_w, b_h, radius=0.48)
        set_solid_fill(bp, fd, 0.44)
        set_line(bp, "FFFFFF", 0.65, 0.55)
        add_textbox(
            slide, cx, cur_y + b_h / 2.0, pill_w - 0.06, b_h, en_badge,
            font_size=m_pt, color=ft, bold=True, letter_spacing=60,
        )
        cur_y += b_h + gap_bt

    add_textbox(
        slide, cx, cur_y + t_h / 2.0, bw * 0.90, t_h, title,
        font_size=t_pt, color=ft, bold=True, line_spacing=1.10,
    )
    cur_y += t_h + gap_ts

    if subtitle:
        # Auto-fit subtitle width inside narrowing lower portion of orb/hex so glyphs never cross beveled rims
        max_sub_w = bw * (0.68 if shape == "hex" else (0.74 if shape == "orb" else 0.86))
        sub_longest = max(subtitle.split("\n"), key=lambda ln: sum(1.04 if ord(c) > 127 else 0.58 for c in ln))
        sub_em = sum(1.04 if ord(c) > 127 else 0.58 for c in sub_longest)
        if sub_em > 0 and subtitle_size is None:
            max_sub_pt = (max_sub_w * 72.0) / sub_em
            if s_pt > max_sub_pt:
                s_pt = max(8.5, round(max_sub_pt, 1))
        add_textbox(
            slide, cx, cur_y + s_h / 2.0, max_sub_w, s_h, subtitle,
            font_size=s_pt, color=ft, bold=False, alpha=0.95, line_spacing=1.15,
        )
        cur_y += s_h + gap_se
    if en_sub:
        add_textbox(
            slide, cx, cur_y + e_h / 2.0, bw * 0.72, e_h, en_sub,
            font_size=min(6.0, m_pt), color=fr if is_dark else ft, bold=False, alpha=0.72, letter_spacing=60,
        )
    return body


def draw_focal_hero_slab(
    slide, cx, cy, w, h, title, theme,
    subtitle="", badge="", density="standard",
    style="banner", title_size=None, align="left", radius=0.14,
):
    """
    Flagship Hero Breakthrough Layer / Core Engine Card / Dominant Center Pillar:
    - Establishes unmistakable visual gravity in layered stacks, high-density matrices,
      data pipelines, and multi-pillar frameworks (without needing a central sphere).
    - style: 'banner' (horizontal hero layer), 'card' (core engine container), 'monolith' (tall center pillar)
    - Returns (card_shape, inner_rect) where inner_rect = (ix, iy, iw, ih) for clean child module placement.
    """
    scale = TYPE_SCALES.get(density, TYPE_SCALES["standard"])
    t_pt = title_size if title_size is not None else scale["focal"]
    s_pt = max(9.5, scale["body"] + 0.8)
    m_pt = scale["micro"]
    ft, fr, fd = theme["focal_text"], theme["focal_rim"], theme["focal_deep"]

    card = draw_fading_border_glass_card(slide, cx, cy, w, h, theme, style="focal_hero", radius=radius)

    pad_x = 0.26 if style != "banner" else 0.22
    pad_y = 0.20 if style != "banner" else 0.14
    x0 = cx - w / 2.0 + pad_x
    y0 = cy - h / 2.0 + pad_y
    usable_w = w - pad_x * 2
    if title_size is None and style != "banner":
        est_em = sum(1.04 if ord(c) > 127 else 0.60 for c in title)
        if est_em > 0:
            max_fit = (usable_w * 0.94 * 72.0) / est_em
            if t_pt > max_fit:
                t_pt = max(21.0, round(max_fit, 1))
    t_h = max(0.36, (t_pt / 72.0) * 1.26)

    if style == "banner":
        # Left-anchored focal headline block + right inner area for sub-modules/chips
        header_w = min(usable_w * 0.36, max(2.35, len(title) * (t_pt / 72.0) * 1.12 + 0.32))
        if align != "center" and title_size is None:
            est_em = sum(1.04 if ord(c) > 127 else 0.58 for c in title)
            if est_em > 0:
                max_fit = ((header_w - 0.14) * 72.0) / est_em
                if t_pt > max_fit:
                    t_pt = max(18.5, round(max_fit, 1))
            t_h = max(0.32, (t_pt / 72.0) * 1.24)
        if align == "center":
            # Full-width top header band inside banner
            cur_y = y0
            if badge:
                bw = max(0.82, len(badge) * 0.088 + 0.28)
                bp = add_round_rect(slide, cx, cur_y + 0.10, bw, 0.20, radius=0.48)
                set_solid_fill(bp, fd, 0.42)
                set_line(bp, "FFFFFF", 0.65, 0.55)
                add_textbox(slide, cx, cur_y + 0.10, bw - 0.06, 0.19, badge, font_size=m_pt, color=ft, bold=True, letter_spacing=90)
                cur_y += 0.25
            add_textbox(slide, cx, cur_y + t_h / 2.0, usable_w, t_h, title, font_size=t_pt, color=ft, bold=True)
            cur_y += t_h + 0.04
            if subtitle:
                add_textbox(slide, cx, cur_y + 0.10, usable_w, 0.20, subtitle, font_size=s_pt, color=ft, bold=False, alpha=0.95)
                cur_y += 0.22
            inner_rect = (x0, cur_y + 0.04, usable_w, max(0.10, (cy + h / 2.0 - pad_y) - (cur_y + 0.04)))
        else:
            # Left title block centered vertically inside banner + vertical separator + right module zone
            b_h = 0.20 if badge else 0.0
            s_h = 0.20 if subtitle else 0.0
            stack_h = b_h + (0.06 if badge else 0.0) + t_h + (0.04 if subtitle else 0.0) + s_h
            cur_y = cy - stack_h / 2.0
            if badge:
                bw = min(header_w, max(0.80, len(badge) * 0.088 + 0.26))
                bp = add_round_rect(slide, x0 + bw / 2.0, cur_y + b_h / 2.0, bw, b_h, radius=0.48)
                set_solid_fill(bp, fd, 0.42)
                set_line(bp, "FFFFFF", 0.65, 0.55)
                add_textbox(slide, x0 + bw / 2.0, cur_y + b_h / 2.0, bw - 0.06, b_h, badge, font_size=m_pt, color=ft, bold=True, letter_spacing=85)
                cur_y += b_h + 0.06
            add_textbox(slide, x0, cur_y + t_h / 2.0, header_w, t_h, title, font_size=t_pt, color=ft, bold=True, align=PP_ALIGN.LEFT, anchor_left=True)
            cur_y += t_h + 0.04
            if subtitle:
                add_textbox(slide, x0, cur_y + s_h / 2.0, header_w, s_h, subtitle, font_size=s_pt, color=ft, bold=False, align=PP_ALIGN.LEFT, anchor_left=True, alpha=0.95)
            sep_x = x0 + header_w + 0.14
            add_polyline(slide, [(sep_x, cy - h * 0.34), (sep_x, cy + h * 0.34)], "FFFFFF", 0.75, 0.32)
            inner_rect = (sep_x + 0.16, y0, max(0.20, (cx + w / 2.0 - pad_x) - (sep_x + 0.16)), h - pad_y * 2)
    else:
        # 'card' or 'monolith': top focal header + translucent divider + bottom inner content zone
        is_ctr = (style == "monolith" or align == "center")
        cur_y = y0
        if badge:
            bw = min(usable_w, max(0.84, len(badge) * 0.088 + 0.28))
            bcx = cx if is_ctr else (x0 + bw / 2.0)
            bp = add_round_rect(slide, bcx, cur_y + 0.10, bw, 0.20, radius=0.48)
            set_solid_fill(bp, fd, 0.42)
            set_line(bp, "FFFFFF", 0.65, 0.55)
            add_textbox(slide, bcx, cur_y + 0.10, bw - 0.06, 0.19, badge, font_size=m_pt, color=ft, bold=True, letter_spacing=90)
            cur_y += 0.26
        add_textbox(
            slide, cx if is_ctr else x0, cur_y + t_h / 2.0, usable_w, t_h, title,
            font_size=t_pt, color=ft, bold=True,
            align=PP_ALIGN.CENTER if is_ctr else PP_ALIGN.LEFT,
            anchor_left=(not is_ctr),
        )
        cur_y += t_h + 0.03
        if subtitle:
            add_textbox(
                slide, cx if is_ctr else x0, cur_y + 0.10, usable_w, 0.20, subtitle,
                font_size=s_pt, color=ft, bold=False, alpha=0.95,
                align=PP_ALIGN.CENTER if is_ctr else PP_ALIGN.LEFT,
                anchor_left=(not is_ctr),
            )
            cur_y += 0.23
        div_y = cur_y + 0.04
        add_polyline(
            slide, [(x0, div_y), (x0 + usable_w, div_y)],
            width_pt=0.80,
            grad_stroke=[(0.0, "FFFFFF", 0.08 if is_ctr else 0.55), (0.5, "FFFFFF", 0.55), (1.0, "FFFFFF", 0.08)],
            grad_angle=0,
        )
        inner_y = div_y + 0.10
        inner_rect = (x0, inner_y, usable_w, max(0.15, (cy + h / 2.0 - pad_y) - inner_y))

    return card, inner_rect


def draw_focal_kpi_anchor(
    slide, cx, cy, w, h, metric, label, theme,
    sublabel="", density="standard", metric_size=None, align="center", card=True,
):
    """
    Oversized focal KPI anchor (32-40pt Bold metric in focal accent color + luminous top bar + clean descriptor).
    Pulls key quantitative impact metrics out of cramped boxes into instant visual focal magnets.
    """
    scale = TYPE_SCALES.get(density, TYPE_SCALES["standard"])
    k_pt = metric_size if metric_size is not None else scale["kpi"]
    l_pt = scale["h3"]
    s_pt = scale["body"]
    is_dark = theme["mode"] == "dark"
    num_c = theme["focal_hi"] if is_dark else theme["focal_mid"]
    bar_hi = theme["focal_hi"]
    bar_c = theme["focal_mid"]

    if card:
        card_r = cap_corner_radius(w, h, 0.16, max_in=0.15)
        c_sh = add_round_rect(slide, cx, cy, w, h, radius=card_r)
        if is_dark:
            draw_decoupled_bloom(slide, cx, cy, w * 1.18, h * 1.24, theme["focal_glow"], peak_alpha=0.22)
            # Re-add card cleanly above bloom
            slide.shapes._spTree.remove(c_sh._element)
            c_sh = add_round_rect(slide, cx, cy, w, h, radius=card_r)
            set_linear_gradient(c_sh, [(0.0, theme["surface_top"], 0.78), (1.0, theme["surface_bot"], 0.62)], 90)
            set_line(c_sh, width_pt=1.15, grad_stops=[(0.0, theme["focal_rim"], 0.90), (0.6, theme["focal_mid"], 0.40), (1.0, theme["surface_bot"], 0.10)], grad_angle=90)
        else:
            sh = add_round_rect(slide, cx, cy + 0.05, w * 0.95, h * 0.90, radius=card_r)
            set_solid_fill(sh, theme["focal_glow"], 0.14)
            set_soft_edge(sh, rad_pt=12)
            slide.shapes._spTree.remove(c_sh._element)
            c_sh = add_round_rect(slide, cx, cy, w, h, radius=card_r)
            set_linear_gradient(c_sh, [(0.0, "FFFFFF", 0.98), (1.0, theme["surface_mid"], 0.92)], 135)
            set_line(c_sh, theme["focal_mid"], 0.90, 0.35)

    # Crisp luminous top accent hairline
    add_polyline(
        slide,
        [(cx - w * 0.34, cy - h / 2.0 + 0.03), (cx + w * 0.34, cy - h / 2.0 + 0.03)],
        width_pt=2.0,
        grad_stroke=[(0.0, bar_c, 0.0), (0.5, bar_hi if is_dark else bar_c, 0.98), (1.0, bar_c, 0.0)],
        grad_angle=0,
    )

    k_h = max(0.42, (k_pt / 72.0) * 1.10)
    l_h = max(0.22, (l_pt / 72.0) * 1.18)
    s_h = 0.18 if sublabel else 0.0
    gap1 = 0.03
    gap2 = 0.02 if sublabel else 0.0
    total_h = k_h + gap1 + l_h + gap2 + s_h
    max_inner_h = max(0.45, h - 0.22)
    if total_h > max_inner_h:
        scale_f = max_inner_h / total_h
        k_h *= scale_f
        l_h *= scale_f
        s_h *= scale_f
        gap1 *= scale_f
        gap2 *= scale_f
        total_h = max_inner_h
    cur_y = cy - total_h / 2.0 - 0.02

    pp_align = PP_ALIGN.LEFT if align == "left" else (PP_ALIGN.RIGHT if align == "right" else PP_ALIGN.CENTER)
    tx = (cx - w / 2.0 + 0.18) if align == "left" else ((cx + w / 2.0 - 0.18) if align == "right" else cx)
    tw = w - 0.24

    add_textbox(
        slide, tx, cur_y + k_h / 2.0, tw, k_h, metric,
        font_size=k_pt, color=num_c, bold=True, align=pp_align,
        font_name=TABULAR_FONT, ea_font_name=DEFAULT_FONT,
        anchor_left=(align == "left"), anchor_right=(align == "right"),
    )
    cur_y += k_h + gap1
    add_textbox(
        slide, tx, cur_y + l_h / 2.0, tw, l_h, label,
        font_size=l_pt, color=theme["text_title"], bold=True, align=pp_align,
        anchor_left=(align == "left"), anchor_right=(align == "right"),
    )
    if sublabel:
        cur_y += l_h + gap2
        add_textbox(
            slide, tx, cur_y + s_h / 2.0, tw, s_h, sublabel,
            font_size=s_pt, color=theme["text_body"], bold=False, alpha=0.90, align=pp_align,
            anchor_left=(align == "left"), anchor_right=(align == "right"),
        )


def draw_neumorphic_tray(slide, cx, cy, w, h, canvas_hex="EEEEEE"):
    """Double-bezel tactile light-mode neumorphic stadium tray (#103)."""
    sh = add_round_rect(slide, cx + 0.04, cy + 0.08, w, h, radius=0.49)
    set_solid_fill(sh, "C8CED8", 0.45)
    set_soft_edge(sh, rad_pt=12)
    outer = add_round_rect(slide, cx, cy, w, h, radius=0.49)
    set_linear_gradient(outer, [(0.0, "FFFFFF", 1.0), (1.0, "F2F3F6", 1.0)], 135)
    set_line(outer, "FFFFFF", 1.0, 0.9)
    well = add_round_rect(slide, cx, cy, w - 0.34, h - 0.34, radius=0.49)
    set_solid_fill(well, canvas_hex, 1.0)
    set_inner_shadow(well, "CFD4DC", alpha=0.55, blur_pt=7, dist_pt=2.5, dir_deg=45)
    return outer, well


def draw_depth_attenuated_orbit_back(slide, cx, cy, rx, ry, theme, width_pt=0.9):
    """Draw rear 180-deg half of a 3D orbit BEHIND central geometry."""
    return add_ellipse_arc(slide, cx, cy, rx, ry, 180, 360, theme["rim_rear"], width_pt=width_pt, alpha=0.38)


def draw_depth_attenuated_orbit_front(slide, cx, cy, rx, ry, theme, width_pt=1.2):
    """Draw front 180-deg half of a 3D orbit IN FRONT with bright specular center fade."""
    return add_ellipse_arc(
        slide, cx, cy, rx, ry, 0, 180, width_pt=width_pt,
        grad_stroke=[(0.0, theme["rim_mid"], 0.45), (0.5, theme["rim_bright"], 0.98), (1.0, theme["rim_mid"], 0.45)],
        grad_angle=0,
    )


def draw_fading_straight_arrow(slide, cx, cy, length, thickness, direction="right", color="3B7BE0", tip_color=None):
    """Sleek 0% -> 100% alpha-ramped directional arrow (replaces chunky block arrows, #191/#204)."""
    tc = tip_color or color
    if direction in ("right", "left"):
        w, h = length, thickness
        head = min(0.28, w * 0.32) / w
        if direction == "right":
            cmds = [("M", 0.0, 0.28), ("L", 1.0 - head, 0.28), ("L", 1.0 - head, 0.0), ("L", 1.0, 0.5), ("L", 1.0 - head, 1.0), ("L", 1.0 - head, 0.72), ("L", 0.0, 0.72), ("Z",)]
            ang = 0
        else:
            cmds = [("M", 1.0, 0.28), ("L", head, 0.28), ("L", head, 0.0), ("L", 0.0, 0.5), ("L", head, 1.0), ("L", head, 0.72), ("L", 1.0, 0.72), ("Z",)]
            ang = 180
        sh = add_cust_geom(slide, cx - w / 2, cy - h / 2, w, h, cmds)
    else:
        w, h = thickness, length
        head = min(0.28, h * 0.32) / h
        if direction == "up":
            cmds = [("M", 0.28, 1.0), ("L", 0.28, head), ("L", 0.0, head), ("L", 0.5, 0.0), ("L", 1.0, head), ("L", 0.72, head), ("L", 0.72, 1.0), ("Z",)]
            ang = 270
        else:
            cmds = [("M", 0.28, 0.0), ("L", 0.28, 1.0 - head), ("L", 0.0, 1.0 - head), ("L", 0.5, 1.0), ("L", 1.0, 1.0 - head), ("L", 0.72, 1.0 - head), ("L", 0.72, 0.0), ("Z",)]
            ang = 90
        sh = add_cust_geom(slide, cx - w / 2, cy - h / 2, w, h, cmds)
    set_linear_gradient(sh, [(0.0, color, 0.0), (0.55, color, 0.58), (1.0, tc, 0.96)], ang)
    return sh


def draw_leader_pin(slide, pts, theme, pin_style="bullseye", width_pt=0.75, dash=None, color=None):
    """Precision hairline orthogonal/45-deg leader ending in bead or bull's-eye socket (#091/#154)."""
    c = color or theme["line"]
    add_polyline(slide, pts, stroke_color=c, width_pt=width_pt, alpha=0.82, dash=dash)
    tx, ty = pts[-1]
    if pin_style == "bullseye":
        ring = add_oval(slide, tx, ty, 0.13, 0.13)
        set_no_fill(ring)
        set_line(ring, theme["primary_bright"] if theme["mode"] == "dark" else theme["primary"], 0.85, 0.85)
        dot = add_oval(slide, tx, ty, 0.055, 0.055)
        set_solid_fill(dot, theme["primary_bright"] if theme["mode"] == "dark" else theme["primary"], 1.0)
    else:
        draw_glow_dot(slide, tx, ty, size=0.06, color=theme["primary"], halo=False)


def draw_glass_pill(slide, cx, cy, w, h, text, theme, style="subtle", font_size=9.8, bold=True):
    """Refined capsule badge matching active theme."""
    is_dark = theme["mode"] == "dark"
    p = add_round_rect(slide, cx, cy, w, h, radius=0.48)
    if style == "focal":
        set_linear_gradient(p, [(0.0, theme["focal_hi"], 0.98), (0.48, theme["focal_mid"], 1.0), (1.0, theme["focal_deep"], 1.0)], 90)
        set_line(p, theme["focal_rim"], 1.25, 0.92)
        txt_col = theme["focal_text"]
    elif style == "hero":
        set_linear_gradient(p, [(0.0, theme["primary_bright"], 0.98), (0.55, theme["primary"], 0.98), (1.0, theme["primary_deep"], 0.98)], 90)
        set_line(p, theme["rim_bright"], 0.9, 0.75)
        txt_col = "FFFFFF"
    elif style == "accent":
        set_linear_gradient(p, [(0.0, theme["accent_bright"], 0.96), (0.55, theme["accent"], 0.98), (1.0, theme["accent_deep"], 0.98)], 90)
        set_line(p, "FFFFFF", 0.85, 0.70)
        txt_col = "FFFFFF"
    else:
        if is_dark:
            set_linear_gradient(p, [(0.0, theme["surface_top"], 0.72), (1.0, theme["surface_bot"], 0.56)], 90)
            set_line(p, width_pt=0.85, grad_stops=[(0.0, theme["rim_bright"], 0.82), (1.0, theme["rim_rear"], 0.15)], grad_angle=90)
            txt_col = theme["text_body"]
        else:
            set_linear_gradient(p, [(0.0, "FFFFFF", 0.96), (1.0, theme["surface_mid"], 0.92)], 90)
            set_line(p, "FFFFFF", 1.0, 0.95)
            set_shadow(p, theme["shadow"], alpha=0.18, blur_pt=9, dist_pt=2.5)
            txt_col = theme["text_title"]
    add_textbox(slide, cx, cy, w - 0.08, h, text, font_size=font_size, color=txt_col, bold=bold)
    return p


def draw_bracket_tag(slide, cx, cy, text, theme, font_size=8.6, w=1.45, alpha=0.88, text_color=None, bracket_color=None, bold=False):
    """Architectural open square-bracket tag '[ 模块名 ]' eliminating box-inside-box clutter (#260)."""
    tb = slide.shapes.add_textbox(Inches(cx - w / 2), Inches(cy - 0.12), Inches(w), Inches(0.24))
    tf = tb.text_frame
    tf.word_wrap = False
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    bc = bracket_color or theme["rim_mid"]
    tc = text_color or theme["text_body"]

    for seg, col, a, is_b in [("[ ", bc, 0.85 if bracket_color else 0.68, bold), (text, tc, alpha, bold), (" ]", bc, 0.85 if bracket_color else 0.68, bold)]:
        r = p.add_run()
        r.text = seg
        r.font.name = DEFAULT_FONT
        r.font.size = Pt(font_size)
        r.font.bold = is_b
        rPr = r._r.get_or_add_rPr()
        _clear_tags(rPr, FILL_TAGS)
        sf = etree.Element(qn("a:solidFill"))
        sf.append(_make_srgb(col, a))
        rPr.insert(0, sf)
        etree.SubElement(rPr, qn("a:ea"), typeface=DEFAULT_FONT)
    return tb


def draw_smile_arc_label(slide, cx, cy, w, text, theme, dashed=False, font_size=9.0):
    """Weightless floating label grounded by a delicate curved smile arc (#174)."""
    add_textbox(slide, cx, cy - 0.04, w, 0.22, text, font_size=font_size, color=theme["text_body"], bold=False, alpha=0.90)
    add_ellipse_arc(slide, cx, cy + 0.02, w * 0.44, 0.10, 22, 158, theme["primary"], width_pt=0.75, alpha=0.68, dash="sysDot" if dashed else None)


def draw_dot_tag(slide, x, y, text, theme, dot_side="left", font_size=8.6, w=1.45, bold=False, dot_color=None, alpha=0.88):
    dot_r = 0.042
    dc = dot_color or theme["primary"]
    d = add_oval(slide, x, y, dot_r, dot_r)
    set_solid_fill(d, dc, 0.90)
    if dot_side == "left":
        add_textbox(slide, x + 0.075, y, w, 0.22, text, font_size=font_size, color=theme["text_body"], bold=bold, align=PP_ALIGN.LEFT, anchor_left=True, alpha=alpha)
    else:
        add_textbox(slide, x - 0.075, y, w, 0.22, text, font_size=font_size, color=theme["text_body"], bold=bold, align=PP_ALIGN.RIGHT, anchor_right=True, alpha=alpha)


def draw_s_spline(slide, x1, y1, x2, y2, stroke_color=None, width_pt=1.4, alpha=0.85, dash=None, grad_stroke=None, grad_angle=0.0):
    """Smooth 0-deg horizontal-tangent cubic Bezier S-spline (#168/#186)."""
    min_x, max_x = min(x1, x2), max(x1, x2)
    min_y, max_y = min(y1, y2), max(y1, y2)
    w = max(max_x - min_x, 0.05)
    h = max(max_y - min_y, 0.05)
    mx = (x1 + x2) / 2.0
    norm = lambda px, py: ((px - min_x) / w, (py - min_y) / h)
    cmds = [
        ("M", *norm(x1, y1)),
        ("C", *norm(mx, y1), *norm(mx, y2), *norm(x2, y2)),
    ]
    sh = add_cust_geom(slide, min_x, min_y, w, h, cmds, closed=False, fill_mode="none")
    if grad_stroke is not None:
        set_line(sh, width_pt=width_pt, dash=dash, grad_stops=grad_stroke, grad_angle=grad_angle)
    elif stroke_color is not None:
        set_line(sh, stroke_color, width_pt, alpha, dash=dash)
    return sh


@contextmanager
def diagram_group(slide, name):
    """Group only the shapes appended inside the block. Nest to keep real editing units."""
    start = len(slide.shapes)
    yield
    added = list(slide.shapes)[start:]
    if added:
        group = slide.shapes.add_group_shape(added) if len(added) > 1 else added[0]
        group.name = name
        if len(added) > 1 and slide.shapes.turbo_add_enabled:
            # add_group_shape allocates its ID outside the turbo counter. Refresh that cache.
            slide.shapes.turbo_add_enabled = True


def draw_port_band(slide, source, target, fill_stops, vertical=False):
    """Connect two (x, y, full_width) ports with a tangent-continuous band (#118, #168).
    Width is transverse to the flow. Paint before nodes. No arrow or quantity is implied.
    """
    x0, y0, w0 = source
    x1, y1, w1 = target
    if vertical:
        x0, y0, x1, y1 = y0, x0, y1, x1
    if x0 == x1 or min(w0, w1) <= 0:
        raise ValueError("Use distinct port stations and positive widths")
    left, length = min(x0, x1), abs(x1 - x0)
    lo = min(y0 - w0 / 2, y1 - w1 / 2)
    span = max(y0 + w0 / 2, y1 + w1 / 2) - lo
    a, b = (x0 - left) / length, (x1 - left) / length

    def pt(u, y):
        v = (y - lo) / span
        return (v, u) if vertical else (u, v)

    u0, u1 = y0 - w0 / 2, y1 - w1 / 2
    v0, v1 = y0 + w0 / 2, y1 + w1 / 2
    cmds = [("M", *pt(a, u0)), ("C", *pt(.5, u0), *pt(.5, u1), *pt(b, u1)),
            ("L", *pt(b, v1)), ("C", *pt(.5, v1), *pt(.5, v0), *pt(a, v0))]
    box = (lo, left, span, length) if vertical else (left, lo, length, span)
    band = add_cust_geom(slide, *box, cmds)
    set_linear_gradient(band, fill_stops, (90 if vertical else 0) + (180 if x1 < x0 else 0))
    return band


def draw_return_turn(slide, x, y_from, y_to, side, color, width_pt=1.5, dash=None):
    """Semicircle joining two horizontal tracks (#008, #033), native end arrow."""
    if side not in ("left", "right") or y_from == y_to:
        raise ValueError("Specify left/right and two different track heights")
    r = abs(y_to - y_from) / 2
    k = 4 * (math.sqrt(2) - 1) / 3
    a = 0 if side == "right" else 1
    b = 0 if y_to > y_from else 1
    s, t = 1 - 2 * a, 1 - 2 * b
    cmds = [("M", a, b), ("C", a + s*k, b, 1-a, .5-t*k/2, 1-a, .5),
            ("C", 1-a, .5+t*k/2, a+s*k, 1-b, a, 1-b)]
    curve = add_cust_geom(slide, x-a*r, min(y_from, y_to), r, 2*r, cmds,
                          closed=False, fill_mode="none")
    set_line(curve, color, width_pt, dash=dash)
    etree.SubElement(curve._element.spPr.find(qn("a:ln")), qn("a:tailEnd"), type="triangle")
    return curve


def sector_label_box(cx, cy, r_in, r_out, deg_start, deg_end, height, pad=0.04):
    """Horizontal label at mid-radius, inside both arcs and rays (#197, #281).
    Returns (cx, cy, safe_width, height) in inches for add_textbox; never shrinks type.
    """
    if not (0 <= r_in < r_out and 0 < deg_end-deg_start <= 180 and height > 0 and pad >= 0):
        raise ValueError("Expected ordered radii, sector span in (0,180], positive height and nonnegative pad")
    a, b = map(math.radians, (deg_start, deg_end))
    r, mid = (r_in+r_out)/2, (a+b)/2
    x, y = r*math.cos(mid), r*math.sin(mid)
    dy = height/2 + pad

    def fits(dx):
        # Nearest and farthest rectangle points bound the full radial range.
        if math.hypot(max(abs(x)-dx, 0), max(abs(y)-dy, 0)) < r_in:
            return False
        if math.hypot(abs(x)+dx, abs(y)+dy) > r_out:
            return False
        return all(math.cos(a)*v >= math.sin(a)*u and math.cos(b)*v <= math.sin(b)*u
                   for u in (x-dx, x+dx) for v in (y-dy, y+dy))

    lo, hi = pad, r_out
    if not fits(lo):
        raise ValueError("Label too tall for this sector; move it outside or enlarge the ring")
    for _ in range(22):
        test = (lo+hi)/2
        if fits(test):
            lo = test
        else:
            hi = test
    return cx+x, cy+y, 2*(lo-pad), height


def draw_radial_wedge(
    slide, cx, cy, r_in, r_out, deg_start, deg_end,
    fill_stops, fill_angle=90.0, stroke_color="FFFFFF", stroke_w=1.5, stroke_alpha=0.95, steps=20,
):
    """
    Smooth circular annular sector wedge for 180-deg / 360-deg origami radial fans (#197/#299).
    Angles in standard screen degrees (180=left, 270=top, 360=right).
    """
    outer_pts = [
        (cx + r_out * math.cos(math.radians(deg_start + (deg_end - deg_start) * i / steps)),
         cy + r_out * math.sin(math.radians(deg_start + (deg_end - deg_start) * i / steps)))
        for i in range(steps + 1)
    ]
    inner_pts = [
        (cx + r_in * math.cos(math.radians(deg_end - (deg_end - deg_start) * i / steps)),
         cy + r_in * math.sin(math.radians(deg_end - (deg_end - deg_start) * i / steps)))
        for i in range(steps + 1)
    ]
    pts = outer_pts + inner_pts
    return add_polygon(
        slide, pts, fill_grad=fill_stops, fill_angle=fill_angle,
        stroke_color=stroke_color, stroke_w=stroke_w, stroke_alpha=stroke_alpha,
    )


def draw_3face_plinth(slide, cx, y_top, w_top, w_bot, h_top, h_front, theme):
    """
    Huawei Cloud #204 architectural 3-face beveled foundation plinth:
    Top perspective face (98% L) -> Front vertical face (88% L) -> Left/Right chamfered side wings (78% L).
    """
    is_dark = theme["mode"] == "dark"
    x_tl, x_tr = cx - w_top / 2, cx + w_top / 2
    x_bl, x_br = cx - w_bot / 2, cx + w_bot / 2
    y_mid = y_top + h_top
    y_bot = y_mid + h_front

    # Wide soft floor shadow
    if not is_dark:
        sh = add_rect(slide, x_bl + 0.08, y_bot - 0.04, w_bot - 0.16, 0.14)
        set_solid_fill(sh, theme["shadow"], 0.24)
        set_soft_edge(sh, rad_pt=10)

    top_pts = [(x_tl, y_top), (x_tr, y_top), (x_br, y_mid), (x_bl, y_mid)]
    front_pts = [(x_bl, y_mid), (x_br, y_mid), (x_br, y_bot), (x_bl, y_bot)]
    # Subtle side bevel tabs
    wing = 0.28
    l_wing = [(x_bl, y_mid), (x_bl + wing, y_mid), (x_bl + wing, y_bot), (x_bl, y_bot)]
    r_wing = [(x_br - wing, y_mid), (x_br, y_mid), (x_br, y_bot), (x_br - wing, y_bot)]

    if not is_dark:
        # Theme-aware plinth material: bamboo-mint porcelain for panda_bamboo, warm stone for amber, azure for blue!
        prim = theme.get("primary", "").upper()
        is_warm = prim.startswith(("F", "E", "D", "C"))
        is_green = prim in ("00C560", "00823E")
        if is_green:
            c_t0, c_t1 = "F6FCF9", "E5F6ED"
            c_f0, c_f1 = "DCF2E6", "CBEAD9"
            c_w = "B9E2CC"
        elif is_warm:
            c_t0, c_t1 = "F6F1EC", "E7DDD3"
            c_f0, c_f1 = "DDD2C7", "CFC2B6"
            c_w = "C4B6A8"
        else:
            c_t0, c_t1 = "F7FAFE", "E3EEFC"
            c_f0, c_f1 = "D3E3F8", "C2D6F2"
            c_w = "B5CBEB"
        add_polygon(slide, top_pts, fill_grad=[(0.0, c_t0, 0.98), (1.0, c_t1, 0.98)], fill_angle=90)
        add_polygon(slide, front_pts, fill_grad=[(0.0, c_f0, 0.98), (1.0, c_f1, 0.98)], fill_angle=90)
        add_polygon(slide, l_wing, fill_color=c_w, fill_alpha=0.88)
        add_polygon(slide, r_wing, fill_color=c_w, fill_alpha=0.88)
        add_polyline(slide, [(x_bl, y_mid), (x_br, y_mid)], "FFFFFF", 1.1, 0.92)
    else:
        add_polygon(slide, top_pts, fill_grad=[(0.0, theme["surface_top"], 0.95), (1.0, theme["surface_mid"], 0.95)], fill_angle=90)
        add_polygon(slide, front_pts, fill_grad=[(0.0, theme["surface_mid"], 0.98), (1.0, theme["surface_bot"], 0.98)], fill_angle=90)
        add_polyline(slide, [(x_bl, y_mid), (x_br, y_mid)], theme["rim_bright"], 1.0, 0.78)
    return (x_bl, y_mid, w_bot, h_front)


def draw_beveled_stage_ring(slide, cx, cy, w, h, theme):
    """
    Tencent Summit #243 metallic 3D beveled elliptical stage ring:
    - Decoupled soft underside bloom
    - Extruded front metallic lip wall
    - Horizontal metallic sweep top bevel surface + inner hollow recess
    - Razor-bright center-front specular rim arc + thin inner track
    """
    draw_decoupled_bloom(slide, cx, cy + 0.14, w * 1.04, h * 1.15, theme["primary"], peak_alpha=0.22)

    # Extruded dark metallic skirt
    skirt = add_oval(slide, cx, cy + 0.14, w, h)
    set_linear_gradient(
        skirt,
        [(0.0, theme["surface_bot"], 0.95), (0.35, theme["surface_top"], 0.95), (0.50, theme["primary_deep"], 0.98), (0.65, theme["surface_top"], 0.95), (1.0, theme["surface_bot"], 0.95)],
        0,
    )

    # Metallic top bevel deck
    outer = add_oval(slide, cx, cy, w, h)
    set_linear_gradient(
        outer,
        [(0.0, theme["surface_bot"], 0.96), (0.28, theme["surface_top"], 0.96), (0.50, theme["primary"], 0.92), (0.72, theme["surface_top"], 0.96), (1.0, theme["surface_bot"], 0.96)],
        0,
    )
    set_line(
        outer, width_pt=1.35,
        grad_stops=[(0.0, theme["rim_rear"], 0.15), (0.60, theme["rim_mid"], 0.72), (1.0, theme["rim_bright"], 1.0)],
        grad_angle=90,
    )

    # Recessed inner dark well (creates a true beveled metallic ring!)
    inner = add_oval(slide, cx, cy - 0.03, w * 0.74, h * 0.68)
    set_radial_gradient(inner, [(0.0, theme["surface_top"], 0.85), (0.7, theme["surface_bot"], 0.96), (1.0, theme["shadow"], 0.98)])
    set_line(inner, theme["rim_mid"], 0.75, 0.50)

    # Razor-bright dead-center front specular catchlight
    add_ellipse_arc(
        slide, cx, cy, w / 2, h / 2, 48, 132, width_pt=2.0,
        grad_stroke=[(0.0, theme["rim_bright"], 0.0), (0.5, "FFFFFF", 1.0), (1.0, theme["rim_bright"], 0.0)],
        grad_angle=0,
    )
    return outer


# ---------------------------------------------------------------------------
# High-Order Architecture Archetype Primitives (Archetypes 11–22)
# ---------------------------------------------------------------------------
def _draw_small_arrowhead(slide, x, y, angle_deg, size, color, alpha=0.95):
    """Crisp small directional triangle arrowhead pointing along angle_deg (0=right, 90=down, 180=left, 270=up)."""
    rad = math.radians(angle_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    tip = (x + size * 0.60 * ca, y + size * 0.60 * sa)
    base_cx = x - size * 0.45 * ca
    base_cy = y - size * 0.45 * sa
    px, py = -sa * size * 0.36, ca * size * 0.36
    pts = [tip, (base_cx + px, base_cy + py), (base_cx - px, base_cy - py)]
    return add_polygon(slide, pts, fill_color=color, fill_alpha=alpha)


def draw_hourglass_waist(
    slide, cx, cy, total_w, h_mouth, waist_w, waist_h, title, theme,
    subtitle="", badge="", n_left=3, n_right=3, density="standard", title_size=None,
    orientation="horizontal", left_ys=None, right_ys=None,
):
    """
    Archetype 11 — Hourglass / Thin-Waist Multiplexing Architecture:
    - orientation='horizontal' (default, ideal for 16:9 / 3:2 / 4:3): Left -> Center Waist -> Right
      Returns {'left_ports': [(x, y), ...], 'right_ports': [(x, y), ...]}.
    - orientation='vertical' (ideal for 3:4 / 2:3 / 9:16 portrait): Top -> Center Waist -> Bottom
      Here total_w is top/bottom mouth span width, h_mouth is total vertical span height.
      Returns {'top_ports': [(x, y), ...], 'bot_ports': [(x, y), ...], 'left_ports': ..., 'right_ports': ...}.
    """
    is_dark = theme["mode"] == "dark"
    wing_c_near = theme["focal_glow"] if is_dark else theme["primary_bright"]
    wing_c_far = theme["primary"] if is_dark else theme["surface_mid"]
    a_near = 0.34 if is_dark else 0.40

    if orientation == "vertical":
        # Vertical hourglass: total_w = wide mouth width, h_mouth = total vertical height
        yt = cy - h_mouth / 2.0
        yb = cy + h_mouth / 2.0
        wy_t = cy - waist_h / 2.0 + 0.12
        wy_b = cy + waist_h / 2.0 - 0.12
        xl_m, xr_m = cx - total_w / 2.0, cx + total_w / 2.0
        xl_w, xr_w = cx - waist_w * 0.42, cx + waist_w * 0.42

        def _add_v_wing(y0, y1, xl0, xr0, xl1, xr1, grad_ang):
            min_x, max_x = min(xl0, xl1), max(xr0, xr1)
            min_y, max_y = min(y0, y1), max(y0, y1)
            ww, wh = max(max_x - min_x, 0.05), max(max_y - min_y, 0.05)
            nrm = lambda px, py: ((px - min_x) / ww, (py - min_y) / wh)
            my = (y0 + y1) / 2.0
            cmds = [
                ("M", *nrm(xl0, y0)),
                ("L", *nrm(xr0, y0)),
                ("C", *nrm(xr0, my), *nrm(xr1, my), *nrm(xr1, y1)),
                ("L", *nrm(xl1, y1)),
                ("C", *nrm(xl1, my), *nrm(xl0, my), *nrm(xl0, y0)),
                ("Z",),
            ]
            sh = add_cust_geom(slide, min_x, min_y, ww, wh, cmds)
            set_linear_gradient(sh, [(0.0, wing_c_far, 0.02), (0.65, wing_c_near, a_near * 0.58), (1.0, wing_c_near, a_near)], grad_ang)

        _add_v_wing(yt, wy_t, xl_m, xr_m, xl_w, xr_w, 90)
        _add_v_wing(yb, wy_b, xl_m, xr_m, xl_w, xr_w, 270)

        top_ports, bot_ports = [], []
        for count, y_m, y_w, out_p in [(n_left, yt, wy_t, top_ports), (n_right, yb, wy_b, bot_ports)]:
            for i in range(max(1, count)):
                # Column-centered spacing (i + 0.5) / count aligns ports dead-center with 2-col or 3-col portrait cards
                frac = (i + 0.5) / max(1, count)
                px = xl_m + frac * total_w
                tx = xl_w + frac * (xr_w - xl_w)
                out_p.append((px, y_m))
                my = (y_m + y_w) / 2.0
                add_polyline(slide, [(px, y_m), (px, my), (tx, y_w)], stroke_color=theme["primary"] if not is_dark else theme["rim_mid"], width_pt=1.25, alpha=0.72, smooth=True)
                draw_glow_dot(slide, px, y_m, size=0.075, color=theme["primary"], halo=False)

        draw_focal_core_hub(
            slide, cx, cy, (waist_w, waist_h), title, theme,
            subtitle=subtitle, en_badge=badge, density=density,
            shape="pill", rings=1, title_size=title_size,
        )
        return {"top_ports": top_ports, "bot_ports": bot_ports, "left_ports": top_ports, "right_ports": bot_ports}

    x_l = cx - total_w / 2.0
    x_r = cx + total_w / 2.0
    wx_l = cx - waist_w / 2.0 + 0.14
    wx_r = cx + waist_w / 2.0 - 0.14
    yt_m, yb_m = cy - h_mouth / 2.0, cy + h_mouth / 2.0
    yt_w, yb_w = cy - waist_h * 0.40, cy + waist_h * 0.40

    def _add_wing(x0, x1, y_top0, y_bot0, y_top1, y_bot1, grad_ang):
        min_x, max_x = min(x0, x1), max(x0, x1)
        min_y, max_y = min(y_top0, y_top1), max(y_bot0, y_bot1)
        ww, wh = max(max_x - min_x, 0.05), max(max_y - min_y, 0.05)
        nrm = lambda px, py: ((px - min_x) / ww, (py - min_y) / wh)
        mx = (x0 + x1) / 2.0
        cmds = [
            ("M", *nrm(x0, y_top0)),
            ("C", *nrm(mx, y_top0), *nrm(mx, y_top1), *nrm(x1, y_top1)),
            ("L", *nrm(x1, y_bot1)),
            ("C", *nrm(mx, y_bot1), *nrm(mx, y_bot0), *nrm(x0, y_bot0)),
            ("Z",),
        ]
        sh = add_cust_geom(slide, min_x, min_y, ww, wh, cmds)
        set_linear_gradient(sh, [(0.0, wing_c_far, 0.02), (0.65, wing_c_near, a_near * 0.58), (1.0, wing_c_near, a_near)], grad_ang)
        # Delicate converging edge hairlines
        draw_s_spline(slide, x0, y_top0, x1, y_top1, width_pt=0.85, grad_stroke=[(0.0, theme["line"], 0.08), (1.0, theme["focal_rim"] if is_dark else theme["primary"], 0.72)], grad_angle=grad_ang)
        draw_s_spline(slide, x0, y_bot0, x1, y_bot1, width_pt=0.85, grad_stroke=[(0.0, theme["line"], 0.08), (1.0, theme["focal_rim"] if is_dark else theme["primary"], 0.72)], grad_angle=grad_ang)

    _add_wing(x_l, wx_l, yt_m, yb_m, yt_w, yb_w, 0)
    _add_wing(x_r, wx_r, yt_m, yb_m, yt_w, yb_w, 180)

    # Port coordinates & fanning S-splines (supports explicit left_ys/right_ys to dock cleanly onto flanking cards!)
    left_ports, right_ports = [], []
    n_l = len(left_ys) if left_ys else max(1, n_left)
    for i in range(n_l):
        frac = 0.5 if n_l == 1 else i / (n_l - 1)
        py = left_ys[i] if left_ys else (yt_m + 0.16 + frac * max(0.1, h_mouth - 0.32))
        ty = yt_w + 0.14 + frac * max(0.1, (yb_w - yt_w) - 0.28)
        left_ports.append((x_l, py))
        draw_s_spline(slide, x_l, py, wx_l, ty, width_pt=1.35, grad_stroke=[(0.0, theme["primary"], 0.55), (1.0, theme["focal_hi"] if is_dark else theme["primary"], 0.92)], grad_angle=0)
        draw_glow_dot(slide, x_l, py, size=0.075, color=theme["primary"], halo=False)

    n_r = len(right_ys) if right_ys else max(1, n_right)
    for i in range(n_r):
        frac = 0.5 if n_r == 1 else i / (n_r - 1)
        py = right_ys[i] if right_ys else (yt_m + 0.16 + frac * max(0.1, h_mouth - 0.32))
        sy = yt_w + 0.14 + frac * max(0.1, (yb_w - yt_w) - 0.28)
        right_ports.append((x_r, py))
        draw_s_spline(slide, wx_r, sy, x_r, py, width_pt=1.35, grad_stroke=[(0.0, theme["focal_hi"] if is_dark else theme["primary"], 0.92), (1.0, theme["primary_bright"] if is_dark else theme["primary"], 0.72)], grad_angle=0)
        draw_glow_dot(slide, x_r, py, size=0.075, color=theme["primary"], halo=False)

    # Center blazing focal protocol waist
    draw_focal_core_hub(
        slide, cx, cy, (waist_w, waist_h), title, theme,
        subtitle=subtitle, en_badge=badge, density=density,
        shape="pill", rings=1, title_size=title_size,
    )
    return {"left_ports": left_ports, "right_ports": right_ports}


def draw_dual_coupled_loops(
    slide, cx, cy, total_w, h, left_title, right_title, core_title, theme,
    left_sub="", right_sub="", core_sub="", core_badge="", density="standard",
):
    """
    Archetype 12 — Dual-Loop / Coupled Figure-8 Flywheel (Fast Online Loop x Slow Evolution Loop):
    Two interlocking 2.5D translucent orbital lobes meeting at a blazing focal crossover valve hub.
    Returns {'left_center': (lx, cy), 'right_center': (rx, cy), 'core_center': (cx, cy)}.
    """
    scale = TYPE_SCALES.get(density, TYPE_SCALES["standard"])
    is_dark = theme["mode"] == "dark"
    rx = total_w * 0.275
    ry = h * 0.46
    offset_x = total_w * 0.225
    lcx, rcx = cx - offset_x, cx + offset_x

    # Soft tinted translucent lobe fills
    l_fill = add_oval(slide, lcx, cy, rx * 2.0, ry * 2.0)
    set_radial_gradient(
        l_fill,
        [(0.0, theme["focal_glow"] if is_dark else theme["primary_bright"], 0.14 if is_dark else 0.16),
         (0.75, theme["surface_top"] if is_dark else theme["surface_mid"], 0.10),
         (1.0, theme["surface_bot"] if is_dark else "FFFFFF", 0.0)],
    )
    r_fill = add_oval(slide, rcx, cy, rx * 2.0, ry * 2.0)
    set_radial_gradient(
        r_fill,
        [(0.0, theme["primary"] if is_dark else theme["surface_bot"], 0.14 if is_dark else 0.20),
         (0.75, theme["surface_mid"], 0.08),
         (1.0, theme["surface_bot"] if is_dark else "FFFFFF", 0.0)],
    )

    # Left Fast Loop (high-energy bright stroke) & Right Slow Loop (calm secondary glass stroke)
    add_ellipse_arc(
        slide, lcx, cy, rx, ry, 0, 360, width_pt=2.0, steps=48,
        grad_stroke=[(0.0, theme["focal_hi"] if is_dark else theme["focal_mid"], 0.92),
                     (0.5, theme["primary"] if is_dark else theme["primary_bright"], 0.65),
                     (1.0, theme["focal_mid"], 0.90)],
        grad_angle=45,
    )
    add_ellipse_arc(
        slide, rcx, cy, rx, ry, 0, 360, width_pt=1.35, steps=48,
        grad_stroke=[(0.0, theme["rim_bright"] if is_dark else theme["primary"], 0.72),
                     (0.5, theme["line"], 0.35),
                     (1.0, theme["rim_mid"], 0.72)],
        grad_angle=135,
    )

    # Directional motion arrowheads indicating continuous counter-rotating figure-8 (∞) coupled flow
    _draw_small_arrowhead(slide, lcx, cy - ry, 0, 0.16, theme["focal_hi"] if is_dark else theme["focal_mid"], 0.95)
    _draw_small_arrowhead(slide, lcx, cy + ry, 180, 0.16, theme["focal_hi"] if is_dark else theme["focal_mid"], 0.88)
    _draw_small_arrowhead(slide, rcx, cy - ry, 180, 0.15, theme["primary_bright"] if is_dark else theme["primary"], 0.88)
    _draw_small_arrowhead(slide, rcx, cy + ry, 0, 0.15, theme["primary_bright"] if is_dark else theme["primary"], 0.80)

    # Lobe labels cleanly parked inside each loop's open outer crescent; core_d cleanly encompasses both top/bottom crossings!
    core_d = min(h * 0.58, total_w * 0.285)
    outer_l = lcx - rx * 0.88
    inner_l = cx - core_d * 0.62
    l_tx = (outer_l + inner_l) / 2.0
    r_tx = cx + (cx - l_tx)
    lobe_w = max(1.15, (inner_l - outer_l) * 0.90)
    lobe_pt = scale["h2"]
    for cand in (left_title, right_title):
        est_em = sum(1.04 if ord(c) > 127 else 0.58 for c in cand)
        if est_em > 0:
            lobe_pt = min(lobe_pt, max(13.5, round((lobe_w * 0.96 * 72.0) / est_em, 1)))
    add_textbox(slide, l_tx, cy - (0.14 if left_sub else 0.0), lobe_w, 0.34, left_title, font_size=lobe_pt, color=theme["text_title"], bold=True)
    if left_sub:
        add_tiered_text(slide, l_tx, cy + 0.18, lobe_w, 0.24, left_sub, theme, level="body", density=density)
    add_textbox(slide, r_tx, cy - (0.14 if right_sub else 0.0), lobe_w, 0.34, right_title, font_size=lobe_pt, color=theme["text_title"], bold=True)
    if right_sub:
        add_tiered_text(slide, r_tx, cy + 0.18, lobe_w, 0.24, right_sub, theme, level="body", density=density)

    # Center blazing focal crossover valve
    draw_focal_core_hub(
        slide, cx, cy, core_d, core_title, theme,
        subtitle=core_sub, en_badge=core_badge, density=density, shape="orb", rings=1,
    )
    return {"left_center": (lcx, cy), "right_center": (rcx, cy), "core_center": (cx, cy)}


def draw_decision_node(
    slide, cx, cy, w, h, title, theme,
    subtitle="", style="focal", shape="diamond", density="standard", font_size=None,
):
    """
    Archetype 13 — Decision / Conditional Routing Node (Multi-Agent Planner, Risk Gate, Sorting Router):
    - shape: 'diamond' (4-point decision rhombus) or 'hex' (6-point router monolith)
    - style: 'focal' (high-saturation centerpiece), 'primary', or 'glass'
    """
    scale = TYPE_SCALES.get(density, TYPE_SCALES["standard"])
    is_dark = theme["mode"] == "dark"
    t_pt = font_size if font_size is not None else (scale["focal"] - 2.0 if style == "focal" else scale["h3"])

    if shape == "hex":
        dx = w * 0.22
        pts = [
            (cx - w / 2.0 + dx, cy - h / 2.0),
            (cx + w / 2.0 - dx, cy - h / 2.0),
            (cx + w / 2.0, cy),
            (cx + w / 2.0 - dx, cy + h / 2.0),
            (cx - w / 2.0 + dx, cy + h / 2.0),
            (cx - w / 2.0, cy),
        ]
    else:
        pts = [(cx, cy - h / 2.0), (cx + w / 2.0, cy), (cx, cy + h / 2.0), (cx - w / 2.0, cy)]

    if style == "focal":
        if is_dark:
            draw_decoupled_bloom(slide, cx, cy, w * 1.45, h * 1.45, theme["focal_glow"], peak_alpha=0.36)
        else:
            sh = add_polygon(slide, [(px, py + 0.07) for px, py in pts], fill_color=theme["focal_glow"], fill_alpha=0.22)
            set_soft_edge(sh, rad_pt=12)
        node = add_polygon(
            slide, pts,
            fill_grad=[(0.0, theme["focal_hi"], 0.98), (0.48, theme["focal_mid"], 1.0), (1.0, theme["focal_deep"], 1.0)],
            fill_angle=135,
            stroke_grad=[(0.0, "FFFFFF", 0.98), (0.5, theme["focal_rim"], 0.85), (1.0, theme["focal_mid"], 0.40)],
            stroke_w=1.70, stroke_angle=135,
        )
        tc, sc = theme["focal_text"], theme["focal_text"]
    elif style == "primary":
        node = add_polygon(
            slide, pts,
            fill_grad=[(0.0, theme["primary_bright"], 0.92), (0.55, theme["primary"], 0.96), (1.0, theme["primary_deep"], 0.98)],
            fill_angle=135, stroke_color=theme["rim_bright"], stroke_w=1.15, stroke_alpha=0.85,
        )
        tc, sc = "FFFFFF", "E6F2FF"
    else:
        if is_dark:
            node = add_polygon(
                slide, pts,
                fill_grad=[(0.0, theme["surface_top"], 0.72), (1.0, theme["surface_bot"], 0.56)],
                fill_angle=90, stroke_color=theme["rim_mid"], stroke_w=1.0, stroke_alpha=0.68,
            )
        else:
            node = add_polygon(
                slide, pts,
                fill_grad=[(0.0, "FFFFFF", 0.98), (1.0, theme["surface_mid"], 0.92)],
                fill_angle=135, stroke_color=theme["rim_mid"], stroke_w=1.0, stroke_alpha=0.65,
            )
        tc, sc = theme["text_h3"], theme["text_body"]

    add_textbox(slide, cx, cy - (0.10 if subtitle else 0.0), w * 0.78, 0.34, title, font_size=t_pt, color=tc, bold=True)
    if subtitle:
        add_textbox(slide, cx, cy + 0.17, w * 0.72, 0.22, subtitle, font_size=scale["body"], color=sc, bold=False, alpha=1.0 if style == "focal" else 0.92)
    return node


def draw_routed_branch(
    slide, pts, theme, branch_type="primary", label="",
    label_pos=0.72, label_offset=None, density="standard",
):
    """
    Archetype 13 — Asymmetric DAG Routing Connector:
    - branch_type='primary': luminous solid gradient flow + crisp arrowhead
    - branch_type='fallback': subtle dashed bypass/retry/rollback hairline
    - branch_type='accent': vibrant secondary highlight branch
    """
    scale = TYPE_SCALES.get(density, TYPE_SCALES["standard"])
    is_dark = theme["mode"] == "dark"
    if branch_type == "fallback":
        col = theme["line"]
        add_polyline(slide, pts, stroke_color=col, width_pt=0.95, alpha=0.68, dash="sysDash")
        tip_col = col
    elif branch_type == "accent":
        col = theme["accent"]
        add_polyline(slide, pts, stroke_color=col, width_pt=1.55, alpha=0.92)
        tip_col = theme["accent_bright"] if is_dark else col
    else:
        c0 = theme["primary"]
        c1 = theme["focal_hi"] if is_dark else theme["focal_mid"]
        add_polyline(slide, pts, width_pt=1.85, grad_stroke=[(0.0, c0, 0.45), (0.6, c0, 0.90), (1.0, c1, 0.98)], grad_angle=0)
        tip_col = c1

    p_prev, p_end = pts[-2], pts[-1]
    ang = math.degrees(math.atan2(p_end[1] - p_prev[1], p_end[0] - p_prev[0]))
    _draw_small_arrowhead(slide, p_end[0], p_end[1], ang, 0.13 if branch_type != "fallback" else 0.10, tip_col, 0.95 if branch_type != "fallback" else 0.78)

    if label:
        if label_offset is None:
            # Mirror downward branches below their final horizontal segment so labels never cross diagonal bends
            goes_down = (pts[-1][1] - pts[0][1]) > 0.25
            label_offset = (0.0, 0.17 if goes_down else -0.16)
        idx = min(len(pts) - 2, max(0, int(label_pos * (len(pts) - 1))))
        t_local = (label_pos * (len(pts) - 1)) - idx
        lx = pts[idx][0] + (pts[idx + 1][0] - pts[idx][0]) * t_local + label_offset[0]
        ly = pts[idx][1] + (pts[idx + 1][1] - pts[idx][1]) * t_local + label_offset[1]
        lbl_c = tip_col if branch_type != "fallback" else theme["text_body"]
        add_textbox(slide, lx, ly, max(0.90, len(label) * 0.135 + 0.28), 0.22, label, font_size=scale["body"], color=lbl_c, bold=(branch_type == "primary"))


def draw_evolution_step_ladder(
    slide, x0, y_bot, total_w, total_h, stages, theme,
    focal_index=-1, density="standard", leap_label="",
):
    """
    Archetype 14 — Stage-Gate Evolution / Paradigm Inflection Ladder:
    Ascending 30-deg isometric floating steps where legacy generations recede into frosted glass/porcelain
    and the designated focal_index breakthrough generation blazes with focal color + oversized typography + leap arc.
    - stages: list of (gen_tag, title, subtitle) tuples (3 to 5 stages)
    Returns list of step top-center coordinates [(sx, sy), ...].
    """
    scale = TYPE_SCALES.get(density, TYPE_SCALES["standard"])
    is_dark = theme["mode"] == "dark"
    n = len(stages)
    if focal_index < 0:
        focal_index = n + focal_index

    step_dx = total_w / max(n, 1)
    step_dy = (total_h * 0.56) / max(n - 1, 1)
    iso_s = min(1.05, step_dx * 0.50)
    anchors = []

    for i, (gen_tag, title, subtitle) in enumerate(stages):
        is_focal = (i == focal_index)
        sx = x0 + step_dx * (i + 0.50)
        sy = y_bot - i * step_dy - (0.14 if is_focal else 0.0)
        variant = "focal" if is_focal else ("glass" if is_dark else "porcelain")
        du, dv = (1.65, 1.35) if is_focal else (1.42, 1.18)
        dz = 0.22 if is_focal else 0.15
        _, pts_map = draw_isometric_slab(slide, sx, sy, du, dv, dz, iso_s, theme, variant=variant)
        anchors.append((sx, sy))

        # Place generation badge pill inside slab center & title/subtitle cleanly above
        badge_y = sy - 0.02
        if is_focal:
            add_textbox(slide, sx, badge_y, du * iso_s * 0.95, 0.34, gen_tag, font_size=scale["focal"], color=theme["focal_text"], bold=True)
            title_y = sy - iso_s * 1.12 - 0.36
            add_textbox(slide, sx, title_y, step_dx * 1.05, 0.36, title, font_size=scale["focal"], color=theme["focal_hi"] if is_dark else theme["focal_mid"], bold=True)
            if subtitle:
                add_textbox(slide, sx, title_y + 0.32, step_dx * 1.05, 0.24, subtitle, font_size=scale["body"], color=theme["text_title"], bold=False)
        else:
            add_textbox(slide, sx, badge_y, du * iso_s * 0.92, 0.28, gen_tag, font_size=scale["h3"], color=theme["text_h3"], bold=True)
            title_y = sy - iso_s * 0.96 - 0.32
            add_textbox(slide, sx, title_y, step_dx * 0.98, 0.28, title, font_size=scale["h3"], color=theme["text_h3"], bold=True)
            if subtitle:
                add_textbox(slide, sx, title_y + 0.26, step_dx * 0.98, 0.22, subtitle, font_size=scale["body"], color=theme["text_body"], bold=False, alpha=0.90)

    # Sweeping paradigm-leap arc from early stage to breakthrough stage
    if n >= 2 and 0 < focal_index < n:
        p0 = (anchors[0][0] + 0.20, anchors[0][1] - iso_s * 1.48)
        p1 = (anchors[focal_index][0] - 0.58, anchors[focal_index][1] - iso_s * 1.88)
        mid_y = max(1.52, min(p0[1], p1[1]) - 0.24)
        mid = ((p0[0] + p1[0]) * 0.44, mid_y)
        c_end = theme["focal_hi"] if is_dark else theme["focal_mid"]
        add_polyline(
            slide, [p0, mid, p1], width_pt=2.0, smooth=True,
            grad_stroke=[(0.0, theme["primary"], 0.12), (0.55, theme["primary"], 0.78), (1.0, c_end, 1.0)],
            grad_angle=0,
        )
        _draw_small_arrowhead(slide, p1[0], p1[1], math.degrees(math.atan2(p1[1] - mid[1], p1[0] - mid[0])), 0.16, c_end, 0.98)
        if leap_label:
            add_textbox(slide, mid[0] + 0.08, mid_y - 0.22, 2.9, 0.24, leap_label, font_size=scale["body"] + 0.5, color=c_end, bold=True)
    return anchors


def draw_edge_cloud_stack(
    slide, cx, y_top, w, total_h, tiers, theme,
    focal_tier=1, uplink_label="轻量特征上行", downlink_label="大模型 / 策略下发",
    uplink_labels=None, downlink_labels=None, density="standard",
):
    """
    Archetype 15 — Edge-Cloud / Cyber-Physical Continuum Stack:
    3 vertical spatial tiers (Cloud / Edge / Physical Field) linked by asymmetric dual-color
    upward telemetry & downward intelligence energy beams, elevating focal_tier with focal_hero gravity.
    - tiers: list of 3 tuples (en_tag, title, subtitle, latency_badge)
    Returns list of 3 inner_rect tuples [(ix, iy, iw, ih), ...] for clean module placement.
    """
    scale = TYPE_SCALES.get(density, TYPE_SCALES["standard"])
    is_dark = theme["mode"] == "dark"
    n = len(tiers)
    corridor_h = 0.48
    tier_h = (total_h - corridor_h * (n - 1)) / max(n, 1)
    inner_rects = []
    up_list = uplink_labels or [uplink_label, "原始感知 / 状态回传"]
    dn_list = downlink_labels or [downlink_label, "毫秒级控制 / 执行指令"]

    for i, (en_tag, title, subtitle, lat_badge) in enumerate(tiers):
        ty_center = y_top + tier_h / 2.0 + i * (tier_h + corridor_h)
        is_focal = (i == focal_tier)
        if is_focal:
            comb_badge = f"{en_tag} · {lat_badge}" if (en_tag and lat_badge) else (en_tag or lat_badge)
            _, rect = draw_focal_hero_slab(
                slide, cx, ty_center, w, tier_h, title, theme,
                subtitle=subtitle, badge=comb_badge,
                density=density, style="banner",
            )
            inner_rects.append(rect)
        else:
            style = "top_lit" if is_dark else "light_elevated"
            draw_fading_border_glass_card(slide, cx, ty_center, w, tier_h, theme, style=style)
            x0 = cx - w / 2.0 + 0.22
            hdr_w = min(w * 0.36, 3.45)
            sub_tag = f"{en_tag} · {lat_badge}" if (en_tag and lat_badge) else (en_tag or lat_badge)
            draw_h2_zone_header(
                slide, x0, ty_center - tier_h * 0.36, hdr_w - 0.12, title,
                "", theme, density=density, size_override=scale["h2"] - 1.0,
            )
            if sub_tag:
                add_textbox(
                    slide, x0 + 0.16, ty_center + 0.04, hdr_w - 0.22, 0.22, sub_tag,
                    font_size=max(8.2, scale["body"] - 0.2), color=theme["text_h3"], bold=True,
                    alpha=0.92, align=PP_ALIGN.LEFT, anchor_left=True,
                )
            if subtitle:
                add_tiered_text(slide, x0 + 0.16, ty_center + tier_h * 0.27, hdr_w - 0.22, 0.22, subtitle, theme, level="body", density=density, align=PP_ALIGN.LEFT, anchor_left=True)
            sep_x = x0 + hdr_w + 0.14
            add_polyline(slide, [(sep_x, ty_center - tier_h * 0.32), (sep_x, ty_center + tier_h * 0.32)], theme["line"], 0.65, 0.35)
            inner_rects.append((sep_x + 0.18, ty_center - tier_h / 2.0 + 0.12, w - (sep_x - (cx - w / 2.0)) - 0.40, tier_h - 0.24))

        # Asymmetric bidirectional corridors between adjacent tiers (clean border clearance + balanced labels)
        if i < n - 1:
            mid_y = ty_center + tier_h / 2.0 + corridor_h / 2.0
            up_x = cx - w * 0.18
            dn_x = cx + w * 0.18
            draw_fading_straight_arrow(slide, up_x, mid_y, corridor_h * 0.60, 0.15, direction="up", color=theme["primary"], tip_color=theme["primary_bright"] if is_dark else theme["primary"])
            draw_fading_straight_arrow(slide, dn_x, mid_y, corridor_h * 0.58, 0.21, direction="down", color=theme["focal_mid"], tip_color=theme["focal_hi"] if is_dark else theme["focal_mid"])
            u_lbl = up_list[i] if i < len(up_list) else ""
            d_lbl = dn_list[i] if i < len(dn_list) else ""
            if u_lbl:
                add_textbox(slide, up_x + 0.18, mid_y, 2.4, 0.22, u_lbl, font_size=scale["body"], color=theme["text_h3"], bold=False, align=PP_ALIGN.LEFT, anchor_left=True)
            if d_lbl:
                add_textbox(slide, dn_x + 0.22, mid_y, 2.5, 0.22, d_lbl, font_size=scale["body"], color=theme["focal_hi"] if is_dark else theme["focal_mid"], bold=True, align=PP_ALIGN.LEFT, anchor_left=True)
    return inner_rects


def draw_concentric_shield_rings(
    slide, cx, cy, max_w, max_h, ring_labels, core_title, theme,
    core_sub="", core_badge="", density="standard", core_ratio=0.45,
):
    """
    Archetype 16 — Concentric Onion / Zero-Trust Defense-in-Depth Architecture:
    Nested translucent shield rings eccentrically stepped downward so top annular crescents stay wide
    and ring labels sit on crisp pill backdrops (zero ring-arc-over-text collisions!) protecting a blazing focal core.
    - ring_labels: outer-to-inner list of 2–4 perimeter layer titles
    Returns {'core': (cx, cy_core), 'ring_radii': [(rx, ry), ...]}.
    """
    scale = TYPE_SCALES.get(density, TYPE_SCALES["standard"])
    is_dark = theme["mode"] == "dark"
    n = len(ring_labels)
    core_d = min(max_w, max_h) * core_ratio
    radii = []
    # Eccentric downward progression opens generous upper crescent headroom while keeping bottom rings well-spaced
    step_drop = min(0.18, (max_h - core_d) * 0.062)
    ring_geoms = []

    for i, lbl in enumerate(ring_labels):
        frac = 1.0 - i * (0.46 / max(n, 1))
        rw = max_w * frac
        rh = max_h * frac
        rcy = cy + i * step_drop
        radii.append((rw / 2.0, rh / 2.0))
        ring_geoms.append((rw, rh, rcy, lbl))
        ring = add_oval(slide, cx, rcy, rw, rh)
        alpha_fill = (0.14 + i * 0.10) if is_dark else (0.48 + i * 0.14)
        if is_dark:
            set_linear_gradient(ring, [(0.0, theme["surface_top"], alpha_fill), (1.0, theme["surface_bot"], alpha_fill * 0.65)], 90)
            set_line(
                ring, width_pt=0.85 + i * 0.25,
                grad_stops=[(0.0, theme["rim_bright"], 0.45 + i * 0.16), (0.5, theme["rim_mid"], 0.28 + i * 0.12), (1.0, theme["rim_bright"], 0.55 + i * 0.14)],
                grad_angle=90,
            )
        else:
            set_linear_gradient(ring, [(0.0, "FFFFFF", alpha_fill), (1.0, theme["surface_mid"], alpha_fill)], 90)
            set_line(ring, theme["rim_mid"], 0.85 + i * 0.22, 0.36 + i * 0.16)

    core_cy = cy + n * step_drop + 0.06
    # Draw crisp backdrop-pill labels ABOVE all rings so no inner arc ever slices across text
    for i, (rw, rh, rcy, lbl) in enumerate(ring_geoms):
        top_outer = rcy - rh / 2.0
        if i < n - 1:
            top_inner = ring_geoms[i + 1][2] - ring_geoms[i + 1][1] / 2.0
        else:
            top_inner = core_cy - core_d * 0.58
        band_y = (top_outer + top_inner) / 2.0
        est_w = sum(1.04 if ord(c) > 127 else 0.58 for c in lbl) * (scale["h3"] / 72.0)
        pill_w = min(rw * 0.72, est_w + 0.36)
        pill = add_round_rect(slide, cx, band_y, pill_w, 0.30, radius=0.46)
        set_solid_fill(pill, theme["surface_bot"] if is_dark else "FFFFFF", 0.90 if is_dark else 0.94)
        set_line(pill, theme["rim_mid"], 0.65, 0.48)
        add_textbox(slide, cx, band_y, pill_w - 0.12, 0.28, lbl, font_size=scale["h3"], color=theme["text_h3"], bold=True)

    draw_focal_core_hub(
        slide, cx, core_cy, core_d, core_title, theme,
        subtitle=core_sub, en_badge=core_badge, density=density, shape="orb", rings=1,
    )
    return {"core": (cx, core_cy), "ring_radii": radii}


def draw_backplane_bus(
    slide, cx, cy, w, h, title, theme,
    subtitle="", badge="", n_top_slots=4, n_bot_slots=4,
    density="standard", title_size=None, stem_len=0.22,
):
    """
    Archetype 17 — Full-Span Glowing Optical Backplane Bus / Microkernel Plug-in Spine:
    High-saturation horizontal bus centerpiece with top/bottom specular bevel hairlines and
    precision plug-in socket pins returning exact docking coordinates for upper & lower modules.
    Returns {'top_pins': [(x, y), ...], 'bot_pins': [(x, y), ...]}.
    """
    scale = TYPE_SCALES.get(density, TYPE_SCALES["standard"])
    is_dark = theme["mode"] == "dark"
    t_pt = title_size if title_size is not None else scale["focal"]
    m_pt = scale["micro"]
    x0, x1 = cx - w / 2.0, cx + w / 2.0
    y0, y1 = cy - h / 2.0, cy + h / 2.0

    # Spotlight bloom / tinted floor bounce
    if is_dark:
        draw_decoupled_bloom(slide, cx, cy, w * 1.06, h * 2.15, theme["focal_glow"], peak_alpha=0.34)
    else:
        sh = add_round_rect(slide, cx, cy + 0.08, w * 0.98, h * 0.95, radius=0.22)
        set_solid_fill(sh, theme["focal_glow"], 0.22)
        set_soft_edge(sh, rad_pt=14)

    # Socket stems & glowing pins along top and bottom edges (generous inset keeps outer cards flush within bus ends)
    top_pins, bot_pins = [], []
    margin = min(1.42, w * 0.14)
    pin_col = theme["focal_hi"] if is_dark else theme["focal_mid"]
    for count, is_top, out_list in [(n_top_slots, True, top_pins), (n_bot_slots, False, bot_pins)]:
        for i in range(max(0, count)):
            frac = 0.5 if count == 1 else i / (count - 1)
            px = (x0 + margin) + frac * max(0.2, w - margin * 2.0)
            y_edge = y0 if is_top else y1
            y_seat = (y0 + 0.05) if is_top else (y1 - 0.05)
            y_tip = (y_edge - stem_len) if is_top else (y_edge + stem_len)
            add_polyline(slide, [(px, y_seat), (px, y_tip)], pin_col, 1.35, 0.85)
            draw_glow_dot(slide, px, y_edge, size=0.085, color=theme["focal_rim"], halo=is_dark)
            draw_glow_dot(slide, px, y_tip, size=0.068, color=pin_col, halo=False)
            out_list.append((px, y_tip))

    # Main bus body (top specular glow + rich WCAG-AA focal_mid center band for crisp white typography)
    bus = add_round_rect(slide, cx, cy, w, h, radius=0.20)
    set_linear_gradient(
        bus,
        [(0.0, theme["focal_hi"], 0.96), (0.28, theme["focal_mid"], 1.0),
         (0.76, theme["focal_mid"], 1.0), (1.0, theme["focal_deep"], 1.0)],
        90,
    )
    set_line(bus, theme["focal_rim"], 1.65, 0.92)

    # Top & bottom machined specular bevel hairlines
    for y_rail in (y0 + 0.02, y1 - 0.02):
        add_polyline(
            slide, [(x0 + 0.35, y_rail), (x1 - 0.35, y_rail)], width_pt=1.55,
            grad_stroke=[(0.0, theme["focal_rim"], 0.0), (0.5, "FFFFFF", 0.96), (1.0, theme["focal_rim"], 0.0)],
            grad_angle=0,
        )

    # Crisp centered badge + oversized focal title + subtitle
    if badge:
        bw = max(0.86, len(badge) * 0.088 + 0.28)
        bp = add_round_rect(slide, x0 + 0.28 + bw / 2.0, cy, bw, 0.24, radius=0.48)
        set_solid_fill(bp, theme["focal_deep"], 0.50)
        set_line(bp, "FFFFFF", 0.65, 0.58)
        add_textbox(slide, x0 + 0.28 + bw / 2.0, cy, bw - 0.06, 0.22, badge, font_size=m_pt, color=theme["focal_text"], bold=True, letter_spacing=85)

    t_h = max(0.36, (t_pt / 72.0) * 1.24)
    add_textbox(slide, cx, cy - (0.11 if subtitle else 0.0), w * 0.68, t_h, title, font_size=t_pt, color=theme["focal_text"], bold=True)
    if subtitle:
        add_textbox(slide, cx, cy + 0.22, w * 0.72, 0.22, subtitle, font_size=scale["body"] + 0.5, color=theme["focal_text"], bold=False, alpha=0.95)
    return {"top_pins": top_pins, "bot_pins": bot_pins}


def draw_crosscutting_pillar(
    slide, x, y, w, h, title, theme,
    en_tag="", items=(), style="focal", orientation="vertical", density="standard",
):
    """
    Archetype 18 — Cross-Cutting Governance / Security / AI Spine for 3D Orthogonal Matrices:
    - orientation='vertical': full-height side spine with stacked vertical CJK title (if narrow) + optional pills
    - orientation='horizontal': full-width cross-cutting governance bar
    """
    scale = TYPE_SCALES.get(density, TYPE_SCALES["standard"])
    is_dark = theme["mode"] == "dark"
    cx, cy = x + w / 2.0, y + h / 2.0
    card_style = "focal_hero" if style == "focal" else ("top_lit" if is_dark else "light_elevated")
    card = draw_fading_border_glass_card(slide, cx, cy, w, h, theme, style=card_style, radius=0.14)
    t_col = theme["focal_text"] if style == "focal" else theme["text_title"]
    sub_col = theme["focal_text"] if style == "focal" else theme["text_body"]

    if orientation == "horizontal":
        t_pt = scale["focal"] - 2.0 if style == "focal" else scale["h2"]
        add_textbox(slide, x + 0.22, cy, w * 0.34, 0.36, title, font_size=t_pt, color=t_col, bold=True, align=PP_ALIGN.LEFT, anchor_left=True)
        if items:
            ix0 = x + w * 0.36
            iw = (w * 0.61) / len(items)
            for k, it in enumerate(items):
                icx = ix0 + iw * (k + 0.5)
                p = add_round_rect(slide, icx, cy, iw - 0.12, h * 0.56, radius=0.45)
                set_solid_fill(p, theme["focal_deep"] if style == "focal" else theme["surface_mid"], 0.38 if style == "focal" else 0.72)
                set_line(p, "FFFFFF" if style == "focal" else theme["rim_mid"], 0.65, 0.48)
                add_textbox(slide, icx, cy, iw - 0.18, h * 0.50, it, font_size=scale["body"], color=t_col if style == "focal" else theme["text_h3"], bold=(style == "focal"))
        return card

    # Vertical orientation (Pure Chinese default; optional auxiliary English tucked strictly BELOW title)
    t_pt = scale["focal"] - 2.0 if style == "focal" else scale["h2"]
    cur_y = y + 0.22
    if w < 1.35 and not items:
        # Stack vertical CJK characters gracefully inside narrow spine
        v_text = "\n".join(list(title))
        add_textbox(slide, cx, (cur_y + y + h - 0.18) / 2.0, w - 0.10, h - 0.55, v_text, font_size=t_pt, color=t_col, bold=True, line_spacing=1.18)
    else:
        add_textbox(slide, cx, cur_y + 0.20, w - 0.14, 0.38, title, font_size=t_pt, color=t_col, bold=True)
        cur_y += 0.42
        if en_tag:
            add_textbox(slide, cx, cur_y + 0.06, w - 0.14, 0.13, en_tag, font_size=min(6.0, scale["micro"]), color=sub_col, bold=False, letter_spacing=60, alpha=0.72)
            cur_y += 0.18
        if items:
            avail_h = max(0.6, (y + h - 0.22) - cur_y)
            slot_h = avail_h / max(len(items), 1)
            pill_h = min(0.74, max(0.36, slot_h * 0.72))
            for k, it in enumerate(items):
                iy = cur_y + slot_h * (k + 0.5)
                p = add_round_rect(slide, cx, iy, w - 0.22, pill_h, radius=0.22)
                set_solid_fill(p, theme["focal_deep"] if style == "focal" else theme["surface_mid"], 0.38 if style == "focal" else 0.65)
                set_line(p, "FFFFFF" if style == "focal" else theme["rim_mid"], 0.65, 0.42)
                add_textbox(slide, cx, iy, w - 0.28, pill_h - 0.08, it, font_size=scale["body"], color=t_col if style == "focal" else theme["text_body"], bold=False)
    return card


def draw_tradeoff_triangle(
    slide, cx, cy, radius, vertices, core_title, theme,
    core_sub="", core_badge="", density="standard",
):
    """
    Archetype 19 — Trade-off / Impossible Triangle Resolution Architecture:
    3 quiet outer constraint nodes pulling tension strings inward toward a blazing central breakthrough hub.
    - vertices: list of 3 tuples (title, subtitle) ordered [Top, Bottom-Left, Bottom-Right]
    Returns {'vertices': [(x, y), ...], 'center': (cx, cy)}.
    """
    scale = TYPE_SCALES.get(density, TYPE_SCALES["standard"])
    is_dark = theme["mode"] == "dark"
    # Equilateral vertices (top=270deg, bot-left=150deg, bot-right=30deg)
    angles = [270, 150, 30]
    tri_pts = [(cx + radius * math.cos(math.radians(a)), cy + radius * math.sin(math.radians(a))) for a in angles]

    # Translucent 2.5D tension glass triangle
    add_polygon(
        slide, tri_pts,
        fill_grad=[(0.0, theme["surface_top"] if is_dark else "FFFFFF", 0.30 if is_dark else 0.68),
                   (1.0, theme["surface_bot"] if is_dark else theme["surface_mid"], 0.14 if is_dark else 0.52)],
        fill_angle=90,
        stroke_grad=[(0.0, theme["rim_bright"] if is_dark else theme["primary"], 0.78),
                     (1.0, theme["rim_mid"], 0.36)],
        stroke_w=1.25, stroke_angle=90,
    )

    # Tension strings converging inward from all 3 vertices to central hub
    for vx, vy in tri_pts:
        add_polyline(
            slide, [(vx, vy), (cx, cy)], width_pt=1.35, dash="sysDot",
            grad_stroke=[(0.0, theme["line"], 0.35), (1.0, theme["focal_hi"] if is_dark else theme["focal_mid"], 0.92)],
            grad_angle=90,
        )
        draw_glow_dot(slide, vx, vy, size=0.10, color=theme["primary"], halo=is_dark)

    # Quiet constraint cards placed cleanly outside each vertex with deliberate dot clearance & compact footprint
    card_w, card_h = 2.02, 0.78
    offsets = [(0.0, -0.56), (-0.90, 0.58), (0.90, 0.58)]
    for (vx, vy), (ox, oy), (vt, vs) in zip(tri_pts, offsets, vertices):
        nx, ny = vx + ox, vy + oy
        draw_fading_border_glass_card(slide, nx, ny, card_w, card_h, theme, style="top_lit" if is_dark else "light_elevated")
        add_tiered_text(slide, nx, ny - (0.14 if vs else 0.0), card_w - 0.18, 0.30, vt, theme, level="h3", density=density)
        if vs:
            add_tiered_text(slide, nx, ny + 0.18, card_w - 0.18, 0.24, vs, theme, level="body", density=density)

    # Blazing central breakthrough core hub parked cleanly inside triangle incenter (zero bottom base tangent sliver!)
    hub_d = min(2.05, max(1.64, radius * 1.12))
    draw_focal_core_hub(
        slide, cx, cy - radius * 0.08, hub_d, core_title, theme,
        subtitle=core_sub, en_badge=core_badge, density=density, shape="hex", rings=1,
    )
    return {"vertices": tri_pts, "center": (cx, cy)}


def draw_value_cascade_cone(
    slide, x_left, x_right, cy, h_left, h_right, theme,
    direction="right", color_mode="focal",
):
    """
    Archetype 20 — Refractive Causal Value Light-Fan (Tech Metrics -> Business ROI Cascade):
    Smooth translucent light cone tapering toward the concentrated Hero KPI / Apex side.
    Supports horizontal ('right'|'left') AND vertical ('down'|'up', where x_left/x_right act as y_top/y_bot,
    cy acts as cx, and h_left/h_right act as w_top/w_bot).
    """
    is_dark = theme["mode"] == "dark"
    c_apex = theme["focal_glow"] if color_mode == "focal" else theme["primary"]
    c_wide = theme["primary"] if is_dark else theme["surface_mid"]
    if direction in ("down", "up"):
        y_top, y_bot, cx_v, w_top, w_bot = x_left, x_right, cy, h_left, h_right
        pts = [
            (cx_v - w_top / 2.0, y_top),
            (cx_v + w_top / 2.0, y_top),
            (cx_v + w_bot / 2.0, y_bot),
            (cx_v - w_bot / 2.0, y_bot),
        ]
        ang = 90 if direction == "down" else 270
        e1, e2 = [pts[0], pts[3]], [pts[1], pts[2]]
    else:
        pts = [
            (x_left, cy - h_left / 2.0),
            (x_right, cy - h_right / 2.0),
            (x_right, cy + h_right / 2.0),
            (x_left, cy + h_left / 2.0),
        ]
        ang = 0 if direction == "right" else 180
        e1, e2 = [pts[0], pts[1]], [pts[3], pts[2]]
    sh = add_polygon(
        slide, pts,
        fill_grad=[(0.0, c_wide, 0.04), (0.55, c_apex, 0.18 if is_dark else 0.22), (1.0, c_apex, 0.36 if is_dark else 0.34)],
        fill_angle=ang,
    )
    add_polyline(slide, e1, width_pt=0.85, grad_stroke=[(0.0, theme["line"], 0.10), (1.0, theme["focal_rim"] if is_dark else c_apex, 0.78)], grad_angle=ang)
    add_polyline(slide, e2, width_pt=0.85, grad_stroke=[(0.0, theme["line"], 0.10), (1.0, theme["focal_rim"] if is_dark else c_apex, 0.78)], grad_angle=ang)
    return sh


def draw_value_pyramid_tier(
    slide, cx, y_top, w_top, w_bot, h, title, subtitle, theme,
    style="glass", density="standard",
):
    """Archetype 20 — 2.5D Trapezoid Tier for Vertical Strategic Decode / Value Pyramids."""
    scale = TYPE_SCALES.get(density, TYPE_SCALES["standard"])
    is_dark = theme["mode"] == "dark"
    pts = [
        (cx - w_top / 2.0, y_top),
        (cx + w_top / 2.0, y_top),
        (cx + w_bot / 2.0, y_top + h),
        (cx - w_bot / 2.0, y_top + h),
    ]
    cy = y_top + h / 2.0
    if style == "focal":
        if is_dark:
            draw_decoupled_bloom(slide, cx, cy, max(w_top, w_bot) * 1.22, h * 1.65, theme["focal_glow"], peak_alpha=0.34)
        sh = add_polygon(
            slide, pts,
            fill_grad=[(0.0, theme["focal_hi"], 0.98), (0.5, theme["focal_mid"], 1.0), (1.0, theme["focal_deep"], 1.0)],
            fill_angle=90,
            stroke_grad=[(0.0, "FFFFFF", 0.98), (1.0, theme["focal_rim"], 0.65)],
            stroke_w=1.60, stroke_angle=90,
        )
        t_pt, tc, sc = scale["focal"], theme["focal_text"], theme["focal_text"]
    else:
        if is_dark:
            sh = add_polygon(
                slide, pts,
                fill_grad=[(0.0, theme["surface_top"], 0.72), (1.0, theme["surface_bot"], 0.56)],
                fill_angle=90,
                stroke_grad=[(0.0, theme["rim_bright"], 0.78), (1.0, theme["rim_rear"], 0.18)],
                stroke_w=1.0, stroke_angle=90,
            )
        else:
            sh = add_polygon(
                slide, pts,
                fill_grad=[(0.0, "FFFFFF", 0.98), (1.0, theme["surface_mid"], 0.92)],
                fill_angle=90, stroke_color=theme["rim_mid"], stroke_w=0.90, stroke_alpha=0.55,
            )
        t_pt, tc, sc = scale["h3"], theme["text_h3"], theme["text_body"]

    # Auto-fit headline cleanly inside trapezoid upper-middle width so glyphs never graze slanted walls
    inner_top_w = (w_top * 0.65 + w_bot * 0.35) * 0.84
    est_em = sum(1.04 if ord(c) > 127 else 0.58 for c in title)
    if est_em > 0:
        max_pt = (inner_top_w * 72.0) / est_em
        if t_pt > max_pt:
            t_pt = max(18.0 if style == "focal" else 12.5, round(max_pt, 1))
    tw = (w_top + w_bot) * 0.45
    add_textbox(slide, cx, cy - (0.10 if subtitle else 0.0) + 0.03, tw, 0.34, title, font_size=t_pt, color=tc, bold=True)
    if subtitle:
        add_textbox(slide, cx, cy + 0.24, (w_top * 0.28 + w_bot * 0.72) * 0.88, 0.24, subtitle, font_size=scale["body"], color=sc, bold=False, alpha=0.95)
    return sh


def draw_value_chain_chevron(
    slide, x, y, w, h, title, theme,
    subtitle="", badge="", style="quiet", tip_depth=0.28, is_first=False, density="standard",
):
    """
    Archetype 21 — Industry Value-Chain Stage Chevron (Upstream -> Midstream Focal Moat -> Downstream):
    - style='focal': lifts -0.10" upward with saturated focal fill, bloom, scrim badge & enlarged 22-24pt title
    - style='quiet': calm neutral glass/porcelain stage keeping 80% industry context recessive
    Returns (shape, inner_rect) for cleanly placing player/module tags inside the stage.
    """
    scale = TYPE_SCALES.get(density, TYPE_SCALES["standard"])
    is_dark = theme["mode"] == "dark"
    is_focal = (style == "focal")
    yy = y - (0.10 if is_focal else 0.0)
    hh = h + (0.10 if is_focal else 0.0)
    yc = yy + hh / 2.0

    if is_first:
        pts = [(x, yy), (x + w - tip_depth, yy), (x + w, yc), (x + w - tip_depth, yy + hh), (x, yy + hh)]
    else:
        pts = [(x, yy), (x + w - tip_depth, yy), (x + w, yc), (x + w - tip_depth, yy + hh), (x, yy + hh), (x + tip_depth, yc)]

    if is_focal:
        if is_dark:
            draw_decoupled_bloom(slide, x + w / 2.0, yc, w * 1.18, hh * 1.32, theme["focal_glow"], peak_alpha=0.34)
        else:
            sh_bg = add_polygon(slide, [(px, py + 0.07) for px, py in pts], fill_color=theme["focal_glow"], fill_alpha=0.22)
            set_soft_edge(sh_bg, rad_pt=14)
        sh = add_polygon(
            slide, pts,
            fill_grad=[(0.0, theme["focal_hi"], 0.98), (0.48, theme["focal_mid"], 1.0), (1.0, theme["focal_deep"], 1.0)],
            fill_angle=135,
            stroke_grad=[(0.0, "FFFFFF", 0.98), (0.5, theme["focal_rim"], 0.85), (1.0, theme["focal_mid"], 0.40)],
            stroke_w=1.65, stroke_angle=90,
        )
        t_pt, tc, sc = scale["focal"], theme["focal_text"], theme["focal_text"]
    else:
        if is_dark:
            sh = add_polygon(
                slide, pts,
                fill_grad=[(0.0, theme["surface_top"], 0.68), (1.0, theme["surface_bot"], 0.50)],
                fill_angle=90,
                stroke_grad=[(0.0, theme["rim_bright"], 0.72), (1.0, theme["rim_rear"], 0.15)],
                stroke_w=1.0, stroke_angle=90,
            )
        else:
            sh_bg = add_polygon(slide, [(px, py + 0.04) for px, py in pts], fill_color=theme["shadow"], fill_alpha=0.12)
            set_soft_edge(sh_bg, rad_pt=10)
            sh = add_polygon(
                slide, pts,
                fill_grad=[(0.0, "FFFFFF", 0.98), (1.0, theme["surface_mid"], 0.94)],
                fill_angle=135, stroke_color=theme["rim_mid"], stroke_w=0.85, stroke_alpha=0.48,
            )
        t_pt, tc, sc = scale["h3"], theme["text_h3"], theme["text_body"]

    pad_l = 0.22 if is_first else tip_depth + 0.16
    ix = x + pad_l
    iw = max(0.5, w - pad_l - tip_depth - 0.12)
    cur_y = yy + 0.16
    if badge:
        bw = min(iw, max(0.84, len(badge) * 0.085 + 0.26))
        bp = add_round_rect(slide, ix + bw / 2.0, cur_y + 0.10, bw, 0.20, radius=0.48)
        set_solid_fill(bp, theme["focal_deep"] if is_focal else theme["primary"], 0.44 if is_focal else (0.20 if is_dark else 0.12))
        set_line(bp, "FFFFFF" if is_focal else theme["primary"], 0.65, 0.52)
        add_textbox(slide, ix + bw / 2.0, cur_y + 0.10, bw - 0.06, 0.19, badge, font_size=scale["micro"], color=theme["focal_text"] if is_focal else (theme["primary_bright"] if is_dark else theme["primary"]), bold=True, letter_spacing=80)
        cur_y += 0.26
    t_h = max(0.32, (t_pt / 72.0) * 1.24)
    add_textbox(slide, ix, cur_y + t_h / 2.0, iw, t_h, title, font_size=t_pt, color=tc, bold=True, align=PP_ALIGN.LEFT, anchor_left=True)
    cur_y += t_h + 0.04
    if subtitle:
        add_textbox(slide, ix, cur_y + 0.10, iw, 0.20, subtitle, font_size=scale["body"], color=sc, bold=False, align=PP_ALIGN.LEFT, anchor_left=True, alpha=0.92)
        cur_y += 0.24
    div_y = cur_y + 0.04
    add_polyline(slide, [(ix, div_y), (ix + iw, div_y)], "FFFFFF" if is_focal else theme["rim_mid"], 0.65, 0.35)
    return sh, (ix, div_y + 0.10, iw, max(0.15, yy + hh - (div_y + 0.10) - 0.14))


def draw_strategy_house_roof(
    slide, cx, y_top, w, h, title, theme,
    subtitle="", en_eyebrow="", style="focal", peak_ratio=0.34, density="standard", title_size=None,
):
    """
    Archetype 22 — Sleek Executive 2.5D Architectural Crown / Pediment Roof for Strategy Houses:
    Replaces chunky default triangles with a dignified shallow chamfered architectural crown,
    specular roof-ridge catchlight, and enlarged focal strategic claim. Pairs cleanly above
    translucent glass pillars and draw_3face_plinth(...).
    Returns y_bot = y_top + h.
    """
    scale = TYPE_SCALES.get(density, TYPE_SCALES["standard"])
    is_dark = theme["mode"] == "dark"
    is_focal = (style == "focal")
    t_pt = title_size if title_size is not None else (scale["focal"] if is_focal else scale["h2"])
    x_l, x_r = cx - w / 2.0, cx + w / 2.0
    y_eave = y_top + h * peak_ratio
    y_bot = y_top + h
    pts = [(cx, y_top), (x_r, y_eave), (x_r, y_bot), (x_l, y_bot), (x_l, y_eave)]

    if is_focal:
        if is_dark:
            draw_decoupled_bloom(slide, cx, y_top + h * 0.55, w * 1.06, h * 1.65, theme["focal_glow"], peak_alpha=0.32)
        else:
            sh_bg = add_polygon(slide, [(px, py + 0.06) for px, py in pts], fill_color=theme["focal_glow"], fill_alpha=0.20)
            set_soft_edge(sh_bg, rad_pt=14)
        add_polygon(
            slide, pts,
            fill_grad=[(0.0, theme["focal_hi"], 0.98), (0.45, theme["focal_mid"], 1.0), (1.0, theme["focal_deep"], 1.0)],
            fill_angle=90,
            stroke_grad=[(0.0, "FFFFFF", 0.98), (0.55, theme["focal_rim"], 0.80), (1.0, theme["focal_mid"], 0.35)],
            stroke_w=1.65, stroke_angle=90,
        )
        # Blazing roof-ridge specular catchlight
        add_polyline(
            slide, [(x_l + 0.15, y_eave), (cx, y_top), (x_r - 0.15, y_eave)], width_pt=2.1,
            grad_stroke=[(0.0, theme["focal_rim"], 0.15), (0.5, "FFFFFF", 1.0), (1.0, theme["focal_rim"], 0.15)],
            grad_angle=0,
        )
        tc, sub_c, en_c = theme["focal_text"], theme["focal_text"], theme["focal_rim"]
    else:
        if is_dark:
            add_polygon(
                slide, pts,
                fill_grad=[(0.0, theme["surface_top"], 0.78), (1.0, theme["surface_bot"], 0.58)],
                fill_angle=90,
                stroke_grad=[(0.0, theme["rim_bright"], 0.90), (1.0, theme["rim_rear"], 0.25)],
                stroke_w=1.15, stroke_angle=90,
            )
            add_polyline(slide, [(x_l + 0.15, y_eave), (cx, y_top), (x_r - 0.15, y_eave)], width_pt=1.5, grad_stroke=[(0.0, theme["rim_mid"], 0.15), (0.5, theme["rim_bright"], 0.95), (1.0, theme["rim_mid"], 0.15)], grad_angle=0)
        else:
            sh_bg = add_polygon(slide, [(px, py + 0.05) for px, py in pts], fill_color=theme["shadow"], fill_alpha=0.14)
            set_soft_edge(sh_bg, rad_pt=10)
            add_polygon(
                slide, pts,
                fill_grad=[(0.0, "FFFFFF", 0.99), (1.0, theme["surface_mid"], 0.95)],
                fill_angle=90, stroke_color=theme["rim_mid"], stroke_w=1.0, stroke_alpha=0.55,
            )
        tc, sub_c, en_c = theme["text_title"], theme["text_body"], theme["text_en"]

    # Cleanly centered text stack inside the lower rectangular body of the crown
    # Pure Chinese by default; optional auxiliary English sits strictly BELOW Chinese at whisper-small 6.0pt
    body_cy = (y_eave + y_bot) / 2.0 - 0.04
    t_h = max(0.36, (t_pt / 72.0) * 1.22)
    add_textbox(slide, cx, body_cy - (0.10 if (subtitle or en_eyebrow) else 0.0), w * 0.86, t_h, title, font_size=t_pt, color=tc, bold=True)
    if subtitle:
        add_textbox(slide, cx, y_bot - (0.28 if en_eyebrow else 0.23), w * 0.82, 0.22, subtitle, font_size=scale["body"] + 0.5, color=sub_c, bold=False, alpha=0.92)
    if en_eyebrow:
        add_textbox(slide, cx, y_bot - 0.11, w * 0.72, 0.13, en_eyebrow, font_size=min(6.0, scale["micro"]), color=en_c, bold=False, letter_spacing=75, alpha=0.70)
    return y_bot


# ---------------------------------------------------------------------------
# Anti-Box-Nesting Hairline Grouping & Tabular Metric Primitives
# (Replaces Level-3 nested rounded boxes with whitespace + 0.5pt hairlines
# and right-aligned tabular lining figures for executive spec precision.)
# ---------------------------------------------------------------------------
def draw_hairline_group_list(
    slide, x, y, w, items, theme,
    density="standard", row_h=None, show_dividers=True,
    accent_dots=False, label_color=None, value_color=None,
    mono_values=False, divider_alpha=None,
):
    """
    Render Level-3 items inside a card/zone WITHOUT nested boxes or drop shadows:
    - Enforces a single left alignment axis, strict two-weight discipline (Regular body),
      and crisp 0.5pt hairline dividers + breathing whitespace.
    - Each item may be:
        * str: single left-aligned capability/bullet row
        * (label, value): left-aligned Chinese label + right-aligned tabular metric or concise spec
    Returns bottom Y coordinate.
    """
    if not items:
        return y
    scale = TYPE_SCALES.get(density, TYPE_SCALES["standard"])
    b_pt = scale["body"]
    is_dark = theme["mode"] == "dark"
    rh = row_h if row_h is not None else max(0.28, (b_pt / 72.0) * 1.95)
    div_a = divider_alpha if divider_alpha is not None else (0.18 if is_dark else 0.24)
    div_c = theme["rim_mid"] if is_dark else theme["line"]
    lc = label_color or theme["text_body"]
    vc = value_color or (theme["text_h3"] if is_dark else theme["text_title"])
    v_font = MONO_FONT if mono_values else TABULAR_FONT

    cur_y = y
    dot_pad = 0.14 if accent_dots else 0.0
    for idx, item in enumerate(items):
        cy = cur_y + rh / 2.0
        if accent_dots:
            dot_c = "FFFFFF" if (label_color == theme.get("focal_text")) else (theme["primary_bright"] if is_dark else theme["primary"])
            d = add_oval(slide, x + 0.04, cy, 0.055, 0.055)
            set_solid_fill(d, dot_c, 0.90)

        if isinstance(item, (tuple, list)) and len(item) >= 2:
            lbl, val = str(item[0]), str(item[1])
            val_w = max(0.75, min(w * 0.42, len(val) * (b_pt / 72.0) * 0.72 + 0.24))
            lbl_w = max(0.50, w - dot_pad - val_w - 0.10)
            add_textbox(
                slide, x + dot_pad, cy, lbl_w, rh - 0.04, lbl,
                font_size=b_pt, color=lc, bold=False, align=PP_ALIGN.LEFT,
                anchor_left=True, line_spacing=1.30,
            )
            add_textbox(
                slide, x + w, cy, val_w, rh - 0.04, val,
                font_size=b_pt + 0.3, color=vc, bold=True, align=PP_ALIGN.RIGHT,
                font_name=v_font, ea_font_name=DEFAULT_FONT, anchor_right=True,
            )
        else:
            lbl = str(item)
            add_textbox(
                slide, x + dot_pad, cy, w - dot_pad, rh - 0.04, lbl,
                font_size=b_pt, color=lc, bold=False, align=PP_ALIGN.LEFT,
                anchor_left=True, word_wrap=(len(lbl) > 22), line_spacing=1.32,
            )

        cur_y += rh
        if show_dividers and idx < len(items) - 1:
            add_polyline(
                slide, [(x, cur_y), (x + w, cur_y)],
                stroke_color=div_c, width_pt=0.50, alpha=div_a,
            )
    return cur_y


def draw_metric_rows(
    slide, x, y, w, rows, theme,
    density="standard", row_h=None, highlight_index=None, mono=False,
):
    """
    Executive right-aligned tabular numeral comparison block (Rule #8 + Rule #11):
    Left-aligned Chinese metric labels + right-aligned tabular lining figures (DIN Alternate / Menlo)
    separated by subtle 0.5pt hairlines, with optional single-row focal highlight.
    rows: list of (label, metric_str) tuples. Returns bottom Y coordinate.
    """
    if not rows:
        return y
    scale = TYPE_SCALES.get(density, TYPE_SCALES["standard"])
    b_pt = scale["body"]
    is_dark = theme["mode"] == "dark"
    rh = row_h if row_h is not None else max(0.32, (b_pt / 72.0) * 2.25)
    div_c = theme["rim_mid"] if is_dark else theme["line"]
    div_a = 0.20 if is_dark else 0.26
    num_font = MONO_FONT if mono else TABULAR_FONT

    cur_y = y
    for idx, (lbl, val) in enumerate(rows):
        cy = cur_y + rh / 2.0
        is_hi = (highlight_index is not None and idx == highlight_index)
        if is_hi:
            bw_hi = w + 0.18
            bh_hi = max(0.24, rh - 0.04)
            band = add_round_rect(slide, x + w / 2.0, cy, bw_hi, bh_hi, radius=cap_corner_radius(bw_hi, bh_hi, 0.20, max_in=0.07))
            set_solid_fill(band, theme["focal_mid"], 0.14 if is_dark else 0.09)
            set_line(band, theme["focal_hi"] if is_dark else theme["focal_mid"], 0.65, 0.48)

        val_w = max(0.85, min(w * 0.46, len(str(val)) * ((b_pt + 1.5) / 72.0) * 0.72 + 0.28))
        lbl_w = max(0.55, w - val_w - 0.12)
        lbl_c = theme["text_title"] if is_hi else theme["text_body"]
        val_c = (theme["focal_hi"] if is_dark else theme["focal_mid"]) if is_hi else (theme["text_title"] if is_dark else theme["text_h3"])
        add_textbox(
            slide, x, cy, lbl_w, rh - 0.04, str(lbl),
            font_size=b_pt + (0.5 if is_hi else 0.0), color=lbl_c, bold=is_hi,
            align=PP_ALIGN.LEFT, anchor_left=True,
        )
        add_textbox(
            slide, x + w, cy, val_w, rh - 0.04, str(val),
            font_size=b_pt + (1.3 if is_hi else 0.7), color=val_c, bold=True,
            align=PP_ALIGN.RIGHT, font_name=num_font, ea_font_name=DEFAULT_FONT, anchor_right=True,
        )
        cur_y += rh
        next_is_hi = (highlight_index is not None and (idx + 1) == highlight_index)
        if idx < len(rows) - 1 and (not is_hi) and (not next_is_hi):
            add_polyline(
                slide, [(x, cur_y), (x + w, cur_y)],
                stroke_color=div_c, width_pt=0.50, alpha=div_a,
            )
    return cur_y
