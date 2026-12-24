"""Editable optical illustrations. Depict only the materials named by the author."""

from math import cos, pi, sin

from native_drawing import BODY, DARK, EDGE, GLASS, INK, PALE, RED, STEEL, WHITE, arc, point

METAL = ("444444", "A0A0A0", "FAFAFA", "BCBCBC", "525252", "363636", "AFAFAF")
CARBON = ("525252", "A0A0A0", "C8C8C8", "727272", "363636")


def laminate(c, x, y, w, h, focus=False, level=0, tone=None):
    """An exploded layer with a registered plane, bevel and optional highlighted edge."""
    face = [(x - w, y), (x - 12, y - h), (x + w, y), (x + 12, y + h)]
    bevel = min(10, h * 0.22)
    bevel_fill = tone[4] if tone else ("727272", "DCDCDC", "525252")
    face_fill = (
        tone[3]
        if tone
        else (("AFAFAF", "AFAFAF", "FFFFFF", "DCDCDC") if level % 2 == 0 else ("E5E5E5", "FAFAFA", "DCDCDC"))
    )
    edge_col = tone[0] if tone else (RED if focus else WHITE)
    c.poly(
        "切面",
        face[2:] + face[:1] + [(x - w, y + bevel), (x + 12, y + h + bevel), (x + w, y + bevel)],
        bevel_fill,
        angle=0,
    )
    c.poly(
        "承载面",
        face,
        face_fill,
        tone[0] if tone else EDGE,
        0.75 if tone else 0.6,
        23,
    )
    grid = []
    for j in range(1, 10):
        t = j / 10
        for a, b in ((0, 1), (1, 2)):

            def pos(k, l, t=t):
                return tuple(m * (1 - t) + n * t for m, n in zip(face[k % 4], face[l % 4], strict=False))

            grid.extend([pos(a, b), pos(a - 1, b + 1), None])
    c.line(grid, WHITE if tone else "FAFAFA", 0.6, "平面分格")
    c.line([face[0], face[3], face[2]], RED if focus else edge_col, 2.2 if focus else (1.4 if tone else 0.9), "前缘")
    if focus:
        c.poly(
            "定位框", [(x - 47, y), (x - 2, y - h * 0.25), (x + 47, y), (x + 2, y + h * 0.25)], None, RED, 1.5
        )


def cylinder(c, x, y, r, h, ry, fill=METAL):
    c.poly("圆筒侧壁", arc(x, y, r, 180, 0, ry) + arc(x, y + h, r, 0, 180, ry), fill, "828282", 0.65)
    c.shape("端面", x - r, y - ry, 2 * r, 2 * ry, ("FAFAFA", "C8C8C8", "FAFAFA"), DARK, 0.7, 25, True)
    c.line(arc(x, y + h - 1, r - 1, 8, 172, ry), WHITE, 0.85, "倒角")


