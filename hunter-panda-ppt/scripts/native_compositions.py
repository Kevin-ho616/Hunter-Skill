"""Parametric PowerPoint compositions. Coordinates are in points on the corporate content master."""

from math import atan2, ceil, cos, degrees, pi, sin

from native_drawing import BODY, DARK, INK, PALETTE, RED, WHITE, arc, point, swatch
from native_infographics import RIM, hub, icon, ticks

LINE = "CECECE"
ASH = "888888"
FAINT = "F2F2F2"
SOFT = ("FAFAFA", "E5E5E5", "CDCDCD")
FOLD = ("FDFDFD", "EBEBEB", "C7C7C7", "F3F3F3")
GRAPH = ("959595", "525252", "363636")


def num(i):
    return f"{i + 1:02d}"


def tone(c, i):
    return swatch(i, c.focus)


def color(c, i):
    return tone(c, i)[0]


def at(i, n, start, stop):
    return (start + stop) / 2 if n == 1 else start + (stop - start) * i / (n - 1)


def number(c, i, x, y, r=17, filled=True):
    col = color(c, i)
    if c.d.get("symbols"):
        c.dot(x, y, r, WHITE, col, 1.5)
        c.icon(c.d["symbols"][i], x, y, size=r * 1.05, color=col, badge="none", focus=i == c.focus)
        return
    c.dot(x, y, r, col if filled else WHITE, col, 1.4)
    c.text(x - r, y, 2 * r, num(i), r * 0.77, WHITE if filled else col, True, "c")


def arrow(c, x, y, deg=0, size=7, col=RED):
    c.poly("指向", [point(x, y, size, deg + t) for t in (0, 141, 180, 219)], col)


def rule(c, x, y, w, col=LINE, sw=0.9):
    c.line([(x, y), (x + w, y)], col, sw)


def tooth(c, x, y, w, h, fill=SOFT, angle=35):
    b = min(16, w * 0.14)
    c.poly(
        "折带",
        [
            (x, y - h / 2),
            (x + w - b, y - h / 2),
            (x + w, y),
            (x + w - b, y + h / 2),
            (x, y + h / 2),
            (x + b, y),
        ],
        fill,
        angle=angle,
    )


def underline(c, i, x, y, w):
    rule(c, x, y, w)
    rule(c, x, y, min(32, w * 0.4), color(c, i), 2.5)


def badge(c, i, x, y, r=23):
    if c.d.get("symbols"):
        hub(c, x, y, r, c.d["symbols"][i])
    else:
        number(c, i, x, y, r)


def cols(c, left=41, right=919):
    w = (right - left) / c.n
    for i in range(c.n):
        yield i, left + w * (i + 0.5), w


def label(c, i, x, y, w, size=18, body=14, limit=2):
    c.block(i, x - w / 2, y, w, "c", size, body, limit)


def guide(c, i, x, y, w, sz=16):
    a, b = c.items[i]
    with c.group(a):
        if c.d.get("symbols"):
            c.icon(
                c.d["symbols"][i],
                x + 17,
                y,
                size=min(18, sz * 1.05),
                color=color(c, i),
                badge="soft",
                focus=i == c.focus,
            )
        else:
            c.text(x, y, 38, num(i), sz, color(c, i), True)
        c.block(i, x + 46, y, w - 46, size=sz, body=13)


def sheet(c, x, y, w, h):
    b = min(22, w * 0.15, h * 0.25)
    c.poly(
        "纸页",
        [(x, y), (x + w - b, y), (x + w, y + b), (x + w, y + h), (x, y + h)],
        ("FFFFFF", "EEEEEE"),
        LINE,
        0.75,
        70,
    )
    c.poly("页角", [(x + w - b, y), (x + w, y + b), (x + w - b, y + b)], "BCBCBC")


