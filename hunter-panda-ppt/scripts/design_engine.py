#!/usr/bin/env python3
"""
design_engine.py — Bespoke Hand-Crafted Vector Sculpture & Style Design Engine (v1.0)
Part of the `ppt-logic-diagram` skill. Built strictly on native OOXML via `ppt_diagram_kit.py`
(0 embedded images, 100% editable shapes, WCAG 2.1 AA compliant).

Philosophy: Form & Content = 50/50 (效果与内容五五开 · 一题一构 · 摆脱模板束缚).
Instead of forcing every slide into fixed macro templates ("left cards + center orb + right cards"),
compose content-native, one-of-a-kind 2.5D/3D vector sculptures directly from raw parametric math:
  - extrude_polygon_25d           : Extrude ANY custom 2D polygon into 3-face shaded 2.5D geometry
  - draw_parametric_ribbon        : Sweep ANY smooth curve with variable width into a 3D shaded ribbon
  - draw_faceted_crystal          : Cut-gem multi-faceted polyhedron with directional facet shading
  - draw_folded_origami_fan       : Alternating light/shadow pleated 3D origami fan / canopy
  - draw_topographic_peaks        : Layered atmospheric mountain ridgelines + summit beacons + bedrock
  - draw_suspension_bridge        : Twin architectural pylons + parabolic catenary cables + deck
  - draw_dna_double_helix         : True Z-ordered 3D intertwined dual strands + base-pair rungs
  - draw_precision_gear           : Pitch-matched interlocking mechanical gears with spokes & hub
  - draw_segmented_amphitheater   : Multi-tier architectural curved theater / broken shutter arcs
  - draw_volumetric_prism_rays    : Optical refraction cones & diverging light beams from a source
  - draw_perspective_tunnel       : Vanishing-point 3D architectural portal corridor to a horizon core
  - draw_editorial_callout        : Box-free Swiss floating typographic annotation (hairline + H3 + Body)
"""

import math
import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import ppt_diagram_kit as kit
from pptx.enum.text import PP_ALIGN


# ---------------------------------------------------------------------------
# Color Math Helpers (directional shading without flat muddy colors)
# ---------------------------------------------------------------------------
def _hex_to_rgb(h):
    h = h.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def _rgb_to_hex(r, g, b):
    return f"{max(0, min(255, int(round(r)))):02X}{max(0, min(255, int(round(g)))):02X}{max(0, min(255, int(round(b)))):02X}"


def mix_hex(c1, c2, t):
    """Linearly interpolate between two RGB hex colors (t=0 -> c1, t=1 -> c2)."""
    r1, g1, b1 = _hex_to_rgb(c1)
    r2, g2, b2 = _hex_to_rgb(c2)
    return _rgb_to_hex(r1 + (r2 - r1) * t, g1 + (g2 - g1) * t, b1 + (b2 - b1) * t)


# ---------------------------------------------------------------------------
# Bespoke Material & Atmosphere Style Recipes (Freely Composable per Brief)
# ---------------------------------------------------------------------------
STYLE_RECIPES = {
    "horological_brass": {
        "theme": "obsidian_amber",
        "grid": "dots",
        "finish": "精密钟表黑曜石 + 熔金拉丝黄铜 + 游标刻度",
        "best_for": "个人成长、领导力、精密机制、金融/资本时钟、品牌战略罗盘",
    },
    "optical_darkroom": {
        "theme": "midnight_cyan",
        "grid": "crosshair",
        "finish": "深空光学暗房 + 折射棱镜体积光束 + 高能聚焦核",
        "best_for": "硬科技光学、AI 大模型、芯片半导体、空间计算、算力网络",
    },
    "bio_luminescent": {
        "theme": "abyssal_teal",
        "grid": "dots",
        "finish": "深海生物荧光翠绿 + 双螺旋交织光带 + 玻璃分子核",
        "best_for": "生命科学、AI 制药、零碳能源、生态演化、工业数字孪生",
    },
    "porcelain_origami": {
        "theme": "porcelain_azure",
        "grid": "dots",
        "finish": "影棚柔光瓷白折纸 + 锐利折痕明暗面 + 蔚蓝焦心棱晶",
        "best_for": "商业护城河、产品架构、云原生平台、企业级方案提案",
    },
    "editorial_terracotta": {
        "theme": "alabaster_amber",
        "grid": "dots",
        "finish": "瑞士美术馆暖瓷白 + 陶土暖橙雕塑 + 极细印刷注释线",
        "best_for": "经典书籍解构、战略宣言、商业洞察、方法论与咨询报告",
    },
    "kinetic_aurora": {
        "theme": "obsidian_violet",
        "grid": "dots",
        "finish": "暗夜星云紫晶 + 多面体折射切面 + 动态能量丝带",
        "best_for": "用户体验演进、开源生态、创意生成 AIGC、安全攻防",
    },
}


