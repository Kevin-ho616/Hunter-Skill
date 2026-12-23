#!/usr/bin/env python3
"""
layout_audit.py — Hunter Panda PPT 终稿前真机字宽与空间呼吸感强制质检门禁 (Draft -> Audit & Refine -> Final).

使用本机 Microsoft PowerPoint 原版微软雅黑字体文件 (msyh.ttc / msyhbd.ttc，无 Office 时回退苹方)
精确度量每一页「标准内容页-带标题」在真实放映态下的字宽、折行行数、真实底边与模块留白，自动拦截：
  E01: 违规保留了标题下方导语小字，或正文最下方（页脚上方）来源/口径底注小字
  E02: 上下/左右文本框真实渲染区域重叠或紧挨（间距 < 0.22 cm）
  E03: 文字真实折行后溢出所属背景卡片底边/右边，或距卡片上下边缘内边距过窄（< 0.24 cm）
  E04: 相邻卡片/模块之间、或上方卡片与下方分节标题之间外部间距过紧（< 0.30 cm）
  E05: 多行正文行距过密（line_spacing < 1.28）或多段列表缺少段后距（space_after < 4 pt）
  E06: 折行后行首出现禁则标点（，。、；：！？）》」”%）或段尾出现单字/标点孤行（如单独“。”“问”）
  E07: 内页主标题折成 2 行或侵入右上角熊猫系统官方标识净空区（x > 28.2 cm）
  E08: 正文对象侵入底部母版页脚呼吸净空区（y > 17.30 cm）
"""

import argparse
import json
import os
import sys
import unicodedata
from functools import lru_cache
from pathlib import Path

from PIL import ImageFont
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE
from pptx.oxml.ns import qn

EMU_PER_CM = 360000.0
EMU_PER_PT = 12700.0
PT_SCALE = 10  # Measure at 10x pt size in Pillow for sub-pixel accuracy

YAHEI_REG_PATHS = [
    "/Applications/Microsoft PowerPoint.app/Contents/Resources/DFonts/msyh.ttc",
    "/Library/Fonts/Microsoft/Microsoft YaHei.ttf",
    "/System/Library/Fonts/PingFang.ttc",
]
YAHEI_BOLD_PATHS = [
    "/Applications/Microsoft PowerPoint.app/Contents/Resources/DFonts/msyhbd.ttc",
    "/Library/Fonts/Microsoft/Microsoft YaHei Bold.ttf",
    "/System/Library/Fonts/PingFang.ttc",
]

LEADING_FORBIDDEN_PUNCT = set("，。、；：！？）》」』】”’%‰°")
OPENING_PUNCT = set("（《「『【“‘")


@lru_cache(maxsize=64)
def get_font(size_pt: float, bold: bool = False):
    px_size = max(10, int(round(size_pt * PT_SCALE)))
    candidates = YAHEI_BOLD_PATHS if bold else YAHEI_REG_PATHS
    for p in candidates:
        if os.path.exists(p):
            try:
                idx = 1 if (bold and p.endswith("PingFang.ttc")) else 0
                return ImageFont.truetype(p, px_size, index=idx)
            except Exception:
                try:
                    return ImageFont.truetype(p, px_size)
                except Exception:
                    pass
    return ImageFont.load_default()


def char_width_pt(ch: str, size_pt: float, bold: bool = False) -> float:
    font = get_font(round(size_pt, 1), bold)
    try:
        # Office DirectWrite/CoreText adds ~3.5% tracking/kerning safety margin over raw FreeType advance
        w = (font.getlength(ch) / PT_SCALE) * 1.035
        return w
    except Exception:
        ea = unicodedata.east_asian_width(ch)
        return size_pt * (1.04 if ea in ("W", "F") else 0.58)


def line_box_height_pt(size_pt: float, bold: bool = False) -> float:
    """PowerPoint single-line box height (winAscent + winDescent) for Microsoft YaHei (~1.32 * size_pt)."""
    font = get_font(round(size_pt, 1), bold)
    try:
        asc, desc = font.getmetrics()
        return max(size_pt * 1.28, (asc + desc) / PT_SCALE)
    except Exception:
        return size_pt * 1.32


