"""Look up local reference images by stable sample ID or a phrase in the drawing notes."""
import argparse
import csv
import hashlib
from pathlib import Path

INDEX = Path(__file__).resolve().parents[1] / "references" / "logic-diagrams" / "sample_index.csv"


def matches(terms, root):
    with INDEX.open(encoding="utf-8", newline="") as f:
        rows = [r for r in csv.DictReader(f)
                if any((s.zfill(3) == r["编号"] if s.isdigit() else s in r["主结构"] + r["取法"])
                       for s in terms)]
    wanted = {r["SHA256前16位"] for r in rows}
    paths = {}
    if root.is_dir():
        for p in root.iterdir():
            if not wanted:
                break
            if p.suffix.lower() not in {".jpg", ".jpeg", ".gif", ".webp", ".png"} or not p.is_file():
                continue
            key = hashlib.sha256(p.read_bytes()).hexdigest()[:16]
            if key in wanted:
                paths[key] = p.resolve()
                wanted.remove(key)
    for row in rows:
        yield row, paths.get(row["SHA256前16位"])


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("terms", nargs="+", help="样本编号或关键词，多个取并集")
    desktop = Path.home() / "Desktop"
    folder = Path("逻辑图/逻辑图-样本")
    default = desktop / "Codex" / folder
    ap.add_argument("--root", type=Path, default=default if default.is_dir() else desktop / folder)
    args = ap.parse_args()
    for r, path in matches(args.terms, args.root.expanduser()):
        peer = f'（同构 {r["同构参照"]}）' if r["同构参照"] else ""
        print(r["编号"], r["主结构"], r["取法"] + peer, path or "未匹配原图，仅供文字参考", sep="\t")
