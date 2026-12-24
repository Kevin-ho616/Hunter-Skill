"""Native matrices and numeric evidence. All quantitative geometry uses supplied values."""

from math import isfinite, sqrt

from native_compositions import (
    ASH,
    BODY,
    FAINT,
    INK,
    LINE,
    RED,
    SOFT,
    WHITE,
    arrow,
    at,
    icon,
    label,
    number,
    rule,
)
from native_drawing import CHART_BAR_DEFAULT, CHART_WF_NEG, CHART_WF_POS, CHART_WF_TOTAL, PALETTE, swatch
from native_infographics import handoff
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE
from pptx.util import Pt


def gray(x):
    return ("%02X" % round(x)) * 3


def matrix(c, k):
    cols = c.d["columns"]
    n = c.n
    m = len(cols) - 1
    rows = c.items
    cell = c.d.get("cell")

    def ink(i, j):
        return RED if cell == [i + 1, j + 1] else INK

    if k == "stagegrid":
        return handoff(c)
    if k == "schedule":
        if cell:
            raise ValueError("排期表通过验收标记节点")
        for j, name in enumerate(("执行", "验收", "— 空档")):
            x = 635 + 93 * j
            if not j:
                c.shape("执行图例", x, 99, 26, 11, "DBDBDB")
            if j == 1:
                c.poly("验收图例", [(x + 12, 96), (x + 20, 104), (x + 12, 112), (x + 4, 104)], RED)
            c.text(x + (31 if j < 2 else 0), 104, 65, name, 12, BODY)
    if k == "band":
        for j, name in enumerate(cols[1:]):
            x = 229 + j * 673 / m
            c.shape("系列", x, 126, 10, 10, gray(100 + 132 * j / max(1, m - 1)))
            c.text(x + 16, 130, 673 / m - 17, name, 14, INK, True)
        c.text(45, 130, 157, cols[0], 15, BODY, True)
        for i, row in enumerate(rows):
            y = at(i, n, 192, 439)
            c.text(43, y, 172, row[0], 16, INK, True)
            vals = [float(v.rstrip("%")) for v in row[1:]]
            if not all(map(isfinite, vals)) or min(vals) < 0 or sum(vals) <= 0:
                raise ValueError("构成值须非负，且每行合计大于零")
            x = 229
            for j, v in enumerate(vals):
                w = 672 * v / sum(vals)
                if w < 46:
                    raise ValueError("分段过窄，请移出标注或换查阅表")
                co = gray(100 + 132 * j / max(1, m - 1))
                c.shape("分段", x, y - 18, w - 1, 36, co)
                c.text(x, y, w, row[j + 1], 14, WHITE if int(co[:2], 16) < 130 else INK, True, "c")
                if cell == [i + 1, j + 1]:
                    rule(c, x, y + 21, w, RED, 2)
                x += w
    elif k == "comparegrid":
        if m != 2:
            raise ValueError("并列比较限两套方案")
        for j, x in enumerate([480, 205, 755]):
            c.text(x - 144, 144, 288, cols[j], 19, RED if j == 0 else INK, True, "c")
        for i, row in enumerate(rows):
            h = 298 / n
            y = 177 + (i + 0.5) * h
            c.poly(
                "对照基准",
                [(365, y), (382, y - 18), (578, y - 18), (595, y), (578, y + 18), (382, y + 18)],
                SOFT,
            )
            c.text(390, y, 180, row[0], 15, INK, True, "c")
            for j, x in enumerate([205, 755]):
                c.text(
                    x - 144, y, 288, row[j + 1], 15, ink(i, j), cell == [i + 1, j + 1], "c", 2 if n < 5 else 1
                )
                rule(c, x - 143, y - h / 2, 286)
    elif k == "priority":
        w = 680 / m
        h = 302 / n
        c.text(49, 133, 165, cols[0], 16, RED, True)
        for j, v in enumerate(cols[1:]):
            c.text(216 + j * w, 136, w, v, 16, INK, True, "c")
        for i, row in enumerate(rows):
            y = 161 + i * h + h / 2
            c.text(42, y, 143, row[0], 15, INK, True, "r", 2)
            for j, name in enumerate(row[1:]):
                x = 216 + j * w
                z = [i + 1, j + 1] == cell
                c.shape("决策区", x + 3, y - h / 2 + 3, w - 6, h - 6, "DDDDDD" if z else FAINT)
                if z:
                    c.line([(x + 4, y - h / 2 + 4), (x + 4, y + h / 2 - 4)], RED, 3.5)
                c.text(x + 12, y, w - 24, name, 16, ink(i, j), True, "c", 2)
        c.line([(204, 143), (204, 474), (911, 474)], BODY, 1.4)
        arrow(c, 910, 474)
        arrow(c, 204, 147, -90)
    elif k == "diagonal":
        if (
            n != m
            or cols[1:] != [r[0] for r in rows]
            or any(rows[i][j + 1] != rows[j][i + 1] for i in range(n) for j in range(n))
        ):
            raise ValueError("仅可折叠行列同序且数值对称的矩阵")
        w = 690 / m
        h = 320 / n
        c.text(44, 136, 160, cols[0], 17, BODY, True)
        for i, row in enumerate(rows):
            y = 164 + (i + 0.5) * h
            c.text(44, y, 146, row[0], 16, INK, True)
            for j in range(i + 1):
                x = 206 + j * w
                c.shape("对称下三角", x, y - h / 2 + 2, w - 5, h - 5, "DEDEDE" if i == j else FAINT)
                c.text(
                    x + 3,
                    y,
                    w - 11,
                    row[j + 1],
                    14,
                    RED if cell in ([i + 1, j + 1], [j + 1, i + 1]) else BODY,
                    True,
                    "c",
                )
            c.text(206 + i * w, y - h / 2 - 17, w - 6, row[0], 14, INK, True, "c")
    else:
        h = 302 / n
        w = 703 / m
        c.text(47, 138, 148, cols[0], 15, INK, True)
        for j, t in enumerate(cols[1:]):
            c.text(204 + w * j, 138, w, t, 15, INK, True, "c")
        rule(c, 43, 162, 871, INK, 1.35)
        if k in ("heat", "bubbles"):
            values = [float(v) for row in rows for v in row[1:]]
            if not all(map(isfinite, values)):
                raise ValueError("矩阵数值须有限")
            hi = max(values)
            lo = min(values)
            if k == "bubbles" and (lo < 0 or hi == 0):
                raise ValueError("面积不可为负且应有正值")
        for i, row in enumerate(rows):
            y = 165 + h * (i + 0.5)
            c.text(46, y, 146, row[0], 15, INK, True)
            if k != "heat":
                rule(c, 43, y + h / 2, 871)
            for j, v in enumerate(row[1:]):
                x = 204 + w * (j + 0.5)
                col = ink(i, j)
                if k == "bubbles":
                    r = min(29, h * 0.395, w * 0.21) * sqrt(float(v) / hi)
                    if r:
                        c.dot(x - 17, y, r, RED if col == RED else "B4B4B4")
                    c.text(x + 13, y, w * 0.46 - 12, v, 13, INK, True)
                elif k == "heat":
                    shade = 247 - 79 * (float(v) - lo) / (hi - lo or 1)
                    c.shape("数值色阶", x - w / 2 + 1, y - h / 2 + 1, w - 3, h - 3, gray(shade))
                    if col == RED:
                        rule(c, x - w / 2 + 2, y + h / 2 - 3, w - 4, RED, 3)
                    c.text(x - w / 2, y, w, v, 16, INK, True, "c")
                elif k == "coverage":
                    if v not in ("有", "无", "待定"):
                        raise ValueError("覆盖状态取有、无、待定")
                    if v == "有":
                        icon(c, "check", x - 17, y, 11, BODY, RED)
                    elif v == "无":
                        rule(c, x - 25, y, 16, ASH, 1.5)
                    else:
                        c.dot(x - 17, y, 6, None, ASH, 1.15)
                    c.text(x - 1, y, w * 0.47, v, 13, col, v == "有")
                elif k == "raci":
                    if v not in ("R", "A", "C", "I", "—"):
                        raise ValueError("责任表仅用 R、A、C、I 或 —")
                    if v in ("A", "R"):
                        c.dot(x, y, 16, RED if v == "A" else "DCDCDC")
                    c.text(x - 25, y, 50, v, 14, WHITE if v == "A" else INK, True, "c")
                elif k == "schedule":
                    if v not in ("执行", "验收", "—"):
                        raise ValueError("时段填写执行、验收或 —")
                    c.line([(x - w / 2, y - h / 2), (x - w / 2, y + h / 2)], LINE, 0.7)
                    if v == "执行":
                        c.shape("执行时段", x - w / 2, y - 11, w, 22, "DBDBDB")
                    if v == "验收":
                        c.poly("里程碑", [(x - 13, y), (x, y - 13), (x + 13, y), (x, y + 13)], RED)