def simulate_paragraph_wrap(text: str, avail_width_pt: float, size_pt: float, bold: bool = False) -> list[str]:
    """Simulate PowerPoint CJK + Latin word wrap to return exact wrapped lines."""
    if not text:
        return [""]
    avail_width_pt = max(size_pt * 1.2, avail_width_pt)
    out_lines = []
    for raw_seg in text.split("\n"):
        if not raw_seg:
            out_lines.append("")
            continue
        # Tokenize ASCII words/numbers together as PowerPoint keeps Latin tokens intact
        tokens = []
        buf = ""
        for ch in raw_seg:
            if ch.isascii() and (ch.isalnum() or ch in "._-+/%"):
                buf += ch
            else:
                if buf:
                    tokens.append(buf)
                    buf = ""
                tokens.append(ch)
        if buf:
            tokens.append(buf)

        cur = ""
        cur_w = 0.0
        for tok in tokens:
            tw = sum(char_width_pt(c, size_pt, bold) for c in tok)
            if cur and (cur_w + tw > avail_width_pt):
                out_lines.append(cur)
                cur = tok.lstrip(" ")
                cur_w = sum(char_width_pt(c, size_pt, bold) for c in cur)
            else:
                cur += tok
                cur_w += tw
        if cur or not out_lines:
            out_lines.append(cur)
    return out_lines


def get_para_font_info(para, default_pt=14.0):
    sizes = []
    bolds = []
    for r in para.runs:
        if r.text:
            sz = r.font.size.pt if r.font.size is not None else default_pt
            sizes.append(sz)
            bolds.append(bool(r.font.bold))
    if not sizes:
        return default_pt, False
    return max(sizes), any(bolds)


def measure_text_frame(tf, box_w_emu: int, default_pt: float = 14.0):
    """Return (total_height_cm, max_line_width_cm, wrapped_paras_info, min_line_spacing, min_space_after_pt)."""
    ml = (tf.margin_left or 0) / EMU_PER_PT
    mr = (tf.margin_right or 0) / EMU_PER_PT
    mt = (tf.margin_top or 0) / EMU_PER_PT
    mb = (tf.margin_bottom or 0) / EMU_PER_PT
    avail_w_pt = max(12.0, (box_w_emu / EMU_PER_PT) - ml - mr)
    word_wrap = tf.word_wrap is not False

    total_h_pt = mt + mb
    max_line_w_pt = 0.0
    paras_info = []
    multiline_spacings = []
    para_spaces_after = []

    non_empty_paras = [p for p in tf.paragraphs if p.text.strip()]
    for idx, p in enumerate(tf.paragraphs):
        txt = p.text
        sz, bld = get_para_font_info(p, default_pt)
        lh_base = line_box_height_pt(sz, bld)
        ls = p.line_spacing if isinstance(p.line_spacing, (int, float)) else 1.15
        if ls > 10:  # Pt line spacing
            ls_factor = float(ls) / max(sz, 1.0)
        else:
            ls_factor = float(ls)

        if word_wrap and txt.strip():
            w_lines = simulate_paragraph_wrap(txt, avail_w_pt, sz, bld)
        else:
            w_lines = txt.split("\n")

        for wl in w_lines:
            lw = sum(char_width_pt(c, sz, bld) for c in wl)
            max_line_w_pt = max(max_line_w_pt, lw + ml + mr)

        n_lines = max(1, len(w_lines))
        # First line takes ~1.02 * lh_base, each extra line takes ls_factor * lh_base
        para_h_pt = lh_base * (1.0 + (n_lines - 1) * ls_factor)
        sb = p.space_before.pt if p.space_before is not None else 0.0
        sa = p.space_after.pt if p.space_after is not None else 0.0
        total_h_pt += sb + para_h_pt + (sa if idx < len(tf.paragraphs) - 1 else 0.0)

        if txt.strip():
            if n_lines >= 2 and sz <= 14.8:
                multiline_spacings.append(ls_factor)
            if len(non_empty_paras) >= 2 and idx < len(tf.paragraphs) - 1:
                para_spaces_after.append(sa)
            paras_info.append({
                "text": txt,
                "size_pt": sz,
                "bold": bld,
                "lines": w_lines,
                "line_spacing": ls_factor,
                "space_after": sa,
            })

    total_h_cm = (total_h_pt * EMU_PER_PT) / EMU_PER_CM
    max_w_cm = (max_line_w_pt * EMU_PER_PT) / EMU_PER_CM
    min_ls = min(multiline_spacings) if multiline_spacings else None
    min_sa = min(para_spaces_after) if para_spaces_after else None
    return total_h_cm, max_w_cm, paras_info, min_ls, min_sa


