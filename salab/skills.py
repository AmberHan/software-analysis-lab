"""Discover optional guides and check dependencies / 按需使用技能库。"""

import json
import shutil
import sys
from pathlib import Path

from .inventory import PACKAGE_FORMATS
from .skill_cache import DEFAULT, GUIDES, PACKAGE, available, cached, fetch, guide, remove

TASKS = {"compare": DEFAULT, "package": PACKAGE}
MATCHES = {
    **TASKS, **{name: name for name in GUIDES},
    **dict.fromkeys(sorted(PACKAGE_FORMATS | {"android", "ios", "windows"}), PACKAGE),
    "reverse": "reverse-engineering", "native": "zword", "static": "ghidra-mcp",
    "runtime": "frida-mcp", "web": "chrome-devtools-mcp", "architecture": "archify",
    "artifact": "rea", "cli": "cli-anything",
}
CATALOG = {
    DEFAULT: ("Compare product journeys and grade evidence", "对比竞品流程，按证据分级", "compare 竞品", ()),
    PACKAGE: ("Review package fields and version differences", "核对安装包字段和版本差异",
              "package reverse 逆向 android apk aar apks xapk ios ipa windows exe msix appx", ()),
    "reverse-engineering": ("Cross-platform analysis guide", "跨平台逆向指南",
                            "reverse 逆向 android apk ios ipa flutter", ("jadx", "ghidraRun")),
    "rea": ("Artifact analysis", "发布产物分析", "reverse 逆向 mcp", ("rea",)),
    "zword": ("Native binary inspection", "原生二进制检查", "reverse 逆向 exe", ("zword",)),
    "ghidra-mcp": ("Static analysis", "静态分析", "reverse 逆向", ("ghidraRun",)),
    "frida-mcp": ("Authorized runtime observation", "授权运行时观察", "reverse 逆向 android", ("frida",)),
    "chrome-devtools-mcp": ("Browser observation", "浏览器观察", "reverse 逆向 web", ("node",)),
    "archify": ("Architecture diagrams", "架构图", "reverse 逆向 architecture", ()),
    "cli-anything": ("Discover software CLIs", "查询软件命令行入口", "reverse 逆向 cli", ()),
}


def details(home, name, zh):
    en, cn, tags, tools = CATALOG[name]
    row = {"name": name, "description": cn if zh else en, "tags": tags.split(),
           "downloadable": True, "source": GUIDES[name].repo, "path": GUIDES[name].path,
           "files": list(GUIDES[name].files()),
           "on_path": {tool: bool(shutil.which(tool)) for tool in tools}}
    try:
        row["state"], row["commit"], _ = available(home, name)
        row["cached"] = row["state"] == "cached" or (
            row["state"] == "subscribed" and cached(home, name) is not None)
    except (OSError, ValueError, RecursionError):
        row["state"] = "invalid"
    return row


def question(row, zh):
    name = row["name"]
    source = f"GitHub {row['source']}@{row['commit'][:12]}"
    files = ", ".join(row["files"])
    if zh:
        return (f"本次可选用 {name}（{row['description']}）。是否从 {source} 下载 {files} 到本地缓存？"
                "不会上传样本或安装工具，跳过仍可继续分析。")
    return (f"{name} can help with this task ({row['description']}). Download {files} "
            f"from {source} to the local cache? No samples uploaded or tools installed. Skipping is fine.")


def advice(home, name, zh):
    hint = ""
    if home is not None:
        hint = "沿用本次 --home 设置。" if zh else "Reuse the same --home setting. "
    row = details(home, name, zh)
    if row["state"] == "missing":
        ask = question(row, zh)
        command = f"salab skill fetch {name}"
        if zh:
            return (hint + f"若确有需要且本次尚未询问，先问用户“{ask}” 仅在明确同意后运行 {command}。"
                    f"拒绝或未答复则跳过。可用 salab skill show {name} 复核已下载文本。")
        return (hint + f"If needed and not already asked, ask the user “{ask}” Only after explicit approval "
                f"run {command}. Otherwise skip. Review with salab skill show {name}.")
    if row["state"] == "invalid":
        return f"{name} · " + ("本地校验失败，跳过并检查缓存。" if zh else "Verification failed. Skip and inspect.")
    return hint + f"{name} · " + ("已可用，按需复核" if zh else "Available for review") + f" · salab skill show {name}"


