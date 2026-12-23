"""逐页核对两个 PPTX 中可从文件读取的原稿内容。"""

import argparse
from collections import Counter
from hashlib import sha256
import posixpath
import sys
from xml.etree import ElementTree as ET
from zipfile import BadZipFile, ZipFile


def relationships(package, part):
    parent, name = posixpath.split(part)
    rel_file = posixpath.join(parent, "_rels", name + ".rels")
    if rel_file not in package.namelist():
        return {}
    result = {}
    for rel in ET.fromstring(package.read(rel_file)):
        kind = rel.attrib["Type"].rsplit("/", 1)[-1]
        target = rel.attrib["Target"]
        if rel.get("TargetMode") != "External":
            target = posixpath.normpath(posixpath.join(parent, target)).lstrip("/")
        elif kind not in {"image", "hyperlink"}:
            target = None
        result[rel.attrib["Id"]] = (kind, target)
    return result


def paragraphs(body):
    result = []
    for paragraph in body.findall("./{*}p"):
        text = "".join(node.text or "" for node in paragraph.findall(".//{*}t"))
        if text:
            result.append(text)
    return tuple(result)


def xml_values(node):
    kind = node.tag.rsplit("}", 1)[-1]
    value = (node.text or "") if not len(node) else ""
    return kind, tuple(sorted(node.attrib.items())), value, tuple(xml_values(child) for child in node)


def chart_data(package, part):
    root = ET.fromstring(package.read(part))
    fields = {"tx", "cat", "val", "xVal", "yVal", "bubbleSize"}
    series = [tuple(xml_values(child) for child in item if child.tag.rsplit("}", 1)[-1] in fields)
              for item in root.findall(".//{*}ser")]
    books = [sha256(package.read(target)).digest()
             for kind, target in relationships(package, part).values() if kind == "package" and target]
    return tuple(series), tuple(sorted(books))


def inspect_slide(package, part):
    slide = ET.fromstring(package.read(part))
    texts = Counter()
    blocks = Counter()
    for body in slide.findall(".//{*}sp/{*}txBody"):
        block = paragraphs(body)
        texts.update(block)
        if block:
            blocks[block] += 1
    tables = []
    for table in slide.findall(".//{*}tbl"):
        rows = []
        for row in table.findall("./{*}tr"):
            cells = []
            for cell in row.findall("./{*}tc"):
                contents = cell.find("./{*}txBody")
                merge = tuple(cell.get(key) for key in ("gridSpan", "rowSpan", "hMerge", "vMerge"))
                cells.append((paragraphs(contents) if contents is not None else (), merge))
            rows.append(tuple(cells))
        tables.append(tuple(rows))
    notes = []
    objects = set()
    links = relationships(package, part)
    images = Counter()
    for blip in slide.findall(".//{*}blip"):
        for attribute, rid in blip.attrib.items():
            if attribute.rsplit("}", 1)[-1] in {"embed", "link"}:
                kind, target = links[rid]
                if kind == "image" and target:
                    image_id = sha256(package.read(target)).digest() if attribute.endswith("}embed") else target
                    images[image_id] += 1
    hyperlinks = Counter()
    for tag in ("hlinkClick", "hlinkMouseOver"):
        for node in slide.findall(".//{*}" + tag):
            rid = next((v for k, v in node.attrib.items() if k.endswith("}id")), "")
            hyperlinks[(tag, links.get(rid), node.get("action"))] += 1
    charts = Counter()
    for chart in slide.findall(".//{*}chart"):
        rid = next((v for k, v in chart.attrib.items() if k.endswith("}id")), None)
        kind, target = links.get(rid, (None, None))
        if kind == "chart" and target:
            charts[chart_data(package, target)] += 1
    for kind, target in links.values():
        if kind in {"image", "chart", "chartEx", "diagramData", "audio", "video", "media", "oleObject", "package", "hyperlink"}:
            objects.add(kind)
        if kind == "notesSlide" and target:
            notes_page = ET.fromstring(package.read(target))
            for shape in notes_page.findall(".//{*}sp"):
                placeholder = shape.find("./{*}nvSpPr/{*}nvPr/{*}ph")
                body = shape.find("./{*}txBody")
                if body is not None and (placeholder is None or placeholder.get("type") == "body"):
                    notes.extend(paragraphs(body))
    shown = slide.get("show", "1").lower() not in {"0", "false", "off"}
    return {"文字": texts, "段落分组或次序": blocks, "表格": Counter(tables), "图表数据或工作簿": charts,
            "页内图片": images, "超链接目标": hyperlinks, "备注": tuple(notes), "显示状态": shown}, objects


def read_deck(path):
    with ZipFile(path) as package:
        entry = next((target for kind, target in relationships(package, "").values() if kind == "officeDocument"), None)
        if not entry:
            raise ValueError("找不到演示文稿入口")
        root = ET.fromstring(package.read(entry))
        if root.tag.rsplit("}", 1)[-1] != "presentation":
            raise ValueError("输入文件不是 PowerPoint 演示文稿")
        links = relationships(package, entry)
        slides = []
        for slide in root.findall("./{*}sldIdLst/{*}sldId"):
            rid = next((v for k, v in slide.attrib.items() if k.endswith("}id")), None)
            if rid not in links or links[rid][0] != "slide" or not links[rid][1]:
                raise ValueError("遇到无法解析的幻灯片关系")
            slides.append(inspect_slide(package, links[rid][1]))
        return slides


def compare(original, edited):
    differences = len(original) != len(edited)
    if differences:
        print(f"页数差异：{len(original)} → {len(edited)}")
    checks = {}
    for page, ((before, a_objects), (after, b_objects)) in enumerate(zip(original, edited), 1):
        for key in before:
            if before[key] == after[key]:
                continue
            differences = True
            print(f"第 {page} 页｜{key}差异")
            if key == "文字":
                for label, entries in [("原稿独有", before[key] - after[key]), ("成稿独有", after[key] - before[key])]:
                    for text, count in entries.items():
                        print(f"  {label} ×{count} {text!r}")
        for kind in sorted(a_objects | b_objects):
            checks.setdefault(kind, []).append(str(page))
    for kind, pages in checks.items():
        print(f"需复核 {kind}：第 {', '.join(pages)} 页")
    print("逐页内容核对：" + ("存在待复核差异。" if differences else "本次比较未发现差异。"))
    print("请另外核对实际可见性、图表坐标与标注、外链数据、图文对应、媒体、母版、链接和动画。")
    return int(differences)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", help="原始 PPTX")
    parser.add_argument("edited", help="美化后的 PPTX")
    args = parser.parse_args()
    try:
        result = compare(read_deck(args.original), read_deck(args.edited))
    except (OSError, BadZipFile, ET.ParseError, KeyError, ValueError, RuntimeError) as error:
        print(f"无法完成核对：{error}", file=sys.stderr)
        result = 2
    sys.exit(result)