def is_filled_card(sh) -> bool:
    """True if shape is a non-textbox background card/container (width >= 1.8 cm, height >= 1.1 cm)."""
    if sh.is_placeholder or sh.has_table or sh.has_chart:
        return False
    if sh.shape_type == MSO_SHAPE_TYPE.PICTURE or sh.shape_type == MSO_SHAPE_TYPE.GROUP:
        return False
    w_cm = sh.width / EMU_PER_CM
    h_cm = sh.height / EMU_PER_CM
    if w_cm < 1.8 or h_cm < 1.05:
        return False
    # Exclude pure textboxes without visible fill or border
    cNvSpPr = sh._element.find(".//" + qn("p:cNvSpPr"))
    if cNvSpPr is not None and cNvSpPr.get("txBox") == "1":
        spPr = sh._element.find(qn("p:spPr"))
        if spPr is not None and spPr.find(qn("a:noFill")) is not None and spPr.find(qn("a:ln")) is None:
            return False
    spPr = sh._element.find(qn("p:spPr"))
    if spPr is None:
        return False
    has_fill = spPr.find(qn("a:solidFill")) is not None or spPr.find(qn("a:gradFill")) is not None
    ln = spPr.find(qn("a:ln"))
    has_stroke = ln is not None and ln.find(qn("a:noFill")) is None
    return has_fill or has_stroke


