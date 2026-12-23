"""Compositions for records with explicit evidence. No automatic example data."""

from math import sqrt

from native_drawing import BODY, INK, RED, WHITE, arc, length, point
from native_illustrations import camera, cylinder, illustrated
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE
from pptx.oxml import parse_xml
from pptx.util import Pt

CARBON, ACCENT, SLATE = "282828", "00C560", "525252"
MID, LIGHT, HAIR = "A0A0A0", "F6F6F6", "C8C8C8"
RIM = ("727272", "EBEBEB", "FFFFFF", "BCBCBC", "727272", "DCDCDC")
TINT = ("FAFAFA", "E5E5E5", "BCBCBC")
FROST = ("FFFFFF", "F6F6F6", "E5E5E5")
GRAPHITE = ("A0A0A0", "525252", "363636")
SATIN = ("EBEBEB", "BCBCBC", "828282")


def ticks(c, x, y, r, start, end, n, major=5, size=9, co=CARBON):
    strokes = []
    for i in range(n + 1):
        a = start + (end - start) * i / n
        strokes += [point(x, y, r - (size if i % major == 0 else size * 0.41), a), point(x, y, r, a), None]
    c.line(strokes, co, 0.78, "刻线")


def corners(c, x, y, w, h, arm=7, col=RED, width=1.7):
    marks = []
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        u, v = x + a * w / 2, y + b * h / 2
        marks.extend([(u - arm * a, v), (u, v), (u, v - b * arm), None])
    c.line(marks, col, width, "取景角")


def icon(c, key, x, y, r=16, co=CARBON, accent=ACCENT):
    """Small semantic line art with consistent optical weight, in a 32×32 design grid."""
    k = r / 16

    def draw(coords, color=co, sw=1.9):
        c.line(
            [
                None if z is None else tuple((y if i % 2 else x) + p * k for i, p in enumerate(z))
                for z in coords
            ],
            color,
            k * sw,
            "轮廓",
        )

    def dot(a, b, d, col=co):
        c.dot(x + a * k, y + b * k, d * k, None, col, 1.9 * k)

    with c.group("图意 · " + key):
        if key == "target":
            corners(c, x, y, 26 * k, 26 * k, 6 * k, co, 2 * k)
            dot(0, 0, 8, accent)
            draw([(-10, 0), (-4, 0), None, (4, 0), (10, 0), None, (0, -10), (0, -4), None, (0, 4), (0, 10)])
            c.dot(x, y, 1.7 * k, accent)
        elif key == "image":
            draw([(-14, 11), (-14, -10), (13, -10), (13, 11), (-14, 11)])
            draw([(-13, 6), (-6, -1), (-1, 4), (5, -4), (12, 3)], accent)
            dot(-5, -5, 1.6)
        elif key == "judge":
            draw([(-13, -7), (13, -7), None, (0, -13), (0, 11), None, (-7, 12), (7, 12)])
            draw(
                [(-10, -7), (-15, 4), (-5, 4), (-10, -7), None, (10, -7), (5, 4), (15, 4), (10, -7)],
                accent,
                1.5,
            )
            draw([(-15, 4), (-13, 9, -7, 9, -5, 4), None, (5, 4), (7, 9, 13, 9, 15, 4)])
        elif key == "archive":
            for j in (11, 4, -3, -10):
                c.line(
                    arc(x, y + j * k, 12 * k, 0, 360 if j == -10 else 180, 3.8 * k),
                    co if j != 4 else accent,
                    1.8 * k,
                )
            draw([(-12, -10), (-12, 11), None, (12, -10), (12, 11)])
        elif key == "search":
            dot(-3, -3, 10)
            draw([(4, 4), (13, 13)], co, 3)
            draw([(-8, -1), (-5, -4), (-2, -2), (2, -6)], accent, 2)
        elif key == "record":
            draw(
                [
                    (-5, -11),
                    (-11, -11),
                    (-11, 13),
                    (10, 13),
                    (10, -11),
                    (5, -11),
                    None,
                    (-5, -14),
                    (5, -14),
                    (5, -8),
                    (-5, -8),
                    (-5, -14),
                ]
            )
            draw([(-6, 2), (-2, 6), (6, -3)], accent, 2.4)
        elif key == "user":
            dot(0, -7, 6)
            draw([(-12, 13), (-12, 0, 12, 0, 12, 13), (-12, 13)])
            draw([(-4, 5), (0, 9), (4, 5)], accent)
        elif key == "ruler":
            draw([(-13, 6), (6, -13), (13, -6), (-6, 13), (-13, 6)])
            draw(
                [(-9, 2), (-5, 6), None, (-5, -2), (-2, 1), None, (-1, -6), (3, -2), None, (3, -10), (6, -7)],
                accent,
            )
        elif key == "settings":
            for i in range(3):
                u, v = -10 + i * 10, (4, -6, 1)[i]
                draw([(u, -13), (u, v - 3), None, (u, v + 3), (u, 13)])
                dot(u, v, 3, accent)
        elif key == "layers":
            draw([(-14, -6), (0, -13), (14, -6), (0, 1), (-14, -6)])
            for i in (0, 6):
                draw([(-14, i), (0, i + 7), (14, i)], accent if not i else co)
        elif key == "chip":
            for w in (20, 11):
                c.shape(
                    "芯片",
                    x - k * w / 2,
                    y - k * w / 2,
                    k * w,
                    k * w,
                    None,
                    co if w == 20 else accent,
                    1.6 * k,
                )
            for j in (-6, 0, 6):
                draw(
                    [
                        (j, -10),
                        (j, -14),
                        None,
                        (j, 10),
                        (j, 14),
                        None,
                        (-10, j),
                        (-14, j),
                        None,
                        (10, j),
                        (14, j),
                    ]
                )
        elif key == "check":
            draw([(-12, 1), (-4, 9), (12, -9)], accent, 3)
            c.line(arc(x, y, 14 * k, -20, 307), co, 1.6 * k)
        else:
            raise ValueError("请补充对应的原生图标：" + key)


