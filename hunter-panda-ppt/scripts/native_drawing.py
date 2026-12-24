"""PowerPoint drawing primitives, in points on the 960 × 540 Hunter Panda PPT canvas."""

import re
import unicodedata
from contextlib import contextmanager
from math import ceil, cos, radians, sin, tan

from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Pt

INK, BODY, DARK, RED = "1A1A1A", "525252", "393939", "00C560"
BRAND = RED
EDGE, PALE, WHITE = "BCBCBC", "F1F1F1", "FFFFFF"
GLASS = ("FAFAFA", "E5E5E5", "C8C8C8")
STEEL = ("BCBCBC", "FAFAFA", "E5E5E5", "A0A0A0")

# Hunter Panda Brand Chromatic Palette: (vivid, deep, pale, face_grad, bevel_grad)
PALETTE = {
    "focus": ("00A854", "007036", "ECFBF3", ("EFFCF5", "B8F0D2", "63D99B"), ("1D8E52", "5AC48A", "0E6B3A")),
    "blue": ("1890FF", "0E5CAD", "EAF4FF", ("EDF6FF", "BDE0FF", "6CB8FF"), ("287AD0", "6FB2F2", "1358A1")),
    "orange": ("F27B18", "A84D06", "FFF3E8", ("FFF5EC", "FFD7B3", "FFA95E"), ("CC6D1B", "F2A45E", "994B0A")),
    "teal": ("129E94", "0B6B64", "E6F8F6", ("EAF9F8", "B6EBE6", "67D1C7"), ("1D867E", "62C2B9", "0F5E58")),
    "indigo": ("5066C6", "2F408C", "EEF1FC", ("F1F3FD", "CBD3F7", "8E9FE9"), ("4C5DA8", "8E9CD8", "344282")),
    "gold": ("D69800", "8C6200", "FEF8E4", ("FFF9E8", "FAE5A2", "EFC956"), ("B88918", "E4BF5A", "8C660C")),
}
NON_FOCUS_SERIES = ("blue", "orange", "teal", "indigo", "gold")
FULL_SERIES = ("focus", "blue", "orange", "teal", "indigo", "gold")
TINT_BY_VIVID = {v[0]: v[2] for v in PALETTE.values()}
CHART_BAR_DEFAULT = "4AA8FF"
CHART_WF_POS, CHART_WF_NEG, CHART_WF_TOTAL = "00A854", "E5484D", "4E6E8E"
APPROVED_CHROMATIC = {
    c[:6]
    for entry in PALETTE.values()
    for item in entry
    for c in (item if isinstance(item, tuple) else (item,))
} | {"00C560", "00823E", "4AA8FF", "E5484D", "4E6E8E", "DCEBF8"}


def swatch(i, focus=-1):
    """Return (vivid, deep, pale, face_grad, bevel_grad) in Hunter Panda's chromatic system."""
    if focus >= 0:
        if i == focus:
            return PALETTE["focus"]
        slot = i - 1 if i > focus else i
        return PALETTE[NON_FOCUS_SERIES[slot % len(NON_FOCUS_SERIES)]]
    return PALETTE[FULL_SERIES[i % len(FULL_SERIES)]]


def sub(node, tag, **attrs):
    item = OxmlElement("a:" + tag)
    for k, v in attrs.items():
        item.set(k, str(v))
    node.append(item)
    return item


def paint(s, fill=None, stroke=None, weight=1, angle=0):
    props = s._element.spPr
    if isinstance(fill, tuple):
        s.fill.gradient()
        grad = props.find(qn("a:gradFill"))
        grad.clear()
        stops = sub(grad, "gsLst")
        for i, c in enumerate(fill):
            stop = sub(stops, "gs", pos=round(i * 100000 / (len(fill) - 1)))
            rgb = sub(stop, "srgbClr", val=c[:6])
            if len(c) > 6:
                sub(rgb, "alpha", val=round(float(c[6:]) * 1000))
        sub(grad, "lin", ang=int(angle % 360 * 60000), scaled=0)
    elif fill:
        s.fill.solid()
        s.fill.fore_color.rgb = RGBColor.from_string(fill)
    else:
        s.fill.background()
    if stroke:
        s.line.color.rgb = RGBColor.from_string(stroke)
        s.line.width = Pt(weight)
        s.line._get_or_add_ln().set("cap", "rnd")
        sub(s.line._get_or_add_ln(), "round")
    else:
        s.line.fill.background()
    style = s._element.find(qn("p:style"))
    if style is not None:
        s._element.remove(style)
    return s