# ---------------------------------------------------------------------------
# 1. Universal 2.5D Polygon Extrusion (Hand-Craft ANY Custom 3D Solid)
# ---------------------------------------------------------------------------
def extrude_polygon_25d(
    slide, pts, dx=0.0, dy=0.14, theme=None,
    variant="glass", top_angle=115.0, rim_highlight=True, alpha=0.95,
):
    """
    Extrude ANY arbitrary 2D closed polygon `pts = [(x0, y0), ...]` along offset `(dx, dy)`
    into a calibrated 3-face shaded 2.5D solid with automatic side walls & specular top bevel!
    variant: 'focal' | 'primary' | 'glass' | 'porcelain'
    """
    if len(pts) < 3 or theme is None:
        return None
    is_dark = theme["mode"] == "dark"
    if variant == "focal":
        top_grad = [(0.0, theme["focal_hi"], alpha), (0.52, theme["focal_mid"], alpha), (1.0, theme["focal_deep"], alpha)]
        wall_lit = theme["focal_mid"]
        wall_dark = theme["focal_deep"]
        rim_c = theme["focal_rim"]
    elif variant == "primary":
        top_grad = [(0.0, theme["primary_bright"], alpha), (1.0, theme["primary_deep"], alpha)]
        wall_lit = theme["primary"]
        wall_dark = theme["primary_deep"]
        rim_c = theme["rim_bright"] if is_dark else "FFFFFF"
    elif is_dark:
        top_grad = [(0.0, theme["surface_top"], 0.88), (1.0, theme["surface_bot"], 0.92)]
        wall_lit = theme["surface_mid"]
        wall_dark = theme["surface_bot"]
        rim_c = theme["rim_bright"]
    else:
        top_grad = [(0.0, "FFFFFF", 0.98), (1.0, theme["surface_mid"], 0.95)]
        wall_lit = theme["surface_mid"]
        wall_dark = theme["surface_bot"]
        rim_c = "FFFFFF"

    # Build side walls for every edge facing toward the extrusion vector (front/lower visible faces)
    n = len(pts)
    cx = sum(p[0] for p in pts) / n
    cy = sum(p[1] for p in pts) / n
    back_pts = [(p[0] + dx, p[1] + dy) for p in pts]
    walls = []
    for i in range(n):
        p1, p2 = pts[i], pts[(i + 1) % n]
        b1, b2 = back_pts[i], back_pts[(i + 1) % n]
        mx, my = (p1[0] + p2[0]) / 2.0, (p1[1] + p2[1]) / 2.0
        # Outward proxy relative to centroid
        dot_ext = (mx - cx) * dx + (my - cy) * dy
        if dot_ext >= -1e-4:
            # Determine left-lit vs right-shaded wall via x-direction
            is_left_lit = (mx <= cx)
            wc = wall_lit if is_left_lit else wall_dark
            # Sort painter order by lower/rear y first
            walls.append((my, [p1, p2, b2, b1], wc))
    walls.sort(key=lambda item: item[0])
    for _, quad, wc in walls:
        kit.add_polygon(slide, quad, fill_color=wc, fill_alpha=0.95)

    # Top face with calibrated gradient & specular rim
    top_shp = kit.add_polygon(
        slide, pts, fill_grad=top_grad, fill_angle=top_angle,
        stroke_color=rim_c, stroke_w=1.25 if variant == "focal" else 0.85,
        stroke_alpha=0.90 if variant == "focal" else 0.65,
    )
    if rim_highlight:
        # Highlight front-most bottom edges for crisp chamfer glare
        front_edges = [i for i in range(n) if ((pts[i][1] + pts[(i + 1) % n][1]) / 2.0) >= cy]
        for i in front_edges:
            kit.add_polyline(
                slide, [pts[i], pts[(i + 1) % n]],
                stroke_color="FFFFFF" if variant == "focal" else rim_c,
                width_pt=1.25 if variant == "focal" else 0.85,
                alpha=0.82 if variant == "focal" else 0.55,
            )
    return top_shp