def info(c, i, x, y, w):
    term, value = c.d["evidence"][i]
    tw = max(44, length(term) * 12 + 15)
    c.text(x, y, tw, term, 12, BODY)
    c.line([(x + tw - 6, y - 6), (x + tw - 6, y + 6)], MID, 0.9, "字段")
    c.text(x + tw + 4, y, w - tw - 4, value, 13, CARBON, True)


def title_color(c, i):
    return RED if i == c.focus else CARBON


def hub(c, x, y, r, key):
    """Metallic rim and a single line pictogram."""
    c.dot(x, y, r + 3, RIM, WHITE, 1, angle=55)
    c.dot(x, y, r, WHITE, CARBON, 0.65)
    c.dot(x, y, r - 3, FROST, WHITE, 0.75)
    icon(c, key, x, y, r * 0.62)


def dial(c):
    x, y = 224, 298
    m = c.n
    with c.group("章节导航 · 分段索引盘"):
        c.dot(x, y, 180, ("FAFAFA", "EBEBEB"), angle=60)
        c.dot(x, y, 166, WHITE, HAIR, 0.8)
        ticks(c, x, y, 176, -90, 270, 120, 5, 8)
        for j in range(m):
            a, b = -90 + 360 * j / m + 1, -90 + 360 * (j + 1) / m - 1
            v = j == c.focus
            c.poly(
                "章节分区",
                arc(x, y, 162, a, b) + arc(x, y, 128, b, a),
                RED if v else TINT,
                WHITE,
                0.7,
                (a + b) / 2 + 65,
            )
            u, t = point(x, y, 145, (a + b) / 2)
            c.text(u - 23, t, 46, f"{j + 1:02d}", 15, WHITE if v else CARBON, True, "c")
            if v:
                c.line(arc(x, y, 164, a, b), RED, 3, "当前章节")
        c.dot(x, y, 124, RIM, WHITE, 0.8, angle=37)
        c.dot(x, y, 118, WHITE, CARBON, 0.8)
        for j in range(10):
            a = j * 36
            c.poly(
                "内圈折面",
                arc(x, y, 115, a, a + 36) + [point(x, y, 91, a + 63), point(x, y, 91, a + 27)],
                ("AFAFAF", "F6F6F6"),
                WHITE,
                0.9,
                a + 30,
            )
        c.dot(x, y, 91, WHITE, WHITE, 1.5)
        c.text(x - 75, y - 54, 150, "当前章节", 13, CARBON, True, "c")
        c.text(x - 81, y - 5, 162, f"{c.focus + 1:02d}", 73, INK, True, "c")
        c.line([(x - 13, y + 33), (x + 13, y + 33)], RED, 2.5)
        c.text(x - 85, y + 56, 170, c.items[c.focus][0], 18, INK, True, "c")
    step = 366 / m
    for i, (a, b) in enumerate(c.items):
        t = 293 + (i - (m - 1) / 2) * step
        co = title_color(c, i)
        with c.group("章节 · " + a):
            if i == c.focus:
                c.poly(
                    "章节选中",
                    [
                        (438, t),
                        (459, t - step * 0.44),
                        (918, t - step * 0.44),
                        (918, t + step * 0.44),
                        (459, t + step * 0.44),
                    ],
                    ("E5E5E5", "F6F6F6", "FFFFFF"),
                )
            if i < m - 1:
                c.line([(467, t + step / 2), (917, t + step / 2)], HAIR, 0.8)
            c.text(466, t, 56, f"{i + 1:02d}", 28, co, True)
            icon(c, c.d["symbols"][i], 541, t, 17, co)
            c.text(580, t - 14, 193, a, 19, RED if i == c.focus else INK, True)
            c.text(580, t + 15, 339, b, 14, BODY)
            c.text(770, t - 13, 147, "   ".join(c.d["evidence"][i]), 12, CARBON, True, "r")


def loop(c):
    x, y = 480, 300
    with c.group("复用对象"):
        c.dot(x, y, 182, ("FFFFFF", "E5E5E5"), HAIR, 0.55)
        ticks(c, x, y, 180, 0, 360, 144, 6, 8, CARBON)
        c.dot(x, y, 168, WHITE)
        c.dot(x, y, 108, RIM, WHITE, 1, angle=37)
        c.dot(x, y, 101, WHITE, CARBON, 0.75)
        c.dot(x, y, 92, FROST, HAIR, 0.7, angle=60)
        if c.d.get("center_symbol"):
            icon(c, c.d["center_symbol"], x, y - 25, 27, CARBON, ACCENT)
        c.text(x - 79, y + 22 if c.d.get("center_symbol") else y, 158, c.d["subject"], 21, INK, True, "c", 2)
    for j in range(4):
        a = -90 + 90 * j
        b = a + 90
        angle = a + 45
        dx, dy = point(x, y, 139, angle)
        with c.group("环节 · " + c.items[j][0]):
            for dy0, fill in (
                (5, ("A0A0A0", "BCBCBC")),
                (0, (GRAPHITE, SATIN, ("727272", "525252", "444444"), ("EBEBEB", "D2D2D2", "929292"))[j]),
            ):
                arrow = (
                    arc(x, y + dy0, 165, a + 1, b - 1)
                    + [point(x, y + dy0, 138, b + 10)]
                    + arc(x, y + dy0, 111, b - 1, a + 1)
                    + [point(x, y + dy0, 138, a + 12)]
                )
                c.poly("顺时针递交", arrow, fill, WHITE, 1.1, angle + 45)
            c.line(arc(x, y, 159, a + 11, b - 9), "EBEBEB", 0.65)
            c.line(arc(x, y, 117, a + 12, b - 10), "DCDCDC", 0.6)
            if j == c.focus:
                c.line(arc(x, y, 168, a + 4, b - 4), RED, 3)
            hub(c, dx, dy, 27, c.d["symbols"][j])
            right = j < 2
            top = j in (0, 3)
            xx = 690 if right else 42
            yy = 179 if top else 361
            co = title_color(c, j)
            c.line(
                [
                    (dx + (30 if right else -30), dy),
                    (646 if right else 314, dy),
                    (672 if right else 288, yy + 6),
                    (682 if right else 278, yy + 6),
                ],
                co,
                1.1,
            )
            c.dot(682 if right else 278, yy + 6, 3, co)
            c.text(xx, yy, 51, f"{j + 1:02d}", 27, co, True)
            c.text(xx + 57, yy, 169, c.items[j][0], 20, INK, True)
            c.text(xx, yy + 36, 228, c.items[j][1], 14, BODY, False, "l", 2)
            c.line([(xx, yy + 66), (xx + 223, yy + 66)], HAIR, 0.8)
            info(c, j, xx, yy + 84, 228)


