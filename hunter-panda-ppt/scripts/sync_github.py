"""按 GitHub 上本技能的提交同步。只读取上游，不上传本地文件。"""
import base64
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
REPO = "Kevin-ho616/Hunter-Skill"
BRANCH = "main"
DIRECTORY = "hunter-panda-ppt"
NAME = "hunter-panda-ppt"
PRIVATE = False
STATE = ".github-sync-base"
SCRIPT = "scripts/sync_github.py"
REQUIRED = {"SKILL.md", SCRIPT, "agents/openai.yaml"}


def api(path):
    endpoint = f"repos/{REPO}/{path}"
    if not PRIVATE:
        try:
            req = Request("https://api.github.com/" + endpoint, headers={"Cache-Control": "no-cache"})
            with urlopen(req, timeout=25) as response:
                return json.loads(response.read())
        except HTTPError as exc:
            if exc.code not in (403, 429):
                raise
    raw = subprocess.check_output(["gh", "api", "--hostname", "github.com", endpoint], timeout=40)
    return json.loads(raw)


def check(ok, message):
    if not ok:
        raise ValueError(message)


def local(key):
    file = ROOT / key
    check(key and "\\" not in key and ":" not in key and not Path(key).is_absolute()
          and all(part and part not in (".", "..") for part in key.split("/"))
          and not file.is_symlink() and file.resolve() == file, f"路径异常 {key}")
    return file


def digest(data):
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def current(key):
    file = local(key)
    if file.exists():
        check(file.is_file(), f"同名目录冲突 {key}")
        return digest(file.read_bytes())


def snapshot(revision):
    # 只展开选定目录，避免下载仓库中的其他技能和素材。
    tree = revision
    for part in DIRECTORY.split("/") if DIRECTORY else []:
        listing = api("git/trees/" + tree)
        folders = {e["path"]: e["sha"] for e in listing["tree"] if e["type"] == "tree"}
        check(not listing["truncated"] and part in folders, "上游目录缺失或不完整")
        tree = folders[part]
    listing = api("git/trees/" + tree + "?recursive=1")
    check(not listing["truncated"], "上游文件清单不完整")
    files = {}
    for item in listing["tree"]:
        key = item["path"]
        if item["type"] == "tree" or any(p.startswith(".") and p not in (".", "..") for p in key.split("/")):
            continue
        local(key)
        check(re.fullmatch("[0-9a-f]{40}", item["sha"]) and item["type"] == "blob" and item["mode"] in ("100644", "100755")
              and key not in files, f"不支持的上游文件 {key}")
        files[key] = item["sha"], item["mode"]
    return files


def validate(stage, files):
    def read(key):
        path = stage / key
        return (path if path.is_file() else local(key)).read_text(encoding="utf-8")

    entry = read("SKILL.md")
    check(entry.startswith("---\n"), "缺少入口元数据")
    front, sep, body = entry[4:].partition("\n---\n")
    check(sep and re.search(r"(?m)^name:\s*['\"]?" + re.escape(NAME) + r"['\"]?\s*$", front)
          and re.search(r"(?m)^description:[ \t]*\S", front) and SCRIPT in body, "技能入口或更新步骤无效")
    compile(read(SCRIPT), SCRIPT, "exec")
    for key in REQUIRED:
        if key.endswith(".md"):
            for link in re.findall(r"\]\(([^):# ]+)(?:#[^)]*)?\)", read(key)):
                rel = (Path(key).parent / link).as_posix()
                check(rel in files and ((stage / rel).is_file() or local(rel).is_file()), f"引用缺失 {rel}")
    if "agents/openai.yaml" in REQUIRED:
        check(re.search(r"(?m)^\s*display_name:[ \t]*\S", read("agents/openai.yaml")), "缺少显示名称")


def install(stage, changes, base):
    store = Path.home() / ".codex" / "skill-backups" / NAME
    backup = None
    applied = []
    try:
        for key, (before, after) in changes.items():
            dest = local(key)
            check(current(key) == before, f"同步期间本地文件发生变化 {key}")
            if before is not None and key != STATE:
                if backup is None:
                    store.mkdir(parents=True, exist_ok=True)
                    tag = (base[:12] if base else "init") + "-"
                    backup = Path(tempfile.mkdtemp(prefix=tag, dir=store))
                    print(f"备份目录 {backup}")
                (backup / key).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(dest, backup / key)
            if after is None:
                dest.unlink()
            else:
                dest.parent.mkdir(parents=True, exist_ok=True)
                (stage / key).replace(dest)
            applied.append(key)
            check(current(key) == after, f"回读失败 {key}")
    except BaseException:
        for key in reversed(applied):
            if changes[key][0] is None:
                local(key).unlink(missing_ok=True)
            elif key != STATE and backup is not None and (backup / key).exists():
                shutil.copy2(backup / key, local(key))
        raise


def sync():
    prior = current(STATE)
    base = local(STATE).read_text().strip() if prior else ""
    query = {"sha": BRANCH, "per_page": 1}
    if DIRECTORY:
        query["path"] = DIRECTORY
    commits = api("commits?" + urlencode(query))
    head = commits[0]["sha"] if commits else ""
    check(re.fullmatch("[0-9a-f]{40}", head) and (not prior or re.fullmatch("[0-9a-f]{40}", base)),
          "本地或上游版本无效")
    if head == base:
        print(f"{NAME} 已是最新版本 {head}")
        return
    new = snapshot(head)
    check(REQUIRED <= new.keys(), "上游缺少入口、更新脚本或必要资源")
    old = {}
    if not prior and any(current(k) != sha for k, (sha, _) in new.items()):
        # 安装后首次使用前可能已有更新。仅接受与已发布版本逐文件一致的副本。
        query.update(sha=head, per_page=6)
        for revision in api("commits?" + urlencode(query))[1:]:
            candidate = snapshot(revision["sha"])
            if SCRIPT in candidate and all(current(k) == h for k, (h, _) in candidate.items()):
                base, old = revision["sha"], candidate
                break
        check(base, "首次核对不一致，无法确认本地版本")
    if base:
        history = api(f"compare/{base}...{head}?per_page=1")
        check(history["status"] == "ahead" and history["merge_base_commit"]["sha"] == base,
              "上游回退或版本分叉")
        old = old or snapshot(base)
    changes = {}
    with tempfile.TemporaryDirectory(dir=ROOT) as directory:
        stage = Path(directory)
        for key in sorted(new.keys() | old.keys(), key=lambda k: (k == "SKILL.md", k)):
            before = current(key)
            after, mode = new.get(key, (None, None))
            if before == after or (base and old.get(key) == new.get(key)):
                continue
            check(base and before == old.get(key, (None, None))[0], f"首次核对不一致或本地修改冲突 {key}")
            if after:
                data = base64.b64decode(api("git/blobs/" + after)["content"])
                check(digest(data) == after, f"下载校验失败 {key}")
                path = stage / key
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(data)
                path.chmod(int(mode, 8) & 0o777)
            changes[key] = before, after
        validate(stage, new)
        state = (head + "\n").encode()
        (stage / STATE).write_bytes(state)
        changes[STATE] = prior, digest(state)
        install(stage, changes, base)
    print(f"{NAME} 已更新 {base} -> {head}，更新 {len(changes) - 1} 个文件" if base
          else f"{NAME} 已核对初始版本 {head}")


if __name__ == "__main__":
    try:
        with open(__file__, "rb") as lock:
            if os.name == "posix":
                import fcntl
                fcntl.flock(lock, fcntl.LOCK_EX)
            sync()
    except Exception as error:
        sys.exit(f"未完成 GitHub 同步，保留本地版本。{error}")
