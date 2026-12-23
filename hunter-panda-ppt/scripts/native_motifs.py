"""Illustrative mechanisms and metaphors, deliberately uncalibrated."""

from math import cos, pi, sin

from native_compositions import (
    ASH,
    BODY,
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
    ticks,
)


def side(c, start=480):
    step = min(114, 371 / c.n)
    for i, (a, b) in enumerate(c.items):
        y = 294 + (i - (c.n - 1) / 2) * step
        if i:
            rule(c, start, y - step * 0.5, 913 - start)
        guide(c, i, start + 3, y, 906 - start, 19)


def gear(c, x, y, r, z, offset):
    pts = []
    for i in range(z):
        a = i * 360 / z + offset
        for t, b in ((0, 0.84), (0.16, 0.84), (0.28, 1), (0.66, 1), (0.8, 0.84)):
            pts.append(point(x, y, r * b, a + t * 360 / z))
    c.poly("齿轮侧壁", [(u, v + 6) for u, v in pts], GRAPH)
    c.poly("齿面", pts, ("F8F8F8", "ABABAB", "EBEBEB", "878787"), BODY, 0.75, 44)
    c.dot(x, y, r * 0.75, WHITE, ASH, 0.9)
    for j in range(6):
        a = offset + 60 * j
        c.poly("辐条", arc(x, y, r * 0.76, a, a + 12) + arc(x, y, r * 0.4, a + 18, a - 5), RIM, LINE, 0.8, 20)
    c.dot(x, y, r * 0.43, RIM, BODY, 0.6)
    c.dot(x, y, r * 0.34, WHITE, LINE, 1)
    c.line(arc(x, y, r * 0.795, 202, 304), WHITE, 1.5)


def chip(c):
    x, y = 246, 289
    with c.group("封装与电气引脚"):
        for j in range(4):
            a = 90 * j

            def pt(u, v, a=a):
                return x + u * cos(a * pi / 180) - v * sin(a * pi / 180), y + u * sin(a * pi / 180) + v * cos(
                    a * pi / 180
                )

            pins = []
            wires = []
            for h in range(-8, 9):
                b = h * 13
                pins.extend([pt(b, 101), pt(b, 138), None])
                wires.extend([pt(b, 139), pt(b, 147), pt(b * 1.14, 163), pt(b * 1.14, 175), None])
            c.line(wires, "A6A6A6", 1.1, "印刷线路")
            c.line(pins, "686868", 6, "接触面")
            c.line(pins, "D1D1D1", 3, "金属引脚")
        c.shape("封装基板", x - 120, y - 120, 240, 240, GRAPH, INK, 0.7, 38)
        c.shape("内框", x - 108, y - 108, 216, 216, RIM, WHITE, 0.7, 45)
        c.shape("晶圆切片", x - 89, y - 89, 178, 178, ("9E9E9E", "EBEBEB", "717171"), BODY, 1.1, 30)
        for j in range(7):
            for t in (0, 1):
                u = x - 80 + j * 23
                v = y - 81 + 135 * t
                c.shape("片上单元", u, v, 19, 27, FOLD, WHITE, 0.4)
        c.shape("核心", x - 80, y - 43, 160, 86, WHITE, RED, 1.5)
        c.text(x - 73, y, 146, c.d["subject"], 20, INK, True, "c", 2)
        c.dot(x - 113, y - 112, 3, RED)
        for j in range(4):
            rule(c, x - 79, y - 52 + j * 34, 158, WHITE, 0.65) if j in (0, 3) else None
    for i in range(c.n):
        v = at(i, c.n, 153, 431)
        c.line([(390, v), (464, v)], color(c, i), 1)
        c.dot(390, v, 4, RED, WHITE, 0.7)
        guide(c, i, 477, v, 434, 17)