def conveyor(c):
    w = 868 / c.n
    with c.group("交接主线"):
        c.poly(
            "交接轴",
            [(42, 174), (897, 174), (918, 182), (897, 190), (42, 190)],
            ("F6F6F6", "D2D2D2", "DCDCDC"),
        )
        c.line([(42, 182), (897, 182)], MID, 0.9)
    for i, (a, b) in enumerate(c.items):
        x = 42 + i * w
        cx = x + w / 2
        co = title_color(c, i)
        with c.group("交付 · " + a):
            if i:
                c.line([(x, 233), (x, 408)], HAIR, 0.75, "交接边界")
            c.text(x, 125, w, c.d["roles"][i], 14, CARBON, True, "c")
            hub(c, cx, 182, 31, c.d["symbols"][i])
            end = x + w - 2
            g = RED if i == c.focus else GRAPHITE
            c.poly(
                "阶段折带",
                [(x, 237), (end - 14, 237), (end, 261), (end - 14, 285), (x, 285), (x + 14 if i else x, 261)],
                FROST,
                angle=88,
            )
            c.poly(
                "方向",
                [(x, 237), (x + 44, 237), (x + 57, 261), (x + 44, 285), (x, 285), (x + 14 if i else x, 261)],
                g,
                angle=45,
            )
            c.text(x + 14, 261, 33, f"{i + 1:02d}", 17, WHITE, True, "c")
            c.text(x + 61, 261, w - 75, a, 18, RED if i == c.focus else INK, True, "c")
            c.text(x + 7, 328, w - 14, b, 15, BODY, False, "c", 2)
            c.line([(cx, 361), (cx, 386)], MID, 1.1)
            c.poly("产出", [(cx - 5, 382), (cx, 389), (cx + 5, 382)], co)
            label, record = c.d["evidence"][i]
            c.poly(
                "交接文件",
                [(x + 4, 401), (end - 15, 401), (end - 2, 414), (end - 2, 473), (x + 4, 473)],
                ("F6F6F6", "EBEBEB"),
                angle=76,
            )
            c.poly("折角", [(end - 15, 401), (end - 15, 414), (end - 2, 414)], "BCBCBC")
            c.text(x + 7, 419, w - 14, label, 12, BODY, False, "c")
            c.text(x + 7, 450, w - 14, record, 16, co, True, "c")


def channel(c):
    pivot = c.d["pivot"] - 1
    x, y = 480, 295
    for incoming in (True, False):
        ids = [a - 1 if incoming else b - 1 for a, b in c.d["links"] if (b if incoming else a) == pivot + 1]

        def mirror(n, incoming=incoming):
            return n if incoming else 960 - n

        for j, i in enumerate(ids):
            yy = y + (j - (len(ids) - 1) / 2) * min(130, 380 / len(ids))
            t = y + (j - (len(ids) - 1) / 2) * 30
            with c.group(c.items[i][0]):
                c.poly(
                    "传递带",
                    [
                        (mirror(250), yy - 13),
                        (mirror(315), yy - 13, mirror(329), t - 8, mirror(392), t - 8),
                        (mirror(392), t + 8),
                        (mirror(329), t + 8, mirror(315), yy + 13, mirror(250), yy + 13),
                    ],
                    ("DCDCDC", "828282", "DCDCDC") if incoming else ("DCDCDC", "A0A0A0", "EBEBEB"),
                    angle=0,
                )
                c.line([(mirror(250), yy), (mirror(315), yy, mirror(329), t, mirror(392), t)], WHITE, 0.85)
                xx, ty = (355, t + 0.10 * (yy - t)) if incoming else (670, yy + 0.12 * (t - yy))
                ratio = ((t - yy) if incoming else (yy - t)) * 0.007
                norm = sqrt(1 + ratio**2)
                c.poly(
                    "流向",
                    [
                        (xx + (u - ratio * v) / norm, ty + (v + ratio * u) / norm)
                        for u, v in [(-6, -5.8), (7, 0), (-6, 5.8)]
                    ],
                    WHITE,
                )
                hub(c, mirror(250), yy, 23, c.d["symbols"][i])
                c.block(i, 42 if incoming else 754, yy - 9, 167, "r" if incoming else "l", 18, 13, 2)
                field, val = c.d["evidence"][i]
                c.text(
                    41 if incoming else 752,
                    yy + 35,
                    168,
                    field + "   " + val,
                    12,
                    CARBON,
                    True,
                    "r" if incoming else "l",
                )
    with c.group(c.items[pivot][0]):
        c.dot(x, y, 115, ("EBEBEB", "BCBCBC", "DCDCDC"), WHITE, 1)
        c.dot(x, y, 105, WHITE, CARBON, 0.8)
        for j in (0, 180):
            c.line(arc(x, y, 109, j - 58, j + 58), SLATE if j == 0 else CARBON, 4)
        for idx in (2, 1, 0):
            cylinder(c, x, 232 + idx * 13, 36, 12, 8, ("626262", "BCBCBC", "727272", "444444"))
            c.dot(x - 22, 246 + idx * 13, 1.7, WHITE)
        c.text(x - 88, y + 3, 176, c.items[pivot][0], 20, INK, True, "c")
        c.text(x - 93, y + 31, 186, c.items[pivot][1], 14, BODY, False, "c")
        c.text(x - 76, y + 60, 152, "   ".join(c.d["evidence"][pivot]), 12, title_color(c, pivot), True, "c")