def grouped(c, k):
    headings = c.d["groups"]
    if (
        sum(count for name, count in headings) != c.n
        or any(count < 1 for _, count in headings)
        or len(headings) not in (2, 3)
    ):
        raise ValueError("请给出两至三组 [组名, 项数]，覆盖全部条目")
    off = 0
    for j, (title, total) in enumerate(headings):
        if k == "paired_index":
            w = 876 / len(headings)
            x = 42 + j * w
            if j:
                c.line([(x - 12, 122), (x - 12, 483)], LINE, 0.9)
            c.text(x + 4, 146, 52, chr(65 + j), 37, RED, True)
            c.text(x + 57, 146, w - 76, title, 20, INK, True)
            underline(c, off, x, 179, w - 24)
            for i in range(total):
                guide(c, off + i, x + 5, 185 + 300 * (i + 0.5) / total, w - 29, 17)
        else:
            step = 374 / len(headings)
            y = 295 + (j - (len(headings) - 1) / 2) * step
            c.poly(
                "组签",
                [
                    (42, y - step * 0.36),
                    (161, y - step * 0.36),
                    (183, y),
                    (161, y + step * 0.36),
                    (42, y + step * 0.36),
                ],
                SOFT,
            )
            c.text(45, y, 120, title, 17, INK, True, "c")
            c.line([(42, y - 20), (42, y + 20)], RED, 3)
            w = 718 / total
            for i in range(total):
                x = 201 + i * w
                if i:
                    c.line([(x, y - 22), (x, y + 22)], LINE)
                label(c, off + i, x + w / 2, y, w - 10, 16, 13)
            if j:
                rule(c, 42, y - step * 0.5, 876)
        off += total


