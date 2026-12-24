"""Generate native, editable diagrams in the Hunter Panda PPT (小熊美家 · 熊猫系统) PowerPoint master."""

import argparse
import json
from io import BytesIO
from math import acos, ceil, degrees
from pathlib import Path
from zipfile import ZipFile

from lxml import etree as ET
from native_catalog import BASIC, CATALOG, options
from native_drawing import (
    BODY,
    DARK,
    EDGE,
    GLASS,
    INK,
    PALE,
    PALETTE,
    RED,
    WHITE,
    Canvas,
    arc,
    length,
    lines,
    point,
    sub,
    swatch,
    typeset,
)
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR
from pptx.oxml.ns import qn
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Pt

ROOT = Path(__file__).resolve().parents[1]
KINDS = {"agenda", "list", "flow", "cycle", "hierarchy", "relation", "matrix", "pyramid", "creative", "other"}


def legacy_plan(d):
    """Use only stated edges and semantics. Never infer chronology from enumeration."""
    kind = d.get("kind")
    items = d["items"]
    n = len(items)
    if kind and kind not in KINDS:
        raise ValueError("未知逻辑：" + kind)
    if n < 1 or not 0 <= d.get("focus", 0) <= n:
        raise ValueError("检查条目数和焦点序号")
    if any(not isinstance(row, list) or not all(isinstance(v, str) for v in row) for row in items):
        raise ValueError("逐项提供文字，不可省略行")
    if "pivot" in d and not d.get("links"):
        raise ValueError("汇入和分发需要输入与输出边")
    if d.get("columns"):
        if d.get("links") or kind not in (None, "matrix"):
            raise ValueError("矩阵不能丢弃其他逻辑或连接")
        kind = "matrix"
    if kind == "matrix":
        cols = len(d["columns"])
        if d.get("focus"):
            raise ValueError("矩阵请用 cell 指定行列")
        if "cell" in d:
            row, col = d["cell"]
            if not (1 <= row <= n and 1 <= col < cols):
                raise ValueError("高亮格必须位于矩阵数据区")
        if not (2 <= cols <= 7 and n <= 8 and all(len(x) == cols for x in items)):
            raise ValueError("矩阵含行名在内须 2–7 列、最多 8 行，逐行对齐")
        return (
            "quadrants"
            if n == 2
            and "stages" not in d
            and cols == 3
            and max(length(v) for row in items for v in row) <= 9
            and max(map(length, d["columns"])) <= 9
            else "table"
        )
    if any(len(x) != 2 or not x[0] for x in items):
        raise ValueError("每项需要标题和说明，说明可为空串")
    edges = {tuple(e) for e in d.get("links", [])}
    if len(edges) != len(d.get("links", [])) or any(
        a == b or min(a, b) < 1 or max(a, b) > n for a, b in edges
    ):
        raise ValueError("连线有重复、自环或端点越界")
    if edges:
        nodes = set(range(1, n + 1))
        chain = {(i, i + 1) for i in range(1, n)}
        first = {a for a, b in edges}
        last = {b for a, b in edges}
        if "pivot" in d:
            pivot = d["pivot"]
            ins = {a for a, b in edges if b == pivot}
            outs = {b for a, b in edges if a == pivot}
            if (
                kind not in (None, "relation")
                or first | last != nodes
                or len(ins) + len(outs) != len(edges)
                or ins & outs
                or not (1 <= len(ins) <= 4 and 1 <= len(outs) <= 4)
            ):
                raise ValueError("输入和输出须各 1–4 项，且仅经过同一个共享节点")
            return "hub"
        if n == 5 and edges == {(1, 2), (2, 3), (3, 1), (1, 4), (4, 5), (5, 1)} and kind in (None, "cycle"):
            if len(d.get("loops", [])) != 2:
                raise ValueError("两条循环分别需要一个名称")
            return "twin"
        if kind == "hierarchy":
            return "tree"
        # A split and a true join need all edges from the source through each branch.
        if (
            n >= 4
            and (kind is None or kind == "flow")
            and edges == ({(1, i) for i in range(2, n)} | {(i, n) for i in range(2, n)})
        ):
            return "join"
        if edges == chain:
            inferred = "flow"
        elif edges == chain | {(n, 1)}:
            inferred = "cycle"
        elif kind != "flow" and (len(first) == 1 or len(last) == 1) and first | last == nodes:
            inferred = "relation"
        else:
            inferred = "flow"
        if kind and kind != inferred:
            raise ValueError("所选逻辑与连线不一致，请核对方向与分支")
        kind = inferred
        if kind == "flow" and edges != chain:
            return "branch"
        if kind == "relation":
            return "fan_in" if len(last) == 1 else "fan_out"
    if kind == "relation":
        if d.get("motif") == "overlap" and n == 3:
            return "overlap"
        raise ValueError("用 links 声明中心与支路的方向")
    if kind == "cycle":
        if not edges:
            raise ValueError("闭环必须明确写出所有连接，包括回到第一步的边")
        if n == 2:
            return "exchange"
        if n < 3 or n > 8:
            raise ValueError("分段循环适合 3–8 项")
        if n == 4 and all(length(a) <= 8 and length(b) <= 26 and b.count("\n") <= 1 for a, b in items):
            return "iris"
        if n >= 5 and all(length(a) <= 7 and length(b) <= 19 and b.count("\n") <= 1 for a, b in items):
            return "track"
        return "wheel"
    if kind == "flow":
        if n < 2:
            raise ValueError("流程至少需要两步")
        return (
            "ribbon"
            if n <= 5 and all(length(a) <= 8 and length(b) <= 20 and b.count("\n") <= 1 for a, b in items)
            else "itinerary"
        )
    if kind == "hierarchy":
        return "layers"
    if kind == "pyramid":
        return "funnel" if d.get("narrowing") else "pyramid"
    if kind == "creative":
        if d.get("motif") not in ("camera", "aperture"):
            raise ValueError("选择有实物依据的 camera 或 aperture，其他主题用 Canvas 定制")
        return d["motif"]
    if kind == "other":
        if d.get("motif") not in ("detail", "compare"):
            raise ValueError("请指定 detail 或 compare，其他内容先确定读者任务")
        return d["motif"]
    if kind == "agenda":
        return (
            "dial"
            if 2 <= n <= 6 and all(length(a) <= 10 and length(b) <= 21 and "\n" not in b for a, b in items)
            else "index"
        )
    return "illustrated" if d.get("icons") else "list"