def proportion(c, x, y, data, labels):
    # Preserve the four original counts in the editable chart's embedded workbook.
    values = CategoryChartData()
    values.categories = labels
    values.add_series("样本数", data)
    frame = c.shapes.add_chart(XL_CHART_TYPE.DOUGHNUT, Pt(x - 101), Pt(y - 101), Pt(202), Pt(202), values)
    frame.name = "判定分歧 · 编辑数据可查四格计数"
    chart = frame.chart
    chart.has_legend = chart.has_title = False
    chart.chart_style = 2
    hole = chart._chartSpace.xpath(".//c:holeSize")
    if hole:
        hole[0].set("val", "79")
    for i, pt in enumerate(chart.series[0].points):
        pt.format.fill.solid()
        pt.format.fill.fore_color.rgb = RGBColor.from_string(ACCENT if i < 2 else "DCDCDC")
        pt.format.line.fill.background()
    chart._chartSpace.xpath("./c:txPr")[0].addprevious(
        parse_xml(
            '<c:spPr xmlns:c="http://schemas.openxmlformats.org/drawingml/2006/chart" xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><a:noFill/><a:ln><a:noFill/></a:ln></c:spPr>'
        )
    )


def paired_counts(c):
    """The axes must be in matching order. Recompute agreement from the four observed counts."""
    data = c.d["counts"]
    if c.d.get("comparison") != "paired":
        raise ValueError("仅当行列类别同序、非对角表示分歧且分歧须复核时，才可指定 paired")
    if not (
        len(data) == 2 and all(len(row) == 2 and all(type(n) is int and n >= 0 for n in row) for row in data)
    ):
        raise ValueError("交叉计数需要 2×2 个非负整数")
    n = sum(sum(row) for row in data)
    if not n:
        raise ValueError("样本总数须大于零")
    discord = data[0][1] + data[1][0]
    with c.group("判定维度"):
        for j, col in enumerate(c.d["columns"]):
            c.text(
                (41, 164, 392)[j], 139, 117 if j == 0 else 216, col, 15, CARBON if not j else INK, True, "c"
            )
        c.line([(41, 165), (609, 165)], CARBON, 1.3)
        for i, row in enumerate(c.items):
            yy = 235 + 139 * i
            c.text(40, yy, 117, row[0], 15, INK, True, "c")
            for j, label in enumerate(row[1:]):
                x = 164 + 228 * j
                chosen = c.d.get("cell") == [i + 1, j + 1]
                col = RED if chosen else CARBON if j == i else SLATE
                with c.group(row[0] + " · " + label):
                    c.shape(
                        "一致" if j == i else "分歧",
                        x,
                        yy - 65,
                        220,
                        130,
                        ("EBEBEB", "D2D2D2") if i == j else ("FAFAFA", "EBEBEB"),
                        angle=75,
                    )
                    if chosen:
                        corners(c, x + 110, yy, 218, 128, 14, RED, 2)
                    c.text(x + 18, yy - 19, 183, str(data[i][j]), 39, col, True)
                    c.text(x + 18, yy + 21, 183, label, 15, INK, True)
                    c.shape("同尺度底线", x + 18, yy + 46, 178, 4, WHITE)
                    if data[i][j]:
                        c.shape("占所有样本的份额", x + 18, yy + 46, 178 * data[i][j] / n, 4, col)
                    if i == j:
                        icon(c, "check", x + 185, yy - 31, 13, CARBON, ACCENT)
                    else:
                        icon(c, "search", x + 185, yy - 31, 13, col, SLATE)
    x, y = 778, 231
    with c.group("分歧占比 · 由四格合计"):
        c.dot(x, y, 112, FROST)
        ticks(c, x, y, 110, -90, 270, 100, 10, 6)
        c.dot(x, y, 99, WHITE)
    order = [(0, 1), (1, 0), (0, 0), (1, 1)]
    proportion(c, x, y, [data[i][j] for i, j in order], [c.items[i][j + 1] for i, j in order])
    with c.group("分歧率与合计"):
        c.text(x - 81, y - 25, 162, "分歧占比", 13, CARBON, True, "c")
        c.text(x - 81, y + 4, 162, f"{discord / n:.1%}", 29, INK, True, "c")
        c.text(x - 81, y + 33, 162, f"{discord} / {n}", 13, BODY, True, "c")
        for i, (term, val) in enumerate((("结论一致", n - discord), ("需要复核", discord))):
            yy = 378 + 38 * i
            c.dot(675, yy, 5, "DCDCDC" if not i else ACCENT)
            c.text(693, yy, 129, term, 15, INK, True)
            c.text(807, yy, 76, str(val), 20, CARBON if not i else SLATE, True, "r")
        c.line([(668, 397), (893, 397)], HAIR, 0.7)


def evidence_rows(c, i, y, base=478):
    col = title_color(c, i)
    a, b = c.items[i]
    with c.group(a + " · 依据"):
        if i:
            c.line([(base, y - 46), (916, y - 46)], HAIR, 0.7)
        icon(c, c.d["symbols"][i], base + 20, y - 9, 19, col, ACCENT)
        c.text(base + 63, y - 23, 844 - base, a, 19, INK, True)
        c.text(base + 63, y + 5, 855 - base, b, 14, BODY)
        info(c, i, base + 63, y + 30, 855 - base)


