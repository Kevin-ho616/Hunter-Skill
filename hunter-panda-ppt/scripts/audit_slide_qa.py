#!/usr/bin/env python3
"""
audit_slide_qa.py — Automated Final QA Gate (终检环节) for 100% Native PPT Logic Diagrams.

Checks every slide in a .pptx for:
1. Zero embedded images (ppt/media/ must be empty).
2. Canvas margin overflow (shapes/text clipped outside safe slide edges).
3. Estimated textbox collisions, including translated and scaled nested groups.
4. Subtle alignment drift among sibling cards/headings (flags 0.02"-0.12" near-misses).
5. CJK East Asian font binding (<a:ea>) and text-width overflow risk.
6. Lighting hygiene (warns on muddy pure-black outerShdw on light slides or chunky >1.8pt solid strokes).
7. Typographic scale & visual hierarchy (verifies distinct H1 / Focal / H2 / H3 / Body font-size steps so headings and body never compress into a flat wall of text).
8. Focal size and saturation estimates. Review shared axes and equal peers visually.
9. Pure-Chinese cleanliness (flags unrequested decorative English eyebrows/badges by default; pass --allow-bilingual only when bilingual output was requested, verifying auxiliary English stays <= 7.5pt and sits below Chinese headlines).
10. WCAG 2.1 perceptual contrast gate (normal text >= 4.5:1 / warning < 4.2:1; large >=18pt or bold >=14pt headings & focal >= 3.0:1 against composited underlying surface/canvas).
11. Micro-typography & breathing layout hygiene: body line measure (<= 34 CJK-equiv chars/line), two-weight discipline (prevent bolding majority of body labels), and canvas negative-space breathing budget (>= 12% unobstructed body canvas).
12. Duplicate object IDs, including groups, within each slide.
"""

import argparse
import os
import re
import statistics
import sys
import unicodedata
import zipfile
from collections import defaultdict
from lxml import etree
from pptx import Presentation
from pptx.oxml.ns import qn

EMU_PER_IN = 914400.0
KPI_METRIC_RE = re.compile(r"^[¥￥$€<>≤≥~±+\-]?\d[\d.,]*\s*(?:[%×xX+＋]|ms|s|ns|GB|TB|PB|Gbps|Tbps|TOPS|亿|万|倍|千|个月|月|年|天|小时|K|M|B)?[+]?$")


def is_kpi_numeral(txt):
    s = txt.strip()
    return len(s) <= 12 and any(ch.isdigit() for ch in s) and bool(KPI_METRIC_RE.match(s))


def is_decorative_en_eyebrow(txt, font_pt):
    """Detect standalone auxiliary English eyebrows/badges (e.g. 'DATA INGESTION', 'THIN WAIST', 'VERIFIER').
    Excludes legitimate short technical acronyms (<=4 letters like AI/API/RAG/L1-L4), KPI numerals,
    and proper-noun module bracket tags like '[ DeepSpeed ]'.
    """
    s = txt.strip()
    if not s or any(ord(c) > 127 for c in s):
        return False
    if is_kpi_numeral(s):
        return False
    if s.startswith("[") and s.endswith("]"):
        return False
    letters = [c for c in s if c.isalpha()]
    if len(letters) < 5:
        return False
    upper_ratio = sum(1 for c in letters if c.isupper()) / len(letters)
    return (font_pt <= 10.5 and upper_ratio >= 0.78) or (font_pt <= 7.8 and " " in s)


def extract_fill_chroma(spPr):
    """Return (max_chroma, max_alpha, is_effect_layer) for solidFill or gradFill inside spPr.
    Perceptual chroma = max(r,g,b) - min(r,g,b) cleanly separates vivid focal colors (>=0.48)
    from quiet dark/light neutral surfaces (<=0.32).
    """
    if spPr is None:
        return (0.0, 0.0, False)
    # Soft-edge shadows and specular glints are atmospheric layers, not foreground cards
    if spPr.find(".//" + qn("a:softEdge")) is not None:
        return (0.0, 0.0, True)
    fill = spPr.find(qn("a:solidFill"))
    is_grad = False
    if fill is None:
        fill = spPr.find(qn("a:gradFill"))
        is_grad = fill is not None
    if fill is None:
        return (0.0, 0.0, False)

    best_c, best_a, min_a, max_a = 0.0, 0.0, 1.0, 0.0
    for clr in fill.findall(".//" + qn("a:srgbClr")):
        val = clr.get("val", "")
        if len(val) != 6:
            continue
        r, g, b = int(val[0:2], 16) / 255.0, int(val[2:4], 16) / 255.0, int(val[4:6], 16) / 255.0
        chroma = max(r, g, b) - min(r, g, b)
        a_el = clr.find(qn("a:alpha"))
        alpha = int(a_el.get("val", "100000")) / 100000.0 if a_el is not None else 1.0
        min_a = min(min_a, alpha)
        max_a = max(max_a, alpha)
        if chroma * alpha > best_c * best_a:
            best_c, best_a = chroma, alpha

    # Decoupled behind-layer radial blooms fade to 0% alpha with low peak alpha
    if is_grad and fill.find(qn("a:path")) is not None and min_a <= 0.05 and max_a <= 0.48:
        return (best_c, best_a, True)
    return (best_c, best_a, False)