def agenda(c, k):
    n = c.n
    sel = max(0, c.focus)
    if k == "paired_index":
        return grouped(c, k)
    if k in ("folio", "spot_index"):
        w = 332 if k == "folio" else 405
        if k == "folio":
            for j in reversed(range(n)):
                x = 46 + 18 * j
                c.poly(
                    "翻页",
                    [(x, 151 - j * 7), (x + 245, 128 - j * 5), (x + 245, 425 + j * 6), (x, 460)],
                    ("FFFFFF", "DADADA"),
                    "BDBDBD",
                    0.8,
                    35,
                )
                c.line(
                    [(x + 244, 128 - j * 5), (x + 244, 425 + j * 6)],
                    RED if j == sel else ASH,
                    3 if j == sel else 1,
                )
            c.text(71, 285, 207, num(sel), 114, RED, True, "c")
            c.text(68, 390, 202, c.items[sel][0], 18, INK, True, "c", 2)
        else:
            c.line([(45, 426), (373, 157)], "EDEDED", 48)
            c.line([(80, 465), (403, 203)], "DBDBDB", 2)
            c.text(60, 227, 285, num(sel), 110, RED, True)
            c.block(sel, 67, 369, 330, "l", 26, 16, 3)
        ids = list(range(n)) if k == "folio" else [i for i in range(n) if i != sel]
        if len(ids) == 1 and n == 1:
            c.block(0, 445, 290, 450, size=30, body=18, limit=6)
            return
        for j, i in enumerate(ids):
            x = 80 + w
            h = min(107, 366 / len(ids))
            y = 295 + (j - (len(ids) - 1) / 2) * h
            if j:
                rule(c, x, y - h / 2, 916 - x)
            if h < 59:
                c.text(x, y, 45, num(i), 18, color(c, i), True)
                c.text(x + 50, y, 122, c.items[i][0], 16, INK, True)
                c.text(x + 176, y, 739 - x, c.items[i][1], 13, BODY)
            else:
                guide(c, i, x, y, 914 - x, 20)
    elif k == "concertina":
        for i, x, w in cols(c, 57, 903):
            a = x - w / 2
            b = a + w
            t = 143 + (i % 2) * 36
            u = 322 + (i % 2) * 36
            v = 36 if not i % 2 else -36
            with c.group(c.items[i][0]):
                c.poly(
                    "折页",
                    [(a, t), (b, t + v), (b, u + v), (a, u)],
                    tone(c, i)[3],
                    WHITE,
                    0.9,
                )
                c.line([(a, t), (b, t + v)], color(c, i), 5 if i == sel else 1.2)
                c.text(a + 4, 251, w - 8, num(i), 57, color(c, i), True, "c")
                c.line([(x, 303), (x, 375)], color(c, i), 1)
                c.dot(x, 375, 3, color(c, i))
                label(c, i, x, 425, w - 12, 18, 13)
    elif k == "arcindex":
        x, y = 480, 416
        for i in range(n):
            a = -174 + 168 * (i + 0.5) / n
            lo, hi = a - 82 / n, a + 82 / n
            c.poly("拱段", arc(x, y, 220, lo, hi, 194) + arc(x, y, 142, hi, lo, 117), tone(c, i)[3], WHITE, 1.0, angle=a)
            u, v = point(0, 0, 1, a)
            c.text(x + u * 180 - 31, y + v * 156, 62, num(i), 24, color(c, i), True, "c")
            c.line(arc(x, y, 225, lo, hi, 199), color(c, i), 3 if i == sel else 1)
            dx = 480 + u * 348
            dy = y + v * 263
            c.line([(x + u * 230, y + v * 203), (x + u * 267, y + v * 211)], color(c, i), 1.1)
            label(c, i, dx, dy, 171 if n >= 5 else 202, 17, 13)
        rule(c, 150, 448, 660)
        c.text(377, 398, 206, c.d.get("subject", "目录"), 23, INK, True, "c", 2)
    elif k == "tabbook":
        for side in (-1, 1):
            x = 480 + side * 404
            for off in [10, 5, 0]:
                c.poly(
                    "书页",
                    [
                        (480, 146 + off),
                        (480 + 210 * side, 100 + off, x - 65 * side, 139 + off, x, 124 + off),
                        (x, 442 + off),
                        (x - 80 * side, 453 + off, 694 if side == 1 else 266, 419 + off, 480, 464 + off),
                    ],
                    ("FFFFFF", "F2F2F2", "FFFFFF"),
                    LINE,
                    0.85,
                )
            ids = list(range(ceil(n / 2))) if side < 0 else list(range(ceil(n / 2), n))
            for j, i in enumerate(ids):
                y = 290 + (j - (len(ids) - 1) / 2) * min(94, 291 / len(ids))
                c.shape("侧签", x - 22, y - 17, 44, 34, RED if i == sel else "E2E2E2")
                c.text(x - 21, y, 42, num(i), 15, WHITE if i == sel else INK, True, "c")
                c.block(i, 125 if side < 0 else 518, y, 318, size=17, body=13, limit=1)
    elif k == "ascend":
        for i, x, w in cols(c):
            y = 365 - 171 * i / (n - 1)
            a = x - w / 2 + 2
            c.poly(
                "台阶", [(a, y), (a + w - 4, y), (a + w - 4, 463), (a, 463)], ("DDDDDD", "F9F9F9"), angle=90
            )
            c.poly("踏面", [(a, y), (a + 22, y - 13), (a + w + 13, y - 13), (a + w - 4, y)], "D0D0D0")
            rule(c, a, y, w - 4, color(c, i), 2.4)
            c.text(a + 12, y + 33, w - 20, num(i), 28, color(c, i), True)
            label(c, i, x, y - 53, w - 8, 17, 13, 1)
    elif k == "stripes":
        for i, x, w in cols(c, 58, 902):
            ww = min(w * 0.42, 88)
            with c.group(c.items[i][0]):
                c.poly(
                    "垂签",
                    [(x - ww / 2, 124), (x + ww / 2, 124), (x + ww / 2, 315), (x, 285), (x - ww / 2, 315)],
                    tone(c, i)[3],
                    angle=90,
                )
                c.poly("回折", [(x + ww / 2, 124), (x + ww / 2 + 17, 142), (x + ww / 2, 142)], color(c, i))
                rule(c, x - ww / 2, 124, ww, color(c, i), 3.2)
                c.text(x - ww / 2, 218, ww, num(i), 34, color(c, i), True, "c")
                label(c, i, x, 393, w - 16, 20, 14)
    elif k == "transit":
        c.line([(86, 297), (871, 297)], "DEDEDE", 19)
        rule(c, 86, 297, 785, INK, 1)
        for i in range(n):
            x = at(i, n, 112, 848)
            t = 1 if i % 2 else -1
            c.line([(x, 297), (x, 297 + t * 66)], color(c, i), 1.4)
            number(c, i, x, 297, 22)
            label(c, i, x, 297 + 119 * t, 146, 17, 13)
    elif k == "register":
        c.line([(273, 122), (273, 473)], "E7E7E7", 34)
        c.line([(275, 122), (275, 473)], ASH, 0.7)
        for i, (a, b) in enumerate(c.items):
            y = 297 + (i - (n - 1) / 2) * min(83, 365 / n)
            c.text(41, y, 182, a, 18, INK, True, "r")
            c.shape("书脊", 248, y - 17, 50, 34, RED if i == sel else WHITE, LINE, 0.6)
            c.text(248, y, 50, num(i), 16, WHITE if i == sel else BODY, True, "c")
            c.text(333, y, 574, b, 15, BODY)
            if i:
                rule(c, 330, y - min(83, 365 / n) / 2, 583)


