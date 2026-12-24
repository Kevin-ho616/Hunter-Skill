"""Native hierarchies, relationships and tiered graphics."""

from math import asin, atan2, ceil, cos, degrees, pi, sin

from native_compositions import (
    ASH,
    BODY,
    FAINT,
    FOLD,
    GRAPH,
    INK,
    LINE,
    RED,
    RIM,
    SOFT,
    WHITE,
    arc,
    arrow,
    at,
    badge,
    color,
    cols,
    guide,
    label,
    num,
    point,
    rule,
    tone,
)
from native_drawing import PALETTE


def branches(c, k):
    """Parents get exactly the span of their children. No duplicated child nodes."""
    children = {i: [] for i in range(c.n)}
    for a, b in c.d["links"]:
        children[a - 1].append(b - 1)
    roots = set(children) - {b - 1 for a, b in c.d["links"]}
    if len(roots) != 1 or len(c.d["links"]) != c.n - 1:
        raise ValueError("只接受一棵单根从属树")
    root = roots.pop()
    order = []
    loc = {}

    def walk(i, d):
        if i in order:
            raise ValueError("父子关系出现回路")
        order.append(i)
        start = leaf[0]
        if children[i]:
            for j in children[i]:
                walk(j, d + 1)
        else:
            leaf[0] += 1
        loc[i] = (d, start, leaf[0])

    leaf = [0]
    walk(root, 0)
    if len(order) != c.n:
        raise ValueError("存在孤立节点或循环")
    h = max(d for d, a, b in loc.values()) + 1
    if k == "outline":
        step = min(76, 378 / c.n)
        ys = {i: 296 + (j - (c.n - 1) / 2) * step for j, i in enumerate(order)}
        for i in order:
            d, a, b = loc[i]
            x = 62 + d * 48
            if x > 280:
                raise ValueError("层数超过缩进容量")
            y = ys[i]
            for j in children[i]:
                c.line([(x, y + 7), (x, ys[j]), (x + 40, ys[j])], ASH, 1)
            c.dot(x, y, 5.5, RED if children[i] else WHITE, RED if children[i] else ASH, 1.4)
            c.text(x + 17, y, 375 - x, c.items[i][0], 16, INK, bool(children[i]))
            c.text(426, y, 488, c.items[i][1], 14, BODY)
        return
    if h > 4 or leaf[0] > 7:
        raise ValueError("适合四层和七个叶子以内的树")
    step = 370 / h
    space = 872 / leaf[0]
    boxes = {}
    for i, (d, a, b) in loc.items():
        x = 480 + space * (a + b - leaf[0]) / 2
        y = 294 + (d - (h - 1) / 2) * step
        w = space * (b - a) - 6 if k == "icicle" else min(218, space * (b - a) - 16)
        boxes[i] = x, y, w
    if k == "org":
        for i in order:
            x, y, w = boxes[i]
            for j in children[i]:
                u, v, _ = boxes[j]
                c.line([(x, y), (x, (v + y) / 2), (u, (v + y) / 2), (u, v)], ASH, 1.25)
    for i in order:
        x, y, w = boxes[i]
        depth = loc[i][0]
        with c.group(c.items[i][0]):
            if k == "icicle":
                c.shape(
                    "所属区间",
                    x - w / 2,
                    y - step * 0.469,
                    w,
                    0.938 * step,
                    ("CFCFCF", "E2E2E2", "F1F1F1", "F7F7F7")[depth],
                )
                rule(c, x - w / 2, y - step * 0.469, w, color(c, i), 1.6)
            else:
                c.shape("部门", x - w / 2, y - 33, w, 66, FAINT if depth else SOFT, LINE, 0.8, 65)
                rule(c, x - 20, y - 33, 40, color(c, i), 3)
            label(c, i, x, y, w - 7, 17 if w > 140 else 15, 13, 1)