class Diagram(Canvas):
    def __init__(self, slide, d):
        super().__init__(slide)
        self.d, self.items = d, d["items"]
        self.n, self.focus = len(self.items), d.get("focus", 0) - 1

    def tone(self, i):
        return swatch(i, self.focus)

    def accent(self, i):
        return self.tone(i)[0]

    def sym(self, i):
        syms = self.d.get("symbols")
        return syms[i] if syms else None

    def block(self, i, x, y, w, align="l", size=20, body=15, limit=2):
        title, desc = self.items[i]
        with self.group(title + " · 文字"):
            h = 1.42 * body * len(lines(desc, w, body, limit)) if desc else 0
            self.text(
                x,
                y - (h + 10) / 2 if desc else y,
                w,
                title,
                size,
                RED if i == self.focus else INK,
                True,
                align,
            )
            if desc:
                self.text(x, y + size * 0.71 + 5, w, desc, body, BODY, False, align, limit)

    def dial(self):
        x, y = 227, 298
        n = self.n
        with self.group("章节刻度"):
            self.dot(x, y, 161, ("FAFAFA", "EBEBEB", "FAFAFA"), angle=120)
            self.dot(x, y, 134, WHITE, EDGE, 0.6)
            self.line(arc(x, y, 119, 0, 360), "E5E5E5", 0.6, "内圈")
            ticks = []
            for a in range(0, 360, 3):
                ticks.extend([point(x, y, 139 if a % 15 == 0 else 146, a), point(x, y, 152, a), None])
            self.line(ticks, "A0A0A0", 0.8, "刻度")
            self.line(arc(x, y, 161, 118, 243), "DCDCDC", 3, "章节范围")
            self.line(arc(x, y, 178, -58, 58), EDGE, 0.9, "章次索引")
            if self.focus >= 0:
                self.text(x - 88, y - 24, 176, f"{self.focus + 1:02d}", 76, RED, True, "c")
                self.text(x - 99, y + 56, 198, self.items[self.focus][0], 18, INK, True, "c")
            else:
                self.text(x - 110, y, 220, self.d.get("subject", "目录"), 30, INK, True, "c", 2)
        for i, (a, _b) in enumerate(self.items):
            yy = y + (i - (n - 1) / 2) * min(90, 320 / (n - 1))
            deg = -56 + 112 * i / (n - 1)
            dx, dy = point(x, y, 178, deg)
            co = self.accent(i)
            with self.group("章节 " + a):
                self.line([(dx, dy), (424, dy, 422, yy, 472, yy)], co if i == self.focus else EDGE, 1.2)
                self.dot(dx, dy, 5.5 if i == self.focus else 3.5, co, WHITE, 1)
                if i == self.focus:
                    self.line(arc(x, y, 161, deg - 44 / (n - 1), deg + 44 / (n - 1)), RED, 4, "当前章")
                if self.sym(i):
                    self.text(484, yy, 38, f"{i + 1:02d}", 22, co, True)
                    self.icon(self.sym(i), 538, yy, size=18, color=co, badge="soft", focus=i == self.focus)
                else:
                    self.text(488, yy, 66, f"{i + 1:02d}", 27, co, True)
                self.block(i, 562, yy, 355, body=14 if n == 6 else 15, limit=1)

    def rows(self, route):
        agenda = route == "index"
        n = self.n
        if n > 10:
            raise ValueError("超过十项请改用查阅表或经确认后分组")
        step = min(108, 374 / n)
        sz = 16 if n > 6 else 19
        x = 41
        if route == "wheel":
            self.ring(218, 295, 158)
            x = 417
        if n == 1:
            self.block(0, 75, 290, 805, size=36, body=21, limit=5)
            return
        for i, (a, b) in enumerate(self.items):
            y = 293 + (i - (n - 1) / 2) * step
            co = self.accent(i)
            with self.group(a):
                if i:
                    self.line([(x, y - step / 2), (917, y - step / 2)], "DCDCDC", 0.7, "条目分隔")
                if route == "wheel":
                    if self.sym(i):
                        self.icon(
                            self.sym(i),
                            x + 19,
                            y,
                            size=17 if n > 5 else 20,
                            color=co,
                            badge="soft",
                            focus=i == self.focus,
                        )
                    else:
                        self.text(x, y, 46, f"{i + 1:02d}", 18, co, True)
                    self.block(
                        i,
                        x + 56,
                        y,
                        917 - x - 56,
                        size=16 if n > 5 else 19,
                        body=13 if n > 5 else 15,
                        limit=1 if n > 4 else 2,
                    )
                else:
                    if agenda:
                        if self.sym(i):
                            self.text(x, y, 42, f"{i + 1:02d}", min(26, step * 0.52), co, True)
                            self.icon(
                                self.sym(i),
                                x + 59,
                                y,
                                size=min(18, step * 0.42),
                                color=co,
                                badge="soft",
                                focus=i == self.focus,
                            )
                        else:
                            self.text(x, y, 77, f"{i + 1:02d}", min(36, step * 0.6), co, True)
                    else:
                        if self.sym(i):
                            self.icon(
                                self.sym(i),
                                x + 14,
                                y,
                                size=min(18, step * 0.42),
                                color=co,
                                badge="ring",
                                focus=i == self.focus,
                            )
                        else:
                            self.line([(x, y), (x + 15, y)], co, 3, "并列项")
                    left = x + (85 if agenda else 36)
                    self.text(left, y, 270, a, sz, RED if i == self.focus else INK, True)
                    self.text(
                        left + 282, y, 917 - left - 282, b, 14 if n > 6 else 16, BODY, limit=1 if n > 6 else 2
                    )

    def ring(self, x, y, r):
        n = self.n
        inner = 0.61 * r
        delta = 360 / n
        with self.group("内圈"):
            self.dot(x, y, inner - 9, ("EBEBEB", "FFFFFF"), angle=70)
            self.line(arc(x, y, r + 10, 0, 360), "DCDCDC", 0.7, "外缘")
            self.line(arc(x, y, inner - 9, 0, 360), "D2D2D2", 0.8, "内缘")
            if self.d.get("subject"):
                self.text(
                    x - inner + 14,
                    y,
                    2 * inner - 28,
                    self.d["subject"],
                    21 if r > 160 else 17,
                    INK,
                    True,
                    "c",
                    2,
                )
        for i, (title, _) in enumerate(self.items):
            a = -90 + i * delta
            b = a + delta
            mid = (a + b) / 2
            vivid, deep, _pale, fill, _bevel = self.tone(i)
            with self.group("环节 " + title):
                band = (
                    arc(x, y, r, a + 1, b - 1)
                    + [point(x, y, r * 0.81, b + 8)]
                    + arc(x, y, inner, b - 1, a + 1)
                    + [point(x, y, r * 0.81, a + 10)]
                )
                self.poly("顺时针弧形箭头", band, fill, WHITE, 1.3, mid + 67)
                self.line(
                    arc(x, y, r + 3, a + 2, b - 2), vivid, 3.3 if i == self.focus else 1.6, "方向"
                )
                dx, dy = point(x, y, 0.81 * r, mid + 3)
                self.text(dx - 29, dy, 58, f"{i + 1:02d}", 24 if n <= 5 else 20, deep, True, "c")

    def iris(self):
        self.ring(480, 295, 165)
        for i, (title, _) in enumerate(self.items):
            right = i < 2
            top = i in (0, 3)
            a = 45 + i * 90 - 90
            x, y = point(480, 295, 175, a)
            yy = 186 if top else 404
            with self.group("注解 " + title):
                if self.sym(i):
                    self.line(
                        [(x, y), (650 if right else 310, y), (665 if right else 295, yy)],
                        self.accent(i),
                        1,
                    )
                    self.dot(x, y, 4, self.accent(i), WHITE, 1)
                    self.icon(
                        self.sym(i),
                        680 if right else 280,
                        yy,
                        size=17,
                        color=self.accent(i),
                        badge="ring",
                        focus=i == self.focus,
                    )
                else:
                    self.line(
                        [(x, y), (674 if right else 286, y), (694 if right else 266, yy)],
                        self.accent(i),
                        1,
                    )
                    self.dot(x, y, 4, self.accent(i), WHITE, 1)
                self.block(i, 704 if right else 42, yy, 214, "l" if right else "r", size=21, body=15)

    def track(self):
        top = ceil(self.n / 2)
        for j in (0, 1):
            y = 232 + j * 122
            m = top if j == 0 else self.n - top
            path = (
                [(130, y), (830, y)] + arc(830, 293, 61, -90, 90)[1:]
                if j == 0
                else [(830, y), (130, y)] + arc(130, 293, 61, 90, 270)[1:]
            )
            self.line(path, "E5E5E5", 23, "返程" if j else "去程")
            self.line(path, "A0A0A0", 1)
            x = 891 if not j else 69
            v = 1 if not j else -1
            self.poly("方向", [(x - 8, 293 - v * 6), (x, 293 + v * 8), (x + 8, 293 - v * 6)], DARK)
            for k in range(m):
                i = k if j == 0 else self.n - 1 - k
                dx = 480 + (k - (m - 1) / 2) * (804 / m)
                with self.group(self.items[i][0]):
                    self.dot(dx, y, 22, WHITE, self.accent(i), 2.3)
                    if self.sym(i):
                        self.icon(self.sym(i), dx, y, size=19, color=self.accent(i), badge="none", focus=i == self.focus)
                    else:
                        self.text(dx - 21, y, 42, f"{i + 1:02d}", 16, self.accent(i), True, "c")
                    self.block(i, dx - 94, 161 if not j else 426, 188, "c", 18, 14)
        if self.d.get("subject"):
            self.text(185, 293, 590, self.d["subject"], 21, INK, True, "c")

    def ribbon(self):
        w = 850 / self.n
        for i, (a, _b) in enumerate(self.items):
            x = 48 + i * w
            y = 331
            with self.group("步骤 " + a):
                # The right edge of one cubic segment is the start of the next one.
                end = x + w
                tip = 15 if i == self.n - 1 else 0
                upper = [(x, y - 22), (x + w * 0.37, y - 22, x + w * 0.63, y - 101, end, y - 101)]
                lower = [(end, y - 57), (x + w * 0.63, y - 57, x + w * 0.37, y + 22, x, y + 22)]
                if i % 2:
                    upper = [(x, y - 101), (x + w * 0.37, y - 101, x + w * 0.63, y - 22, end, y - 22)]
                    lower = [(end, y + 22), (x + w * 0.63, y + 22, x + w * 0.37, y - 57, x, y - 57)]
                self.poly(
                    "连续带",
                    upper + ([(end + tip, upper[-1][-1] + 22)] if tip else []) + lower,
                    self.tone(i)[3],
                    WHITE,
                    0.9,
                    angle=0,
                )
                cx = x + w / 2
                cy = y - 39.5
                self.dot(cx, cy, 25, WHITE, self.accent(i), 1.8)
                if self.sym(i):
                    self.icon(self.sym(i), cx, cy, size=22, color=self.accent(i), badge="none", focus=i == self.focus)
                else:
                    self.text(cx - 22, cy, 44, f"{i + 1:02d}", 18, self.accent(i), True, "c")
                self.line(
                    [(cx, cy - 27 if i % 2 else cy + 27), (cx, 233 if i % 2 else 350)], self.accent(i), 1
                )
                self.block(i, cx - w / 2 + 5, 175 if i % 2 else 407, w - 10, "c", size=19, body=15, limit=2)

    def itinerary(self):
        if self.n > 8:
            raise ValueError("展开路径最多八站，长流程需要分段")
        m = ceil(self.n / 2)
        if self.n == 2:
            self.line([(235, 293), (725, 293)], "D2D2D2", 4, "路径")
            self.poly("前进", [(483, 284), (498, 293), (483, 302)], DARK)
            for i, x in enumerate((235, 725)):
                self.dot(x, 293, 25, WHITE, self.accent(i), 2)
                if self.sym(i):
                    self.icon(self.sym(i), x, 293, size=22, color=self.accent(i), badge="none", focus=i == self.focus)
                else:
                    self.text(x - 22, 293, 44, f"{i + 1:02d}", 18, self.accent(i), True, "c")
                self.block(i, x - 183, 193 if not i else 393, 366, "c", 20, 16, 3)
            return
        pts = [(151 + 640 * k / (m - 1), 207) for k in range(m)]
        pts.extend((151 + 640 * (m - 1 - k) / (m - 1), 387) for k in range(self.n - m))
        path = [pts[0], pts[m - 1]] + arc(791, 297, 90, -90, 90)[1:] + [pts[-1]]
        self.line(path, "EBEBEB", 13, "展开路径")
        self.line(path, DARK, 1.2)
        for i, (x, y) in enumerate(pts):
            direction = 1 if i < m else -1
            with self.group(self.items[i][0]):
                self.dot(x, y, 18, WHITE, self.accent(i), 2)
                if self.sym(i):
                    self.icon(self.sym(i), x, y, size=16, color=self.accent(i), badge="none", focus=i == self.focus)
                else:
                    self.text(x - 20, y, 40, str(i + 1), 16, self.accent(i), True, "c")
                self.block(i, x - 98, y - direction * 61, 196, "c", 17, 13, 2)
                if i + 1 == m:
                    self.poly("转向", [(875, 293), (887, 293), (881, 303)], DARK)
                elif i + 1 < self.n:
                    t = (x + pts[i + 1][0]) / 2
                    self.poly("下一步", [(t, y - 5), (t + direction * 9, y), (t, y + 5)], DARK)

    def network(self, route):
        """Place leaves in input order and bind connector endpoints to real nodes."""
        nodes = set(range(1, self.n + 1))
        root = nodes - {b for a, b in self.d["links"]}
        if route != "join" and (len(root) != 1 or len(self.d["links"]) != self.n - 1):
            raise ValueError("多父节点、局部回路或孤立点需要专门布线，不能当作树")
        children = {i: [] for i in nodes}
        for a, b in self.d["links"]:
            children[a].append(b)
        pos, leaves = {}, []

        def visit(i, depth):
            if depth >= 4 or i in pos:
                raise ValueError("树不可重复访问节点，且最多画四层")
            pos[i] = None
            if children[i]:
                yy = [visit(j, depth + 1) for j in children[i]]
                y = (yy[0] + yy[-1]) / 2
            else:
                y = len(leaves)
                leaves.append(i)
            pos[i] = depth, y
            return y

        if route == "join":
            leaves = list(range(2, self.n))
            pos = {i: (1, i - 2) for i in leaves}
            pos[1] = (0, (len(leaves) - 1) / 2)
            pos[self.n] = (2, (len(leaves) - 1) / 2)
        else:
            visit(root.pop(), 0)
        levels = 1 + max(d for d, y in pos.values())
        if len(pos) != self.n or levels > 4 or len(leaves) > 6:
            raise ValueError("检查不可达节点，或将超过四层、六个叶子的图单独分区")
        w = (878 - 64 * (levels - 1)) / levels
        step = min(172, 378 / len(leaves))
        anchors = {}
        with self.group("从属层级" if route == "tree" else "有向分支"):
            for i, (depth, slot) in pos.items():
                x = 41 + depth * (w + 64)
                y = 295 + step * (slot - (len(leaves) - 1) / 2)
                a, b = self.items[i - 1]
                col = self.accent(i - 1)
                vivid, _deep, pale, face, _bevel = self.tone(depth)
                h = min(92, step - 9) if b else min(60, step - 10)
                s = self.shape(
                    a,
                    x,
                    y - h / 2,
                    w,
                    h,
                    face if not depth else pale,
                    PALETTE["focus"][0] if i - 1 == self.focus else vivid,
                    1.8 if i - 1 == self.focus else 1.0,
                    35,
                )
                sz = 16 if levels == 4 or len(leaves) > 4 else 18
                rows = lines(a, w - 14, sz, 1)
                if b:
                    rows += lines(b, w - 14, 13, 1)
                typeset(s.text_frame, rows, sz, RED if i - 1 == self.focus else INK, True, "c")
                if b:
                    s.text_frame.paragraphs[1].space_before = Pt(5 if step > 76 else 2)
                    f = s.text_frame.paragraphs[1].runs[0].font
                    f.size, f.bold = Pt(13), False
                    f.color.rgb = RGBColor.from_string(BODY)
                anchors[i] = s
            for a, b in self.d["links"]:
                self.connector(anchors[a], anchors[b], route != "tree")

    def fan(self, route):
        incoming = route == "fan_in"
        center = self.d["links"][0][int(incoming)] - 1
        others = [i for i in range(self.n) if i != center]
        if not 2 <= len(others) <= 6:
            raise ValueError("一对多或多对一适合 2–6 条支路")
        step = min(145, 370 / len(others))

        def mirror(x):
            return x if incoming else 960 - x

        for j, i in enumerate(others):
            y = 295 + (j - (len(others) - 1) / 2) * step
            t = 295 + (j - (len(others) - 1) / 2) * min(30, 102 / len(others))
            with self.group(self.items[i][0]):
                self.poly(
                    "关系带",
                    [
                        (mirror(327), y - 9),
                        (mirror(462), y - 9, mirror(452), t - 7, mirror(614), t - 7),
                        (mirror(614), t + 7),
                        (mirror(452), t + 7, mirror(462), y + 9, mirror(327), y + 9),
                    ],
                    self.tone(i)[3],
                    angle=30,
                )
                self.line(
                    [(mirror(322), y), (mirror(462), y, mirror(452), t, mirror(614), t)], self.accent(i), 1.4
                )
                px, py = (567, t + (y - t) * 0.033) if incoming else (337, y)
                px = mirror(px)
                self.poly("指向", [(px - 5, py - 5), (px + 5, py), (px - 5, py + 5)], self.accent(i))
                if self.sym(i):
                    self.icon(
                        self.sym(i),
                        mirror(321),
                        y,
                        size=18,
                        color=self.accent(i),
                        badge="ring",
                        focus=i == self.focus,
                    )
                else:
                    self.dot(mirror(321), y, 4, self.accent(i))
                self.block(
                    i,
                    42 if incoming else 663,
                    y,
                    255,
                    "r" if incoming else "l",
                    18 if self.n > 5 else 20,
                    14 if self.n > 5 else 15,
                    1 if self.n > 5 else 2,
                )
        x = mirror(747)
        with self.group("共用对象"):
            c_vivid, _c_deep, _c_pale, c_face, _c_bevel = self.tone(center)
            self.dot(x, 295, 153, c_face, angle=125)
            self.dot(x, 295, 131, WHITE, c_vivid, 0.9)
            self.line(arc(x, 295, 143, 154 if incoming else -26, 206 if incoming else 26), c_vivid, 3, "接口")
            if self.sym(center):
                self.icon(self.sym(center), x, 200, size=22, color=c_vivid, badge="soft", focus=center == self.focus)
            self.block(center, x - 112, 295, 224, "c", 23, 15, 3)

    def levels(self, route):
        if not 2 <= self.n <= 6:
            raise ValueError("分层立体图适合 2–6 层")
        n = self.n
        step = min(112, 332 / n)
        if route == "layers":
            from native_illustrations import laminate
        for i in reversed(range(n)):
            y = 293 + (i - (n - 1) / 2) * step
            tone = self.tone(i)
            vivid, _deep, pale, face, bevel = tone
            with self.group("层级 " + self.items[i][0]):
                if route == "layers":
                    laminate(self, 253, y, 195, min(50, step * 0.53), i == self.focus, i, tone=tone)
                    x = 420
                elif route == "funnel":
                    r = 205 - 163 * i / n
                    b = 205 - 163 * (i + 1) / n
                    top = y - step / 2 + 5
                    bot = y + step / 2 - 6
                    ry = r * 0.115
                    self.poly(
                        "筛选截面",
                        arc(249, top, r, 180, 0, ry) + arc(249, bot, b, 0, 180, b * 0.115),
                        face,
                        angle=6,
                    )
                    self.shape("入口", 249 - r, top - ry, 2 * r, 2 * ry, pale, WHITE, 1, 100, True)
                    self.line(
                        arc(249, bot, b, 0, 180, b * 0.115), vivid, 1.8 if i == self.focus else 1.4, "出口"
                    )
                    x = 249 + b * 0.7
                else:
                    p = 201 * i / n
                    q = 201 * (i + 1) / n
                    top = y - step / 2 + 3
                    bot = y + step / 2 - 3
                    self.poly(
                        "主面", [(251 - p, top), (251 + p, top), (251 + q, bot), (251 - q, bot)], face, angle=40
                    )
                    self.poly(
                        "折面",
                        [(251 + p * 0.41, top), (251 + p, top), (251 + q, bot), (251 + q * 0.41, bot)],
                        bevel,
                        angle=60,
                    )
                    if self.focus == i:
                        self.line([(251 - p, top), (251 - q, bot)], RED, 3, "关注层")
                    x = 251 + (p + q) / 2 * 0.74
                co = vivid
                self.line([(x, y), (495, y)], co, 1.3 if i == self.focus else 1.0)
                self.dot(x, y, 4, co, WHITE, 1)
                if self.sym(i):
                    self.icon(
                        self.sym(i),
                        532,
                        y,
                        size=min(20, step * 0.36),
                        color=co,
                        badge="soft",
                        focus=i == self.focus,
                    )
                else:
                    self.text(510, y, 52, f"{i + 1:02d}", 18, co, True)
                self.block(
                    i,
                    568,
                    y,
                    345,
                    size=19 if n < 6 else 17,
                    body=15 if n < 6 else 14,
                    limit=1 if n >= 5 else 2,
                )

    def quadrants(self):
        cols = self.d["columns"]
        self.text(44, 142, 144, cols[0], 16, DARK, True)
        for j in (1, 2):
            self.text(203 + (j - 1) * 340, 142, 330, cols[j], 19, INK, True, "c")
        self.line([(41, 170), (906, 170), None, (195, 117), (195, 433)], DARK, 1, "分类轴")
        self.line([(542, 123), (542, 435), None, (41, 301), (902, 301)], EDGE, 0.75, "象限")
        for i, row in enumerate(self.items, 1):
            y = 236 + (i - 1) * 130
            self.text(42, y, 148, row[0], 16, INK, True)
            for j, v in enumerate(row[1:], 1):
                x = 375 + 340 * (j - 1)
                picked = [i, j] == self.d.get("cell")
                with self.group(row[0] + " / " + cols[j]):
                    if picked:
                        self.shape("重点象限", x - 166, y - 59, 327, 118, PALETTE["focus"][2])
                        self.line([(x - 166, y - 59), (x - 166, y + 59)], RED, 3.4)
                    self.text(x - 153, y, 306, v, 22, RED if picked else BODY, picked, "c")

    def overlap(self):
        # Exact lens intersection from two equal circles.
        deg = degrees(acos(105 / 181))
        for k, (x, t) in enumerate(((375, swatch(0, -1)), (585, swatch(1, -1)))):
            self.dot(x, 290, 181, t[3], t[0], 1.1, angle=180 * k)
        self.poly(
            "共有区域",
            arc(375, 290, 181, -deg, deg) + arc(585, 290, 181, 180 - deg, 180 + deg),
            ("DCEBF8", "ECFBF3"),
            WHITE,
            1.4,
            80,
        )
        for i, x in enumerate((300, 480, 660)):
            self.block(i, x - 70, 290, 140, "c", 18, 14, 3)

    def exchange(self):
        for i, (x, v) in enumerate(((248, 1), (712, -1))):
            vivid, _deep, _pale, face, _bevel = self.tone(i)
            with self.group(self.items[i][0]):
                self.dot(x, 293, 145, face, angle=40 + i * 100)
                self.dot(x, 293, 125, WHITE, vivid, 1.0)
                if self.sym(i):
                    self.icon(self.sym(i), x, 198, size=24, color=vivid, badge="soft", focus=i == self.focus)
                self.block(i, x - 104, 293, 208, "c", 21, 15, 3)
                start, end = x + v * 121, x + v * 343
                y = 293 - v * 80
                self.line(
                    [(start, y), (start + v * 52, y - 66 * v, end - v * 48, y - 66 * v, end, y)],
                    vivid,
                    3,
                )
                self.poly(
                    "返回" if i else "传递",
                    [(end - 11 * v, y - 4 * v), (end + 4 * v, y + 6 * v), (end - 2 * v, y - 13 * v)],
                    vivid,
                )

    def twin(self):
        # Two separate 3-node cycles meet at item 1. Outer nodes follow the path.
        for j in (0, 1):
            sign = 1 if j else -1

            def pt(x, y, sign=sign):
                return 480 + sign * x, 294 + sign * y

            def path(steps):
                return [tuple(v for k in range(0, len(s), 2) for v in pt(s[k], s[k + 1])) for s in steps]

            loop = path(
                [
                    (0, -31),
                    (84, -31, 133, -120, 251, -120),
                    (407, -120, 407, 120, 251, 120),
                    (133, 120, 84, 31, 0, 31),
                    (0, -9),
                    (94, -9, 146, 77, 251, 77),
                    (350, 77, 350, -77, 251, -77),
                    (146, -77, 94, 9, 0, 9),
                ]
            )
            self.poly(
                "右侧回路" if j else "左侧回路",
                loop,
                swatch(1 if j else 0, -1)[3],
                angle=48 + j * 90,
            )
            for k in (0, 1):
                i = 1 + j * 2 + k
                x, y = pt(251, -99 if k == 0 else 99)
                with self.group("环节 " + self.items[i][0]):
                    self.dot(x, y, 18, WHITE, self.accent(i), 1.7)
                    self.text(x - 19, y, 38, str(k + 1), 16, self.accent(i), True, "c")
                    self.block(i, x - 160, y + (y - 294) * 0.57, 320, "c", 17, 13, 1)
            x, y = pt(347, 0)
            self.poly("回转方向", [(x - 8, y - 6 * sign), (x + 8, y - 6 * sign), (x, y + 9 * sign)], DARK)
            self.text(119 if j == 0 else 599, 294, 242, self.d["loops"][j], 20, DARK, True, "c")
        with self.group("共同节点"):
            self.dot(480, 294, 79, WHITE, DARK, 1.3)
            self.dot(480, 294, 70, PALE)
            self.block(0, 416, 294, 128, "c", 18, 13, 2)

    def matrix(self, stages=False):
        cols = self.d["columns"]
        data = [cols] + self.items
        n = len(cols)
        w0 = 165 if stages or n <= 4 else 126
        w = (878 - w0) / (n - 1)
        h = min(320, 96 * self.n + 56)
        y = 291 - h / 2
        if stages:
            y, h = 214, 238
        frame = self.shapes.add_table(self.n + 1, n, Pt(41), Pt(y), Pt(878), Pt(h))
        frame.name = "交叉核对表"
        table = frame.table
        table.first_row = table.horz_banding = False
        for j, c in enumerate(table.columns):
            c.width = Pt(w if j else w0)
        for i, row in enumerate(data):
            rh = 47 if not i else (h - 47) / self.n
            table.rows[i].height = Pt(rh)
            for j, t in enumerate(row):
                c = table.cell(i, j)
                c.vertical_anchor = MSO_ANCHOR.MIDDLE
                props = c._tc.get_or_add_tcPr()
                for side in "LRTB":
                    ln = sub(props, "ln" + side, w=Pt(1.8))
                    sub(sub(ln, "solidFill"), "srgbClr", val=WHITE)
                chosen = [i, j] == self.d.get("cell")
                sz = 14 if stages or self.n >= 6 or n > 5 else 16
                if chosen:
                    bg = "E5E5E5"
                elif not i:
                    bg = ("E5E5E5" if j % 2 else "E5E5E5") if stages else "EBEBEB"
                elif not j:
                    bg = "F1F1F1"
                else:
                    bg = "F6F6F6" if i % 2 else "FAFAFA"
                c.fill.solid()
                c.fill.fore_color.rgb = RGBColor.from_string(bg)
                c.margin_left = c.margin_right = Pt(5)
                c.margin_top = c.margin_bottom = Pt(0)
                typeset(
                    c.text_frame,
                    lines(t, (w if j else w0) - 12, sz, max(1, int(rh / (sz * 1.44)))),
                    sz,
                    RED if chosen else INK if not i or not j else BODY,
                    chosen or not i or not j,
                    "c",
                )


