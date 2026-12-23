"""回归检查。运行 python3 -B scripts/test_compare_copy.py。"""

from io import BytesIO
import unittest
from zipfile import ZipFile

from compare_copy import inspect_slide


def snapshot(body):
    stream = BytesIO()
    part = "ppt/slides/slide1.xml"
    slide = ('<p:sld xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" '
             'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
             f'<p:cSld><p:spTree>{body}</p:spTree></p:cSld></p:sld>')
    with ZipFile(stream, "w") as file:
        file.writestr(part, slide)
    with ZipFile(stream) as file:
        return inspect_slide(file, part)[0]


class CompareCopyTest(unittest.TestCase):
    def test_run_split_preserves_content(self):
        shape = "<p:sp><p:txBody><a:p>{}</a:p></p:txBody></p:sp>"
        before = '<a:r><a:t>复验 99%</a:t></a:r>'
        after = '<a:r><a:t>复验 </a:t></a:r><a:r><a:rPr b="1"/><a:t>99%</a:t></a:r>'
        self.assertEqual(snapshot(shape.format(before)), snapshot(shape.format(after)))

    def test_exchanging_cells_changes_meaning(self):
        cell = "<a:tc><a:txBody><a:p><a:r><a:t>{}</a:t></a:r></a:p></a:txBody></a:tc>"
        table = "<p:graphicFrame><a:graphic><a:graphicData><a:tbl><a:tr>{}</a:tr></a:tbl></a:graphicData></a:graphic></p:graphicFrame>"
        first, second = cell.format("7"), cell.format("9")
        self.assertNotEqual(snapshot(table.format(first + second))["表格"],
                            snapshot(table.format(second + first))["表格"])


if __name__ == "__main__":
    unittest.main()