def listing(c, k):
    n = c.n
    if k == "cluster":
        return grouped(c, k)
    if k == "emphasis":
        j = max(c.focus, 0)
        c.line(arc(238, 294, 161, 25, 335), FAINT, 23)
        c.line(arc(238, 294, 162, 210, 290), RED, 4)
        c.line(arc(238, 294, 147, 45, 315), LINE, 0.8)
        label(c, j, 234, 298, 252, 24, 16, 3)
        ids = [i for i in range(n) if i != j]
        for h, i in enumerate(ids):
            y = at(h, len(ids), 165, 426)
            c.line([(421, 295), (465, 295, 466, y, 519, y)], LINE, 1.5)
            if c.d.get("symbols"):
                c.icon(c.d["symbols"][i], 512, y, size=17, color=color(c, i), badge="ring", focus=i == c.focus)
            else:
                c.dot(519, y, 4, color(c, i))
            c.block(i, 536, y, 366, size=18, body=14)
    elif k in ("hive", "rosette"):
        x, y = 480, 299
        for i, (a, b) in enumerate(c.items):
            side = 1 if i < ceil(n / 2) else -1
            j = i if side == 1 else i - ceil(n / 2)
            m = ceil(n / 2) if side == 1 else n // 2
            yy = at(j, m, 175, 420)
            deg = at(j, m, -62, 62)
            if side < 0:
                deg = 180 - deg
            u, v = point(x, y, 116, deg)
            if k == "hive":
                rr = 60 if m > 1 else 65
                c.poly("蜂窝", [point(u, v, rr, z * 60 + 30) for z in range(6)], tone(c, i)[3], WHITE, 1.4, deg)
            else:
                a0 = 168 / m
                c.poly(
                    "扇叶",
                    arc(x, y, 160, deg - a0 * 0.45, deg + a0 * 0.45)
                    + arc(x, y, 57, deg + a0 * 0.33, deg - a0 * 0.33),
                    tone(c, i)[3],
                    WHITE,
                    1.2,
                    deg,
                )
            c.text(u - 29, v, 58, num(i), 23, color(c, i), True, "c")
            c.line([(u + side * 34, v), (x + side * 181, yy), (x + side * 202, yy)], color(c, i), 1)
            c.dot(x + side * 202, yy, 3.4, color(c, i))
            c.block(i, 697 if side == 1 else 42, yy, 220, "l" if side == 1 else "r", 18, 14)
        c.dot(x, y, 55, WHITE, LINE, 1)
        c.text(x - 50, y, 100, c.d.get("subject", f"{n} 项"), 17, INK, True, "c", 2)
    elif k in ("shelf", "badges", "spread"):
        if k == "shelf":
            c.poly("陈列台", [(43, 300), (78, 265), (882, 265), (917, 300)], FOLD, angle=83)
            c.shape("前沿", 43, 300, 874, 11, RIM)
        if k == "badges":
            rule(c, 62, 134, 836, ASH, 1.3)
        for i, x, w in cols(c):
            with c.group(c.items[i][0]):
                if k == "spread":
                    if c.d.get("symbols"):
                        c.icon(c.d["symbols"][i], x, 208, size=34, color=color(c, i), badge="soft", focus=i == c.focus)
                        rule(c, x - w * 0.36, 281, w * 0.72)
                        rule(c, x - 18, 281, 36, color(c, i), 2.5)
                    else:
                        c.text(x - w / 2, 212, w, num(i), 78, color(c, i), True, "c")
                        underline(c, i, x - w * 0.38, 281, w * 0.76)
                    label(c, i, x, 365, w - 32, 22, 15, 3)
                else:
                    if k == "badges":
                        c.line(
                            [(x - 27, 134), (x - 9, 221), None, (x + 27, 134), (x + 9, 221)], color(c, i), 3.1
                        )
                        c.dot(x, 250, 59, RIM, LINE, 0.8)
                        ticks(c, x, 250, 56, 0, 360, 48, 4, 5)
                    else:
                        c.shape("投影", x - 64, 262, 128, 28, SOFT, oval=True)
                        c.line(arc(x, 231, 59, 32, 328), LINE, 1.6)
                    hub(c, x, 250 if k == "badges" else 231, 45, c.d["symbols"][i])
                    label(c, i, x, 392, w - 14, 18, 14, 3)
    elif k == "brace":
        if n % 2:
            raise ValueError("配对清单须逐对录入")
        for i in range(n // 2):
            y = 296 + (i - (n // 2 - 1) / 2) * min(121, 367 / (n // 2))
            c.block(i * 2, 45, y, 330, "r", 18, 14)
            c.block(i * 2 + 1, 582, y, 330, "l", 18, 14)
            c.line(
                [
                    (396, y - 22),
                    (432, y - 22, 419, y, 459, y),
                    None,
                    (501, y),
                    (533, y, 520, y + 22, 564, y + 22),
                ],
                ASH,
                1.4,
            )
            number(c, i, 480, y, 18)
    elif k == "checklist":
        rows = ceil(n / 2)
        c.line([(479, 128), (479, 463)], LINE)
        for i, (a, b) in enumerate(c.items):
            u, v = divmod(i, rows)
            x = 51 + 460 * u
            y = 297 + (v - (rows - 1) / 2) * min(120, 356 / rows)
            icon(c, "check", x + 18, y, 15, INK, RED)
            c.block(i, x + 56, y, 335, size=17, body=13, limit=1)
    elif k == "ledger":
        for i, (a, b) in enumerate(c.items):
            h = min(65, 364 / n)
            y = 297 + (i - (n - 1) / 2) * h
            if i % 2 == 0:
                c.shape("隔行", 41, y - h * 0.49, 877, h * 0.98, FAINT)
            c.text(53, y, 44, num(i), 16, color(c, i), True)
            if c.d.get("symbols"):
                c.icon(c.d["symbols"][i], 103, y, size=min(16, h * 0.44), color=color(c, i), badge="none", focus=i == c.focus)
            c.text(127, y, 212, a, 15, INK, True)
            c.text(350, y, 554, b, 14, BODY)


def flow(c, k):
    n = c.n
    if k == "handover":
        from native_infographics import detailed

        return detailed(c, "ribbon")
    if k == "stations":
        for i, x, w in cols(c):
            with c.group(c.items[i][0]):
                tooth(c, x - w / 2 + 2, 266, w - 5, 83, tone(c, i)[3])
                c.text(x - w / 2 + 17, 266, w - 34, c.items[i][0], 17, tone(c, i)[1], True, "c")
                c.line([(x, 191), (x, 225)], color(c, i), 1)
                number(c, i, x, 171, 19)
                c.text(x - w / 2 + 7, 360, w - 14, c.items[i][1], 15, BODY, False, "c", 3)
                rule(c, x - 13, 417, 26, color(c, i), 2)
    elif k == "timeline":
        c.line([(53, 294), (908, 294)], INK, 1.3)
        arrow(c, 911, 294)
        for i in range(n):
            x = at(i, n, 123, 837)
            t = -1 if not i % 2 else 1
            c.line([(x, 294), (x, 294 + t * 69)], ASH, 1)
            if c.d.get("symbols"):
                c.icon(c.d["symbols"][i], x, 294, size=17, color=color(c, i), badge="ring", focus=i == c.focus)
            else:
                c.dot(x, 294, 9, WHITE, color(c, i), 2)
                c.dot(x, 294, 4, color(c, i))
            c.text(x - 70, 294 - t * 31, 140, c.d["tags"][i], 15, color(c, i), True, "c")
            label(c, i, x, 294 + t * 117, 162, 18, 14)
    elif k == "lanes":
        roles = list(dict.fromkeys(c.d["roles"]))
        if not 2 <= len(roles) <= 4:
            raise ValueError("泳道需 2–4 个岗位")
        h = 360 / len(roles)
        for j, role in enumerate(roles):
            y = 118 + (j + 0.5) * h
            c.shape("工作范围", 41, y - h / 2, 878, h - 3, "F9F9F9" if j % 2 else "EFEFEF")
            c.text(54, y, 100, role, 16, INK, True)
            c.line([(158, y - 22), (158, y + 22)], RED, 2.3)
        prev = None
        w = 750 / n
        for i in range(n):
            x = 165 + w * (i + 0.5)
            y = 118 + h * (0.5 + roles.index(c.d["roles"][i]))
            if i:
                z = x - w / 2
                c.line([(z - 15, prev), (z, prev), (z, y), (z + 13, y)], RED, 1.5)
                arrow(c, z + 14, y, 0, 5)
            label(c, i, x, y, w - 28, 16, 12)
            prev = y
    elif k == "switchback":
        # One continuous path wound into three rows.
        m = ceil(n / 3)
        for i in range(n):
            r, j = divmod(i, m)
            x = at(j if r != 1 else m - 1 - j, m, 96, 702)
            y = 164 + 130 * r
            if i:
                if j:
                    a = prev + 145 if r != 1 else x + 145
                    b = x - 26 if r != 1 else prev - 26
                    rule(c, a, y, b - a, ASH)
                    arrow(c, b - 4 if r != 1 else a + 3, y, 0 if r != 1 else 180)
                else:
                    t = 1 if r == 1 else -1
                    dx = x + (145 if t == 1 else -25)
                    c.line([(dx, y - 130)] + arc(dx, y - 65, 32, -90, 90 if t == 1 else -270, 65)[1:], RED, 2)
                    arrow(c, dx + t * 32, y - 65, 90, 6)
            number(c, i, x, y, 19)
            c.block(i, x + 29, y, 114, size=16, body=13)
            prev = x
    elif k == "gates":
        for i, x, w in cols(c):
            with c.group(c.items[i][0]):
                c.text(x - w / 2 + 4, 160, w - 8, c.items[i][0], 19, INK, True, "c")
                rule(c, x - w / 2 + 12, 274, w - 26, LINE, 3)
                if i + 1 < n:
                    arrow(c, x + w / 2 - 4, 274, 0, 8)
                for r, col in [(64, "EBEBEB"), (51, "FFFFFF")]:
                    c.poly(
                        "核对门槛", [(x, 274 - r), (x + r, 274), (x, 274 + r), (x - r, 274)], col, LINE, 0.6
                    )
                icon(c, "check", x, 274, 24, INK, RED)
                c.line([(x, 339), (x, 364)], color(c, i), 1.2)
                c.text(x - w / 2 + 4, 391, w - 8, c.items[i][1], 14, BODY, False, "c", 2)
                c.text(x - w / 2 + 4, 449, w - 8, c.d["tags"][i], 15, RED, True, "c")
    elif k == "escalate":
        for i, x, w in cols(c):
            y = 394 - at(i, n, 0, 199)
            if i:
                c.line(
                    [(x - w / 2 - 15, prev), (x - w / 2, prev), (x - w / 2, y), (x - w / 2 + 16, y)], ASH, 1.4
                )
                arrow(c, x - w / 2, (prev + y) / 2, -90, 6)
            tooth(c, x - w / 2 + 4, y, w - 8, 44, tone(c, i)[3])
            c.text(x - 45, y, 90, num(i), 19, tone(c, i)[1], True, "c")
            label(c, i, x, y - 61, w - 7, 17, 13)
            c.line([(x, y + 26), (x, 465)], LINE, 0.8)
            c.dot(x, 465, 3, color(c, i))
            prev = y
        rule(c, 43, 465, 875)
    elif k == "logbook":
        for i, (a, b) in enumerate(c.items):
            h = min(90, 370 / n)
            y = 295 + (i - (n - 1) / 2) * h
            if i < n - 1:
                c.line([(70, y), (70, y + h)], ASH, 1.7)
                arrow(c, 70, y + h * 0.5, 90, 5)
            number(c, i, 70, y, 15)
            c.text(110, y, 148, c.d["roles"][i], 15, BODY, True)
            c.text(275, y, 177, a, 17, color(c, i), True)
            c.line([(462, y), (495, y)], ASH)
            arrow(c, 493, y)
            c.text(522, y, 389, b, 14, BODY, limit=2 if h > 55 else 1)
            if i:
                rule(c, 110, y - h / 2, 805)


def cycle(c, k):
    n = c.n
    if k == "feedback":
        for i, x, w in cols(c, 72, 888):
            if i == 0:
                first = x
            if i:
                rule(c, x - w + 29, 239, w - 58, ASH, 1)
                arrow(c, x - 39, 239)
            number(c, i, x, 239, 23)
            c.text(x - w / 2 + 2, 173, w - 4, c.items[i][0], 17, INK, True, "c")
            c.text(x - w / 2 + 5, 307, w - 10, c.items[i][1], 14, BODY, False, "c", 2)
        c.line(
            [
                (x + 24, 239),
                (896, 239),
                (921, 239, 923, 269, 923, 298),
                (923, 373),
                (923, 415, 903, 423, 867, 423),
                (88, 423),
                (45, 423, 39, 400, 39, 370),
                (39, 271),
                (39, 239, 60, 239, 80, 239),
                (first - 24, 239),
            ],
            RED,
            2.1,
        )
        arrow(c, first - 32, 239)
        c.shape("返回标注", 304, 394, 352, 55, WHITE)
        c.text(307, 421, 346, c.d.get("return_label", "回到" + c.items[0][0]), 16, RED, True, "c")
    elif k == "turn":
        m = ceil(n / 2)
        c.line([(159, 143), (801, 143), (801, 449), (159, 449), (159, 143)], "DADADA", 9)
        for i in range(n):
            a = i < m
            x = 159 if a else 801
            y = at(i if a else n - i - 1, m if a else n - m, 155, 437)
            number(c, i, x, y, 19)
            c.block(i, 193 if a else 526, y, 243, "l" if a else "r", 16, 13, 1)
            if i not in (m - 1, n - 1):
                arrow(c, x, y + (141 / (m - 1) if a else -141 / (n - m - 1)), 90 if a else -90, 8)
        for v, ang in ((143, 180), (449, 0)):
            arrow(c, 480, v, ang, 12)
        c.text(439, 296, 82, c.d.get("subject", "回传"), 17, RED, True, "c", 3)
    elif k == "perimeter":
        for i, (x, y) in enumerate(((321, 181), (639, 181), (639, 412), (321, 412))):
            pts = [(321, 181), (639, 181), (639, 412), (321, 412)]
            u, v = pts[(i + 1) % 4]
            c.line([(x, y), (u, v)], "DADADA", 14)
            arrow(c, (u + x) / 2, (y + v) / 2, 90 * i, 11)
        for i, (x, y) in enumerate(pts):
            badge(c, i, x, y, 27)
            c.block(i, 50 if x < 480 else 695, y, 214, "r" if x < 480 else "l", 19, 14)
        c.text(352, 296, 256, c.d.get("subject", "循环"), 24, INK, True, "c", 2)
    elif k == "linked":
        w = 862 / n
        r = min(103, w * 0.42)
        for i, x, _ in cols(c, 49, 911):
            y = 278
            c.line(arc(x, y, r, 190, 515), "E2E2E2", 18)
            c.line(arc(x, y, r, -130, 58), color(c, i), 3)
            arrow(c, *point(x, y, r, 58), 148, 8, color(c, i))
            c.text(x - 65, y - 16, 130, num(i), 20, color(c, i), True, "c")
            c.text(x - 72, y + 17, 144, c.items[i][0], 17, INK, True, "c")
            c.text(x - w / 2 + 6, 427, w - 12, c.items[i][1], 14, BODY, False, "c", 2)
            if i:
                rule(c, x - w + r, y, w - 2 * r, ASH, 2)
                arrow(c, x - w * 0.5, y, 0, 7)
        left, right = 49 + w / 2 - r, 911 - w / 2 + r
        c.line([(right, 274), (right, 125), (left, 125), (left, 274)], ASH, 1.4)
        arrow(c, left, 239, 90, 7)
        arrow(c, 479, 125, 180, 8)
    elif k == "tilt":
        x, y = 480, 298
        c.shape("投影", 211, 341, 535, 85, ("FFFFFF", "D4D4D4", "FFFFFF"), oval=True)
        for j in (11, 0):
            c.poly(
                "透视环",
                arc(x, y + j, 285, -90, 270, 125) + arc(x, y + j, 221, 270, -90, 78),
                RIM if j else SOFT,
                WHITE,
                0.6,
                22,
            )
        c.text(347, y, 266, c.d.get("subject", "循环"), 23, INK, True, "c", 2)
        for i in range(n):
            a = -90 + i * 360 / n
            u = cos(a * pi / 180)
            v = sin(a * pi / 180)
            px, py = x + u * 253, y + v * 101
            number(c, i, px, py, 20)
            t = (a + 180 / n) * pi / 180
            arrow(c, x + 253 * cos(t), y + 101 * sin(t), degrees(atan2(101 * cos(t), -253 * sin(t))), 8)
            label(c, i, x + u * 362, y + v * 158, 148, 16, 13)
    elif k in ("rotor", "orbit"):
        x, y = 235, 297
        step = 360 / n
        for i in range(n):
            a = -90 + i * step
            b = a + step
            with c.group(c.items[i][0]):
                if k == "rotor":
                    blade = arc(x, y, 174, a, b - 2) + [
                        point(x, y, 75, b + 31),
                        point(x, y, 59, a + 56),
                        point(x, y, 123, a + 29),
                    ]
                    c.poly("回转叶", blade, tone(c, i)[3], WHITE, 1.8, a + 35)
                    c.line(arc(x, y, 173, a + 4, b - 7), color(c, i), 2.7)
                    arrow(c, *point(x, y, 173, b - 8), b + 82, 7, color(c, i))
                    u, v = point(x, y, 137, a + step * 0.62)
                    c.text(u - 26, v, 52, num(i), 21, tone(c, i)[1], True, "c")
                else:
                    c.line(arc(x, y, 139, a, b), LINE, 13)
                    c.line(arc(x, y, 139, a, b), ASH, 1)
                    arrow(c, *point(x, y, 139, b - step * 0.43), b - step * 0.43 + 90, 8)
        if k == "orbit":
            for i in range(n):
                number(c, i, *point(x, y, 139, -90 + i * step), 23)
            ticks(c, x, y, 178, 0, 360, 120, 4, 7, ASH)
        c.dot(x, y, 65 if k == "rotor" else 96, WHITE, LINE, 0.85)
        c.text(x - 55, y, 110, c.d.get("subject", "循环"), 17, INK, True, "c", 2)
        for i, (a, b) in enumerate(c.items):
            h = min(103, 378 / n)
            yy = 297 + (i - (n - 1) / 2) * h
            if i:
                rule(c, 463, yy - h * 0.5, 452)
            if h >= 64:
                guide(c, i, 468, yy, 450, 18)
            else:
                c.text(464, yy, 46, num(i), 17, color(c, i), True)
                c.text(508, yy, 116, a, 16, INK, True)
                c.text(629, yy, 288, b, 13, BODY)


def compose(c, k):
    for attr in ("symbols", "tags", "roles"):
        if attr in c.d and len(c.d[attr]) != c.n:
            raise ValueError(f"{attr} 需按条目一一提供")
    if "evidence" in c.d and k != "handover":
        raise ValueError("此构图不能省略附带字段，请选择支持依据的画法")
    from native_catalog import CATALOG

    kind = CATALOG[k].kind
    choice = {"agenda": agenda, "list": listing, "flow": flow, "cycle": cycle}
    if kind in choice:
        return choice[kind](c, k)
    from native_structures import structure

    return structure(c, k, kind)