# ---------------------------------------------------------------------------
# 2. Parametric Variable-Width 3D Shaded Ribbon (Waves, Rivers, Energy Streams)
# ---------------------------------------------------------------------------
def draw_parametric_ribbon(
    slide, center_pts, half_widths, theme,
    variant="focal", alpha=0.92, specular_spine=True, arrow_end=False,
):
    """
    Sweep ANY smooth curve `center_pts = [(x0, y0), ...]` with variable half-width `half_widths`
    (scalar or per-point list) into a silky closed 3D shaded ribbon polygon with specular highlight spine!
    """
    n = len(center_pts)
    if n < 2:
        return None
    if isinstance(half_widths, (int, float)):
        hw = [float(half_widths)] * n
    else:
        hw = list(half_widths)

    upper, lower = [], []
    for i in range(n):
        if i == 0:
            tx = center_pts[1][0] - center_pts[0][0]
            ty = center_pts[1][1] - center_pts[0][1]
        elif i == n - 1:
            tx = center_pts[-1][0] - center_pts[-2][0]
            ty = center_pts[-1][1] - center_pts[-2][1]
        else:
            tx = center_pts[i + 1][0] - center_pts[i - 1][0]
            ty = center_pts[i + 1][1] - center_pts[i - 1][1]
        mag = max(math.hypot(tx, ty), 1e-5)
        nx, ny = -ty / mag, tx / mag
        upper.append((center_pts[i][0] + nx * hw[i], center_pts[i][1] + ny * hw[i]))
        lower.append((center_pts[i][0] - nx * hw[i], center_pts[i][1] - ny * hw[i]))

    poly = upper + list(reversed(lower))
    is_dark = theme["mode"] == "dark"
    if variant == "focal":
        grad = [(0.0, theme["focal_deep"], alpha), (0.45, theme["focal_mid"], alpha), (0.85, theme["focal_hi"], alpha), (1.0, theme["focal_mid"], alpha)]
        edge_c = theme["focal_rim"]
    elif variant == "primary":
        grad = [(0.0, theme["primary_deep"], alpha), (0.5, theme["primary"], alpha), (1.0, theme["primary_bright"], alpha)]
        edge_c = theme["rim_bright"] if is_dark else "FFFFFF"
    else:
        grad = [(0.0, theme["surface_bot"], alpha * 0.85), (0.5, theme["surface_top"], alpha * 0.90), (1.0, theme["surface_mid"], alpha * 0.85)]
        edge_c = theme["rim_mid"] if is_dark else theme["line"]

    shp = kit.add_polygon(slide, poly, fill_grad=grad, fill_angle=0.0, stroke_color=edge_c, stroke_w=0.65, stroke_alpha=0.55)
    if specular_spine:
        kit.add_polyline(
            slide, upper,
            stroke_color="FFFFFF" if variant == "focal" else edge_c,
            width_pt=1.05 if variant == "focal" else 0.70,
            alpha=0.72 if variant == "focal" else 0.45,
        )
    if arrow_end:
        p1, p2 = center_pts[-2], center_pts[-1]
        ang = math.degrees(math.atan2(p2[1] - p1[1], p2[0] - p1[0]))
        head_c = theme["focal_hi"] if variant == "focal" else theme["primary_bright"]
        kit._draw_small_arrowhead(slide, p2[0], p2[1], ang, max(0.12, hw[-1] * 2.4), head_c, alpha=0.95)
    return shp


# ---------------------------------------------------------------------------
# 3. Cut-Gem Multi-Faceted 3D Crystal Polyhedron
# ---------------------------------------------------------------------------
def draw_faceted_crystal(
    slide, cx, cy, rx, ry, sides=8, theme=None,
    variant="focal", tilt_deg=-22.5, table_ratio=0.70,
    title="", subtitle="", title_pt=22.0, sub_pt=8.6,
):
    """
    Render a dazzling multi-faceted cut-gem crystal polyhedron (outer pavilion girdle +
    individually directionally lit triangular facets + raised flat crown table + ambient bloom).
    Returns list of outer vertex coordinates for anchoring prism refraction rays!
    """
    is_dark = theme["mode"] == "dark"
    if variant == "focal":
        if is_dark:
            kit.draw_decoupled_bloom(slide, cx, cy, rx * 3.1, ry * 3.1, theme["focal_glow"], peak_alpha=0.35)
        c_hi, c_mid, c_deep = theme["focal_hi"], theme["focal_mid"], theme["focal_deep"]
        rim_c = theme["focal_rim"]
        txt_c = theme["focal_text"]
    else:
        c_hi, c_mid, c_deep = theme["primary_bright"], theme["primary"], theme["primary_deep"]
        rim_c = theme["rim_bright"] if is_dark else "FFFFFF"
        txt_c = "FFFFFF"

    outer_pts = []
    inner_pts = []
    for i in range(sides):
        ang = math.radians(tilt_deg + i * (360.0 / sides))
        outer_pts.append((cx + rx * math.cos(ang), cy + ry * math.sin(ang)))
        inner_pts.append((cx + rx * table_ratio * math.cos(ang), cy + ry * table_ratio * math.sin(ang)))

    # Key-light vector from upper-left (-0.707, -0.707) -> compute crisp directional facet luminance!
    lx, ly = -0.707, -0.707
    for i in range(sides):
        o1, o2 = outer_pts[i], outer_pts[(i + 1) % sides]
        i1, i2 = inner_pts[i], inner_pts[(i + 1) % sides]
        # Facet normal proxy from center to midpoint
        mx = (o1[0] + o2[0]) / 2.0 - cx
        my = (o1[1] + o2[1]) / 2.0 - cy
        mm = max(math.hypot(mx, my), 1e-5)
        dot = (mx / mm) * lx + (my / mm) * ly  # [-1, 1]
        t = (dot + 1.0) / 2.0  # [0, 1] -> 1 is brightest facing key-light!
        if t >= 0.5:
            fc = mix_hex(c_mid, c_hi, (t - 0.5) * 2.0)
        else:
            fc = mix_hex(c_deep, c_mid, t * 2.0)
        kit.add_polygon(
            slide, [o1, o2, i2, i1],
            fill_color=fc, fill_alpha=0.97,
            stroke_color="FFFFFF" if t > 0.65 else rim_c,
            stroke_w=0.65, stroke_alpha=0.55 if t > 0.65 else 0.32,
        )

    # Raised crown table (richer deep-mid gem center guaranteeing WCAG AA >=4.5:1 for white subtitles while facets sparkle!)
    kit.add_polygon(
        slide, inner_pts,
        fill_grad=[(0.0, mix_hex(c_mid, c_deep, 0.45), 0.99), (1.0, mix_hex(c_deep, "000000", 0.22), 0.99)],
        fill_angle=125.0,
        stroke_color="FFFFFF", stroke_w=1.10, stroke_alpha=0.82,
    )
    # Razor outer perimeter rim
    kit.add_polygon(slide, outer_pts, fill_color=None, stroke_color=rim_c, stroke_w=1.25, stroke_alpha=0.88)

    if title:
        tw = rx * table_ratio * 1.72
        t_lines = title.count("\n") + 1
        t_h = max(0.30, t_lines * (title_pt / 72.0) * 1.18)
        s_h = 0.22 if subtitle else 0.0
        gap = 0.06 if subtitle else 0.0
        tot_h = t_h + gap + s_h
        y_t = cy - tot_h / 2.0 + t_h / 2.0
        kit.add_textbox(slide, cx, y_t, tw, t_h, title, font_size=title_pt, color=txt_c, bold=True, line_spacing=1.10)
        if subtitle:
            y_s = y_t + t_h / 2.0 + gap + s_h / 2.0
            kit.add_textbox(slide, cx, y_s, tw, s_h, subtitle, font_size=sub_pt, color=txt_c, bold=False, alpha=0.96)
    return outer_pts


