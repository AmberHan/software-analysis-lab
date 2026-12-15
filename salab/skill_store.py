"""Verified local Skill copies and reversible directory switches."""

import hashlib
import json
import re
import tempfile
import uuid
from pathlib import Path

from .inventory import linked
from .skill_sources import DEFAULT, REA, SOURCES, sha


def location(home):
    path = (home or Path.home() / ".salab" / "updates").expanduser().absolute()
    for component in (*reversed(path.parents), path, path / "history"):
        try:
            if linked(component):
                raise ValueError(f"Linked update directory / 更新目录含链接: {component}")
        except FileNotFoundError:
            continue
    return path


def filenames(name):
    if name == REA:
        return {"metadata/rea-skill.json"}
    return {f"skills/{name}/SKILL.md", f"skills/{name}/LICENSE"}


def checksums(files):
    return {key: hashlib.sha256(data).hexdigest() for key, data in files.items()}


def read(root):
    """Only read files at known paths. Also refuse untracked files and links."""
    try:
        if linked(root):
            raise ValueError(f"Linked snapshot / 快照是链接: {root}")
    except FileNotFoundError:
        return None, {}
    error = f"Unmanaged or modified snapshot / 目录未托管或已被修改，请先备份并核对: {root}"
    manifest = root / "manifest.json"
    if not manifest.is_file() or linked(manifest):
        raise ValueError(error)
    state = json.loads(manifest.read_text(encoding="utf-8"))
    files = {}
    try:
        previous = state["previous"]
        if previous is not None and not re.fullmatch("[a-f0-9]{32}", previous):
            raise ValueError(error)
        items = state["sources"]
        if state["format"] != 1 or not isinstance(items, dict) or DEFAULT not in items:
            raise ValueError(error)
        for name, info in items.items():
            if (info["repository"], info["path"]) != SOURCES[name]:
                raise ValueError(error)
            for key in ("commit", "tree", "entry"):
                sha(info[key])
            if name != REA:
                sha(info["license"])
            for filename in filenames(name):
                files[filename] = None
    except (KeyError, TypeError) as exc:
        raise ValueError(error) from exc
    directories = {parent for filename in files for parent in (root / filename).parents
                   if parent.is_relative_to(root)}
    for directory in sorted(directories, key=lambda p: len(p.parts)):
        for path in directory.iterdir():
            key = path.relative_to(root).as_posix()
            if linked(path):
                raise ValueError(error)
            if (path in directories and path.is_dir()) or path == manifest:
                continue
            if key not in files or not path.is_file():
                raise ValueError(error)
            files[key] = path.read_bytes()
    if None in files.values() or checksums(files) != state.get("files"):
        raise ValueError(error)
    return state, files


def switch(home, old, sources=None, files=None):
    """Keep each displaced generation. Rollback follows the saved history chain."""
    home.mkdir(parents=True, exist_ok=True)
    current = home / "current"
    lock = home / ".lock"
    try:
        lock.touch(exist_ok=False)
    except FileExistsError as exc:
        raise ValueError(f"Update locked / 更新锁已存在: {lock}") from exc
    try:
        if read(current)[0] != old:
            raise ValueError("Concurrent update / 本地版本已变化，请重试")
        history = home / "history"
        history.mkdir(exist_ok=True)
        backup = history / uuid.uuid4().hex
        with tempfile.TemporaryDirectory(dir=home) as temp:
            if sources is None:
                if not old or not old["previous"]:
                    raise ValueError("No earlier snapshot / 暂无可回退的版本")
                target = history / old["previous"]
            else:
                target = Path(temp) / "stage"
                for name, data in files.items():
                    path = target / name
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_bytes(data)
                state = {"format": 1, "previous": backup.name if old else None,
                         "sources": sources, "files": checksums(files)}
                (target / "manifest.json").write_text(json.dumps(state, indent=2) + "\n",
                                                       encoding="utf-8")
            restored, _ = read(target)
            if not restored:
                raise ValueError("Missing snapshot / 历史快照缺失")
            if old:
                current.rename(backup)
            try:
                target.rename(current)
            except OSError:
                if old:
                    backup.rename(current)
                raise
            return restored
    finally:
        lock.unlink()


def installed(home, name):
    root = location(home) / "current"
    state, files = read(root)
    if not state or name not in state["sources"] or name == REA:
        raise ValueError(f"Missing Skill / 尚未安装，请运行 salab update --apply --include {name}")
    return state["sources"][name]["commit"], files[f"skills/{name}/SKILL.md"].decode("utf-8")