def plot(c, k, vals):
    """Embed an editable workbook and set series colours explicitly."""
    types = {
        "bars": XL_CHART_TYPE.BAR_CLUSTERED,
        "mix": XL_CHART_TYPE.DOUGHNUT,
        "trend": XL_CHART_TYPE.LINE_MARKERS,
        "delta": XL_CHART_TYPE.COLUMN_CLUSTERED,
        "waterfall": XL_CHART_TYPE.COLUMN_STACKED,
    }
    data = CategoryChartData()
    data.categories = [a for a, b in c.items]
    if k == "waterfall":
        sums = [sum(vals[: i + 1]) for i in range(len(vals) - 1)]
        if min(sums) < 0 or abs(sums[-1] - vals[-1]) > 1e-6:
            raise ValueError("请核对起点、增减、终值及非负余额")
        data.add_series("基座", [0] + [min(a, b) for a, b in zip(sums, sums[1:])] + [0])
        data.add_series("增减幅度与首尾值", [abs(x) for x in vals])
    else:
        data.add_series(c.d["unit"], vals)
    chart = c.shapes.add_chart(types[k], Pt(43), Pt(130), Pt(485), Pt(330), data).chart
    chart.chart_style = 2
    chart.has_title = chart.has_legend = False
    chart.font.name = "Arial"
    chart.font.size = Pt(13)
    chart.font.color.rgb = RGBColor.from_string(INK)
    ser = chart.series[-1]
    if k == "trend":
        ser.smooth = False
        ser.format.line.color.rgb = RGBColor.from_string(RED)
        ser.format.line.width = Pt(2.8)
        ser.marker.format.fill.solid()
        ser.marker.format.fill.fore_color.rgb = RGBColor.from_string(RED)
        ser.marker.format.line.color.rgb = RGBColor.from_string(RED)
    else:
        if k == "waterfall":
            chart.series[0].format.fill.background()
            chart.series[0].format.line.fill.background()
        for i, pt in enumerate(ser.points):
            pt.format.fill.solid()
            co = (
                PALETTE["focus"][0]
                if i == c.focus
                else (swatch(i, c.focus)[0] if k == "mix" else CHART_BAR_DEFAULT)
            )
            if k == "waterfall":
                co = CHART_WF_NEG if vals[i] < 0 else CHART_WF_TOTAL if i in (0, c.n - 1) else CHART_WF_POS
            pt.format.fill.fore_color.rgb = RGBColor.from_string(co)
            pt.format.line.fill.background()
    if k == "mix":
        chart._chartSpace.xpath(".//c:holeSize")[0].set("val", "70")
    else:
        if k == "bars":
            chart.category_axis.reverse_order = True
        if min(vals) >= 0 or k == "waterfall":
            chart.value_axis.minimum_scale = 0
        chart.value_axis.major_gridlines.format.line.color.rgb = RGBColor.from_string(LINE)
    if k == "mix":
        c.text(177, 278, 217, f"{sum(vals):g}", 30, INK, True, "c")
        c.text(195, 318, 181, c.d["unit"], 14, BODY, False, "c")
    rule(c, 557, 130, 356, INK, 1.1)
    c.text(558, 108, 350, "单位 · " + c.d["unit"], 13, BODY, True, "r")
    for i, (a, b) in enumerate(c.items):
        step = 354 / c.n
        y = 132 + (i + 0.5) * step
        if i:
            rule(c, 556, y - step / 2, 355)
        if k == "mix":
            c.dot(568, y, 5, PALETTE["focus"][0] if i == c.focus else swatch(i, c.focus)[0])
        elif c.d.get("symbols") and step >= 50:
            c.icon(
                c.d["symbols"][i],
                570,
                y,
                size=16,
                color=swatch(i, c.focus)[0],
                badge="soft",
                focus=i == c.focus,
            )
        if step < 50:
            c.text(563, y, 105, a, 14, INK, True)
            c.text(670, y, 125, b, 12, BODY)
        else:
            tx = 596 if (c.d.get("symbols") and k != "mix") else 583
            tw = 186 if (c.d.get("symbols") and k != "mix") else 195
            c.block(i, tx, y, tw, size=15 if c.n >= 6 else 16, body=12 if c.n >= 6 else 13, limit=1)
        text = f"{vals[i]:g}"
        if k == "waterfall" and 0 < i < c.n - 1:
            text = f"{vals[i]:+g}"
        c.text(
            789,
            y,
            121,
            text,
            17 if c.n > 6 else 21,
            RED if (vals[i] < 0 if k == "waterfall" else i == max(0, c.focus)) else INK,
            True,
            "r",
        )