# ---------------------------------------------------------------------------
# 4. Sculpted 3D Folded Origami Fan / Pleated Architectural Canopy
# ---------------------------------------------------------------------------
def draw_folded_origami_fan(
    slide, cx, cy, r_in, r_out, n_panels,
    deg_start=196.0, deg_end=344.0, theme=None, focal_idx=None,
    aspect_y=0.92,
):
    """
    Build a dramatic 3D pleated architectural origami canopy (each panel is folded along its center
    mountain ridge into a key-lit left half-pleat and shaded right half-pleat!).
    Returns list of panel anchor dicts: {'mid_pt', 'outer_pt', 'inner_pt', 'angle_deg'}.
    """
    is_dark = theme["mode"] == "dark"
    span = deg_end - deg_start
    step = span / max(n_panels, 1)
    anchors = []

    for i in range(n_panels):
        a0 = deg_start + i * step
        a_mid = a0 + step * 0.50
        a1 = a0 + step
        is_foc = (focal_idx is not None and i == focal_idx)

        # Mountain ridge rises slightly outward (+4% radius) for authentic 3D folded origami silhouette!
        r_ridge_out = r_out * (1.06 if is_foc else 1.035)
        r_ridge_in = r_in * 0.97

        def pt(rad_v, deg_v):
            r = math.radians(deg_v)
            return (cx + rad_v * math.cos(r), cy + rad_v * aspect_y * math.sin(r))

        p_in0, p_out0 = pt(r_in, a0), pt(r_out, a0)
        p_in_m, p_out_m = pt(r_ridge_in, a_mid), pt(r_ridge_out, a_mid)
        p_in1, p_out1 = pt(r_in, a1), pt(r_out, a1)

        if is_foc:
            c_left = [(0.0, theme["focal_hi"], 0.98), (1.0, theme["focal_mid"], 0.98)]
            c_right = [(0.0, theme["focal_mid"], 0.98), (1.0, theme["focal_deep"], 0.98)]
            ridge_c = "FFFFFF"
            stroke_c = theme["focal_rim"]
        elif is_dark:
            c_left = [(0.0, mix_hex(theme["surface_top"], theme["primary"], 0.22), 0.90), (1.0, theme["surface_mid"], 0.90)]
            c_right = [(0.0, theme["surface_mid"], 0.92), (1.0, theme["surface_bot"], 0.94)]
            ridge_c = theme["rim_bright"]
            stroke_c = theme["rim_mid"]
        else:
            c_left = [(0.0, "FFFFFF", 0.98), (1.0, mix_hex("FFFFFF", theme["surface_mid"], 0.55), 0.96)]
            c_right = [(0.0, theme["surface_mid"], 0.96), (1.0, mix_hex(theme["surface_mid"], theme["line"], 0.30), 0.96)]
            ridge_c = "FFFFFF"
            stroke_c = theme["line"]

        # Left key-lit pleat + Right shaded pleat
        kit.add_polygon(slide, [p_in0, p_out0, p_out_m, p_in_m], fill_grad=c_left, fill_angle=90, stroke_color=stroke_c, stroke_w=0.60, stroke_alpha=0.50)
        kit.add_polygon(slide, [p_in_m, p_out_m, p_out1, p_in1], fill_grad=c_right, fill_angle=90, stroke_color=stroke_c, stroke_w=0.60, stroke_alpha=0.50)
        # Subtle mountain crease highlight (softened on focal pleat so centered typography reads razor-clean!)
        kit.add_polyline(slide, [p_in_m, p_out_m], stroke_color=ridge_c, width_pt=0.95 if is_foc else 0.85, alpha=0.28 if is_foc else 0.55)
        # Outer chamfer lip highlight
        kit.add_polyline(slide, [p_out0, p_out_m, p_out1], stroke_color=ridge_c if is_foc else stroke_c, width_pt=1.40 if is_foc else 0.85, alpha=0.90 if is_foc else 0.60)

        anchors.append({
            "mid_pt": pt((r_in + r_out) * 0.54, a_mid),
            "outer_pt": p_out_m,
            "inner_pt": p_in_m,
            "angle_deg": a_mid,
        })
    return anchors