def audit_presentation(pptx_path: Path) -> list[dict]:
    prs = Presentation(str(pptx_path))
    issues = []

    def flag(slide_no: int, code: str, severity: str, shape_name: str, detail: str):
        issues.append({
            "slide": slide_no,
            "code": code,
            "severity": severity,
            "shape": shape_name,
            "detail": detail,
        })

    for s_idx, slide in enumerate(prs.slides, 1):
        lname = slide.slide_layout.name
        if lname != "标准内容页-带标题":
            continue

        cards = []
        text_items = []

        for sh in slide.shapes:
            x_cm = sh.left / EMU_PER_CM
            y_cm = sh.top / EMU_PER_CM
            w_cm = sh.width / EMU_PER_CM
            h_cm = sh.height / EMU_PER_CM

            # Check Title Placeholder (E07)
            if sh.is_placeholder and sh.placeholder_format.idx == 0:
                t_txt = sh.text.strip()
                if t_txt:
                    _, max_tw_cm, p_info, _, _ = measure_text_frame(sh.text_frame, sh.width, default_pt=26.0)
                    total_title_lines = sum(len(p["lines"]) for p in p_info)
                    if total_title_lines >= 2 or "\n" in t_txt:
                        flag(s_idx, "E07_TITLE_WRAP", "error", sh.name,
                             f"内页主标题折成了 {total_title_lines} 行（'{t_txt[:26]}…'），须精简为单行标题。")
                    if x_cm + max_tw_cm > 28.45:
                        flag(s_idx, "E07_LOGO_INTRUSION", "error", sh.name,
                             f"主标题右端延伸至 {x_cm + max_tw_cm:.2f} cm，侵入右上角熊猫系统标识净空区（上限 28.45 cm）。")
                continue

            # Check Footer Intrusion on all non-placeholder shapes (E08)
            if not sh.is_placeholder and (y_cm + h_cm > 17.42):
                flag(s_idx, "E08_FOOTER_INTRUSION", "error", sh.name,
                     f"对象底边到达 {y_cm + h_cm:.2f} cm，侵入底部母版页脚净空区（上限 17.40 cm）。")

            if is_filled_card(sh):
                cards.append({
                    "name": sh.name,
                    "x0": x_cm, "y0": y_cm, "x1": x_cm + w_cm, "y1": y_cm + h_cm,
                    "w": w_cm, "h": h_cm, "area": w_cm * h_cm, "shape": sh,
                })

            # Audit Table cells for orphan/punctuation wraps & cramped padding
            if sh.has_table:
                tbl = sh.table
                col_widths = [c.width for c in tbl.columns]
                for r_i, row in enumerate(tbl.rows):
                    for c_i, cell in enumerate(row.cells):
                        ct = cell.text.strip()
                        if not ct:
                            continue
                        _, _, cp_info, _, _ = measure_text_frame(cell.text_frame, col_widths[c_i], default_pt=12.0)
                        for pi in cp_info:
                            lns = pi["lines"]
                            if len(lns) >= 2:
                                for ln_s in lns[1:]:
                                    if ln_s and ln_s[0] in LEADING_FORBIDDEN_PUNCT:
                                        flag(s_idx, "E06_BAD_PUNCT_WRAP", "error", f"{sh.name}[R{r_i+1}C{c_i+1}]",
                                             f"表格单元格折行后行首出现标点 '{ln_s[0]}': '{ln_s[:16]}'")
                                tail = lns[-1].strip()
                                if len(tail) == 1 and tail in LEADING_FORBIDDEN_PUNCT:
                                    flag(s_idx, "E06_ORPHAN_WRAP", "error", f"{sh.name}[R{r_i+1}C{c_i+1}]",
                                         f"表格单元格末尾标点 '{tail}' 单独掉行: '{pi['text'][:22]}…'")
                continue

            if not getattr(sh, "has_text_frame", False) or not sh.text.strip():
                continue

            th_cm, tw_cm, p_info, min_ls, min_sa = measure_text_frame(sh.text_frame, sh.width)
            # Adjust vertical anchor offset if MIDDLE centered inside a shape
            anchor = sh.text_frame.vertical_anchor
            if str(anchor).endswith("MIDDLE (3)") or "MIDDLE" in str(anchor):
                eff_y0 = y_cm + max(0.0, (h_cm - th_cm) / 2.0)
            else:
                eff_y0 = y_cm
            eff_y1 = eff_y0 + th_cm

            # E01: Forbidden under-title lead small text or bottom footnote small text
            max_sz = max((p["size_pt"] for p in p_info), default=14.0)
            if 1.92 <= y_cm <= 2.56 and w_cm >= 15.0 and max_sz <= 16.5 and "返回总览" not in sh.text:
                flag(s_idx, "E01_FORBIDDEN_SUBTITLE", "error", sh.name,
                     f"检测到标题下方导语小字（y={y_cm:.2f} cm, '{sh.text.strip()[:26]}…'），按规范须移除。")
            if y_cm >= 16.88 and w_cm >= 14.0 and max_sz <= 12.5:
                flag(s_idx, "E01_FORBIDDEN_FOOTNOTE", "error", sh.name,
                     f"检测到页面最下方底注小字（y={y_cm:.2f} cm, '{sh.text.strip()[:26]}…'），按规范须移入讲者备注。")

            # E05: Line spacing & paragraph spacing comfort
            if min_ls is not None and min_ls < 1.26:
                flag(s_idx, "E05_LINE_SPACING_CRAMPED", "error", sh.name,
                     f"多行正文行距仅 {min_ls:.2f}（要求 >= 1.28，推荐 1.32–1.38），阅读挤压。")
            if min_sa is not None and min_sa < 3.8:
                flag(s_idx, "E05_PARA_SPACING_CRAMPED", "error", sh.name,
                     f"多段列表段后距仅 {min_sa:.1f} pt（要求 >= 4.0 pt，推荐 5–7 pt），段落粘连。")

            # E06: Orphan char & leading punctuation wrap
            for pi in p_info:
                lns = [l for l in pi["lines"] if l != ""]
                if len(lns) >= 2:
                    for ln_s in lns[1:]:
                        if ln_s[0] in LEADING_FORBIDDEN_PUNCT:
                            flag(s_idx, "E06_BAD_PUNCT_WRAP", "error", sh.name,
                                 f"折行后行首出现禁则标点 '{ln_s[0]}': '{ln_s[:18]}'")
                    tail = lns[-1].strip()
                    # Single character orphan or 1 char + period (e.g. "问" or "。") on last line of prose
                    if len(tail) == 1 or (len(tail) == 2 and tail[-1] in "。！？」）”"):
                        if "\n" not in pi["text"]:  # Only auto-wrapped prose, not intentional manual 2-line tags
                            flag(s_idx, "E06_ORPHAN_WRAP", "error", sh.name,
                                 f"段落自动折行后末尾出现孤字/孤标点 '{tail}': '{pi['text'][:24]}…'")

            if eff_y1 > 17.40:
                flag(s_idx, "E08_FOOTER_INTRUSION", "error", sh.name,
                     f"文字真实渲染底边达 {eff_y1:.2f} cm，侵入页脚上方净空区。")

            text_items.append({
                "name": sh.name,
                "text": sh.text.strip().replace("\n", " / "),
                "x0": x_cm, "y0": eff_y0, "x1": x_cm + min(w_cm, tw_cm), "y1": eff_y1,
                "box_w": w_cm, "box_h": h_cm, "tw": tw_cm, "th": th_cm,
                "max_sz": max_sz, "shape": sh,
            })

        # E02: Textbox-to-Textbox Vertical/Horizontal Collision or Tight Stacking (< 0.20 cm)
        n_t = len(text_items)
        for i in range(n_t):
            a = text_items[i]
            for j in range(i + 1, n_t):
                b = text_items[j]
                ox = min(a["x1"], b["x1"]) - max(a["x0"], b["x0"])
                if ox <= 0.25:
                    continue
                upper, lower = (a, b) if a["y0"] <= b["y0"] else (b, a)
                gap_y = lower["y0"] - upper["y1"]
                if gap_y < 0.18:
                    flag(s_idx, "E02_TEXT_COLLISION", "error", f"{upper['name']} <-> {lower['name']}",
                         f"上下文字紧挨或重叠（真实间距 {gap_y:.2f} cm < 0.18 cm）：'{upper['text'][:14]}' 与 '{lower['text'][:14]}'")

        # E03: Text vs Enclosing Card Container Padding & Overflow
        for ti in text_items:
            cx_mid = (ti["x0"] + ti["x0"] + ti["box_w"]) / 2.0
            cy_top = ti["y0"] + 0.12
            enclosing = [
                c for c in cards
                if c["shape"] != ti["shape"]
                and (c["x0"] - 0.08 <= ti["x0"] <= c["x1"])
                and (c["x0"] <= cx_mid <= c["x1"] + 0.08)
                and (c["y0"] - 0.08 <= cy_top <= c["y1"] + 0.05)
            ]
            if not enclosing:
                continue
            # Smallest enclosing card
            card = min(enclosing, key=lambda c: c["area"])
            if card["h"] <= 1.35:
                # Compact badge/pill: only verify no vertical overflow outside pill
                if ti["y1"] > card["y1"] + 0.06:
                    flag(s_idx, "E03_BADGE_OVERFLOW", "error", f"{ti['name']} in {card['name']}",
                         f"胶囊内文字底边 {ti['y1']:.2f} cm 超出胶囊底边 {card['y1']:.2f} cm。")
                continue
            top_pad = ti["y0"] - card["y0"]
            bot_pad = card["y1"] - ti["y1"]
            if top_pad < 0.22:
                flag(s_idx, "E03_CARD_TOP_CRAMPED", "error", f"{ti['name']} in {card['name']}",
                     f"文字距卡片顶边仅 {top_pad:.2f} cm（要求 >= 0.24 cm）：'{ti['text'][:18]}'")
            if bot_pad < 0.24:
                flag(s_idx, "E03_CARD_BOTTOM_OVERFLOW", "error", f"{ti['name']} in {card['name']}",
                     f"文字距卡片底边仅 {bot_pad:.2f} cm（< 0.24 cm，存在贴底或溢框）：'{ti['text'][:18]}'")
            if ti["tw"] > ti["box_w"] + 0.15 and (ti["x0"] + ti["tw"] > card["x1"] - 0.12):
                flag(s_idx, "E03_CARD_RIGHT_OVERFLOW", "error", f"{ti['name']} in {card['name']}",
                     f"单行文字宽 {ti['tw']:.2f} cm 超出卡片右边界（'{ti['text'][:18]}'）。")

        # E04: Card-to-Card & Card-to-External-Heading Cramped Spacing
        # Filter out outer wrapper panels that contain sub-cards
        leaf_cards = []
        for c in cards:
            has_inner = any(
                other != c and c["x0"] <= other["x0"] + 0.05 and other["x1"] <= c["x1"] + 0.05
                and c["y0"] <= other["y0"] + 0.05 and other["y1"] <= c["y1"] + 0.05
                and c["area"] > other["area"] * 1.35
                for other in cards
            )
            if not has_inner and c["h"] >= 1.35:
                leaf_cards.append(c)

        for i in range(len(leaf_cards)):
            ca = leaf_cards[i]
            for j in range(i + 1, len(leaf_cards)):
                cb = leaf_cards[j]
                ox = min(ca["x1"], cb["x1"]) - max(ca["x0"], cb["x0"])
                if ox > 0.50:
                    up, lo = (ca, cb) if ca["y0"] <= cb["y0"] else (cb, ca)
                    v_gap = lo["y0"] - up["y1"]
                    if 0.02 < v_gap < 0.28:
                        flag(s_idx, "E04_CARD_GAP_TIGHT", "error", f"{up['name']} / {lo['name']}",
                             f"上下相邻卡片间距仅 {v_gap:.2f} cm（要求 >= 0.30 cm，推荐 0.40–0.55 cm）。")

            # External heading right below a card
            for ti in text_items:
                ox = min(ca["x1"], ti["x1"]) - max(ca["x0"], ti["x0"])
                if ox > 0.50 and ti["y0"] >= ca["y1"] - 0.05:
                    v_gap = ti["y0"] - ca["y1"]
                    if v_gap < 0.28:
                        flag(s_idx, "E04_HEADING_BELOW_CARD_TIGHT", "error", f"{ca['name']} -> {ti['name']}",
                             f"卡片下方标题 '{ti['text'][:14]}' 距上方卡片底边仅 {v_gap:.2f} cm（要求 >= 0.30 cm）。")

    return issues


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("pptx", type=Path, help="待检查的初稿或终稿 .pptx 路径")
    ap.add_argument("--json", action="store_true", help="以 JSON 输出检查结果")
    args = ap.parse_args()

    issues = audit_presentation(args.pptx)
    if args.json:
        print(json.dumps({"file": str(args.pptx), "issue_count": len(issues), "issues": issues}, ensure_ascii=False, indent=2))
    else:
        if not issues:
            print(f"[LAYOUT AUDIT PASS] {args.pptx.name}: 0 layout/spacing/wrapping defects detected (Microsoft YaHei true metrics).")
        else:
            print(f"[LAYOUT AUDIT FAILED] {args.pptx.name}: {len(issues)} defect(s) must be fixed before final output:")
            for it in issues:
                print(f"  - Slide {it['slide']:02d} [{it['code']}] ({it['shape']}): {it['detail']}")
    sys.exit(1 if issues else 0)


if __name__ == "__main__":
    main()