def display(c, k):
    n = c.n
    if k == "quote":
        a, b = c.items[0]
        c.text(51, 190, 164, "“", 121, RED, True)
        c.text(175, 271, 681, a, 31, INK, True, "l", 4)
        rule(c, 178, 401, 49, RED, 2.2)
        c.text(244, 401, 620, b, 16, BODY)
        return
    if k == "verdict":
        c.line([(58, 163), (58, 430)], RED, 4)
        c.block(0, 92, 294, 304, "l", 29, 17, 5)
        for i in range(1, n):
            h = min(123, 368 / (n - 1))
            y = 293 + (i - n / 2) * h
            number(c, i - 1, 494, y, 17)
            c.block(i, 537, y, 373, size=18, body=14)
            if i > 1:
                rule(c, 468, y - h / 2, 441)
        return
    unit = c.d["unit"]
    vals = c.d["values"]
    if k in ("mix", "bars", "trend", "delta", "waterfall"):
        if k == "mix" and (min(vals) < 0 or sum(vals) <= 0):
            raise ValueError("构成须非负且合计大于零")
        plot(c, k, vals)
    elif k == "metric":
        x = 480 if n == 1 else 243
        if c.d.get("symbols"):
            c.icon(c.d["symbols"][0], x, 148, size=24, color=PALETTE["focus"][0], badge="soft", focus=True)
        c.text(x - 208, 230, 416, f"{vals[0]:g}" + unit, 69, RED, True, "c")
        label(c, 0, x, 346, 386, 21, 16, 3)
        for i in range(1, n):
            y = 295 + (i - n / 2) * min(90, 347 / (n - 1))
            if c.d.get("symbols"):
                c.icon(
                    c.d["symbols"][i],
                    456,
                    y,
                    size=16,
                    color=swatch(i, c.focus)[0],
                    badge="soft",
                    focus=i == c.focus,
                )
            c.block(i, 477, y, 272, size=17, body=13, limit=2)
            c.text(746, y, 168, f"{vals[i]:g}" + unit, 20, INK, True, "r")
            if i > 1:
                rule(c, 477, y - 43, 435)
    else:
        start = c.d["baseline"]
        low = min(vals + start + [0])
        high = max(vals + start + [0])
        if high == low:
            raise ValueError("全部数值相同且为零时用查阅表")

        def pos(v):
            return 270 + (v - low) / (high - low) * 450

        t1, t2 = c.d["series"]
        c.text(44, 128, 215, unit, 15, INK, True)
        c.text(270, 128, 450, f"{low:g}     —     {high:g}", 14, BODY, False, "c")
        c.text(735, 128, 80, t1, 13, BODY, True, "r")
        c.text(830, 128, 82, t2, 13, RED, True, "r")
        for i, (a, b) in enumerate(c.items):
            y = at(i, n, 181, 444)
            c.block(i, 45, y, 196, size=16, body=12, limit=1)
            u, v = pos(start[i]), pos(vals[i])
            rule(c, 270, y, 450, FAINT, 16 if k == "bullet" else 2)
            if k == "bullet":
                if min(start + vals) < 0:
                    raise ValueError("目标条须使用非负数据")
                if v > 270:
                    c.shape("完成", 270, y - 7, v - 270, 14, "AAAAAA")
                c.line([(u, y - 14), (u, y + 14)], INK, 2.2)
                c.dot(v, y, 5, RED)
            else:
                c.line([(u, y), (v, y)], ASH, 3)
                c.dot(u, y, 7, WHITE, BODY, 1.6)
                c.dot(v, y, 5, RED)
            c.text(735, y, 80, f"{start[i]:g}", 16, BODY, True, "r")
            c.text(830, y, 82, f"{vals[i]:g}", 16, RED, True, "r")