def levels(c, k):
    n = c.n
    if k in ("icicle", "outline", "org"):
        return branches(c, k)
    if k in ("house", "departments"):
        house = k == "house"
        if house:
            c.poly("屋顶", [(42, 219), (480, 107), (918, 219)], ("FFFFFF", "E7E7E7"), LINE, 0.6, 90)
            c.line([(42, 218), (480, 107), (918, 218)], RED, 3.3)
            label(c, 0, 480, 172, 401, 21, 14, 1)
        m = n - 1 - int(house)
        w = 854 / m
        for i in range(m):
            j = i + int(house)
            x = 480 + w * (i - (m - 1) / 2)
            top = 235 if house else 135
            if house:
                c.shape("立柱", x - w * 0.4, top + 9, w * 0.8, 131, tone(c, j)[3])
                for dy in [top, top + 138]:
                    c.shape("端面", x - w * 0.45, dy, w * 0.9, 8, tone(c, j)[0])
                if c.d.get("symbols"):
                    c.icon(c.d["symbols"][j], x, top + 30, size=18, color=color(c, j), badge="ring", focus=j == c.focus)
                    label(c, j, x, 326, w * 0.77, 17, 13)
                else:
                    label(c, j, x, 310, w * 0.77, 17, 13)
            else:
                badge(c, j, x, top + 42, 28)
                label(c, j, x, top + 135, w - 18, 18, 14, 3)
                c.line([(x, top + 192), (x, 390)], ASH, 1.1)
                c.dot(x, 385, 4, RED)
        c.poly("底座", [(53, 394), (907, 394), (921, 475), (39, 475)], PALETTE["blue"][3], angle=90)
        rule(c, 53, 393, 854, RED if not house else PALETTE["blue"][0], 2.2)
        label(c, n - 1, 480, 434, 802, 19, 14, 1)
        return
    if k == "nest":
        for i in range(n):
            x = 43 + i * 137
            y = 114 + i * 25
            w = 870 - i * 152
            h = 362 - 50 * i
            c.shape("嵌套域", x, y, w, h, ("FAFAFA", "EBEBEB"), LINE, 1, 37)
            if i == n - 1:
                c.line([(x + 9, y + 10), (x + 9, y + h - 10)], RED, 3.2)
                label(c, i, x + w / 2, 295, w - 34, 21, 14)
            else:
                c.text(x + 18, 244, 105, num(i), 28, color(c, i), True)
                c.block(i, x + 18, 312, 113, size=16, body=13, limit=3)
        return
    if k in ("core", "onion"):
        for i in range(n):
            r = 175 - i * (132 / (n - 1))
            if k == "core":
                c.dot(248, 295, r, ("E0E0E0", "F9F9F9"), WHITE, 2, angle=10 + i * 37)
                a = degrees(asin(at(i, n, -132, 27) / (r - 11)))
                c.line(arc(248, 295, r - 3, a - 16, a + 16), color(c, i), 2.8)
            else:
                r = 307 - 225 * i / (n - 1)
                c.poly("包含", arc(347, 456, r, 180, 360), ("E6E6E6", "FBFBFB"), WHITE, 2, 30)
                c.line(arc(347, 456, r - 4, 190, 261), color(c, i), 2)
        for i in range(n):
            if k == "core":
                r = 175 - i * (132 / (n - 1))
                a = degrees(asin(at(i, n, -132, 27) / (r - 11)))
                u, v = point(248, 295, r - 11, a)
                y = at(i, n, 154, 437)
                c.line([(u, v), (448, v), (471, y), (500, y)], color(c, i), 0.9)
                c.dot(u, v, 4, color(c, i), WHITE, 0.9)
                guide(c, i, 517, y, 394, 18)
            else:
                y = 456 - (307 - 225 * i / (n - 1)) + 20
                c.dot(347, y, 4, color(c, i))
                c.line([(347, y), (680, y)], color(c, i), 1.1)
                c.block(i, 697, y, 212, size=17, body=13, limit=1)
        if k == "onion":
            rule(c, 41, 456, 613, ASH)
    elif k in ("stack", "rack"):
        h = min(109, 355 / n)
        for i, (a, b) in enumerate(c.items):
            y = 296 + (i - (n - 1) / 2) * h
            with c.group(a):
                if k == "stack":
                    c.poly(
                        "层带",
                        [(49, y - h * 0.45), (911, y - h * 0.45), (911, y + h * 0.45), (49, y + h * 0.45)],
                        (tone(c, i)[2], WHITE),
                    )
                    c.poly(
                        "层签",
                        [(48, y - h * 0.45), (147, y - h * 0.45), (126, y + h * 0.45), (48, y + h * 0.45)],
                        tone(c, i)[3],
                    )
                    if c.d.get("symbols"):
                        c.icon(
                            c.d["symbols"][i],
                            90,
                            y,
                            size=min(20, h * 0.38),
                            color=color(c, i),
                            badge="ring",
                            focus=i == c.focus,
                        )
                    else:
                        c.text(54, y, 76, num(i), 21, tone(c, i)[1], True, "c")
                    c.text(166, y, 218, a, 18, INK, True)
                    c.text(399, y, 506, b, 15, BODY, limit=2)
                else:
                    u = y - h * 0.35
                    c.poly("机箱顶板", [(49, u), (106, u - 18), (486, u - 18), (429, u)], SOFT)
                    c.poly(
                        "机箱侧板",
                        [(429, u), (486, u - 18), (486, u + h * 0.68 - 18), (429, u + h * 0.68)],
                        GRAPH,
                    )
                    c.shape("面板", 49, u, 380, h * 0.68, ("EEEEEE", "BDBDBD", "FFFFFF"), ASH, 0.7)
                    slots = []
                    for j in range(30):
                        x = 122 + j * 6
                        slots.extend([(x, y - 9), (x, y + 9), None])
                    c.line(slots, BODY, 1.1, "散热格栅")
                    c.text(58, y, 51, num(i), 16, INK, True, "c")
                    for x in [337, 357, 377]:
                        c.dot(x, y, 3.7, RED if x == 337 else WHITE, ASH, 0.6)
                    c.line([(452, y), (535, y)], color(c, i), 0.8)
                    c.block(i, 552, y, 359, size=18, body=14)