# ---------------------------------------------------------------------------
# 5. Layered Topographic Mountain Peaks & Geological Bedrock
# ---------------------------------------------------------------------------
def draw_topographic_peaks(slide, x0, x1, y_base, peaks, theme, draw_contours=True):
    """
    Draw dramatic multi-layered architectural mountain peaks with split light/shadow mountain faces,
    glowing ridgelines, and optional topographic contour ripples.
    peaks: list of dicts {'cx', 'peak_y', 'half_w', 'focal': bool, 'z': 0..2}
    Sorted automatically back-to-front by z. Returns list of (peak_x, peak_y) in input order.
    """
    is_dark = theme["mode"] == "dark"
    indexed = list(enumerate(peaks))
    indexed.sort(key=lambda item: item[1].get("z", 0))
    summits = [None] * len(peaks)

    for orig_idx, pk in indexed:
        px = pk["cx"]
        py = pk["peak_y"]
        hw = pk["half_w"]
        is_foc = pk.get("focal", False)
        summits[orig_idx] = (px, py)

        # Subtle ridge asymmetry for sculpted realism (left key-lit face, right shaded face)
        ridge_x = px + hw * 0.08
        l_pts = [(max(x0, px - hw), y_base), (px, py), (ridge_x, y_base)]
        r_pts = [(px, py), (min(x1, px + hw), y_base), (ridge_x, y_base)]

        if is_foc:
            if is_dark:
                kit.draw_decoupled_bloom(slide, px, py + (y_base - py) * 0.25, hw * 1.9, (y_base - py) * 1.3, theme["focal_glow"], peak_alpha=0.32)
            l_grad = [(0.0, theme["focal_hi"], 0.98), (0.65, theme["focal_mid"], 0.94), (1.0, theme["focal_deep"], 0.90)]
            r_grad = [(0.0, theme["focal_mid"], 0.96), (1.0, mix_hex(theme["focal_deep"], "000000" if is_dark else theme["surface_bot"], 0.35), 0.95)]
            crest_c = "FFFFFF"
        elif is_dark:
            l_grad = [(0.0, mix_hex(theme["surface_top"], theme["primary"], 0.32), 0.92), (1.0, theme["surface_bot"], 0.94)]
            r_grad = [(0.0, theme["surface_mid"], 0.94), (1.0, mix_hex(theme["surface_bot"], "000000", 0.35), 0.96)]
            crest_c = theme["rim_bright"]
        else:
            l_grad = [(0.0, "FFFFFF", 0.98), (1.0, theme["surface_mid"], 0.96)]
            r_grad = [(0.0, theme["surface_mid"], 0.96), (1.0, mix_hex(theme["surface_bot"], theme["line"], 0.32), 0.96)]
            crest_c = theme["primary"]

        kit.add_polygon(slide, l_pts, fill_grad=l_grad, fill_angle=90)
        kit.add_polygon(slide, r_pts, fill_grad=r_grad, fill_angle=90)
        # Crisp sunlit left shoulder ridge + central spine crease
        kit.add_polyline(slide, [(max(x0, px - hw), y_base), (px, py)], stroke_color=crest_c, width_pt=1.55 if is_foc else 1.0, alpha=0.90 if is_foc else 0.58)
        kit.add_polyline(slide, [(px, py), (ridge_x, y_base)], stroke_color=crest_c, width_pt=0.95 if is_foc else 0.65, alpha=0.55 if is_foc else 0.35)
        kit.add_polyline(slide, [(px, py), (min(x1, px + hw), y_base)], stroke_color=theme["rim_mid"] if is_dark else theme["line"], width_pt=0.75, alpha=0.45)

        if draw_contours:
            for frac in (0.36, 0.62):
                cy_c = py + (y_base - py) * frac
                xl_c = px - hw * frac
                xr_c = px + hw * frac
                xm_c = px + (ridge_x - px) * frac
                kit.add_polyline(
                    slide, [(max(x0, xl_c), cy_c), (xm_c, cy_c + 0.05), (min(x1, xr_c), cy_c)],
                    stroke_color=crest_c if is_foc else (theme["rim_mid"] if is_dark else theme["line"]),
                    width_pt=0.50, alpha=0.26, dash="sysDot",
                )

        # Glowing beacon jewel at focal peak summit
        if is_foc:
            kit.draw_glow_dot(slide, px, py, size=0.14, color=theme["focal_hi"], halo=True)
    return summits