def est_text_width_in(text, font_pt):
    """Conservative visual width estimate in inches for mixed CJK + ASCII single-line text."""
    w_em = 0.0
    for ch in text:
        ea = unicodedata.east_asian_width(ch)
        if ea in ("F", "W"):
            w_em += 1.02
        elif ch.isupper():
            w_em += 0.68
        elif ch == " ":
            w_em += 0.30
        else:
            w_em += 0.56
    return w_em * (font_pt / 72.0)


def bbox_in(sh):
    l = sh.left / EMU_PER_IN
    t = sh.top / EMU_PER_IN
    w = sh.width / EMU_PER_IN
    h = sh.height / EMU_PER_IN
    return (l, t, l + w, t + h)


def iter_leaf_boxes(shapes, warnings, slide_id, origin=(0, 0), scale=(1, 1)):
    """Resolve nested group offsets and scale in paint order, including moved groups."""
    ox, oy = origin
    sx, sy = scale
    for shape in shapes:
        l, t, r, b = bbox_in(shape)
        left, top = ox + sx*l, oy + sy*t
        if shape._element.tag != qn("p:grpSp"):
            yield shape, (left, top, ox + sx*r, oy + sy*b)
            continue
        xf = shape._element.grpSpPr.xfrm
        if xf is None or xf.chOff is None or xf.chExt is None:
            yield from iter_leaf_boxes(shape.shapes, warnings, slide_id, origin, scale)
            continue
        if shape.rotation or xf.flipH or xf.flipV:
            warnings.append(f"[S{slide_id} GROUP] '{shape.name}' rotated/flipped; review rendered positions.")
        ax = sx * shape.width / xf.chExt.cx if xf.chExt.cx else sx
        ay = sy * shape.height / xf.chExt.cy if xf.chExt.cy else sy
        sub_origin = left - ax*xf.chOff.x/EMU_PER_IN, top - ay*xf.chOff.y/EMU_PER_IN
        yield from iter_leaf_boxes(shape.shapes, warnings, slide_id, sub_origin, (ax, ay))


def boxes_overlap(a, b, pad=-0.015):
    """Return overlap area (in^2) if boxes intersect beyond tolerance pad."""
    ox = min(a[2], b[2]) - max(a[0], b[0]) + pad
    oy = min(a[3], b[3]) - max(a[1], b[1]) + pad
    if ox > 0 and oy > 0:
        return ox * oy
    return 0.0


def get_slide_bg_mode(slide):
    """Roughly determine light vs dark from first slide bg gradient stop luminance."""
    cSld = slide._element.cSld
    bg = cSld.find(qn("p:bg"))
    if bg is None:
        return "light"
    clr = bg.find(".//" + qn("a:srgbClr"))
    if clr is None:
        return "light"
    val = clr.get("val", "FFFFFF")
    r, g, b = int(val[0:2], 16), int(val[2:4], 16), int(val[4:6], 16)
    luma = 0.299 * r + 0.587 * g + 0.114 * b
    return "dark" if luma < 110 else "light"


def _hex_to_rgb(val):
    v = val.lstrip("#")
    if len(v) != 6:
        return (255, 255, 255)
    return (int(v[0:2], 16), int(v[2:4], 16), int(v[4:6], 16))


def _blend_rgb(fg, alpha, bg):
    a = max(0.0, min(1.0, alpha))
    return (
        fg[0] * a + bg[0] * (1.0 - a),
        fg[1] * a + bg[1] * (1.0 - a),
        fg[2] * a + bg[2] * (1.0 - a),
    )


def _rel_luminance(rgb):
    vals = []
    for ch in rgb:
        c = max(0.0, min(1.0, ch / 255.0))
        vals.append(c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4)
    return 0.2126 * vals[0] + 0.7152 * vals[1] + 0.0722 * vals[2]