def plane(c, x, y, w, h, j, mark):
    def p(u, v):
        return x + (u - v) * w * 0.5, y + (u + v - 1) * h

    def plate(u, v, s, t):
        return [p(u, v), p(s, v), p(s, t), p(u, t)]

    face = plate(0, 0, 1, 1)
    c.poly(
        "玻璃截面",
        face[1:] + [(a, b + 8) for a, b in reversed(face[1:])],
        ("828282", "EBEBEB", "626262"),
        angle=10,
    )
    c.poly("底板", face, ("D2D2D2", "FAFAFA", "C8C8C8"), MID, 0.7, 20)
    c.line([face[1], face[2], face[3]], RED if mark else WHITE, 1.9)
    col = RED if mark else CARBON
    if j == "record":
        for k in range(2, -1, -1):
            dy = k * 0.055
            c.poly(
                "记录",
                plate(0.12 + dy, 0.23 - dy, 0.71 + dy, 0.93 - dy),
                WHITE if not k else "BCBCBC",
                CARBON,
                0.65,
            )
        for t in range(4):
            c.line(
                [p(0.19, 0.37 + 0.11 * t), p(0.61 if t < 3 else 0.4, 0.37 + 0.11 * t)],
                MID if t else CARBON,
                1.5,
            )
        a, b = p(0.67, 0.64)
        c.shape("核准章", a - 32, b - 13, 64, 26, GRAPHITE, WHITE, 1, 20, True)
        c.line([(a - 14, b), (a - 5, b + 6), (a + 11, b - 5)], WHITE, 2.4)
    elif j in ("target", "image"):
        c.poly(
            "画幅", plate(0.11, 0.11, 0.89, 0.89), ("828282", "E5E5E5", "A0A0A0", "727272"), WHITE, 0.9, 16
        )
        for t in range(1, 11):
            v = 0.11 + t * 0.07
            c.line([p(0.13, v), p(0.87, v)], "DCDCDC", 0.48)
        c.line(
            [
                p(*uv)
                for uv in (
                    (0.23, 0.66),
                    (0.31, 0.61),
                    (0.33, 0.54),
                    (0.45, 0.54),
                    (0.5, 0.41),
                    (0.65, 0.38),
                    (0.70, 0.25),
                )
            ],
            INK,
            1.8,
        )
        if j == "target":
            c.poly("定位框", plate(0.19, 0.17, 0.77, 0.72), None, col, 2)
            for a, b in plate(0.19, 0.17, 0.77, 0.72):
                c.dot(a, b, 2.8, WHITE, col, 0.75)
    elif j == "settings":
        for a in range(3):
            u = 0.2 + 0.22 * a
            c.poly("采集模块", plate(u, 0.17, u + 0.17, 0.83), ("F1F1F1", "A0A0A0"), WHITE, 0.7, 30)
            c.line([p(u + 0.08, 0.27), p(u + 0.08, 0.73)], CARBON, 2)
            b, d = p(u + 0.08, [0.35, 0.5, 0.68][a])
            c.shape("调节位置", b - 12, d - 4, 24, 9, GRAPHITE, WHITE, 1, 0, True)
    else:
        u, v = p(0.5, 0.5)
        icon(c, j, u, v, h * 0.6)
    for u, v in ((0.07, 0.94), (0.94, 0.07)):
        a, b = p(u, v)
        c.shape("层间基准孔", a - 4, b - 1.5, 8, 3, CARBON, WHITE, 0.55, 0, True)