def camera(c, sections=False):
    if c.n != 3:
        raise ValueError("成像拆解从上到下对应感光面、镜头、样件三项")
    x = 467
    with c.group("样件及定位"):
        c.shape("投影", x - 187, 425, 384, 50, ("FFFFFF0", "BCBCBC42", "FFFFFF0"), oval=True)
        laminate(c, x, 413, 202, 54)
        c.poly("样本范围", [(x - 64, 413), (x - 3, 396), (x + 64, 413), (x + 3, 430)], None, RED, 1.7)
        c.line([(x - 38, 419), (x - 8, 414), (x + 2, 415), (x + 15, 408), (x + 34, 406)], INK, 2, "划痕")
    with c.group("取景范围示意"):
        c.poly(
            "视场",
            [(x - 38, 277), (x + 38, 277), (x + 64, 413), (x - 64, 413)],
            ("82828232", "AFAFAF34", "C8C8C88"),
            angle=90,
        )
        c.line([(x - 64, 413), (x - 38, 277), None, (x + 64, 413), (x + 38, 277)], "A0A0A0", 0.9, "视场边界")
        c.line([(x - 3, 396), (x, 292), (x + 3, 430)], "727272", 0.7, "中心投影")
    with c.group("镜头 · 镜筒和镜片"):
        cylinder(c, x, 287, 74, 15, 19)
        cylinder(c, x, 246, 88, 40, 23)
        ribs = []
        for i in range(-24, 25):
            a = i * pi / 52
            xx = x + 87 * sin(a)
            yy = 247 + 22 * cos(a)
            ribs.extend([(xx, yy + 3), (xx, yy + 31), None])
        c.line(ribs, "444444", 1, "调焦环刻纹")
        c.line(arc(x, 282, 87, 0, 180, 22), RED, 2.1, "镜筒识别线")
        cylinder(c, x, 229, 77, 16, 19)
        for r, ry, co in [(66, 16, DARK), (60, 14, CARBON), (53, 12, ("444444", "929292", "363636"))]:
            c.shape("通光面", x - r, 229 - ry, 2 * r, 2 * ry, co, WHITE, 0.7, 15, True)
        c.line(arc(x, 228, 46, 194, 287, 9), WHITE, 1.9, "反光")
        c.line(arc(x, 229, 36, 3, 74, 8), "F6F6F6", 1, "高光")
        c.line(arc(x, 293, 74, 4, 176, 19), "828282", 1.3, "锁紧环")
    with c.group("感光面及支座"):
        c.poly(
            "感光区域投影",
            [(x - 45, 149), (x + 44, 149), (x + 53, 228), (x - 53, 228)],
            ("C8C8C830", "C8C8C85"),
            angle=90,
        )
        c.line([(x - 45, 149), (x - 53, 228), None, (x + 44, 149), (x + 53, 228)], EDGE, 0.8)
        laminate(c, x, 146, 129, 34)
        c.poly(
            "像素阵列",
            [(x - 68, 146), (x - 5, 128), (x + 68, 146), (x + 5, 164)],
            ("525252", "A0A0A0", "444444"),
            DARK,
            0.7,
            28,
        )
        pixels = []
        for k in range(1, 14):
            p = k / 14
            pixels.extend(
                [
                    (x - 68 + 63 * p, 146 - 18 * p),
                    (x + 5 + 63 * p, 164 - 18 * p),
                    None,
                    (x - 68 + 73 * p, 146 + 18 * p),
                    (x - 5 + 73 * p, 128 + 18 * p),
                    None,
                ]
            )
        c.line(pixels, WHITE, 0.5, "感光单元")
        pads = []
        for i in range(13):
            dx = -92 + i * 6.4
            yy = 146 - 34 * (dx + 129) / 117 + 5
            pads.extend(
                [
                    (x + dx, yy),
                    (x + dx + 5, yy + 1.5),
                    None,
                    (x - dx, 292 - yy),
                    (x - dx - 5, 290.5 - yy),
                    None,
                ]
            )
        c.line(pads, DARK, 1.2, "焊盘")
        for dx in (-98, 98):
            c.shape("安装孔", x + dx - 5, 144, 10, 4, DARK, WHITE, 0.6, oval=True)
    if sections:
        return
    for i, (dx, dy, yy) in enumerate(((x + 79, 151, 151), (x - 76, 266, 259), (x + 47, 417, 400))):
        right = i != 1
        with c.group("部件说明 " + c.items[i][0]):
            c.line(
                [
                    (dx, dy),
                    (645 if right else 337, dy),
                    (672 if right else 303, yy),
                    (687 if right else 274, yy),
                ],
                c.accent(i),
                1,
            )
            c.dot(dx, dy, 4.2, c.accent(i), WHITE, 1)
            c.block(i, 702 if right else 42, yy, 215, "l" if right else "r", 20, 14, 3)
    c.text(42, 479, 310, "成像示意图，未按实物比例绘制", 11, BODY)


def aperture(c):
    x, y = 238, 293
    if not 2 <= c.n <= 5:
        raise ValueError("光圈图配 2–5 组要点")
    with c.group("光圈 · 叶片"):
        c.dot(x, y, 177, STEEL, EDGE, 0.8, angle=35)
        c.dot(x, y, 168, WHITE, DARK, 0.8)
        for i in range(9):
            a = i * 40
            blade = arc(x, y, 161, a, a + 40) + [point(x, y, 77, a + 94), point(x, y, 77, a + 54)]
            c.poly("叶片 " + str(i + 1), blade, ("AFAFAF", "E5E5E5", "FAFAFA"), WHITE, 1, a + 18)
        c.dot(x, y, 70, WHITE)
        c.text(x - 64, y, 128, c.d["subject"], 19, INK, True, "c", 2)
    for i in range(c.n):
        yy = 293 + (i - (c.n - 1) / 2) * min(115, 333 / c.n)
        with c.group(c.items[i][0]):
            c.line([(486, yy - 21), (486, yy + 21)], c.accent(i), 2.8, "尺度")
            c.block(i, 510, yy, 395, size=19, body=15)