def _contrast_ratio(rgb1, rgb2):
    l1, l2 = _rel_luminance(rgb1), _rel_luminance(rgb2)
    return (max(l1, l2) + 0.05) / (min(l1, l2) + 0.05)


def get_slide_bg_rgb(slide):
    """Return representative mid-canvas background RGB tuple from slide p:bg."""
    cSld = slide._element.cSld
    bg = cSld.find(qn("p:bg"))
    if bg is None:
        return (255, 255, 255)
    clrs = bg.findall(".//" + qn("a:srgbClr"))
    if not clrs:
        return (255, 255, 255)
    mid = clrs[min(1, len(clrs) - 1)]
    return _hex_to_rgb(mid.get("val", "FFFFFF"))


def extract_shape_fill_rgba(spPr):
    """Return (rgb_tuple, alpha) representing midpoint fill of a solid/gradient shape, or None if transparent/effect."""
    if spPr is None or spPr.find(".//" + qn("a:softEdge")) is not None:
        return None
    sf = spPr.find(qn("a:solidFill"))
    if sf is not None:
        clr = sf.find(qn("a:srgbClr"))
        if clr is None or len(clr.get("val", "")) != 6:
            return None
        a_el = clr.find(qn("a:alpha"))
        a = int(a_el.get("val", "100000")) / 100000.0 if a_el is not None else 1.0
        return (_hex_to_rgb(clr.get("val")), a) if a >= 0.06 else None
    gf = spPr.find(qn("a:gradFill"))
    if gf is not None:
        stops = []
        for gs in gf.findall(".//" + qn("a:gs")):
            pos = int(gs.get("pos", "50000")) / 100000.0
            clr = gs.find(qn("a:srgbClr"))
            if clr is None or len(clr.get("val", "")) != 6:
                continue
            a_el = clr.find(qn("a:alpha"))
            a = int(a_el.get("val", "100000")) / 100000.0 if a_el is not None else 1.0
            stops.append((pos, _hex_to_rgb(clr.get("val")), a))
        if not stops:
            return None
        # Skip behind-layer radial blooms fading to 0% alpha
        if gf.find(qn("a:path")) is not None and min(s[2] for s in stops) <= 0.05 and max(s[2] for s in stops) <= 0.48:
            return None
        # Sample stop closest to center (pos=0.50) where centered text sits
        mid = min(stops, key=lambda s: abs(s[0] - 0.50))
        return (mid[1], mid[2]) if mid[2] >= 0.06 else None
    return None


def extract_text_rgba(sh):
    """Return (rgb_tuple, alpha) of the longest substantive colored text run inside a text_frame."""
    best = None
    best_len = -1
    for p in sh.text_frame.paragraphs:
        for run in p.runs:
            t = run.text.strip()
            if not t:
                continue
            rPr = run._r.find(qn("a:rPr"))
            if rPr is None:
                continue
            clr = rPr.find(qn("a:solidFill") + "/" + qn("a:srgbClr"))
            if clr is not None and len(clr.get("val", "")) == 6:
                a_el = clr.find(qn("a:alpha"))
                a = int(a_el.get("val", "100000")) / 100000.0 if a_el is not None else 1.0
                if len(t) > best_len:
                    best_len = len(t)
                    best = (_hex_to_rgb(clr.get("val")), a)
    return best


def est_cjk_measure(line):
    """Estimate line length in CJK-character equivalents (wide char=1.0, Latin/digit=0.55)."""
    tot = 0.0
    for ch in line.strip():
        ea = unicodedata.east_asian_width(ch)
        tot += 1.0 if ea in ("F", "W") else 0.55
    return tot


def cluster_size_tiers(sizes, min_gap=3.0):
    """Group font sizes descending into distinct perceptual tiers separated by >= min_gap pt."""
    if not sizes:
        return []
    desc = sorted(sizes, reverse=True)
    tiers = []
    cur = [desc[0]]
    for sz in desc[1:]:
        if cur[-1] - sz >= min_gap:
            tiers.append(round(statistics.median(cur), 1))
            cur = [sz]
        else:
            cur.append(sz)
    tiers.append(round(statistics.median(cur), 1))
    return tiers


