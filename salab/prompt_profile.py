"""Explicit, local text extensions. Keep one validated undo snapshot."""

import hashlib
import json
import os
import re
import tempfile
from pathlib import Path

from .inventory import MANIFESTS, linked

TASKS = {
    "takeover": ("Map entry points and dependencies. Record revision, baseline, unknowns and a reversible first change.",
                 "梳理入口和依赖，记录版本、基线、未知项和首个可回退的改动。"),
    "compare": ("Compare user journeys, prerequisites and outcomes. Rank ideas by value, cost and risk.",
                "对比用户操作路径、前置条件和结果，按价值、成本、风险给出取舍。"),
    "fix": ("Reproduce the failure. Compare before and after on the same input and add a regression case.",
            "复现失败，用同一输入对比修复前后结果，补充回归用例。"),
    "refactor": ("Specify invariants first. Compare outputs and side effects, then define rollback triggers.",
                 "先列出必须保持的行为，对照输出和副作用，再明确回滚条件。"),
    "review": ("Check permissions and redaction. Report only sanitized impact, remediation status and missing evidence.",
               "核对授权和脱敏情况，只记录脱敏后的影响、修复状态和缺失证据。"),
}


def read_json(path: Path):
    if linked(path) or not path.is_file():
        raise ValueError("Expected a regular file / 只接受普通文件")
    with path.open("rb") as stream:
        raw = stream.read(1024 * 1024 + 1)
    if len(raw) > 1024 * 1024:
        raise ValueError("File exceeds 1 MiB / 文件过大")
    try:
        return json.loads(raw.decode("utf-8-sig"))
    except RecursionError as exc:
        raise ValueError("JSON nesting too deep / JSON 嵌套过深") from exc


def validate(plugin):
    if not isinstance(plugin, dict) or set(plugin) != {"id", "version", "tasks", "tools", "en", "zh"}:
        raise ValueError("Expected plugin fields / 扩展字段应为 id, version, tasks, tools, en, zh")
    for key, pattern in (("id", r"[a-z][a-z0-9-]{0,47}"), ("version", r"[0-9]+\.[0-9]+\.[0-9]+")):
        if not isinstance(plugin[key], str) or not re.fullmatch(pattern, plugin[key]):
            raise ValueError(f"Invalid plugin / 扩展字段无效 {key}")
    for key, allowed in (("tasks", TASKS), ("tools", MANIFESTS.values())):
        values = plugin[key]
        if (not isinstance(values, list) or (key == "tasks" and not values)
                or any(not isinstance(v, str) or v not in allowed for v in values)):
            raise ValueError(f"Invalid plugin / 扩展字段无效 {key}")
    for key in ("en", "zh"):
        text = plugin[key]
        if not isinstance(text, str) or not text.strip() or len(text) > 4096:
            raise ValueError(f"Invalid plugin text / 扩展文本无效 {key}")
        text.encode("utf-8")


def snapshot(plugins):
    data = json.dumps(plugins, sort_keys=True, separators=(",", ":")).encode()
    return {"plugins": plugins, "sha256": hashlib.sha256(data).hexdigest()}


def unpack(record):
    plugins = record.get("plugins") if isinstance(record, dict) else None
    if not isinstance(plugins, dict):
        raise ValueError("Invalid snapshot / 配置快照损坏")
    for name, plugin in plugins.items():
        validate(plugin)
        if name != plugin["id"]:
            raise ValueError("Plugin ID mismatch / 扩展编号不一致")
    if record != snapshot(plugins):
        raise ValueError("Invalid snapshot / 配置快照损坏")
    return plugins


def load(path):
    if path is None:
        return snapshot({}), None
    data = read_json(path)
    if (not isinstance(data, dict) or set(data) != {"format", "active", "previous"}
            or data["format"] != "salab-prompts-1"):
        raise ValueError("Invalid profile / 配置格式无效")
    if data["previous"] is not None:
        unpack(data["previous"])
    return data["active"], data["previous"]


def change(path, action, value=None):
    try:
        active, previous = load(path)
    except FileNotFoundError:
        if action != "enable":
            raise
        active, previous = load(None)
    if action == "rollback":
        if previous is None:
            raise ValueError("No rollback available / 没有可回退的配置")
        active, previous = previous, None
    else:
        plugins = unpack(active).copy()
        if action == "enable":
            plugin = read_json(value)
            validate(plugin)
            if plugins.get(plugin["id"]) == plugin:
                return active["sha256"]
            plugins[plugin["id"]] = plugin
        elif action == "disable" and value in plugins:
            del plugins[value]
        else:
            raise ValueError("Plugin not enabled / 扩展未启用")
        active, previous = snapshot(plugins), active

    data = {"format": "salab-prompts-1", "active": active, "previous": previous}
    raw = json.dumps(data, ensure_ascii=False, sort_keys=True, indent=2).encode("utf-8")
    if len(raw) > 1024 * 1024:
        raise ValueError("Profile exceeds 1 MiB / 配置过大")
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = tempfile.NamedTemporaryFile(dir=path.parent, delete=False)
    tmp = Path(temp.name)
    try:
        with temp:
            temp.write(raw)
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)
    return active["sha256"]
