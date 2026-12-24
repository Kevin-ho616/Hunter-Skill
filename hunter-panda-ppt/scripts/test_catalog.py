"""Exercise semantic selection, DrawingML, capacity, and invalid inputs without external assets."""

import unittest
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

from native_catalog import CATALOG, GROUPS, required
from native_diagrams import add_diagram, build, new_deck, plan
from native_drawing import APPROVED_CHROMATIC
from pptx import Presentation


def spec(k, n=None):
    """Short synthetic material for one supported topology of each layout."""
    s = CATALOG[k]
    n = n or s.ideal
    p = dict(title="任务", kind=s.kind, layout=k, items=[[f"项{i + 1}", "核对"] for i in range(n)])
    fields = dict(
        groups=[["甲", n // 2], ["乙", n - n // 2]],
        roles=["甲乙"[i % 2] for i in range(n)],
        symbols=["image"] * n,
        icons=["lens"] * n,
        subject="主题",
        tags=[f"周{i + 1}" for i in range(n)],
        evidence=[["依据", "原件"] for i in range(n)],
        trace=[[0.2, 0.3], [0.3, 0.5]],
        loops=["甲", "乙"],
        stages=[["image", "文件"]] * 2,
        pivot=n // 2 + 1,
        split=n // 2,
        unit="件",
        series=["目标", "完成"],
        baseline=[n] * n,
        values=list(range(n, 0, -1)),
    )
    for name in required(k):
        if name in fields:
            p[name] = fields[name]
    if k == "waterfall":
        p["values"] = [1] * (n - 1) + [n - 1]
    if s.kind == "matrix":
        v = {"coverage": "有", "schedule": "执行", "raci": "R"}.get(k, "1")
        cols = n if k == "diagonal" else 2
        p["columns"] = ["项目"] + [f"项{i + 1}" for i in range(cols)]
        p["items"] = [[a] + [v] * cols for a, b in p["items"]]
    if s.kind == "cycle":
        p["links"] = [[i, i % n + 1] for i in range(1, n + 1)]
    if k == "twin":
        p["links"] = [[1, 2], [2, 3], [3, 1], [1, 4], [4, 5], [5, 1]]
    if k == "join":
        p["links"] = [[1, i] for i in range(2, n)] + [[i, n] for i in range(2, n)]
    if k == "branch" or s.intent == "从属":
        p["links"] = [[max(1, i // 2), i] for i in range(2, n + 1)]
    if k == "hub":
        j = p["pivot"]
        p["links"] = [[i, j] for i in range(1, j)] + [[j, i] for i in range(j + 1, n + 1)]
    if k == "bipartite":
        p["links"] = [[1 + i % (n // 2), i + n // 2 + 1] for i in range(n - n // 2)]
    if k in ("fan_out", "radial", "fan_in"):
        p["links"] = [[i, 1] if k == "fan_in" else [1, i] for i in range(2, n + 1)]
    if k == "web":
        p["links"] = [[i, i + 1] for i in range(1, n)]
    return p


class CatalogTest(unittest.TestCase):
    def test_routes(self):
        self.assertEqual(Counter(s.kind for s in CATALOG.values()), {g: 12 for g in GROUPS})
        deck = new_deck()
        for k, s in CATALOG.items():
            with self.subTest(layout=k):
                p = spec(k)
                slide = add_diagram(deck, p)
                root = slide.element
                self.assertEqual(root.cSld.get("name"), k)
                self.assertFalse(root.xpath(".//p:pic|.//a:blip"))
                ids = root.xpath(".//p:cNvPr/@id")
                self.assertEqual(len(ids), len(set(ids)))
                for col in root.xpath(".//a:srgbClr/@val"):
                    self.assertTrue(col in APPROVED_CHROMATIC or col[:2] == col[2:4] == col[4:6], col)
                p.pop("layout")
                p["intent"] = s.intent
                self.assertEqual(CATALOG[plan(p)].intent, s.intent)

    def test_adapt(self):
        def auto(k, n, **changes):
            p = spec(k, n)
            p.pop("layout")
            return plan(dict(p, **changes))

        self.assertEqual(auto("folio", 1), "folio")
        self.assertEqual(auto("concertina", 4), "concertina")
        self.assertEqual(auto("concertina", 4, focus=2), "dial")
        self.assertEqual(auto("ledger", 10), "ledger")
        self.assertEqual(auto("switchback", 9), "switchback")
        self.assertEqual(auto("lanes", 6), "lanes")
        self.assertEqual(auto("rotor", 3), "rotor")
        self.assertEqual(auto("feedback", 4, return_label="复核"), "feedback")
        self.assertEqual(auto("twin", 5), "twin")
        self.assertEqual(auto("volume", 6), "volume")
        self.assertEqual(auto("departments", 4, intent="共用"), "departments")
        self.assertEqual(auto("foundation", 4, intent="共同支撑"), "foundation")
        self.assertEqual(auto("house", 4, intent="支撑"), "house")
        self.assertEqual(auto("spot_index", 7, focus=4), "spot_index")
        with TemporaryDirectory() as td:
            f = Path(td) / "book.pptx"
            p = spec("list", 23)
            p.pop("layout")
            self.assertEqual(len(build([dict(p, paginate=True, focus=17)], f)), 3)
            doc = Presentation(f)
            self.assertEqual(
                "".join(s.element.xpath(".//a:t/text()")[0] for s in doc.slides),
                "任务  1/3任务  2/3任务  3/3",
            )
            self.assertEqual(
                sum("".join(s.element.xpath(".//a:t/text()")).count("核对") for s in doc.slides), 23
            )

    def test_rejection(self):
        deck = new_deck()
        for p in (
            dict(spec("rotor"), links=[[1, 2], [2, 3]]),
            dict(spec("org"), links=[[1, 2], [2, 1]]),
            dict(spec("band"), items=[["甲", "-1", "2"]] * 4),
            dict(spec("trend"), values=[1]),
            dict(spec("bullet"), baseline=[float("nan")] * 4),
            dict(spec("volume"), values=[1, 2, 3, 4, 5]),
            dict(spec("lanes"), roles=[]),
            dict(spec("trinity"), intent="分发"),
            dict(spec("gears"), kind="matrix"),
            dict(spec("timeline"), tags=[]),
            dict(spec("waterfall"), values=[2, 2, 2, 2, 1]),
        ):
            with self.assertRaises(ValueError):
                add_diagram(deck, p)
            self.assertEqual(len(deck.slides), 0)


if __name__ == "__main__":
    unittest.main()