def length(value):
    return sum(
        1
        if unicodedata.east_asian_width(c) in "WF"
        else 0.3
        if c in " il.,·"
        else 0.91
        if c in "MW@%m"
        else 0.62
        for c in value
    )


def lines(text, width, size, limit):
    """Respect hard breaks and keep Latin words, numbers and closing punctuation together."""
    out = []
    for phrase in text.split("\n"):
        tokens = re.findall(r"[\w./%+-]+|.", phrase, re.ASCII)
        while length(phrase) * size > width and tokens:
            room = width / size
            prefix = 0
            breaks = []
            for j, tok in enumerate(tokens[:-1], 1):
                prefix += length(tok)
                if prefix > room:
                    break
                if tokens[j] not in "，。、：；！？）》」”.,:;%?!" and tok not in "（《「“(":
                    breaks.append((j, prefix, tok))
            if not breaks:
                break
            remaining = length(phrase)
            target = remaining / ceil(remaining / room)
            usable = [z for z in breaks if remaining - z[1] <= room * (limit - len(out) - 1)]
            j = min(
                usable or breaks, key=lambda z: abs(z[1] - target) - (3 if z[2] in "，。、：；！？ " else 0)
            )[0]
            out.append("".join(tokens[:j]))
            tokens = tokens[j:]
            phrase = "".join(tokens)
        out.append(phrase)
    if len(out) > limit or any(length(row) * size > width + 1 for row in out):
        raise ValueError(f"文字超出 {width:.0f}pt × {limit} 行，请改用宽栏或调整分行：{text}")
    return out


def typeset(tf, rows, size, color=INK, bold=False, align="l"):
    tf.clear()
    tf.margin_top = tf.margin_bottom = tf.margin_left = tf.margin_right = 0
    tf.word_wrap = False
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    gap = round(size * 0.25, 1)
    for i, row in enumerate(rows):
        p = tf.add_paragraph() if i else tf.paragraphs[0]
        p.alignment = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}[align]
        p.space_before = Pt(0)
        p.space_after = Pt(gap if i < len(rows) - 1 else 0)
        p.line_spacing = 1.36
        pr = p._p.get_or_add_pPr()
        pr.set("marL", "0")
        pr.set("indent", "0")
        sub(pr, "buNone")
        run = p.add_run()
        run.text = row
        f = run.font
        f.name, f.size, f.bold, f.color.rgb = "Arial", Pt(size), bold, RGBColor.from_string(color)
        rp = run._r.get_or_add_rPr()
        rp.set("lang", "zh-CN")
        sub(rp, "ea", typeface="Microsoft YaHei")


def point(x, y, r, deg):
    return x + r * cos(radians(deg)), y + r * sin(radians(deg))


def arc(x, y, r, start, end, ry=None):
    """List of points. A 6-tuple denotes two cubic control points and the endpoint."""
    ry = r if ry is None else ry
    n = max(1, ceil(abs(end - start) / 90))
    a = radians(start)
    inc = radians(end - start) / n
    k = 4 / 3 * tan(inc / 4)
    commands = [(x + r * cos(a), y + ry * sin(a))]
    for _ in range(n):
        b = a + inc
        commands.append(
            (
                x + r * (cos(a) - k * sin(a)),
                y + ry * (sin(a) + k * cos(a)),
                x + r * (cos(b) + k * sin(b)),
                y + ry * (sin(b) - k * cos(b)),
                x + r * cos(b),
                y + ry * sin(b),
            )
        )
        a = b
    return commands