def new_deck():
    prs = Presentation(ROOT / "assets/panda-starter.pptx")
    ids = prs.slides._sldIdLst
    for s in list(ids):
        prs.part.drop_rel(s.rId)
        ids.remove(s)
    # Do not retain the starter cover in the file preview.
    rels = prs.part.package._rels
    for r in list(rels.values()):
        if r.reltype.endswith("/thumbnail"):
            rels.pop(r.rId)
    return prs


def choices(d):
    """Legacy geometry is retained for data using its specific evidence schema."""
    if "layout" in d or "intent" in d:
        return options(d)
    kind = d.get("kind")
    if kind == "flow" and all(k in d for k in ("roles", "symbols", "evidence")) and not d.get("links"):
        return options(d)
    if any(x in d for x in ("evidence", "counts", "motif", "pivot", "icons", "stages", "loops")):
        return [legacy_plan(d)]
    if kind in ("flow", "hierarchy", "list", "agenda", "cycle", "relation", "pyramid", "matrix"):
        return options(d)
    return [legacy_plan(d)]


def plan(d):
    return choices(d)[0]


def add_diagram(prs, d):
    errors = []
    for route in choices(d):
        n = len(prs.slides)
        try:
            if route in ("aperture", "camera", "compare", "detail", "overlap") and "motif" not in d:
                d = dict(d, motif=route)
            if route == "funnel" and "narrowing" not in d:
                d = dict(d, narrowing=True)
            if route in BASIC and legacy_plan(d) != route:
                spec = CATALOG[route]
                if spec.kind == "matrix" and route == "table":
                    pass
                elif route not in {"index", "itinerary", "wheel", "track", "iris", "ribbon", "dial", "list"}:
                    raise ValueError("原始关系与版式不匹配")
            return _draw(prs, d, route)
        except (KeyError, ValueError) as ex:
            if len(prs.slides) > n:
                ids = prs.slides._sldIdLst
                prs.part.drop_rel(ids[-1].rId)
                ids.remove(ids[-1])
            errors.append(f"{route} · {ex}")
    raise ValueError(" / ".join(errors))