def audit_presentation(pptx_path, allow_bilingual=False):
    errors = []
    warnings = []

    # 1. Zero embedded media check
    with zipfile.ZipFile(pptx_path) as zf:
        media = [n for n in zf.namelist() if n.startswith("ppt/media/")]
    if media:
        errors.append(f"[MEDIA] Found {len(media)} embedded image(s): {media}")

    prs = Presentation(pptx_path)
    sw = prs.slide_width / EMU_PER_IN
    sh_h = prs.slide_height / EMU_PER_IN
    canvas_area = sw * sh_h
    ratio = sw / max(sh_h, 0.01)
    aspect_tag = "landscape" if ratio >= 1.15 else ("portrait" if ratio <= 0.87 else "square")
    header_cutoff = 1.20 if aspect_tag == "portrait" else 1.05
    print(f"[QA CANVAS] {sw:.2f}in x {sh_h:.2f}in (ratio={ratio:.2f}, {aspect_tag})")

    for s_idx, slide in enumerate(prs.slides, start=1):
        mode = get_slide_bg_mode(slide)
        slide_bg_rgb = get_slide_bg_rgb(slide)
        text_items = []
        text_meta = []
        card_boxes = []
        bg_layers = []
        occ_boxes = []
        body_shapes_total = 0
        body_shapes_vivid = 0
        missing_ea = 0
        black_shdw_light = 0

        ids = [nv.get("id") for nv in slide.shapes._spTree.iter(qn("p:cNvPr"))]
        if len(ids) != len(set(ids)):
            errors.append(f"[S{s_idx} SHAPE-ID] Duplicate object IDs in slide and groups. Check the shape ID cache after grouping.")

        leaves = list(iter_leaf_boxes(slide.shapes, warnings, s_idx))
        for z_idx, (sh, bounds) in enumerate(leaves):
            l, t, r, b = bounds
            w, h = r - l, b - t
            area = w * h
            spPr = sh._element.find(qn("p:spPr"))

            # Check light-mode muddy black outer shadow
            if mode == "light" and spPr is not None:
                for shdw in spPr.findall(".//" + qn("a:outerShdw")):
                    clr = shdw.find(qn("a:srgbClr"))
                    if clr is not None and clr.get("val", "").upper() == "000000":
                        black_shdw_light += 1

            # Collect medium/large foreground shapes for alignment drift, focal gravity, contrast backdrop & whitespace
            has_visible_text = sh.has_text_frame and bool(sh.text_frame.text.strip())
            chroma, fill_a, is_eff = extract_fill_chroma(spPr)
            fill_rgba = extract_shape_fill_rgba(spPr)
            if fill_rgba is not None and w >= 0.18 and h >= 0.14:
                bg_layers.append((z_idx, (l, t, r, b), fill_rgba[0], fill_rgba[1]))
            if (not is_eff) and fill_a >= 0.18 and area <= canvas_area * 0.65 and w >= 0.12 and h >= 0.10:
                occ_boxes.append((l, t, r, b))

            if (not has_visible_text) and (not is_eff) and fill_a >= 0.20 and 1.2 <= w <= 5.5 and 0.5 <= h <= 4.0:
                card_boxes.append((l, t, r, b, w, h))

            if (not has_visible_text) and (not is_eff) and t >= header_cutoff and 0.30 <= area <= canvas_area * 0.45 and w >= 0.35 and h >= 0.25:
                if fill_a >= 0.28:
                    body_shapes_total += 1
                    if chroma >= 0.46 and fill_a >= 0.75 and area >= 0.38:
                        body_shapes_vivid += 1

            if sh.has_text_frame:
                txt = sh.text_frame.text.strip()
                if not txt:
                    continue
                # Extract max font size, bold flag & check <a:ea>
                max_pt = 0.0
                any_bold = False
                for p in sh.text_frame.paragraphs:
                    for run in p.runs:
                        if run.font.size:
                            max_pt = max(max_pt, run.font.size.pt)
                        if run.font.bold:
                            any_bold = True
                        rPr = run._r.find(qn("a:rPr"))
                        if rPr is None or rPr.find(qn("a:ea")) is None:
                            if any(ord(c) > 127 for c in run.text):
                                missing_ea += 1
                if max_pt <= 0.0:
                    max_pt = 10.0

                # Ignore ultra-faint giant background watermarks & faint 2-digit decorative step indices (01/02)
                is_watermark = False
                is_decorative_index = False
                alpha_el = sh._element.find(".//" + qn("a:rPr") + "/" + qn("a:solidFill") + "/" + qn("a:srgbClr") + "/" + qn("a:alpha"))
                alpha_val = int(alpha_el.get("val", "100000")) if alpha_el is not None else 100000
                if max_pt >= 24 and alpha_val <= 18000:
                    is_watermark = True
                if txt.isdigit() and len(txt) <= 2 and alpha_val <= 55000:
                    is_decorative_index = True

                # Check margin bounds for real text
                if not is_watermark:
                    if l < 0.12 or r > sw - 0.12 or t < 0.08 or b > sh_h - 0.08:
                        warnings.append(
                            f"[S{s_idx} MARGIN] Text '{txt[:18]}' near/over edge: "
                            f"({l:.2f},{t:.2f})-({r:.2f},{b:.2f}) vs ({sw:.2f}x{sh_h:.2f})"
                        )

                    # Estimate tight text content box (not oversized padded textbox) for accurate collision check
                    lines = [ln for ln in txt.split("\n") if ln.strip()]
                    longest = max(lines, key=lambda s: est_text_width_in(s, max_pt)) if lines else ""
                    est_w = min(w, est_text_width_in(longest, max_pt))
                    est_h = min(h, len(lines) * (max_pt / 72.0) * 1.25)

                    # Check potential text overflow if single-line non-wrapping text exceeds textbox width by >18%
                    if not sh.text_frame.word_wrap and est_text_width_in(longest, max_pt) > w * 1.18:
                        warnings.append(
                            f"[S{s_idx} WIDTH] Text '{longest[:20]}' (~{est_text_width_in(longest, max_pt):.2f}in) "
                            f"may exceed textbox width ({w:.2f}in)"
                        )

                    # Compute actual ink bounding box based on alignment
                    align = sh.text_frame.paragraphs[0].alignment
                    cy = (t + b) / 2.0
                    if align == 1:  # LEFT
                        il, ir = l, l + est_w
                    elif align == 3:  # RIGHT
                        il, ir = r - est_w, r
                    else:  # CENTER
                        cx = (l + r) / 2.0
                        il, ir = cx - est_w / 2.0, cx + est_w / 2.0
                    it, ib = cy - est_h / 2.0, cy + est_h / 2.0
                    text_items.append((txt.replace("\n", " / "), (il, it, ir, ib), max_pt, any_bold, is_decorative_index))
                    text_meta.append((txt.replace("\n", " / "), (il, it, ir, ib), max_pt, any_bold, is_decorative_index, z_idx, extract_text_rgba(sh), lines))
                    occ_boxes.append((il, it, ir, ib))

        if missing_ea:
            errors.append(f"[S{s_idx} FONT] {missing_ea} CJK run(s) missing explicit <a:ea> typeface binding.")
        if black_shdw_light:
            warnings.append(f"[S{s_idx} SHADOW] {black_shdw_light} light-mode shape(s) use pure #000000 outerShdw.")

        # 3. Pairwise text ink-box overlap check
        for i in range(len(text_items)):
            t1, b1, _, _, _ = text_items[i]
            for j in range(i + 1, len(text_items)):
                t2, b2, _, _, _ = text_items[j]
                area = boxes_overlap(b1, b2, pad=-0.01)
                if area > 0.008:
                    errors.append(
                        f"[S{s_idx} OVERLAP] '{t1[:16]}' overlaps '{t2[:16]}' "
                        f"(area={area:.3f} in^2, boxes {tuple(round(x,2) for x in b1)} vs {tuple(round(x,2) for x in b2)})"
                    )

        # 4. Sibling card alignment drift check (cards with similar width/height whose top or left differs by 0.025"-0.10")
        for i in range(len(card_boxes)):
            l1, t1, r1, b1, w1, h1 = card_boxes[i]
            for j in range(i + 1, len(card_boxes)):
                l2, t2, r2, b2, w2, h2 = card_boxes[j]
                if abs(w1 - w2) < 0.08 and abs(h1 - h2) < 0.08:
                    dt = abs(t1 - t2)
                    dl = abs(l1 - l2)
                    if 0.025 <= dt <= 0.095 and abs(l1 - l2) > 0.5:
                        warnings.append(f"[S{s_idx} ALIGN-Y] Similar cards slightly misaligned in Y: top {t1:.3f} vs {t2:.3f} (delta={dt:.3f}in)")
                    if 0.025 <= dl <= 0.095 and abs(t1 - t2) > 0.5:
                        warnings.append(f"[S{s_idx} ALIGN-X] Similar cards slightly misaligned in X: left {l1:.3f} vs {l2:.3f} (delta={dl:.3f}in)")

        # 5. Typographic scale & visual hierarchy audit (H1 / Focal >> Eye-Catching H2 >> H3 >> Body)
        # Filter out tiny ASCII-only micro-eyebrows (<= 7.6pt) and faint decorative step indices
        substantive = [
            (pt, is_b, txt, box)
            for txt, box, pt, is_b, is_deco in text_items
            if (not is_deco) and (pt >= 7.8 or any(ord(c) > 127 for c in txt))
        ]
        non_kpi_substantive = [x for x in substantive if not (x[0] >= 26.0 and is_kpi_numeral(x[2]))]
        tiers_detected = cluster_size_tiers([x[0] for x in non_kpi_substantive], min_gap=3.0)
        hier_summary = ""
        focal_summary = ""
        if len(non_kpi_substantive) >= 8:
            h1_pt = max(x[0] for x in non_kpi_substantive)
            body_sizes = [x[0] for x in non_kpi_substantive if (not x[1]) and x[0] < h1_pt - 3.0]
            if not body_sizes:
                body_sizes = sorted(x[0] for x in non_kpi_substantive)[: max(1, len(non_kpi_substantive) // 2)]
            body_pt = statistics.median(body_sizes)
            mid_bold = [x[0] for x in non_kpi_substantive if x[1] and x[0] < h1_pt - 3.0 and x[0] > body_pt + 1.5]

            if h1_pt < 26.0:
                warnings.append(
                    f"[S{s_idx} HIERARCHY-H1] Max slide title is {h1_pt:.1f}pt (<26pt); "
                    f"recommend 28-34pt Bold for unmistakable H1 dominance."
                )
            if h1_pt / max(body_pt, 1.0) < 2.8:
                warnings.append(
                    f"[S{s_idx} HIERARCHY-SPAN] H1/Body ratio is {h1_pt / max(body_pt, 1.0):.2f}x "
                    f"({h1_pt:.1f}pt vs {body_pt:.1f}pt < 2.8x); widen H1 vs Body scale."
                )
            focal_pt = None
            if mid_bold:
                mid_tiers = cluster_size_tiers(mid_bold, min_gap=3.0)
                if len(mid_tiers) >= 3:
                    focal_pt, h2_pt, h3_pt = mid_tiers[0], mid_tiers[1], mid_tiers[2]
                else:
                    h2_pt = mid_tiers[0]
                    h3_pt = mid_tiers[1] if len(mid_tiers) >= 2 else None

                if h2_pt < 18.0:
                    warnings.append(
                        f"[S{s_idx} HIERARCHY-H2-SIZE] H2 is only {h2_pt:.1f}pt (<18pt); "
                        f"elevate H2 to 19-24pt Bold so zone/tier/core headings are genuinely eye-catching."
                    )
                if h2_pt - body_pt < 9.0 or (h2_pt / max(body_pt, 1.0)) < 2.0:
                    warnings.append(
                        f"[S{s_idx} HIERARCHY-H2-BODY] H2 ({h2_pt:.1f}pt) vs Body ({body_pt:.1f}pt) spread is only "
                        f"{h2_pt - body_pt:.1f}pt ({h2_pt/max(body_pt,1.0):.2f}x); need >=9.0pt and >=2.0x."
                    )
                if h3_pt is not None:
                    d23 = h2_pt - h3_pt
                    r23 = h2_pt / max(h3_pt, 1.0)
                    d34 = h3_pt - body_pt
                    r34 = h3_pt / max(body_pt, 1.0)
                    f_str = f"Focal={focal_pt:.1f}/" if focal_pt is not None else ""
                    hier_summary = f" | {f_str}H2={h2_pt:.1f}/H3={h3_pt:.1f}/H4={body_pt:.1f} (d23={d23:.1f}pt/{r23:.2f}x, d34={d34:.1f}pt/{r34:.2f}x)"
                    if d23 < 4.5 or r23 < 1.35:
                        warnings.append(
                            f"[S{s_idx} HIERARCHY-23] H2 ({h2_pt:.1f}pt) vs H3 ({h3_pt:.1f}pt) gap is only "
                            f"{d23:.1f}pt ({r23:.2f}x); need >=4.5pt AND >=1.35x so H2 & H3 clearly separate."
                        )
                    if d34 < 3.5 or r34 < 1.38:
                        warnings.append(
                            f"[S{s_idx} HIERARCHY-34] H3 ({h3_pt:.1f}pt) vs Body ({body_pt:.1f}pt) gap is only "
                            f"{d34:.1f}pt ({r34:.2f}x); need >=3.5pt AND >=1.38x so H3 & H4 clearly separate."
                        )
                elif len(non_kpi_substantive) >= 16:
                    warnings.append(
                        f"[S{s_idx} HIERARCHY-23-MERGED] H2 and H3 collapsed into 1 bold tier ({mid_tiers}pt, min_gap=3.0pt); "
                        f"separate H2 (19-24pt) and H3 (12.8-15pt) by >=5pt."
                    )
            if len(non_kpi_substantive) >= 18 and len(tiers_detected) < 4:
                warnings.append(
                    f"[S{s_idx} HIERARCHY-TIERS] Only {len(tiers_detected)} distinct size tier(s) detected "
                    f"({tiers_detected}pt, min_gap=3.0pt); multi-zone slides need 4+ clear tiers (H1/Focal/H2/H3/Body)."
                )

            # 6. Visual Center of Gravity & Focal Contrast Audit (in-diagram body below top header)
            in_body_bold = [x[0] for x in substantive if x[1] and x[3][1] >= header_cutoff + 0.05]
            in_body_max_pt = max(in_body_bold) if in_body_bold else 0.0
            focal_summary = f" | focal_max={in_body_max_pt:.1f}pt vivid={body_shapes_vivid}/{body_shapes_total}"
            if len(in_body_bold) >= 3 and (in_body_max_pt < 21.0 or (in_body_max_pt / max(body_pt, 1.0)) < 2.25):
                warnings.append(
                    f"[S{s_idx} FOCAL-TEXT] Largest bold headline inside diagram body is only {in_body_max_pt:.1f}pt "
                    f"({in_body_max_pt/max(body_pt,1.0):.2f}x body); check the shared axis, result or core label at 22-28pt Bold "
                    f"(kit.TYPE_SCALES[...]['focal'] / draw_focal_core_hub / draw_focal_hero_slab)."
                )
            if body_shapes_total >= 4:
                if body_shapes_vivid == 0:
                    warnings.append(
                        f"[S{s_idx} FOCAL-COLOR-FLAT] Zero high-saturation focal shapes detected in diagram body "
                        f"(0/{body_shapes_total}); check contrast on the shared axis, outcome or core. Keep peer items equal."
                    )
                elif body_shapes_vivid >= 5 and (body_shapes_vivid / body_shapes_total) > 0.60:
                    warnings.append(
                        f"[S{s_idx} FOCAL-COLOR-OVERLOAD] {body_shapes_vivid}/{body_shapes_total} diagram shapes are high-saturation (>60%); "
                        f"check that supporting zones recede while status colors remain distinct."
                    )

        # 7. Pure-Chinese cleanliness / optional below-CN bilingual discipline audit
        aux_en_items = [(txt, box, pt) for txt, box, pt, _, is_deco in text_items if (not is_deco) and is_decorative_en_eyebrow(txt, pt)]
        if aux_en_items:
            if not allow_bilingual:
                sample = ", ".join(f"'{t[:22]}'" for t, _, _ in aux_en_items[:4])
                warnings.append(
                    f"[S{s_idx} PURE-CN] Found {len(aux_en_items)} decorative auxiliary English label(s) ({sample}); "
                    f"default mode is Pure Chinese (remove English eyebrows/badges unless user explicitly requested bilingual)."
                )
            else:
                # Bilingual mode: auxiliary English must stay tiny (<=7.5pt) and never sit ABOVE the top Chinese H1
                cn_headers = [box[1] for txt, box, pt, is_b, _ in text_items if is_b and pt >= 24.0 and any(ord(c) > 127 for c in txt) and box[1] < 1.1]
                h1_top = min(cn_headers) if cn_headers else None
                for t_en, b_en, p_en in aux_en_items:
                    if p_en > 7.5:
                        warnings.append(
                            f"[S{s_idx} BILINGUAL-SIZE] Auxiliary English '{t_en[:20]}' is {p_en:.1f}pt (>7.5pt); "
                            f"keep auxiliary English ultra-small (5.8-6.8pt) so it never competes with Chinese layout."
                        )
                    if h1_top is not None and b_en[3] <= h1_top + 0.05:
                        warnings.append(
                            f"[S{s_idx} BILINGUAL-POS] Auxiliary English '{t_en[:20]}' sits ABOVE the Chinese H1 title; "
                            f"place auxiliary English strictly BELOW Chinese text."
                        )

        # 8. WCAG 2.1 perceptual contrast audit (normal >=4.5:1 / warn <4.2:1; large/focal >=3.0:1 / warn <2.95:1)
        contrast_warns = 0
        for txt_s, box, pt, is_b, is_deco, tz, fg_rgba, raw_lines in text_meta:
            if is_deco or fg_rgba is None or pt < 7.5:
                continue
            fg_rgb, fg_a = fg_rgba
            if fg_a < 0.50:
                continue
            tcx = (box[0] + box[2]) / 2.0
            tcy = (box[1] + box[3]) / 2.0
            bg_eff = slide_bg_rgb
            for lz, lb, lrgb, la in bg_layers:
                if lz >= tz:
                    break
                if lb[0] <= tcx <= lb[2] and lb[1] <= tcy <= lb[3]:
                    bg_eff = _blend_rgb(lrgb, la, bg_eff)
            fg_eff = _blend_rgb(fg_rgb, fg_a, bg_eff)
            cr = _contrast_ratio(fg_eff, bg_eff)
            is_large = (pt >= 18.0) or (is_b and pt >= 14.0)
            floor_cr = 2.95 if is_large else 4.20
            if cr < floor_cr and contrast_warns < 3:
                contrast_warns += 1
                warnings.append(
                    f"[S{s_idx} CONTRAST] '{txt_s[:18]}' ({pt:.1f}pt) contrast is {cr:.2f}:1 (<{floor_cr:.1f}:1 WCAG AA); "
                    f"brighten text or deepen backing surface."
                )

        # 9. Micro-typography checks: Body line measure (<=34 CJK-equiv chars) & Two-Weight discipline
        measure_warns = 0
        body_weight_total, body_weight_bold = 0, 0
        for txt_s, box, pt, is_b, is_deco, tz, fg_rgba, raw_lines in text_meta:
            if is_deco:
                continue
            if (not is_b) and pt <= 11.5:
                worst_m = max((est_cjk_measure(ln) for ln in raw_lines), default=0.0)
                if worst_m > 34.0 and measure_warns < 2:
                    measure_warns += 1
                    warnings.append(
                        f"[S{s_idx} MEASURE] Body line '{txt_s[:22]}...' is ~{worst_m:.0f} CJK chars wide (>34); "
                        f"wrap or tighten card body lines to 12-22 CJK chars for effortless scanning."
                    )
            if 7.8 <= pt <= 10.5 and (not is_kpi_numeral(txt_s)) and len(txt_s.strip()) >= 5:
                body_weight_total += 1
                if is_b:
                    body_weight_bold += 1
        if body_weight_total >= 8 and (body_weight_bold / body_weight_total) > 0.65:
            warnings.append(
                f"[S{s_idx} WEIGHT] {body_weight_bold}/{body_weight_total} body-size labels are Bold (>65%); "
                f"follow Two-Weight Discipline (Bold ONLY for H1/Focal/KPI/H2/H3, Regular for body)."
            )

        # 10. Canvas negative-space / breathing room budget (grid-sampled body coverage)
        nx, ny = 48, 28
        mx_s = 0.35
        x0_s, x1_s = mx_s, max(mx_s + 0.5, sw - mx_s)
        y0_s, y1_s = header_cutoff, max(header_cutoff + 0.5, sh_h - 0.30)
        occ_cnt = 0
        tot_pts = nx * ny
        for ix in range(nx):
            px = x0_s + (ix + 0.5) * (x1_s - x0_s) / nx
            for iy in range(ny):
                py = y0_s + (iy + 0.5) * (y1_s - y0_s) / ny
                for bx in occ_boxes:
                    if bx[0] <= px <= bx[2] and bx[1] <= py <= bx[3]:
                        occ_cnt += 1
                        break
        air_pct = 100.0 * (1.0 - occ_cnt / max(tot_pts, 1))
        if air_pct < 12.0:
            warnings.append(
                f"[S{s_idx} WHITESPACE] Unobstructed body negative space is only {air_pct:.1f}% (<12%); "
                f"target 22-38% breathing canvas and remove nested boxes."
            )

        print(
            f"[QA S{s_idx}] mode={mode:<5} | shapes={len(leaves):>3} | "
            f"text_nodes={len(text_items):>2} | air={air_pct:>2.0f}% | tiers={tiers_detected}pt{hier_summary}{focal_summary}"
        )

    print("-" * 68)
    print(f"[QA SUMMARY] Errors: {len(errors)} | Warnings: {len(warnings)}")
    for e in errors:
        print("  ERROR:", e)
    for w in warnings[:20]:
        print("  WARN: ", w)
    if len(warnings) > 20:
        print(f"  ... and {len(warnings) - 20} more warnings")
    return len(errors), len(warnings)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pptx", required=True, help="Path to .pptx to audit")
    ap.add_argument("--strict", action="store_true", help="Exit non-zero if any error is found")
    ap.add_argument("--allow-bilingual", action="store_true", help="Allow small <=7.5pt auxiliary English placed strictly below Chinese text")
    args = ap.parse_args()
    errs, _ = audit_presentation(args.pptx, allow_bilingual=args.allow_bilingual)
    if args.strict and errs > 0:
        sys.exit(1)


if __name__ == "__main__":
    main()