class Canvas:
    def __init__(self, slide):
        self.slide = slide
        self.shapes = slide.shapes

    @contextmanager
    def group(self, name):
        start = len(self.shapes)
        yield
        shapes = list(self.shapes)[start:]
        if len(shapes) > 1:
            self.shapes.add_group_shape(shapes).name = name

    def text(self, x, y, w, text, size, color=INK, bold=False, align="l", limit=1):
        """Position the complete block by its vertical centre."""
        rows = lines(text, w, size, limit)
        h = size * 1.42 * len(rows)
        if x < 0 or x + w > 960.01 or y - h / 2 < 0 or y + h / 2 > 508:
            raise ValueError("文字越过内容边界：" + text)
        s = self.shapes.add_textbox(Pt(x), Pt(y - h / 2), Pt(w), Pt(h))
        s.name = text.replace("\n", " ")[:40]
        typeset(s.text_frame, rows, size, color, bold, align)
        return s

    def shape(self, name, x, y, w, h, fill, line=None, sw=1, angle=0, oval=False):
        kind = MSO_SHAPE.OVAL if oval else MSO_SHAPE.RECTANGLE
        s = self.shapes.add_shape(kind, *map(Pt, (x, y, w, h)))
        s.name = name
        return paint(s, fill, line, sw, angle)

    def dot(self, x, y, r, fill, line=None, sw=1, name="定位点", angle=45):
        return self.shape(name, x - r, y - r, r * 2, r * 2, fill, line, sw, angle, True)

    def path(self, name, coords, fill=None, stroke=None, sw=1, angle=0):
        """Real DrawingML freeform. None starts a new subpath. No raster or SVG wrapper."""
        pairs = [(pt[j], pt[j + 1]) for pt in coords if pt for j in range(0, len(pt), 2)]
        xs, ys = zip(*pairs, strict=False)
        x, y = min(xs), min(ys)
        w, h = max(0.01, max(xs) - x), max(0.01, max(ys) - y)
        s = self.shape(name, x, y, w, h, fill, stroke, sw, angle)
        props = s._element.spPr
        geom = OxmlElement("a:custGeom")
        props.replace(props.find(qn("a:prstGeom")), geom)
        for k in ("avLst", "gdLst", "ahLst", "cxnLst"):
            sub(geom, k)
        sub(geom, "rect", l="l", t="t", r="r", b="b")
        path = sub(sub(geom, "pathLst"), "path", w=Pt(w), h=Pt(h), fill="norm" if fill else "none")
        move = True
        for pt in coords:
            if pt is None:
                move = True
                continue
            cmd = sub(path, "moveTo" if move else "lnTo" if len(pt) == 2 else "cubicBezTo")
            for j in range(0, len(pt), 2):
                sub(cmd, "pt", x=Pt(pt[j] - x), y=Pt(pt[j + 1] - y))
            move = False
        return s

    def poly(self, name, coords, fill, stroke=None, sw=1, angle=0):
        return self.path(name, coords + [coords[0]], fill, stroke, sw, angle)

    def line(self, coords, color=EDGE, sw=1, name="引线"):
        return self.path(name, coords, None, color, sw)

    def icon(self, name, x, y, size=22, color=DARK, sw=None, badge="none", accent=RED, focus=False, tint=None):
        """Draw a native DrawingML vector icon centered at (x, y) in points."""
        stroke_col = PALETTE["focus"][0] if focus else color
        stroke_w = sw if sw is not None else max(1.1, round(size * 0.082, 2))
        r_badge = size * 0.82
        soft_bg = tint or TINT_BY_VIVID.get(stroke_col, PALE)
        ring_col = stroke_col if stroke_col in TINT_BY_VIVID else (PALETTE["focus"][0] if focus else EDGE)
        builtin_keys = {
            "target", "image", "judge", "archive", "search", "record",
            "user", "ruler", "settings", "layers", "chip", "check",
        }

        def _glyph(g_pt):
            if name in builtin_keys:
                from native_infographics import icon as builtin_icon

                builtin_icon(self, name, x, y, g_pt * 0.52, stroke_col, PALETTE["focus"][0] if focus else stroke_col)
            else:
                from native_icons import draw_icon

                pt_to_cm = 2.54 / 72.0
                draw_icon(
                    self.slide,
                    name,
                    (x - g_pt / 2.0) * pt_to_cm,
                    (y - g_pt / 2.0) * pt_to_cm,
                    size_cm=g_pt * pt_to_cm,
                    color=stroke_col,
                    stroke_pt=stroke_w,
                )

        if badge == "none":
            _glyph(size)
            return
        with self.group(f"图标锚点 · {name}"):
            if badge == "soft":
                self.dot(
                    x, y, r_badge, soft_bg,
                    stroke_col if (focus or stroke_col in TINT_BY_VIVID) else None,
                    1.35 if focus else (0.75 if stroke_col in TINT_BY_VIVID else 0),
                    name="图标衬底",
                )
            elif badge == "ring":
                self.dot(x, y, r_badge, WHITE, ring_col, 1.5 if focus else 1.15, name="图标细环")
            _glyph(size * 0.9)

    def connector(self, start, end, arrow=True):
        s = self.shapes.add_connector(MSO_CONNECTOR.ELBOW, 0, 0, 0, 0)
        s.name = start.name + " → " + end.name if arrow else start.name + " / " + end.name
        s.begin_connect(start, 3)
        s.end_connect(end, 1)
        s.line.color.rgb = RGBColor.from_string(DARK)
        s.line.width = Pt(1.3)
        if arrow:
            sub(s.line._get_or_add_ln(), "tailEnd", type="triangle", w="med", len="med")
        return s
