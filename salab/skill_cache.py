"""Single-use downloads, independent of the update subscription snapshots."""

import hashlib
import http.client
import tempfile
from dataclasses import dataclass
from pathlib import Path
from urllib.request import urlopen

from .inventory import linked
from .skill_sources import DEFAULT, MAX_TEXT, SOURCES
from .skill_store import installed, location, read

REPO = SOURCES[DEFAULT][0]
PIN = "9002eb3873b183e43436610ec95acfb0bbf4c890"
LICENSE = "3aa8ff471e13680f42afa9737d2ae88a68613306c0682339aa80516db15acbae"
PACKAGE = "package-evidence"
# The initial cache keys remain valid when adding guides at other revisions.
TOOL_PIN = "2872e5108f9468a6bc0f6dfbb95867d3b49f7431"


@dataclass(frozen=True)
class Guide:
    repo: str
    commit: str
    path: str
    entry: str
    license: str = LICENSE
    notice: str = ""

    def files(self):
        paths = {"SKILL.md": (self.path, self.entry), "LICENSE": ("LICENSE", self.license)}
        if self.notice:
            paths["NOTICE"] = ("NOTICE", self.notice)
        return paths


def local(name, commit, digest):
    return Guide(REPO, commit, f"skills/{name}/SKILL.md", digest)


GUIDES = {
    DEFAULT: local(DEFAULT, PIN, "85661634685ae844c3bbdeacd6d9519e8a444b7b86731cf1776f90440331f845"),
    PACKAGE: local(PACKAGE, PIN, "50bb4ade10ce42d673b84d1a93c45dbdc397080b833247d01d8a97c41ff9b8db"),
    "zword": local("zword", TOOL_PIN, "9741e38e6b45ac5bc0804d7fc873d188d928186f90b01183b5d9c70d7ff69843"),
    "ghidra-mcp": local("ghidra-mcp", TOOL_PIN, "454ac019aeeb76aa949eee9fc2bcbe61a3e96a290026f3deb967605c38785b65"),
    "frida-mcp": local("frida-mcp", TOOL_PIN, "ed7bae3c1773495f717431c2e93d41ad53056bbb1d0f0db43a206e93d8dfa739"),
    "chrome-devtools-mcp": Guide(
        "ChromeDevTools/chrome-devtools-mcp", "09ccf1c00bcbe3fa8d4d89fd1313c6cca69bc0e9",
        "skills/chrome-devtools/SKILL.md",
        "2627b0e638315e26e8a3aab75ff9241aea389efeb96c62d72a1d166143548288",
        "cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30",
    ),
    "reverse-engineering": Guide(
        "EncidXVII/claude-reverse-engineering-skill", "c80130dcb4ddbeb9f663352ff86ad72dd2d29c2a",
        "skills/reverse-engineering/SKILL.md",
        "a3251f72de32b1e0163846aae3a7e1d32c3fc8c3467405c6b5c68c2441852752",
        "290f281edc4d5aa169582c47fab6596efb261c4e4d9cf3ff80c7e634a40f9a27",
    ),
    "rea": Guide(
        "morluto/rea", "d9df77f7506363c0c3e192decd9c1dd844a66f29",
        ".agents/skills/reverse-engineer-anything/SKILL.md",
        "e5ce6acae75e72f25f45a5ee7377b16a9bb77c8e90654aec59faecb635cc902a",
        "798f9e4d18e49b30bf2f12696c8ced73dc4e1413da375a333d01281543a1ea8b",
    ),
    "archify": Guide(
        "tt-a1i/archify", "e49d268e89f10970039b2e14975a2da39720fa73",
        "archify/SKILL.md",
        "f3f2d1f3c8f08a8ec506d340279d1eeff58265fd248c5c7edf8a647b5431ef3f",
        "cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30",
        "4c88357b600f24214bd6d12ee70e37d66a160c6069bba2aec2d35486f6ff1a3a",
    ),
    "cli-anything": Guide(
        "HKUDS/CLI-Anything", "34f519533bc175d2fe287ab8316b0dd99bb9cc43",
        "cli-hub-meta-skill/SKILL.md",
        "50c3cd3c839aff628a028f0d15931f2dcb91a8cf784ab5da3088351299cd3dd1",
        "0cff1a8ac2a381870a2c57cbe9b25f95bea0925b39b7fbf6a04ec23df7c77760",
    ),
}


def directory(home, name):
    if name not in GUIDES:
        raise ValueError("Not downloadable / 未开放下载")
    return location(location(home) / "on-demand" / GUIDES[name].commit / name)


def verify(name, data):
    for file, (_, digest) in GUIDES[name].files().items():
        if hashlib.sha256(data[file]).hexdigest() != digest:
            raise ValueError(f"{name}/{file}: SHA-256 mismatch / 校验失败")
    return data["SKILL.md"].decode("utf-8")


def cached(home, name):
    root = directory(home, name)
    if not root.exists():
        return None
    files = GUIDES[name].files()
    if {item.name for item in root.iterdir()} != set(files):
        raise ValueError(f"{name}: unexpected cache contents / 缓存文件异常")
    data = {}
    for file in files:
        path = root / file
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
    return ("cached" if text else "missing"), GUIDES[name].commit, text


def guide(home, name):
    if name not in GUIDES:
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
    source = GUIDES[name]
    for file, (path, _) in source.files().items():
        try:
            url = f"https://raw.githubusercontent.com/{source.repo}/{source.commit}/{path}"
            with urlopen(url, timeout=20) as resp:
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
    for file in GUIDES[name].files():
        (root / file).unlink()
    root.rmdir()