def motif(c, k):
    n = c.n
    x, y = 234, 297
    if k == "chip":
        return chip(c)
    if k == "optics":
        with c.group("光学导轨"):
            c.poly("轨道", [(69, 321), (94, 306), (917, 306), (889, 321)], FOLD)
            c.shape("导轨下缘", 69, 321, 820, 12, RIM)
            for i in range(53):
                rule(c, 80 + 15.2 * i, 326, 3, ASH, 1.2)
        for i, u, w in cols(c, 69, 902):
            with c.group(c.items[i][0]):
                c.shape("底座", u - 34, 303, 68, 14, GRAPH)
                c.shape("支杆", u - 5, 235, 10, 68, RIM)
                if i == 0:
                    c.shape("光源外壳", u - 65, 187, 105, 77, SOFT, BODY, 0.75, 90)
                    for j in range(10):
                        c.line([(u - 58 + j * 7, 196), (u - 58 + j * 7, 255)], ASH, 1.3)
                    c.shape("出光口", u + 37, 188, 20, 75, RIM, INK, 0.75, 15, True)
                elif i == n - 1:
                    c.poly(
                        "接收平面",
                        [(u - 22, 143), (u + 21, 171), (u + 21, 290), (u - 22, 264)],
                        SOFT,
                        ASH,
                        0.9,
                    )
                    for j in range(8):
                        c.line([(u - 20, 152 + j * 15), (u + 19, 178 + j * 15)], WHITE, 0.8)
                else:
                    c.shape("镜框", u - 24, 145, 48, 158, RIM, BODY, 0.9, 20, True)
                    c.shape("透镜", u - 15, 155, 33, 138, ("ABABAB", "FFFFFF", "A6A6A6"), ASH, 0.6, 38, True)
                    c.line(arc(u, 225, 12, 105, 247, 61), WHITE, 2)
                label(c, i, u, 405, w - 9, 18, 14)
        start = 69 + w / 2 + 50
        end = 902 - w / 2
        c.poly("光束示意", [(start, 204), (start, 246), (end, 225)], ("00C56025", "00C56003"), angle=3)
        c.line([(start, 204), (end, 225), (start, 246), None, (start, 225), (end, 225)], RED, 1)
        arrow(c, end - 7, 225)
    elif k == "gears":
        w = min(845 / n, 247)
        r = w * 0.548
        for i, (a, b) in enumerate(c.items):
            u = 480 + (i - (n - 1) / 2) * w
            with c.group(a):
                gear(c, u, 272, r, 18, 0 if i % 2 else 10)
                c.text(u - r * 0.31, 272, r * 0.62, num(i), r * 0.24, color(c, i), True, "c")
                c.line(arc(u, 272, r * 0.57, 195, 335), color(c, i), 1.65)
                ang = 335 if i % 2 else 195
                arrow(c, *point(u, 272, r * 0.57, ang), ang + (90 if i % 2 else -90), 6, color(c, i))
                label(c, i, u, 439, w - 9, 18, 14)
    elif k == "bridge":
        with c.group("桥面和悬索"):
            for a, b in [(66, 236), (236, 724), (724, 894)]:
                c.line(
                    [
                        (a, 212 if a == 66 else 136),
                        (a + (b - a) / 3, 241, b - (b - a) / 3, 241, b, 212 if b == 894 else 136),
                    ],
                    BODY,
                    2.2,
                )
            for t in range(1, 22):
                p = t / 22
                u = 236 + 488 * p
                v = 136 + 315 * p * (1 - p)
                c.line([(u, v), (u, 252)], ASH, 0.7)
            for u in (236, 724):
                c.shape("桥塔", u - 9, 124, 18, 134, RIM)
                c.shape("塔尖", u - 10, 123, 20, 6, RED)
            c.shape("桥面", 51, 248, 858, 18, GRAPH, angle=90)
            rule(c, 51, 246, 858, RED, 2)
            c.text(309, 143, 342, c.d["subject"], 20, INK, True, "c")
        for i, u, w in cols(c, 52, 908):
            c.poly(
                "支柱",
                [(u - 42, 268), (u + 42, 268), (u + 22, 301), (u + 22, 350), (u - 22, 350), (u - 22, 301)],
                SOFT,
            )
            c.shape("基座", u - 36, 350, 72, 8, "ACACAC")
            label(c, i, u, 418, w - 14, 18, 14)
    elif k == "beacon":
        with c.group("灯塔与指向光束"):
            c.poly("光束", [(194, 160), (913, 104), (913, 250), (194, 177)], ("00C56021", "00C56003"))
            c.poly(
                "远岸",
                [
                    (42, 439),
                    (108, 395),
                    (196, 405),
                    (272, 380),
                    (335, 412),
                    (433, 432),
                    (433, 459),
                    (42, 459),
                ],
                SOFT,
            )
            for j in range(5):
                v = 199 + j * 46
                a, b = 39 + j * 5, 44 + j * 5
                c.poly(
                    "塔身",
                    [(194 - a, v), (194 + a, v), (194 + b, v + 46), (194 - b, v + 46)],
                    RIM if j % 2 == 0 else GRAPH,
                )
                c.shape("采光窗", 189, v + 12, 11, 20, WHITE if j % 2 else BODY)
            c.shape("灯室", 161, 149, 66, 54, SOFT, BODY, 0.8)
            c.poly("穹顶", [(152, 148), (194, 111), (236, 148)], GRAPH)
            c.dot(194, 171, 13, RED)
            for j in range(11):
                u = 131 + j * 12.5
                c.line([(u, 178), (u, 200)], BODY, 0.9)
            rule(c, 131, 179, 125, BODY, 1.4)
            rule(c, 124, 200, 140, BODY, 4)
            rule(c, 42, 459, 394, ASH, 1)
        side(c, 449)
    elif k == "bullseye":
        for i in range(n):
            r = 172 - (127 / max(1, n - 1)) * i
            c.dot(x, y, r, SOFT if i % 2 == 0 else WHITE, ASH, 0.8)
            c.line(arc(x, y, r, 92, 165), RED if i == n - 1 else BODY, 1.4)
        c.dot(x, y, 26, RED, WHITE, 2)
        c.line([(x, y), (394, 139)], WHITE, 9)
        c.line([(x, y), (394, 139)], INK, 4.5)
        c.poly(
            "箭羽", [(350, 183), (350, 143), (392, 104), (394, 139), (430, 140), (393, 177)], GRAPH, angle=42
        )
        arrow(c, x + 6, y - 6, 136, 11, INK)
        side(c, 475)
    elif k == "puzzle":
        w = 842 / n
        for i, u, _ in cols(c, 59, 901):
            a = u - w * 0.5
            b = u + w * 0.5
            r = min(24, w * 0.14)
            pts = [(a, 148), (b, 148)]
            if i < n - 1:
                pts += arc(b, 243, r, -90, 90)
            pts.extend([(b, 338), (a, 338)])
            if i:
                pts += arc(a, 243, r, 90, -90)
            with c.group(c.items[i][0]):
                c.poly("契合面", pts, FOLD if i % 2 else SOFT, WHITE, 2, 32)
                c.line([(a + 3, 149), (b - 3, 149)], color(c, i), 3)
                badge(c, i, u, 241, 26)
                label(c, i, u, 416, w - 19, 18, 14)
    elif k == "rollers":
        w = 815 / n
        r = min(64, w * 0.32)
        prev = None
        track = []
        for i, u, _ in cols(c, 73, 888):
            z = 286 if i % 2 == 0 else 231
            with c.group(c.items[i][0]):
                c.dot(u, z, r, RIM, BODY, 1)
                c.dot(u, z, r * 0.78, SOFT, WHITE, 0.9)
                ticks(c, u, z, r * 0.71, 0, 360, 40, 5, 8, ASH)
                c.dot(u, z, r * 0.45, WHITE, ASH, 0.9)
                c.text(u - 31, z, 62, num(i), 17, color(c, i), True, "c")
                label(c, i, u, 429, w - 8, 18, 14)
            t = 1 if i % 2 else -1
            v = z + (r + 6) * t
            if i == 0:
                track = [(46, v), (u, v)]
            else:
                track.append((u - w * 0.5, prev, u - w * 0.5, v, u, v))
            prev = v
        c.line(track + [(910, prev)], RED, 3.8, "材料行进示意")
        arrow(c, 908, prev, 0, 9)
    elif k == "prism":
        c.poly(
            "分解棱镜", [(136, 406), (298, 132), (444, 406)], ("F9F9F9", "ACACAC", "EAEAEA"), BODY, 0.85, 24
        )
        c.poly("侧棱", [(298, 132), (364, 112), (515, 380), (444, 406)], RIM, ASH, 0.8, 68)
        c.poly("底棱", [(136, 406), (215, 380), (515, 380), (444, 406)], ("FFFFFF85", "9E9E9E60"))
        c.line([(41, 271), (301, 271)], RED, 3)
        c.text(42, 242, 151, c.d["subject"], 17, INK, True)
        for i in range(n):
            yy = at(i, n, 153, 433)
            c.line([(301, 271), (420, 271 + (yy - 271) * 0.34), (578, yy)], color(c, i), 1.7)
            c.dot(578, yy, 4, color(c, i))
            c.block(i, 601, yy, 310, size=18, body=14)
    elif k == "compass":
        x = 480
        c.dot(x, y, 175, RIM, INK, 0.75, angle=44)
        c.dot(x, y, 164, WHITE, BODY, 0.8)
        ticks(c, x, y, 158, 0, 360, 144, 6, 11, BODY)
        for r in (137, 93, 62):
            c.dot(x, y, r, None, LINE, 0.85)
        for j in range(8):
            a = -90 + j * 45
            tip = point(x, y, 132 if not j % 2 else 77, a)
            for s in (-1, 1):
                c.poly(
                    "方位针",
                    [(x, y), point(x, y, 24, a + s * 72), tip],
                    (RED if not j else GRAPH) if s == -1 else SOFT,
                    angle=a,
                )
        c.dot(x, y, 17, RIM, BODY, 1.1)
        c.dot(x, y, 6, WHITE, BODY, 0.8)
        for i, (a, b) in enumerate(c.items):
            right = i in (0, 1)
            yy = 196 if i in (0, 3) else 395
            dx = 657 if right else 303
            c.line([(dx, yy), (x + (110 if right else -110), yy)], color(c, i), 1)
            c.dot(dx, yy, 3, RED)
            c.block(i, 672 if right else 43, yy, 245, "l" if right else "r", 19, 14)