def _draw(prs, d, route):
    layout = prs.slide_layouts.get_by_name("标准内容页-带标题")
    if layout is None or (prs.slide_width, prs.slide_height) != (Pt(960), Pt(540)):
        raise ValueError("需要小熊美家（熊猫系统）标准宽屏母版")
    slide = prs.slides.add_slide(layout)
    slide.shapes.title.text = lines(d["title"], 686, 28, 1)[0]
    c = Diagram(slide, d)
    if "symbols" in d and len(d["symbols"]) != len(d["items"]):
        raise ValueError("symbols 需按条目一一提供")
    if "counts" in d and route != "quadrants":
        raise ValueError("成对计数只适用顺序一致的双分类矩阵")
    if "stages" in d and route not in ("table", "stagegrid"):
        raise ValueError("交接轴须与表格匹配")
    slide._element.cSld.set("name", route)
    if route not in BASIC:
        from native_compositions import compose

        compose(c, route)
    elif "evidence" in d or "counts" in d or "stages" in d or route == "hub":
        from native_infographics import detailed

        detailed(c, route)
    elif route in (
        "dial",
        "track",
        "iris",
        "ribbon",
        "itinerary",
        "quadrants",
        "twin",
        "overlap",
        "exchange",
    ):
        getattr(c, route)()
    elif route in ("index", "list", "wheel"):
        c.rows(route)
    elif route in ("tree", "branch", "join"):
        c.network(route)
    elif route in ("fan_in", "fan_out"):
        c.fan(route)
    elif route in ("layers", "pyramid", "funnel"):
        c.levels(route)
    elif route == "table":
        c.matrix()
    else:
        from native_illustrations import illustrate

        illustrate(c, route)
    note_parts = [d[k] for k in ("lead", "caption", "note") if d.get(k)]
    if note_parts:
        slide.notes_slide.notes_text_frame.text = "\n".join(note_parts)
    return slide


