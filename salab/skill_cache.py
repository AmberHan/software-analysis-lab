"""Single-use downloads, independent of the update subscription snapshots."""

import hashlib
import http.client
import tempfile
from pathlib import Path
from urllib.request import urlopen

from .inventory import linked
from .skill_sources import DEFAULT, MAX_TEXT, SOURCES
from .skill_store import installed, location, read

REPO = SOURCES[DEFAULT][0]
PIN = "9002eb3873b183e43436610ec95acfb0bbf4c890"
LICENSE = "3aa8ff471e13680f42afa9737d2ae88a68613306c0682339aa80516db15acbae"
PACKAGE = "package-evidence"
# Reviewed UTF-8 files at PIN, hashed with LF endings. No user-defined URLs.
DIGESTS = {
    DEFAULT: "85661634685ae844c3bbdeacd6d9519e8a444b7b86731cf1776f90440331f845",
    PACKAGE: "50bb4ade10ce42d673b84d1a93c45dbdc397080b833247d01d8a97c41ff9b8db",
}


def directory(home, name):
    if name not in DIGESTS:
        raise ValueError("Not downloadable / 未开放下载")
    return location(location(home) / "on-demand" / PIN / name)


def verify(name, data):
    for file, digest in (("SKILL.md", DIGESTS[name]), ("LICENSE", LICENSE)):
        if hashlib.sha256(data[file]).hexdigest() != digest:
            raise ValueError(f"{name}/{file}: SHA-256 mismatch / 校验失败")
    return data["SKILL.md"].decode("utf-8")


def cached(home, name):
    root = directory(home, name)
    if not root.exists():
        return None
    if {item.name for item in root.iterdir()} != {"SKILL.md", "LICENSE"}:
        raise ValueError(f"{name}: unexpected cache contents / 缓存文件异常")
    data = {}
    for path in (root / "SKILL.md", root / "LICENSE"):
        if linked(path) or not path.is_file() or path.stat().st_size > MAX_TEXT:
            raise ValueError(f"{name}: invalid file / 非法缓存文件")
        data[path.name] = path.read_bytes()
    return verify(name, data)


def available(home, name):
    """Prefer an existing subscription. Never mask a failed integrity check."""
    if name == DEFAULT:
        state, files = read(location(home) / "current")
        if state:
            return "subscribed", state["sources"][name]["commit"], files[f"skills/{name}/SKILL.md"].decode()
    text = cached(home, name)
    return ("cached", PIN, text) if text else ("missing", PIN, None)


def guide(home, name):
    if name not in DIGESTS:
        return installed(home, name)
    _, commit, text = available(home, name)
    if not text:
        raise ValueError(f"Missing Skill / 尚未安装，请运行 salab skill fetch {name}")
    return commit, text


def fetch(home, name):
    state, _, _ = available(home, name)
    if state != "missing":
        return state
    root = directory(home, name)
    data = {}
    for file, path in (("SKILL.md", f"skills/{name}/SKILL.md"), ("LICENSE", "LICENSE")):
        try:
            with urlopen(f"https://raw.githubusercontent.com/{REPO}/{PIN}/{path}", timeout=20) as resp:
                data[file] = resp.read(MAX_TEXT + 1)
        except (http.client.HTTPException, OSError) as exc:
            raise ValueError(f"Download failed / 下载失败: {exc}") from exc
    verify(name, data)
    root.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=root.parent) as temp:
        stage = Path(temp) / "guide"
        stage.mkdir()
        for file, content in data.items():
            (stage / file).write_bytes(content)
        stage.rename(root)
    return "cached"


def remove(home, name):
    if not cached(home, name):
        raise ValueError("No on-demand copy / 没有按需缓存，订阅请用 update 管理")
    root = directory(home, name)
    # Only ever remove these two verified files, never a user-specified tree.
    (root / "SKILL.md").unlink()
    (root / "LICENSE").unlink()
    root.rmdir()