def endpoint(c, x, y, u, v, gap=0, col=ASH):
    a = degrees(atan2(v - y, u - x))
    start = point(x, y, gap, a)
    end = point(u, v, -gap, a)
    c.line([start, end], col, 1.2)
    arrow(c, *point(*end, -4, a), a, 6, col)


def relation(c, k):
    n = c.n
    if k in ("versus", "balance"):
        if k == "balance":
            c.poly("支点", [(480, 228), (427, 423), (533, 423)], SOFT, angle=15)
            c.line([(183, 207), (777, 207)], BODY, 5)
            c.dot(480, 207, 17, RED, WHITE, 3)
            c.shape("基座", 394, 422, 172, 11, SOFT)
        for i, x in enumerate([188, 772] if k == "balance" else [240, 720]):
            if k == "balance":
                c.line([(x - 119, 313), (x, 208), (x + 119, 313)], ASH, 1)
                c.poly("托盘", [(x - 127, 313), (x - 78, 338), (x + 78, 338), (x + 127, 313)], RIM)
                c.text(x - 142, 159, 284, c.items[i][0], 21, color(c, i), True, "c")
                c.text(x - 144, 390, 288, c.items[i][1], 15, BODY, False, "c", 3)
            else:
                s = 1 if i == 0 else -1
                c.poly(
                    "比较区",
                    [(x - 196 * s, 135), (x + 209 * s, 135), (x + 159 * s, 449), (x - 196 * s, 449)],
                    (WHITE, tone(c, i)[2]),
                    angle=i * 180,
                )
                c.line([(x + 209 * s, 135), (x + 159 * s, 449)], color(c, i), 3)
                if c.d.get("symbols"):
                    c.icon(c.d["symbols"][i], x, 174, size=24, color=color(c, i), badge="ring", focus=i == c.focus)
                label(c, i, x, 294, 316, 26, 17, 4)
        if k == "versus":
            c.text(431, 295, 98, "VS", 29, RED, True, "c")
        if c.d.get("subject"):
            c.text(206, 476, 548, c.d["subject"], 16, INK, True, "c")
    elif k in ("web", "radial"):
        center = c.d["links"][0][0] - 1 if k == "radial" else -1
        ids = [i for i in range(n) if i != center]
        loc = {
            i: (
                480 + 309 * cos(-pi / 2 + j * 2 * pi / len(ids)),
                296 + 142 * sin(-pi / 2 + j * 2 * pi / len(ids)),
            )
            for j, i in enumerate(ids)
        }
        if center >= 0:
            loc[center] = (480, 296)
        for a, b in c.d["links"]:
            x, y = loc[a - 1]
            u, v = loc[b - 1]
            t = max(abs(x - u), abs(y - v))
            endpoint(
                c,
                x,
                y,
                u,
                v,
                min(
                    t * 0.43, 1 / max(abs(u - x) / 96, abs(v - y) / 42) * ((x - u) ** 2 + (y - v) ** 2) ** 0.5
                ),
                RED if b - 1 == c.focus else ASH,
            )
        for i, (x, y) in loc.items():
            c.shape("节点", x - 86, y - 34, 172, 68, FAINT, LINE, 0.8)
            rule(c, x - 22, y - 34, 44, color(c, i), 2)
            label(c, i, x, y, 164, 16, 13, 1)
    elif k == "trinity":
        for j, (x, y) in enumerate([(480, 230), (395, 354), (565, 354)]):
            c.dot(x, y, 123, ("EFEFEF75", "ACACAC58"), ASH, 0.8)
        c.text(420, 169, 120, c.items[0][0], 18, INK, True, "c")
        for i in (1, 2):
            x = 339 if i == 1 else 621
            c.text(x - 55, 382, 110, c.items[i][0], 17, INK, True, "c")
        c.dot(480, 308, 60, WHITE, RED, 1.6)
        label(c, 3, 480, 308, 104, 16, 12)
        for j, (x, y, u) in enumerate(((45, 166, 375), (45, 393, 279), (750, 393, 681))):
            c.text(x, y, 165, c.items[j][1], 15, BODY, False, "r" if j < 2 else "l", 3)
            c.line([(224 if j < 2 else 736, y), (u, y)], ASH, 0.8)
            c.dot(u, y, 3, color(c, j))
    elif k == "cause":
        rule(c, 42, 294, 660, INK, 3)
        arrow(c, 699, 294, 0, 10)
        c.poly("结果", [(725, 219), (910, 219), (910, 369), (725, 369), (700, 294)], SOFT)
        label(c, n - 1, 808, 294, 172, 19, 14)
        for i in range(n - 1):
            x = at(i // 2, ceil((n - 1) / 2), 117, 588)
            s = 1 if i % 2 else -1
            c.line([(x, 294 + s * 80), (x + 65, 294)], color(c, i), 1.5)
            c.dot(x + 65, 294, 4, RED)
            label(c, i, x, 294 + s * 125, 151, 16, 13)
    elif k == "bipartite":
        split = c.d["split"]
        if (
            not 2 <= split <= n - 2
            or max(split, n - split) > 5
            or any(not a <= split < b for a, b in c.d["links"])
        ):
            raise ValueError("按组先后排列，各组 2–5 项，连线从左组到右组")
        ys = [at(i, split, 157, 428) for i in range(split)] + [
            at(i, n - split, 157, 428) for i in range(n - split)
        ]
        for a, b in c.d["links"]:
            y = ys[a - 1]
            v = ys[b - 1]
            col = RED if c.focus in (a - 1, b - 1) else "ACACAC"
            c.line([(304, y), (485, y, 476, v, 648, v)], col, 2 if col == RED else 1.2)
            arrow(c, 649, v, 0, 6, col)
        for i, y in enumerate(ys):
            side = i < split
            c.dot(298 if side else 660, y, 7, WHITE, INK, 1.2)
            c.block(i, 46 if side else 680, y, 235, "r" if side else "l", 17, 14)
    elif k == "chain":
        for i, x, w in cols(c, 58, 902):
            r = min(w * 0.57, 154)
            c.line(arc(x, 265, r, 0, 360, 76), "E2E2E2", 23)
            c.line(arc(x, 265, r, -64, 114, 76), color(c, i), 2)
            c.text(x - w * 0.42, 265, w * 0.84, c.items[i][0], 18, INK, True, "c")
            c.text(x - w * 0.45, 409, w * 0.9, c.items[i][1], 14, BODY, False, "c", 3)
            if i:
                c.line(arc(x - w, 265, r, -22, 20, 76), RIM[1], 12)


def pyramid(c, k):
    n = c.n
    if k in ("ridge", "nozzle"):
        w = 866 / n
        for i in range(n):
            x = 47 + i * w
            if k == "nozzle":
                a = 146 - 106 * i / n
                b = 146 - 106 * (i + 1) / n
                c.poly(
                    "收束截面",
                    [(x, 293 - a), (x + w - 10, 293 - b), (x + w - 10, 293 + b), (x, 293 + a)],
                    FOLD,
                    angle=90,
                )
                c.line([(x, 293 - a), (x, 293 + a)], color(c, i), 2.1)
                c.text(x + 8, 293, w - 25, c.items[i][0], 17, INK, True, "c")
                s = 1 if i % 2 else -1
                c.line(
                    [(x + w * 0.46, 293 + s * (a + b) * 0.5), (x + w * 0.46, 293 + s * 145)], color(c, i), 1
                )
                c.dot(x + w * 0.46, 293 + s * (a + b) * 0.5, 3, color(c, i))
                c.text(x + 5, 293 + s * 168, w - 20, c.items[i][1], 14, BODY, False, "c", 2)
            else:
                y = 381 - 202 * i / n
                z = 381 - 202 * (i + 1) / n
                c.poly(
                    "坡面",
                    [(x, y), (x + w - 5, z), (x + w - 5, 461), (x, 461)],
                    ("CDCDCD", "FFFFFF"),
                    angle=90,
                )
                c.poly("楔形截面", [(x, y), (x + w - 5, z), (x + w - 5, 461)], ("9F9F9F", "EFEFEF"), angle=65)
                c.line([(x, y), (x + w - 5, z)], color(c, i), 3)
                c.text(x + 9, 427, w - 18, num(i), 23, INK, True)
                label(c, i, x + w / 2, z - 29, w - 8, 17, 13)
        return
    if k == "foundation":
        m = n - 1
        c.poly("尖顶", [(480, 115), (144, 299), (816, 299)], SOFT, angle=80)
        c.poly("棱面", [(480, 115), (657, 299), (816, 299)], ("ABABAB", "727272"))
        label(c, 0, 455, 239, 294, 23, 16, 2)
        for i in range(m):
            x = 47 + 868 * i / m
            w = 868 / m - 6
            c.poly(
                "基础",
                [(x + 95 * (1 - i / m), 309), (x + w - 95 * (i + 1) / m, 309), (x + w, 447), (x, 447)],
                ("E7E7E7", "FAFAFA"),
                LINE,
                0.6,
                90,
            )
            label(c, i + 1, x + w / 2, 391, w - 92, 18, 14)
            rule(c, x + 4, 447, w - 8, RED if i == 0 else ASH, 2)
        return
    step = 330 / n
    x = 251
    if k == "volume":
        values = c.d["values"]
        if values[0] <= 0 or any(a < b or b < 0 for a, b in zip(values, values[1:])):
            raise ValueError("数量漏斗需要非负且不递增的记录")
    if k == "hourglass" and n % 2 != 1:
        raise ValueError("沙漏须有唯一的中间层")
    for i in reversed(range(n)):
        y = 296 + (i - (n - 1) / 2) * step
        top = y - step * 0.46
        bot = y + step * 0.46
        b = 194 * (i + 1) / n
        a = 194 * i / n
        with c.group(c.items[i][0]):
            if k in ("inverted", "hourglass", "slices"):
                if k == "inverted":
                    a, b = 200 - a * 0.85, 200 - b * 0.85
                if k == "hourglass":
                    a, b = (30 + abs(u - 97) * 1.72 for u in (a, b))
                c.poly(
                    "切片", [(x - a, top), (x + a, top), (x + b, bot), (x - b, bot)], FOLD, angle=27 + 20 * i
                )
                c.line([(x - a, top), (x - b, bot)], color(c, i), 2)
                if a + b > 73:
                    c.text(x - 34, y, 68, num(i), 19, INK, True, "c")
                start = x + (a + b) * 0.42
            elif k == "cone":
                r = b * 0.12
                c.poly("锥面", [(x - a, top), (x + a, top)] + arc(x, bot, b, 0, 180, r), RIM)
                if a:
                    c.shape("圆截面", x - a, top - a * 0.10, 2 * a, a * 0.2, SOFT, WHITE, 0.8, 90, True)
                c.line(arc(x, bot, b, 0, 180, r), color(c, i), 2)
                start = x + (a + b) * 0.39
            elif k == "ziggurat":
                ww = 68 + 126 * i / (n - 1)
                h = min(33, step * 0.32)
                c.poly(
                    "台面",
                    [(x - ww, top + 16), (x, top + 16 - h), (x + ww, top + 16), (x, top + 16 + h)],
                    ("FBFBFB", "BABABA"),
                    WHITE,
                    0.75,
                )
                c.poly(
                    "受光侧",
                    [(x - ww, top + 16), (x, top + 16 + h), (x, bot + h), (x - ww, bot)],
                    SOFT,
                    WHITE,
                    0.65,
                    15,
                )
                c.poly(
                    "侧投影",
                    [(x + ww, top + 16), (x, top + 16 + h), (x, bot + h), (x + ww, bot)],
                    ("969696", "C4C4C4"),
                    WHITE,
                    0.65,
                    15,
                )
                c.line([(x - ww, top + 16), (x, top + 16 + h), (x + ww, top + 16)], color(c, i), 1.8)
                start = x + ww * 0.8
            elif k == "terrace":
                ww = 170 + 210 * i / (n - 1)
                c.shape("阶面", 53, top, ww, step * 0.90, tone(c, i)[3], angle=12)
                c.shape("侧线", 53, top, 5, step * 0.9, color(c, i))
                if c.d.get("symbols"):
                    c.icon(
                        c.d["symbols"][i],
                        92,
                        y,
                        size=min(20, step * 0.42),
                        color=color(c, i),
                        badge="ring",
                        focus=i == c.focus,
                    )
                else:
                    c.text(71, y, 131, num(i), 25, tone(c, i)[1], True)
                start = 38 + ww
            elif k == "volume":
                rr = 201 * values[i] / values[0]
                if rr:
                    c.shape("实际数量", x - rr, top, 2 * rr, step * 0.89, "E3E3E3")
                c.text(x - 78, y, 156, f"{values[i]:g} " + c.d["unit"], 18, color(c, i), True, "c")
                start = x + max(rr, 85)
            c.line([(start, y), (489, y)], color(c, i), 0.95)
            c.dot(start, y, 3.7, color(c, i), WHITE, 0.7)
            c.block(
                i, 510, y, 399, size=18 if n < 6 else 16, body=14 if n < 6 else 13, limit=2 if n < 5 else 1
            )


def structure(c, k, kind):
    if kind == "hierarchy":
        return levels(c, k)
    if kind == "relation":
        return relation(c, k)
    if kind == "pyramid":
        return pyramid(c, k)
    if kind == "creative":
        from native_motifs import motif

        return motif(c, k)
    from native_evidence import display, matrix

    return (matrix if kind == "matrix" else display)(c, k)