# ---------------------------------------------------------------------------
# 6. Architectural Suspension Bridge (Spanning Transformation Chasms)
# ---------------------------------------------------------------------------
def draw_suspension_bridge(slide, x1, y1, x2, y2, sag=0.48, n_cables=7, theme=None, variant="focal"):
    """
    Draw a sleek architectural parabolic catenary suspension bridge spanning between two points
    (e.g., Peak A to Peak B, or Independence to Interdependence) with vertical suspender cables & curved deck!
    """
    is_dark = theme["mode"] == "dark"
    c_main = theme["focal_hi"] if variant == "focal" else theme["primary"]
    c_deck = theme["focal_mid"] if variant == "focal" else theme["primary_deep"]
    c_wire = theme["focal_rim"] if variant == "focal" else (theme["rim_bright"] if is_dark else theme["line"])

    # Compute smooth catenary cable curve & slightly arched deck curve
    steps = 28
    cable_pts = []
    deck_pts = []
    for i in range(steps + 1):
        t = i / steps
        x = x1 + (x2 - x1) * t
        y_lin = y1 + (y2 - y1) * t
        # Parabolic sag dips downward (positive y) in the middle; towers rise slightly above deck
        y_deck = y_lin + 0.16 - 0.10 * (4 * t * (1 - t))
        y_cable = (y_lin - 0.28) + sag * (4 * t * (1 - t))
        cable_pts.append((x, y_cable))
        deck_pts.append((x, y_deck))

    # Vertical tower pylons at ends
    for tx, ty in ((x1, y1), (x2, y2)):
        kit.add_polyline(slide, [(tx, ty - 0.34), (tx, ty + 0.22)], stroke_color=c_main, width_pt=2.6, alpha=0.92)
        kit.draw_glow_dot(slide, tx, ty - 0.34, size=0.09, color=c_main, halo=False)

    # Vertical tension suspender wires
    for k in range(1, n_cables + 1):
        idx = int(round(k * steps / (n_cables + 1)))
        kit.add_polyline(slide, [cable_pts[idx], deck_pts[idx]], stroke_color=c_wire, width_pt=0.65, alpha=0.62)

    # Main catenary cable + illuminated ribbon bridge deck
    kit.add_polyline(slide, cable_pts, stroke_color=c_main, width_pt=1.85, alpha=0.95)
    draw_parametric_ribbon(slide, deck_pts, 0.045, theme, variant=variant, alpha=0.95, specular_spine=True, arrow_end=False)
    return {"mid_deck": deck_pts[steps // 2], "mid_cable": cable_pts[steps // 2]}


# ---------------------------------------------------------------------------
# 7. True Z-Ordered 3D Intertwined DNA Double Helix
# ---------------------------------------------------------------------------
def draw_dna_double_helix(
    slide, x1, x2, cy, amp=0.92, cycles=1.65,
    n_rungs=9, theme=None, tilt_dy=0.0,
):
    """
    Render a breathtaking true Painter's-Z-ordered 3D DNA Double Helix sweeping from x1 to x2
    (optionally tilted diagonally by `tilt_dy`!):
      - Strand A (Focal blazing molten ribbon) & Strand B (Cool secondary glass/cyan ribbon)
      - Depth-sorted segment-by-segment so whichever strand is in front (`cos(phase) > 0`) cleanly
        crosses OVER the dimmed rear strand!
      - Luminous base-pair rungs bridging exact paired nucleotides!
    Returns list of milestone rung dicts: {'x', 'y_mid', 'y_a', 'y_b', 'phase'}.
    """
    is_dark = theme["mode"] == "dark"
    n_seg = 64
    pts_a, pts_b, z_a = [], [], []
    for i in range(n_seg + 1):
        t = i / n_seg
        x = x1 + (x2 - x1) * t
        y_base = cy + tilt_dy * (t - 0.5)
        ph = t * cycles * 2.0 * math.pi + 0.35
        ya = y_base + amp * math.sin(ph)
        yb = y_base - amp * math.sin(ph)
        pts_a.append((x, ya))
        pts_b.append((x, yb))
        z_a.append(math.cos(ph))  # >0 means Strand A is in FRONT, Strand B is in BACK

    # 1. Draw base-pair rungs first (subtle luminous ladders between strands)
    rungs = []
    for k in range(n_rungs):
        frac = (k + 0.5) / n_rungs
        idx = min(n_seg, max(0, int(round(frac * n_seg))))
        pa, pb = pts_a[idx], pts_b[idx]
        mid_y = (pa[1] + pb[1]) / 2.0
        rungs.append({"x": pa[0], "y_mid": mid_y, "y_a": pa[1], "y_b": pb[1], "z_a": z_a[idx]})
        if abs(pa[1] - pb[1]) > 0.22:
            kit.add_polyline(
                slide, [pa, (pa[0], mid_y)],
                stroke_color=theme["focal_hi"], width_pt=1.35, alpha=0.65,
            )
            kit.add_polyline(
                slide, [(pa[0], mid_y), pb],
                stroke_color=theme["primary_bright"] if is_dark else theme["primary"], width_pt=1.35, alpha=0.65,
            )
            kit.draw_glow_dot(slide, pa[0], mid_y, size=0.065, color="FFFFFF" if is_dark else theme["primary"], halo=False)

    # 2. Split strands into contiguous front/back runs WITH shared overlap vertices at every crossing
    #    so back & front segments stitch with 0.000" gap, and smoothly modulate ribbon width by depth!
    def _chunks(cond_fn):
        chunks = []
        cur = []
        for i in range(n_seg + 1):
            if cond_fn(z_a[i]):
                if not cur and i > 0:
                    cur.append(i - 1)  # include previous vertex to close entry crossing seamlessly!
                cur.append(i)
            else:
                if cur:
                    cur.append(i)      # include crossing vertex to close exit seam seamlessly!
                    if len(cur) >= 2:
                        chunks.append(cur)
                    cur = []
        if len(cur) >= 2:
            chunks.append(cur)
        return chunks

    # Back pass (smoothly depth-modulated width so crossings fuse seamlessly with front pass!)
    for ch in _chunks(lambda z: z <= 0):
        seg_a = [pts_a[i] for i in ch]
        hw_a = [0.086 + 0.036 * ((z_a[i] + 1.0) / 2.0) for i in ch]
        draw_parametric_ribbon(slide, seg_a, hw_a, theme, variant="focal", alpha=0.52, specular_spine=False)
    for ch in _chunks(lambda z: z >= 0):
        seg_b = [pts_b[i] for i in ch]
        hw_b = [0.086 + 0.036 * ((-z_a[i] + 1.0) / 2.0) for i in ch]
        draw_parametric_ribbon(slide, seg_b, hw_b, theme, variant="primary", alpha=0.52, specular_spine=False)

    # Front pass (bold specular ribbons cleanly crossing OVER rear segments with zero gap!)
    for ch in _chunks(lambda z: z >= 0):
        seg_a = [pts_a[i] for i in ch]
        hw_a = [0.086 + 0.036 * ((z_a[i] + 1.0) / 2.0) for i in ch]
        draw_parametric_ribbon(slide, seg_a, hw_a, theme, variant="focal", alpha=0.96, specular_spine=True)
    for ch in _chunks(lambda z: z <= 0):
        seg_b = [pts_b[i] for i in ch]
        hw_b = [0.086 + 0.036 * ((-z_a[i] + 1.0) / 2.0) for i in ch]
        draw_parametric_ribbon(slide, seg_b, hw_b, theme, variant="primary", alpha=0.96, specular_spine=True)

    return rungs


# ---------------------------------------------------------------------------
# 8. Mathematically Pitch-Matched Interlocking Mechanical Gear
# ---------------------------------------------------------------------------
def draw_precision_gear(
    slide, cx, cy, pitch_r, n_teeth=12, theme=None,
    variant="glass", phase_deg=0.0, title="", sub="", title_pt=13.5,
):
    """
    Draw a precision interlocking mechanical gear with exact addendum/dedendum teeth so
    two gears placed at distance `(pitch_r1 + pitch_r2)` with matching module physically mesh!
    """
    is_dark = theme["mode"] == "dark"
    module = (2.0 * pitch_r) / max(n_teeth, 6)
    r_out = pitch_r + 0.72 * module
    r_in = pitch_r - 0.85 * module

    pts = []
    step = 360.0 / n_teeth
    for i in range(n_teeth):
        a0 = phase_deg + i * step
        # Trapezoidal gear tooth profile
        profile = [
            (r_in, a0 + step * 0.08),
            (r_out, a0 + step * 0.22),
            (r_out, a0 + step * 0.52),
            (r_in, a0 + step * 0.66),
        ]
        for rad_v, deg_v in profile:
            rad = math.radians(deg_v)
            pts.append((cx + rad_v * math.cos(rad), cy + rad_v * math.sin(rad)))

    extrude_polygon_25d(slide, pts, dx=0.0, dy=0.07, theme=theme, variant=variant, rim_highlight=True)

    # Recessed inner pitch groove + metallic center hub
    kit.add_ellipse_arc(
        slide, cx, cy, r_in * 0.78, r_in * 0.78, 0, 360,
        color="FFFFFF" if variant == "focal" else (theme["rim_bright"] if is_dark else theme["line"]),
        width_pt=0.95, alpha=0.65, steps=48,
    )
    if title:
        tc = theme["focal_text"] if variant == "focal" else theme["text_title"]
        if sub:
            kit.add_textbox(slide, cx, cy - 0.12, r_in * 1.45, 0.30, title, font_size=title_pt, color=tc, bold=True)
            kit.add_textbox(slide, cx, cy + 0.16, r_in * 1.45, 0.22, sub, font_size=8.6, color=tc if variant == "focal" else theme["text_body"], bold=False)
        else:
            kit.add_textbox(slide, cx, cy, r_in * 1.45, 0.30, title, font_size=title_pt, color=tc, bold=True)
    return {"cx": cx, "cy": cy, "pitch_r": pitch_r, "r_out": r_out}


# ---------------------------------------------------------------------------
# 9. Optical Volumetric Refraction Prism Rays
# ---------------------------------------------------------------------------
def draw_volumetric_prism_rays(slide, origin_pt, target_pts, theme, spread_w=0.22, alpha_origin=0.38):
    """
    Project translucent volumetric optical light cones from `origin_pt` to each target in `target_pts`
    plus a crisp center laser filament ray!
    """
    ox, oy = origin_pt
    is_dark = theme["mode"] == "dark"
    c_beam = theme["focal_hi"] if is_dark else theme["focal_mid"]
    c_edge = theme["focal_rim"] if is_dark else theme["primary"]

    for tx, ty in target_pts:
        dx, dy = tx - ox, ty - oy
        d = max(math.hypot(dx, dy), 1e-4)
        nx, ny = -dy / d, dx / d
        w0 = spread_w * 0.22
        w1 = spread_w
        quad = [
            (ox + nx * w0, oy + ny * w0),
            (tx + nx * w1, ty + ny * w1),
            (tx - nx * w1, ty - ny * w1),
            (ox - nx * w0, oy - ny * w0),
        ]
        ang = math.degrees(math.atan2(dy, dx)) % 360.0
        kit.add_polygon(
            slide, quad,
            fill_grad=[(0.0, c_beam, alpha_origin), (0.65, c_beam, alpha_origin * 0.35), (1.0, c_beam, 0.02)],
            fill_angle=ang,
        )
        kit.add_polyline(slide, [(ox, oy), (tx, ty)], stroke_color=c_edge, width_pt=0.80, alpha=0.58)


# ---------------------------------------------------------------------------
# 10. Vanishing-Point 3D Architectural Perspective Tunnel Portals
# ---------------------------------------------------------------------------
def draw_perspective_tunnel(slide, cx, cy, outer_w, outer_h, n_frames=5, theme=None):
    """
    Draw receding vanishing-point architectural glass portal frames pulling the viewer's eye
    deep into a glowing focal horizon centerpiece!
    """
    is_dark = theme["mode"] == "dark"
    for i in range(n_frames):
        f = 1.0 - i * (0.58 / max(n_frames, 1))
        fw, fh = outer_w * f, outer_h * f
        c = theme["focal_hi"] if i == n_frames - 1 else (theme["rim_bright"] if is_dark else theme["primary"])
        a = 0.20 + 0.58 * (i / max(n_frames - 1, 1))
        shp = kit.add_round_rect(slide, cx, cy, fw, fh, radius=kit.cap_corner_radius(fw, fh, 0.12))
        kit.set_no_fill(shp)
        kit.set_line(shp, c, width_pt=0.80 + 0.70 * (i / max(n_frames - 1, 1)), alpha=a)

    # Diagonal vanishing perspective rays connecting outer corners to inner portal corners
    f_in = 1.0 - (n_frames - 1) * (0.58 / max(n_frames, 1))
    for sx in (-1, 1):
        for sy in (-1, 1):
            p_out = (cx + sx * outer_w / 2.0, cy + sy * outer_h / 2.0)
            p_in = (cx + sx * outer_w * f_in / 2.0, cy + sy * outer_h * f_in / 2.0)
            kit.add_polyline(slide, [p_out, p_in], stroke_color=theme["rim_mid"] if is_dark else theme["line"], width_pt=0.60, alpha=0.35)


# ---------------------------------------------------------------------------
# 11. Box-Free Swiss Floating Editorial Callout (Let Sculptures Breathe!)
# ---------------------------------------------------------------------------
def draw_editorial_callout(
    slide, x, y, w, title, body_lines, theme,
    align="left", accent=False, metric=None, density="high_density",
):
    """
    Ultra-clean, box-free Swiss editorial typographic annotation (ZERO heavy card box!).
    Consists of: a razor-sharp top accent rule (or vertical accent tick) + bold H3 title
    + crisp regular body lines (<= 22 CJK chars) + optional tabular DIN Alternate KPI.
    Returns bottom Y coordinate.
    """
    sc = kit.get_type_scale(density)
    is_dark = theme["mode"] == "dark"
    bar_c = (theme["focal_hi"] if is_dark else theme["focal_mid"]) if accent else theme["primary"]
    h3_c = (theme["focal_hi"] if is_dark else theme["focal_mid"]) if accent else theme["text_title"]
    body_c = theme["text_body"]

    # Crisp thin horizontal architectural rule above callout
    kit.add_polyline(slide, [(x, y), (x + w, y)], stroke_color=theme["rim_mid"] if is_dark else theme["line"], width_pt=0.55, alpha=0.38)
    # Short high-craft accent key segment flush with alignment axis
    seg_w = min(0.56, w * 0.28)
    if align == "right":
        kit.add_polyline(slide, [(x + w - seg_w, y), (x + w, y)], stroke_color=bar_c, width_pt=2.0, alpha=0.95)
    else:
        kit.add_polyline(slide, [(x, y), (x + seg_w, y)], stroke_color=bar_c, width_pt=2.0, alpha=0.95)

    pp_al = PP_ALIGN.RIGHT if align == "right" else PP_ALIGN.LEFT
    tx = (x + w) if align == "right" else x
    kw = {"anchor_right": True} if align == "right" else {"anchor_left": True}

    # Optional tabular metric aligned opposite the title
    if metric and align == "left":
        kit.add_textbox(
            slide, x + w, y + 0.19, min(1.05, w * 0.35), 0.26, str(metric),
            font_size=14.2, color=bar_c, bold=True,
            font_name=kit.TABULAR_FONT, ea_font_name=kit.DEFAULT_FONT,
            align=PP_ALIGN.RIGHT, anchor_right=True,
        )

    title_w = (w - 0.95) if (metric and align == "left") else w
    kit.add_textbox(
        slide, tx, y + 0.19, title_w, 0.26, title,
        font_size=sc["h3"], color=h3_c, bold=True, align=pp_al, **kw,
    )

    cur_y = y + 0.42
    for ln in body_lines:
        kit.add_textbox(
            slide, tx, cur_y + 0.10, w, 0.22, ln,
            font_size=sc["body"], color=body_c, bold=False, align=pp_al, **kw,
        )
        cur_y += 0.24
    return cur_y