def strata(c, route):
    x = 231 if route == "layers" else 480
    if route == "pyramid":
        c.shape("棱锥投影", 279, 437, 402, 59, ("FFFFFF0", "AFAFAF45", "FFFFFF0"), oval=True)
    for i in reversed(range(c.n)):
        y = 297 + (i - (c.n - 1) / 2) * 94
        with c.group("证据层 · " + c.items[i][0]):
            if route == "layers":
                plane(c, x, y, 364, 41, c.d["symbols"][i], i == c.focus)
                start = x + 122
                for t in (-1, 1):
                    if i:
                        rx = x + t * 159
                        c.line([(rx, y - 10), (rx, y - 81)], MID, 0.65, "层间定位")
            else:
                # A frustum with independent top, front and side faces.
                a = 192 * i / c.n
                b = 192 * (i + 1) / c.n - 6
                top = y - 38
                bot = y + 27

                def diamond(w, yy):
                    return [
                        (x - w, yy),
                        (x - 0.23 * w, yy - 0.109 * w),
                        (x + w, yy),
                        (x + 0.23 * w, yy + 0.109 * w),
                    ]

                p, q = diamond(a, top), diamond(b, bot)
                if a:
                    c.poly("上表面", p, ("E5E5E5", "F1F1F1", "AFAFAF"), WHITE, 0.7, 8)
                c.poly(
                    "受光面",
                    [p[0], p[3], q[3], q[0]],
                    (
                        SATIN,
                        ("C8C8C8", "A0A0A0", "828282"),
                        ("DCDCDC", "AFAFAF", "828282"),
                        ("F1F1F1", "D2D2D2", "A0A0A0"),
                    )[i],
                    WHITE,
                    0.8,
                    30,
                )
                c.poly("背光面", [p[3], p[2], q[2], q[3]], ("A0A0A0", "525252", "727272"), WHITE, 0.8, 28)
                c.line([q[0], q[3], q[2]], RED if i == c.focus else CARBON, 1.3)
                if i:
                    hatch = []
                    for k in range(1, 12):
                        t = k / 12
                        hatch += [
                            (u * (1 - t) + v * t, o * (1 - t) + s * t)
                            for (u, o), (v, s) in ((p[3], p[2]), (q[3], q[2]))
                        ] + [None]
                    c.line(hatch, "AFAFAF", 0.45, "棱面")
                    c.text(
                        x - 50 - 0.41 * a, y, 90, f"{i + 1:02d}", 22, CARBON if i > 1 else WHITE, True, "c"
                    )
                else:
                    c.text(x - 30, y + 13, 46, "01", 14, WHITE, True, "c")
                right = i % 2 == 0
                start = x + (a + b) * (0.36 if right else -0.43)
                left = 698 if right else 42
                anchor = 678 if right else 282
                top = 159 + (i // 2) * 192 + 49 * (i % 2)
                co = title_color(c, i)
                c.line([(start, y), (anchor + (-36 if right else 36), y), (anchor, top + 2)], co, 1)
                c.dot(start, y, 4, co, WHITE, 1.15)
                c.dot(anchor, top + 2, 3, co)
                icon(c, c.d["symbols"][i], left + 15, top, 16, co, ACCENT)
                c.text(left + 45, top, 174, c.items[i][0], 20, INK, True)
                c.text(left, top + 45, 221, c.items[i][1], 14, BODY, limit=2)
                c.line([(left, top + 75), (left + 220, top + 75)], HAIR, 0.8)
                info(c, i, left, top + 91, 224)
                continue
            end = 454
            co = title_color(c, i)
            c.line([(start, y), (end, y)], co, 1)
            c.dot(start, y, 4, co, WHITE, 1.15)
            c.dot(end, y, 2.4, co)
            evidence_rows(c, i, y)


def microscope(c):
    """Draw the same normalized ROI in the film and the enlarged optical window."""
    trace = c.d["trace"]
    if len(trace) < 2 or any(not 0 <= u <= 1 or not 0 <= v <= 1 for u, v in trace):
        raise ValueError("归一化轮廓需要至少两个点")
    x, y = 295, 257
    xx, yy = 720, 258

    def draw_trace(u, v, w):
        pts = [(u + w * (a - 0.5), v + w * (b - 0.5)) for a, b in trace]
        c.line([(d, e + 1.3) for d, e in pts], WHITE, 2.9, "受光缘")
        c.line(pts, INK, w / 53, "示意轮廓")
        for j in (0, -1):
            c.dot(*pts[j], 3, RED, WHITE, 0.75)

    with c.group("完整视野 · 取景位置"):
        c.shape("薄膜", 47, 143, 418, 231, ("A0A0A0", "F6F6F6", "BCBCBC", "EBEBEB", "A0A0A0"), MID, 0.8, 35)
        grain = []
        for i in range(1, 44):
            yy0 = 144 + i * 5.17
            grain.extend([(49, yy0), (465, yy0), None])
        c.line(grain, "EBEBEB", 0.45, "材料纹理")
        for a, b in ((47, 144), (47, 365)):
            c.shape("留边", a, b, 418, 8, ("626262", "BCBCBC", "727272"))
        for j in range(42):
            t = 48 + 10 * j
            c.line([(t, 143), (t, 135 if j % 5 == 0 else 139)], CARBON, 0.65)
        corners(c, x, y, 88, 88, 12, RED, 2.2)
        c.shape("取景框", x - 44, y - 44, 88, 88, None, RED, 0.75)
        draw_trace(x, y, 88)
        c.line(
            [(x + 44, y - 44), (475, y - 44), (609, 149), None, (x + 44, y + 44), (475, y + 44), (609, 365)],
            CARBON,
            1,
        )
        for j in (-1, 1):
            c.dot(475, y + 44 * j, 3, CARBON, WHITE, 0.8)
    with c.group("局部放大 · 同源轮廓"):
        c.dot(xx, yy, 151, RIM, CARBON, 0.8)
        c.dot(xx, yy, 144, WHITE, MID, 0.8)
        ticks(c, xx, yy, 142, 0, 360, 120, 5, 9)
        c.dot(xx, yy, 129, GRAPHITE, CARBON, 1)
        c.dot(xx, yy, 122, ("BCBCBC", "EBEBEB", "C8C8C8"), WHITE, 1)
        grain = []
        for t in range(-110, 111, 12):
            l = sqrt(121**2 - t * t)
            grain.extend([(xx - l, yy + t), (xx + l, yy + t), None])
        c.line(grain, "F1F1F1", 0.9, "同向纹理")
        draw_trace(xx, yy, 150)
        for j, side in ((0, -1), (-1, 1)):
            u, v = trace[j]
            px, py = xx + 150 * (u - 0.5), yy + 150 * (v - 0.5)
            c.line([(px, py), (px, py - side * 23), (px + side * 14, py - side * 23)], CARBON, 1)
            c.text(px + side * 24 - 17, py - side * 23, 34, ["A", "B"][j], 14, CARBON, True, "c")
        c.line(arc(xx, yy, 125, 216, 268), RED, 2.6)
    for i, u in enumerate((254, 720)):
        with c.group(c.items[i][0]):
            c.text(u - 183, 422, 366, c.items[i][0], 19, INK, True, "c")
            c.text(u - 193, 448, 386, c.items[i][1], 14, BODY, False, "c")
            c.text(u - 205, 477, 410, "   ".join(c.d["evidence"][i]), 13, CARBON, True, "c")


def optic_sections(c):
    camera(c, sections=True)
    for j, (a, b) in enumerate(c.items):
        y = 164 + 130 * j
        x = 117
        col = title_color(c, j)
        with c.group(a + " · 局部结构"):
            c.dot(x, y, 54, RIM, WHITE, 1)
            c.dot(x, y, 50, WHITE, CARBON, 0.7)
            c.dot(x, y, 45, ("E5E5E5", "F1F1F1"), MID, 0.6)
            if j == 0:
                for row in range(-3, 4):
                    for k in range(-3, 4):
                        if row**2 + k * k > 12:
                            continue
                        c.shape(
                            "感光单元",
                            x + 11 * k - 4.8,
                            y + 11 * row - 4.8,
                            9.6,
                            9.6,
                            GRAPHITE if (k + row) % 2 else SATIN,
                            angle=55,
                        )
                corners(c, x, y, 36, 36, 6, WHITE, 1.2)
            elif j == 1:
                for h in (-16, 0, 16):
                    c.poly(
                        "光学截面",
                        [
                            (x - 29, y + h),
                            (x - 15, y + h - 10, x + 15, y + h - 10, x + 29, y + h),
                            (x + 10, y + h + 8, x - 10, y + h + 8, x - 29, y + h),
                        ],
                        GRAPHITE,
                        CARBON,
                        0.8,
                        45,
                    )
                c.line(
                    [(x - 24, y + 29), (x + 17, y - 31), None, (x + 24, y + 29), (x - 17, y - 31)],
                    ACCENT,
                    0.8,
                )
            else:
                for t in range(-35, 36, 7):
                    w = sqrt(41**2 - t * t)
                    c.line([(x - w, y + t), (x + w, y + t)], MID, 0.7)
                c.line(
                    [(x - 22, y + 14), (x - 6, y + 2), (x + 2, y + 4), (x + 9, y - 9), (x + 22, y - 15)],
                    INK,
                    2,
                )
                corners(c, x, y, 53, 43, 8, RED, 1.6)
            u, v = [(402, 147), (388, 271), (416, 410)][j]
            c.line([(x + 54, y), (238, y), (269, v), (u, v)], col, 0.95)
            c.dot(u, v, 3.3, col, WHITE, 0.8)
            c.text(184, y - 17, 116, ["感光单元", "镜片截面", "表面纹理"][j], 13, CARBON, True)
            if j:
                c.line([(686, y - 67), (916, y - 67)], HAIR, 0.8)
            c.text(687, y - 36, 42, f"{3 - j:02d}", 19, col, True)
            c.text(731, y - 36, 183, a, 19, INK, True)
            c.text(687, y + 4, 228, b, 14, BODY, limit=2)
            info(c, j, 687, y + 44, 230)
            u, v = [(553, 149), (549, 267), (519, 415)][j]
            c.line([(u, v), (617, v), (659, y - 36), (678, y - 36)], col, 1)
            c.dot(u, v, 3.4, col, WHITE, 1)
    c.text(42, 493, 498, "成像与局部结构均为示意，未按实物比例绘制。", 11, BODY)


def objects(c):
    step = 870 / c.n
    for j in range(c.n):
        x = 480 + step * (j - (c.n - 1) / 2)
        with c.group("材料示例 · " + c.items[j][0]):
            c.shape("载物台", x - step * 0.446, 212, step * 0.892, 108, FROST, angle=95, oval=True)
            c.line(arc(x, 266, step * 0.446, 8, 172, 54), MID, 1.2)
            if j:
                c.line([(x - step / 2, 171), (x - step / 2, 465)], HAIR, 0.65)
    illustrated(c, records=True)
    for j, key in enumerate(c.d["icons"]):
        x, y = 480 + step * (j - (c.n - 1) / 2), 221
        with c.group("部件细节 · " + key):
            if key == "film":
                c.line(
                    [(x - 28, y - 26), (x - 8, y - 28), (x + 6, y - 27), (x + 15, y - 31), (x + 27, y - 32)],
                    CARBON,
                    1.45,
                )
                for dx in (-76, 76):
                    c.line([(x + dx, y - 21), (x + dx, y + 23)], ACCENT, 1.15)
                for dx in (-54, 54):
                    c.dot(x + dx, y - 28, 2.3, CARBON)
            elif key == "target":
                ticks(c, x, y, 65, 0, 360, 64, 4, 9)
                for a in range(0, 360, 90):
                    c.line(arc(x, y, 69, a + 8, a + 82), CARBON if a % 180 else SLATE, 3.2)
                c.line(arc(x, y, 33, 298, 350), RED, 2.0)
                c.line([(x + 2, y - 2), (x + 23, y - 22), (x + 44, y - 22)], RED, 1.2)
                c.dot(x + 23, y - 22, 3, WHITE, RED, 1.5)
            elif key == "record":
                c.shape("夹板", x - 33, y - 63, 48, 14, GRAPHITE, CARBON, 0.7, angle=60)
                c.shape("夹扣", x - 22, y - 69, 26, 9, RIM, CARBON, 0.65, angle=90)
                for k in range(4):
                    c.dot(x - 44, y - 30 + 17 * k, 2.4, SLATE)
                c.line(arc(x + 30, y + 42, 30, 210, 467), CARBON, 2.6)
                c.line(
                    [
                        (x - 33, y + 52),
                        (x - 23, y + 43),
                        (x - 28, y + 52),
                        (x - 19, y + 46),
                        (x - 17, y + 50),
                        (x - 8, y + 47),
                    ],
                    ACCENT,
                    1.2,
                )

    for j, (a, b) in enumerate(c.items):
        x = 480 + step * (j - (c.n - 1) / 2)
        field, value = c.d["evidence"][j]
        with c.group(a + " · 字段"):
            c.text(x - step / 2 + 10, 348, step - 20, a, 20, INK, True, "c")
            c.text(x - step / 2 + 10, 392, step - 20, b, 15, BODY, False, "c", 2)
            c.line([(x - step * 0.33, 431), (x + step * 0.33, 431)], HAIR, 0.85)
            c.text(x - step / 2 + 5, 459, step - 10, field + "   " + value, 14, CARBON, True, "c")


def detailed(c, route):
    if "counts" in c.d and ("stages" in c.d or "evidence" in c.d):
        raise ValueError("双分类计数不能同时传入附列或阶段")
    if route == "table" and "stages" in c.d:
        if "evidence" in c.d:
            raise ValueError("阶段表请将依据写在单元格内")
        handoff(c)
        return
    if route == "quadrants" and "counts" in c.d:
        paired_counts(c)
        return
    if len(c.d.get("evidence", [])) != c.n or any(
        not isinstance(pair, list) or len(pair) != 2 or not all(isinstance(v, str) for v in pair)
        for pair in c.d["evidence"]
    ):
        raise ValueError("每项需要一组 [依据名称, 内容]，保持原始顺序")
    if (
        route in ("dial", "iris", "ribbon", "layers", "pyramid", "hub", "twin")
        and len(c.d.get("symbols", [])) != c.n
    ):
        raise ValueError("逐项指定图意明确的原生符号")
    if route == "dial" and 3 <= c.n <= 5 and c.focus >= 0:
        dial(c)
    elif route == "ribbon" and len(c.d.get("roles", [])) == c.n:
        conveyor(c)
    elif route == "iris" and c.d.get("subject"):
        loop(c)
    elif route == "hub":
        channel(c)
    elif route == "twin":
        shared_cycles(c)
    elif route in ("layers", "pyramid") and 2 <= c.n <= 4:
        strata(c, route)
    elif route == "camera" and c.n == 3:
        optic_sections(c)
    elif route == "illustrated":
        objects(c)
    elif route == "detail" and c.n == 2:
        microscope(c)
    else:
        raise ValueError(f"{route} 的附件字段或条数不匹配，请先核对信息结构，再重排宽栏")


def shared_cycles(c):
    for j in range(2):
        sign = 1 if j else -1
        color = CARBON if j == 0 else SLATE

        def pt(u, v, sign=sign):
            return 480 + sign * u, 298 + sign * v

        def path(coords):
            return [tuple(z for k in range(0, len(pair), 2) for z in pt(*pair[k : k + 2])) for pair in coords]

        with c.group(c.d["loops"][j]):
            for direction in (-1, 1):
                # Two half-bands with a common vertical tangent at the broad end.
                def half(v):
                    return path(
                        [
                            (0, v * 32),
                            (91, v * 32, 132, v * 115, 250, v * 115),
                            (325, v * 115, 386, v * 76, 386, 0),
                            (338, 0),
                            (338, v * 43, 307, v * 75, 250, v * 75),
                            (141, v * 75, 96, -v * 10, 0, -v * 10),
                        ]
                    )

                fill = GRAPHITE if j == 0 else SATIN
                c.poly(
                    "去程" if direction == -1 else "回程",
                    half(direction),
                    fill if direction == -1 else fill[::-1],
                    angle=16,
                )
                c.line(
                    path(
                        [
                            (72, direction * 34),
                            (138, direction * 53, 162, direction * 97, 250, direction * 97),
                            (309, direction * 97, 362, direction * 59, 362, 0),
                        ]
                    ),
                    "FAFAFA",
                    0.85,
                )
            c.poly("回转", path([(349, -8), (362, 0), (375, -8), (362, 12)]), WHITE)
            c.poly("出发", path([(130, -70), (148, -60), (142, -43), (161, -64)]), WHITE)
            c.poly("返回", path([(148, 49), (140, 66), (156, 75), (128, 70)]), WHITE)
            x, y = pt(246, 0)
            c.text(x - 96, y, 192, c.d["loops"][j], 21, color, True, "c")

            for step in range(2):
                i = 1 + j * 2 + step
                dx, dy = pt(250, 95 if step else -95)
                a, b = c.items[i]
                with c.group(a):
                    hub(c, dx, dy, 23, c.d["symbols"][i])
                    ty = 131 if dy < 298 else 452
                    c.text(dx - 132, ty, 264, f"0{step + 1}    " + a, 17, INK, True, "c")
                    c.text(dx - 182, ty + 25, 364, b, 13, BODY, False, "c")
                    c.text(
                        x - 91,
                        y + (-33 if dy < 298 else 33),
                        182,
                        "   /   ".join(c.d["evidence"][i]),
                        13,
                        BODY,
                        True,
                        "c",
                    )
    with c.group("共享对象 · " + c.items[0][0]):
        c.dot(480, 298, 101, ("EBEBEB", "D2D2D2"), WHITE, 1)
        ticks(c, 480, 298, 96, 0, 360, 96, 4, 7)
        c.dot(480, 298, 85, WHITE, CARBON, 0.8)
        icon(c, c.d["symbols"][0], 480, 258, 18)
        c.text(406, 293, 148, c.items[0][0], 18, title_color(c, 0), True, "c")
        c.text(410, 320, 140, c.items[0][1], 12, BODY, False, "c")
        c.text(411, 347, 138, "  ".join(c.d["evidence"][0]), 12, CARBON, True, "c")


def handoff(c):
    """A stage axis and matching native table columns, using one shared column width."""
    n = len(c.d["columns"]) - 1
    if not (2 <= n <= 5 and 2 <= c.n <= 5 and len(c.d["stages"]) == n):
        raise ValueError("阶段查阅适合 2–5 个阶段，每阶段提供一项图标和交付物，说明行数 2–5")
    width = 713 / n
    with c.group("交接物"):
        c.text(42, 166, 144, c.d["subject"], 17, CARBON, True)
        c.line([(42, 188), (158, 188)], ACCENT, 1.3)
        c.line([(206 + width / 2, 143), (919 - width / 2, 143)], MID, 1.6)
        for i, (symbol, desc) in enumerate(c.d["stages"]):
            x = 206 + width * (0.5 + i)
            with c.group(desc):
                if i:
                    u = x - width / 2
                    c.poly("交接", [(u - 5, 136), (u + 6, 143), (u - 5, 150)], ACCENT)
                hub(c, x, 143, 23, symbol)
                c.text(x - width * 0.5 + 4, 190, width - 8, desc, 14, CARBON, True, "c")
    c.matrix(stages=True)
