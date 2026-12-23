"""Exercise the authoring routes and failure cases without a GUI or HTML."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from native_diagrams import build, plan
from pptx import Presentation


def sample(n, kind=None, **extras):
    return dict(title="方案评审", items=[[f"条目{i + 1}", "说明"] for i in range(n)], kind=kind, **extras)


def cycle(n):
    return sample(n, links=[[i, i % n + 1] for i in range(1, n + 1)], subject="复检")


class NativeDiagrams(unittest.TestCase):
    def test_routes(self):
        pages = {
            "dial": sample(4, "agenda", focus=3),
            "index": sample(8, "agenda"),
            "illustrated": sample(4, icons=["film", "record", "target", "lens"]),
            "list": sample(1),
            "ribbon": sample(4, links=[[1, 2], [2, 3], [3, 4]]),
            "itinerary": sample(7, "flow"),
            "branch": sample(5, links=[[1, 2], [1, 3], [2, 4], [3, 5]]),
            "join": sample(4, links=[[1, 2], [1, 3], [2, 4], [3, 4]]),
            "iris": cycle(4),
            "wheel": cycle(3),
            "track": cycle(8),
            "exchange": cycle(2),
            "twin": sample(5, links=[[1, 2], [2, 3], [3, 1], [1, 4], [4, 5], [5, 1]], loops=["标注", "回测"]),
            "layers": sample(5, "hierarchy"),
            "tree": sample(3, "hierarchy", links=[[1, 2], [1, 3]]),
            "fan_out": sample(4, links=[[2, 1], [2, 3], [2, 4]]),
            "fan_in": sample(3, links=[[1, 3], [2, 3]]),
            "overlap": sample(3, "relation", motif="overlap"),
            "quadrants": {
                "title": "判断",
                "columns": ["类别", "甲", "乙"],
                "items": [["一", "优", "良"], ["二", "中", "优"]],
            },
            "table": sample(3, columns=["项目", "结果"], cell=[2, 1], note="查阅"),
            "pyramid": sample(3, "pyramid"),
            "funnel": sample(5, "pyramid", narrowing=True),
            "camera": sample(3, "creative", motif="camera"),
            "aperture": sample(3, "creative", motif="aperture", subject="光圈"),
            "detail": sample(2, "other", motif="detail", trace=[[0.3, 0.4], [0.4, 0.8]]),
            "compare": sample(2, "other", motif="compare", trace=[[0.3, 0.4], [0.4, 0.8]]),
        }
        for expected, page in pages.items():
            self.assertEqual(plan(page), expected)
        with TemporaryDirectory() as td:
            target = Path(td) / "test.pptx"
            build(list(pages.values()), target)
            deck = Presentation(target)
            self.assertEqual(len(deck.slides), len(pages))
            for slide, (route, page) in zip(deck.slides, pages.items(), strict=False):
                root = slide.element
                ids = root.xpath(".//p:cNvPr/@id")
                self.assertEqual(len(ids), len(set(ids)), route)
                self.assertFalse(root.xpath(".//p:pic|.//a:blip"), route)
                self.assertEqual(slide.slide_layout.name, "标准内容页-带标题")
                text = "".join(root.xpath(".//a:t/text()"))
                for row in page["items"]:
                    for val in row:
                        self.assertIn(val, text, route)
                if route in ("tree", "branch", "join"):
                    for which in ("stCxn", "endCxn"):
                        targets = root.xpath(f".//a:{which}/@id")
                        self.assertEqual(len(targets), len(page["links"]))
                        self.assertTrue(set(targets) <= set(ids))
                self.assertEqual(bool(root.xpath(".//a:tbl")), route == "table")

    def test_detail_and_data(self):
        # Keep fixtures synthetic and independent of any presentation supplied by an author.
        def enrich(page):
            n = len(page["items"])
            return dict(
                page,
                evidence=[["依据", f"资料{i}"] for i in range(n)],
                symbols=["record", "image", "target", "settings", "user"][:n],
            )

        hub = enrich(sample(5, "relation", pivot=2, links=[[1, 2], [3, 2], [2, 4], [2, 5]]))
        paired = {
            "title": "交叉判断",
            "comparison": "paired",
            "columns": ["件", "甲", "乙"],
            "items": [["一", "同甲", "异甲"], ["二", "异乙", "同乙"]],
            "counts": [[12, 1], [3, 4]],
        }
        stages = sample(
            3, columns=["项目", "甲", "乙"], stages=[["target", "选定"], ["image", "发布"]], subject="输出"
        )
        stages["items"] = [["名称", "内容", "内容"] for _ in range(3)]
        pages = [
            enrich(sample(4, "agenda", focus=1)),
            enrich(sample(2, icons=["record", "lens"])),
            enrich(sample(3, "flow", roles=["角色甲", "角色乙", "角色丙"])),
            enrich(cycle(4)),
            enrich(sample(4, "hierarchy")),
            hub,
            paired,
            enrich(sample(3, "pyramid")),
            enrich(sample(3, "creative", motif="camera")),
            enrich(sample(2, "other", motif="detail", trace=[[0.2, 0.5], [0.7, 0.3]])),
            enrich(sample(5, links=[[1, 2], [2, 3], [3, 1], [1, 4], [4, 5], [5, 1]], loops=["甲", "乙"])),
            stages,
        ]
        self.assertEqual(plan(hub), "hub")
        with TemporaryDirectory() as td:
            f = Path(td) / "test.pptx"
            build(pages, f)
            deck = Presentation(f)
            for slide, page in zip(deck.slides, pages, strict=False):
                xml = slide.element
                text = "".join(xml.xpath(".//a:t/text()"))
                for row in page["items"] + page.get("evidence", []):
                    for name in row:
                        self.assertIn(name, text)
                self.assertFalse(xml.xpath(".//p:pic|.//a:blip"))
                ids = xml.xpath(".//p:cNvPr/@id")
                self.assertEqual(len(ids), len(set(ids)))
            chart = next(s.chart for s in deck.slides[6].shapes if s.has_chart)
            self.assertEqual(tuple(chart.series[0].values), (1, 3, 12, 4))
            self.assertIn("20.0%", "".join(deck.slides[6].element.xpath(".//a:t/text()")))
            self.assertTrue(deck.slides[11].element.xpath(".//a:tbl"))
            for bad in (
                dict(paired, counts=[[1, -1], [1, 0]]),
                dict(paired, comparison=""),
                dict(paired, counts=[[0, 0], [0, 0]]),
                dict(hub, evidence=[]),
                dict(hub, links=[[1, 2], [2, 1], [3, 4], [4, 5]]),
                dict(stages, stages=[]),
                dict(pages[2], roles=[]),
                dict(pages[4], symbols=["record"]),
            ):
                with self.assertRaises(ValueError):
                    build([bad], f)

    def test_fit_and_semantics(self):
        agenda = sample(4, "agenda")
        agenda["items"][0][1] = "一段需要在宽栏中完整保留的章节说明文字，用来验证文字容量"
        self.assertEqual(plan(agenda), "index")
        loop = cycle(4)
        loop["items"][0][1] = "保留现场提出异议的样本和对应版本，一起送往复核岗位再次判定。"
        self.assertEqual(plan(loop), "wheel")
        self.assertEqual(plan(sample(4)), "list")
        with TemporaryDirectory() as td:
            target = Path(td) / "new.pptx"
            build([agenda, loop], target)
            for bad in [
                sample(4, "cycle"),
                sample(3, "list", links=[[1, 2]]),
                sample(3, links=[[1, 2], [2, 4]]),
                sample(3, links=[[1, 2], [2, 1]]),
                sample(3, links=[[1, 2], [1, 2]]),
                sample(3, columns=["x", "y", "z"]),
                sample(4, "hierarchy", links=[[1, 2], [2, 3], [3, 2]]),
                sample(4, "other"),
                {"title": "说明", "items": [["字" * 80, "不许隐去"]]},
            ]:
                with self.assertRaises(ValueError):
                    build([bad], target)


if __name__ == "__main__":
    unittest.main()