def illustrated(c, records=False):
    if not 2 <= c.n <= 4 or len(c.d["icons"]) != c.n:
        raise ValueError("插图并列要求 2–4 项，图意和条目一一对应")
    w = 870 / c.n
    for i, key in enumerate(c.d["icons"]):
        x, y = 480 + w * (i - (c.n - 1) / 2), 221
        with c.group(c.items[i][0]):
            with c.group("立体图标 " + key):
                if key == "film":
                    for j in (2, 1, 0):
                        laminate(c, x, y - 28 + 27 * j, 93, 25, not j, j)
                elif key == "target":
                    for r in (67, 42, 16):
                        c.dot(x, y, r, GLASS if r > 16 else WHITE, DARK, 1)
                    c.line(
                        [
                            (x - 81, y),
                            (x - 22, y),
                            None,
                            (x + 22, y),
                            (x + 81, y),
                            None,
                            (x, y - 81),
                            (x, y - 22),
                            None,
                            (x, y + 22),
                            (x, y + 81),
                        ],
                        DARK,
                        1.2,
                    )
                    c.dot(x, y, 6, RED)
                elif key == "record":
                    for j in (2, 1, 0):
                        dx = x - 55 + 10 * j
                        c.shape("记录页", dx, y - 55 - 5 * j, 92, 130, GLASS if j else WHITE, EDGE, 1, 30)
                    for k in range(4):
                        c.line([(x - 37, y - 30 + k * 17), (x + 18, y - 30 + k * 17)], "A0A0A0", 2.5)
                    c.dot(x + 30, y + 42, 26, PALE, DARK, 1.1)
                    c.line([(x + 17, y + 41), (x + 27, y + 51), (x + 43, y + 33)], RED, 3.4, "复核")
                elif key == "lens":
                    cylinder(c, x, y + 10, 61, 29, 18)
                    cylinder(c, x, y - 30, 73, 44, 21)
                    c.shape("镜片", x - 58, y - 46, 116, 32, CARBON, WHITE, 1, 15, True)
                    c.line(arc(x, y, 73, 0, 180, 21), RED, 2)
                else:
                    raise ValueError("没有该图标，请用 Canvas 按内容绘制：" + key)
            if not records:
                c.block(i, x - w / 2 + 9, 385, w - 18, "c", 21, 15)


def detail(c, route):
    trace = c.d["trace"]
    if c.n != 2 or len(trace) < 2 or any(not (0 <= x <= 1 and 0 <= y <= 1) for x, y in trace):
        raise ValueError("两幅对照需要同一条轮廓，点坐标范围为 0–1")
    zoom = route == "detail"
    for i in range(2):
        x, y = (258 if not i else 702), 252
        with c.group(c.items[i][0]):
            r = 77
            cx, cy = x + 43, y - 18
            if zoom and i:
                r = 171
                cx, cy = x, y
                c.dot(x, y, 132, METAL, EDGE, 0.7, angle=40)
                c.dot(x, y, 121, WHITE, DARK, 0.75)
                c.dot(x, y, 113, ("F6F6F6", "DCDCDC", "FAFAFA"), angle=36)
                c.line(arc(x, y, 117, 214, 285), RED, 2, "观察窗")
            else:
                c.shape(
                    "薄膜视野",
                    x - 190,
                    y - 104,
                    380,
                    208,
                    ("D2D2D2", "F6F6F6", "E5E5E5", "F6F6F6", "C8C8C8"),
                    EDGE,
                    0.7,
                    28,
                )
                for v in (-1, 1):
                    c.line([(x - 190, y + v * 88), (x + 190, y + v * 88)], WHITE, 1.1, "薄膜边界")
                if zoom or i:
                    c.shape("定位框", cx - r / 2, cy - r / 2, r, r, None, RED, 1.7)
                if zoom:
                    c.line(
                        [
                            (cx + r / 2, cy - r / 2),
                            (x + 190, cy - r / 2),
                            (617, 151),
                            None,
                            (cx + r / 2, cy + r / 2),
                            (x + 190, cy + r / 2),
                            (617, 353),
                        ],
                        DARK,
                        1,
                        "同一观察区",
                    )
            pts = [(cx + r * (u - 0.5), cy + r * (v - 0.5)) for u, v in trace]
            c.line(pts, INK, r / 40, "同源轮廓")
            c.block(i, x - 195, 429, 390, "c", 20, 15)
    c.text(360, 482, 240, "示意轮廓，非实测图像", 11, BODY, False, "c")


def illustrate(c, route):
    if route in ("detail", "compare"):
        detail(c, route)
    else:
        {"aperture": aperture, "camera": camera, "illustrated": illustrated}[route](c)
