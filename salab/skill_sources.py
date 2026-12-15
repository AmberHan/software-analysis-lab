"""Reviewed public sources shared between the updater and weekly checks."""

import base64
import hashlib
import http.client
import json
import posixpath
import re
from urllib.request import urlopen

DEFAULT = "competitor-software-analysis"
REA = "rea-version"
# Only explicitly listed text is eligible. Candidate repositories are not subscriptions.
SOURCES = {
    DEFAULT: ("AmberHan/software-analysis-lab", "skills/" + DEFAULT),
    "project-takeover-maintenance": ("AmberHan/vibe-coding-standards",
                                     "skills/project-takeover-maintenance"),
    REA: ("morluto/rea", ".agents/skills/reverse-engineer-anything"),
}
MAX_TEXT = 512 * 1024


def sha(value):
    if not isinstance(value, str) or not re.fullmatch("[0-9a-f]{40}", value):
        raise ValueError("Invalid Git object ID / 无效的版本号")
    return value


def query(repo, route):
    try:
        with urlopen(f"https://api.github.com/repos/{repo}/{route}", timeout=25) as response:
            raw = response.read(12 * 1024 * 1024 + 1)
        if len(raw) > 12 * 1024 * 1024:
            raise ValueError("GitHub response too large")
        return json.loads(raw)
    except (http.client.HTTPException, OSError) as exc:
        raise ValueError(f"{repo}: GitHub request failed / 上游查询失败: {exc}") from exc


def revision(name, fetch=query):
    repo, path = SOURCES[name]
    try:
        commit = sha(fetch(repo, "git/ref/heads/main")["object"]["sha"])
        data = fetch(repo, f"git/trees/{commit}?recursive=1")
        if data["truncated"] is not False:
            raise ValueError(f"{repo}: incomplete tree / 上游目录不完整")
        objects = {item["path"]: item for item in data["tree"]}

        def blob(filename):
            obj = objects[filename]
            if obj["type"] != "blob" or obj["mode"] not in ("100644", "100755"):
                raise ValueError(f"{repo}: expected a regular file / 需要普通文件: {filename}")
            return sha(obj["sha"])

        folder = objects[path]
        if folder["type"] != "tree":
            raise ValueError(f"{repo}: invalid skill directory")
        info = {"repository": repo, "path": path, "commit": commit,
                "tree": sha(folder["sha"]), "entry": blob(path + "/SKILL.md")}
        if name != REA:
            info["license"] = blob("LICENSE")
        return info
    except (TypeError, KeyError) as exc:
        raise ValueError(f"{repo}: missing Skill or incomplete data / 缺少 Skill 或查询结果不完整") from exc


def same_content(name, old, new):
    keys = ("path", "repository", "tree", "entry") if name == REA else (
        "path", "repository", "entry", "license")
    return all(old.get(k) == new[k] for k in keys)


def blob_text(repo, oid, fetch):
    result = fetch(repo, "git/blobs/" + sha(oid))
    if (not isinstance(result, dict) or result.get("encoding") != "base64"
            or not isinstance(result.get("content"), str)):
        raise ValueError("Invalid Git blob / 无效的文件内容")
    data = base64.b64decode("".join(result["content"].split()), validate=True)
    if not data or len(data) > MAX_TEXT or b"\0" in data:
        raise ValueError("Expected nonempty text up to 512 KiB / 文本为空或超过大小限制")
    header = f"blob {len(data)}\0".encode()
    if hashlib.sha1(header + data, usedforsecurity=False).hexdigest() != oid:
        raise ValueError(f"{repo}: Git blob mismatch / 文件校验失败")
    return data.decode("utf-8-sig")


def download(name, info, fetch=query):
    if name == REA:
        return {"metadata/rea-skill.json": (json.dumps(info, indent=2) + "\n").encode()}
    repo, path = SOURCES[name]
    text = blob_text(repo, info["entry"], fetch).replace("\r\n", "\n")
    header = text.split("---\n", 2)
    if (len(header) != 3 or header[0] or f"name: {name}" not in header[1].splitlines()
            or not re.search(r"^description: \S", header[1], re.M) or not header[2].strip()):
        raise ValueError(f"{name}: incompatible SKILL.md / 入口格式不匹配")

    def link(match):
        target = posixpath.normpath(posixpath.join(path, match[1]))
        if target.startswith("../"):
            raise ValueError("Link outside repository")
        return f"](https://github.com/{repo}/blob/{info['commit']}/{target})"

    # Relative guides live outside this standalone copy. Pin links to the same revision.
    text = re.sub(r"\]\(((?:\.\.?/)[^)\s]+)\)", link, text)
    return {f"skills/{name}/SKILL.md": text.encode(),
            f"skills/{name}/LICENSE": blob_text(repo, info["license"], fetch).encode()}