def save(prs, target):
    root = prs._element
    if root.find(qn("p:notesMasterIdLst")) is None:
        for r in prs.part.rels.values():
            if r.reltype.endswith("/notesMaster"):
                lst = OxmlElement("p:notesMasterIdLst")
                child = OxmlElement("p:notesMasterId")
                child.set(qn("r:id"), r.rId)
                lst.append(child)
                root.insert(1, lst)
    prs.core_properties.title = prs.slides[0].shapes.title.text
    prs.core_properties.author = prs.core_properties.last_modified_by = ""
    buf = BytesIO()
    prs.save(buf)
    with ZipFile(buf) as archive, ZipFile(target, "w") as out:
        for part in archive.infolist():
            data = archive.read(part)
            if part.filename == "docProps/app.xml":
                app = ET.fromstring(data)
                app.find("{*}Slides").text = str(len(prs.slides))
                app.find("{*}Notes").text = str(sum(s.has_notes_slide for s in prs.slides))
                for tag in ("HeadingPairs", "TitlesOfParts", "Words", "Paragraphs"):
                    for old in app.findall("{*}" + tag):
                        app.remove(old)
                data = ET.tostring(app, xml_declaration=True, encoding="UTF-8", standalone=True)
            out.writestr(part, data)


def paginate(page):
    """Split only independent records. Never cut an edge or silently discard metadata."""
    if not page.get("paginate"):
        yield page
        return
    kind = page.get("kind")
    if kind not in ("agenda", "list", "matrix") or set(page) - {
        "title",
        "items",
        "kind",
        "columns",
        "lead",
        "focus",
        "cell",
        "paginate",
        "note",
    }:
        raise ValueError("仅可将无附加关系的目录、列表或查阅表分页")
    n = len(page["items"])
    if (kind == "matrix") != ("columns" in page) or "cell" in page and kind != "matrix":
        raise ValueError("核对矩阵与分页字段")
    if not n or not 0 <= page.get("focus", 0) <= n or not 1 <= page.get("cell", [1])[0] <= n:
        raise ValueError("核对条数或焦点")
    total = ceil(n / (8 if kind == "matrix" else 10))
    for j in range(total):
        lo, hi = j * n // total, (j + 1) * n // total
        d = dict(page, items=page["items"][lo:hi])
        if total > 1:
            d["title"] += f"  {j + 1}/{total}"
            d["layout"] = {"agenda": "index", "list": "list", "matrix": "table"}[kind]
            if "focus" in page:
                d["focus"] = page["focus"] - lo if lo < page["focus"] <= hi else 0
            if "cell" in page:
                r, c = d.pop("cell")
                if lo < r <= hi:
                    d["cell"] = [r - lo, c]
        yield d


def build(pages, target):
    if not pages:
        raise ValueError("请提供至少一页内容")
    prs = new_deck()
    for i, page in enumerate(pages, 1):
        try:
            for part in paginate(page):
                add_diagram(prs, part)
        except (KeyError, ValueError) as ex:
            raise ValueError(f"第 {i} 页 {page.get('title', '')} · {ex}") from ex
    save(prs, target)
    return [(s._element.cSld.get("name"), s.shapes.title.text) for s in prs.slides]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.output.suffix.lower() != ".pptx" or args.output.exists():
        parser.error("请指定新的 .pptx 文件名，保留原件")
    pages = json.loads(args.source.read_text(encoding="utf-8"))
    for i, (route, title) in enumerate(build(pages, args.output), 1):
        print(i, route, title)