def offer(args):
    """Keep reports and automation independent of optional downloads."""
    if args.json or args.out or args.bundle or args.no_skill_hints:
        return
    name, zh = MATCHES[args.need or args.command], args.lang == "zh"
    row = details(args.home, name, zh)
    if row["state"] != "missing":
        if row["state"] == "invalid":
            print(advice(args.home, name, zh), file=sys.stderr)
        return
    print(question(row, zh), file=sys.stderr)
    if args.home is not None:
        print("Reuse --home / 请沿用本次 --home 设置", file=sys.stderr)
    if not (sys.stdin and sys.stdin.isatty() and sys.stdout.isatty() and sys.stderr.isatty()):
        print(("同意后运行 " if zh else "After approval run ") + f"salab skill fetch {name}", file=sys.stderr)
        return
    print("[y/N] ", end="", file=sys.stderr, flush=True)
    try:
        if input().strip().casefold() in {"y", "yes", "是"}:
            fetch(args.home, name)
            print(f"salab skill show {name}", file=sys.stderr)
    except (EOFError, OSError, ValueError, RecursionError) as exc:
        print(f"Skipped / 已跳过 · {exc}", file=sys.stderr)


def add_commands(parent):
    parser = parent.add_parser("skill", help=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    for action, help_text in (
        ("list", "Browse / 浏览"), ("search", "Find by keyword / 关键词检索"),
        ("recommend", "Match a task / 按任务推荐"), ("status", "Verify cache / 校验缓存"),
        ("fetch", "Download one guide / 下载一份指南"), ("show", "Read verified text / 阅读已校验文本"),
        ("remove", "Remove one cache entry / 移除按需缓存"),
    ):
        sub = commands.add_parser(action, help=help_text)
        sub.add_argument("--home", type=Path, help="Same as update --home / 同更新目录")
        if action in ("fetch", "show", "remove"):
            sub.add_argument("name", choices=GUIDES)
        else:
            sub.add_argument("--lang", choices=("zh", "en"), default="en")
            sub.add_argument("--json", action="store_true")
            if action == "search":
                sub.add_argument("query")
            if action == "recommend":
                sub.add_argument("task", type=str.lower, choices=MATCHES)


def run(args):
    action, home = args.action, args.home
    if action == "show":
        print(guide(home, args.name)[1])
        return
    if action == "fetch":
        print(args.name, fetch(home, args.name))
        return
    if action == "remove":
        remove(home, args.name)
        print(args.name, "removed / 已移除")
        return
    zh = args.lang == "zh"
    names = (MATCHES[args.task],) if action == "recommend" else CATALOG
    query = getattr(args, "query", "").casefold()
    rows = [details(home, name, zh) for name in names
            if query in " ".join((name, *CATALOG[name][:3])).casefold()]
    if action == "recommend" and rows[0]["state"] == "missing":
        rows[0]["question"] = question(rows[0], zh)
    if args.json:
        print(json.dumps(rows, ensure_ascii=False, indent=2))
    else:
        labels = {"cached": "已缓存", "subscribed": "已订阅", "missing": "可下载",
                  "invalid": "校验失败"}
        for row in rows:
            state = row["state"]
            parts = [row["name"], row["description"], labels[state] if zh else state]
            if "commit" in row:
                parts.append(f"{row['source']}@{row['commit'][:12]}")
            for tool, found in row["on_path"].items():
                parts.append(f"{tool} PATH {'+' if found else '-'}")
            print(" · ".join(parts))
            if "question" in row:
                print(row["question"])
    if action == "status" and any(row["state"] == "invalid" for row in rows):
        raise SystemExit(2)
