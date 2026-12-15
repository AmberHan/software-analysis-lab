"""Check or sync selected Skills / 检查或同步本地 Skill。"""

import json
import subprocess
import sys
from pathlib import Path

from .skill_sources import DEFAULT, REA, SOURCES, download, revision, same_content, sha
from .skill_store import filenames, location, read, switch


def add_commands(parent):
    parser = parent.add_parser("update", help=__doc__, description=__doc__, allow_abbrev=False)
    modes = parser.add_mutually_exclusive_group()
    for mode, text in (
        ("check", "Preview on GitHub (default) / 联网预览，默认不写入"),
        ("apply", "Install changes / 下载并应用更新"),
        ("status", "Verify installed copies offline / 离线查看与校验"),
        ("rollback", "Restore previous Skills offline / 离线回退上次更新"),
    ):
        modes.add_argument("--" + mode, action="store_const", dest="mode", const=mode, help=text)
    parser.set_defaults(mode="check")
    parser.add_argument("--include", choices=SOURCES, action="append", default=[],
                        help="Add a subscription (repeatable) / 新增订阅，可重复，rea-version 仅元数据")
    parser.add_argument("--all", action="store_true", help="Select all listed sources / 选择全部来源")
    parser.add_argument("--remove", choices=[name for name in SOURCES if name != DEFAULT],
                        action="append", default=[], help="Drop an optional source / 取消可选订阅")
    parser.add_argument("--project", action="store_true",
                        help="Also check or fast-forward the main checkout / 同时检查或快进项目主分支")
    parser.add_argument("--home", type=Path, help="Update storage / 更新目录，默认 ~/.salab/updates")
    parser.add_argument("--json", action="store_true", help="Structured output / 输出 JSON")


def git(*args):
    result = subprocess.run(["git", *args], capture_output=True, text=True,
                            encoding="utf-8", errors="replace", timeout=90)
    if result.returncode:
        raise ValueError(result.stderr.strip() or "Git operation failed / Git 操作失败")
    return result.stdout.strip()


def checkout():
    repo = SOURCES[DEFAULT][0]
    origin = git("remote", "get-url", "origin").removesuffix(".git")
    if origin not in (f"https://github.com/{repo}", f"git@github.com:{repo}",
                      f"ssh://git@github.com/{repo}"):
        raise ValueError(f"Expected official origin / 需要官方仓库: {repo}")
    if git("branch", "--show-current") != "main" or git("status", "--porcelain"):
        raise ValueError("Expected clean main / 请先切换到 main 并处理未提交的修改")
    return sha(git("rev-parse", "HEAD"))


def advance(before, target):
    git("fetch", "origin", "main")
    if checkout() != before or git("rev-parse", "FETCH_HEAD") != target:
        raise ValueError("Checkout or upstream changed / 本地或上游已变化，请重试")
    if git("merge-base", before, target) != before:
        raise ValueError("Cannot fast-forward / 本地主分支领先或已分叉，请先核对差异")
    git("merge", "--ff-only", "--no-overwrite-ignore", target)


def execute(args):
    offline = args.mode in ("status", "rollback")
    if offline and (args.project or args.include or args.all or args.remove):
        raise ValueError("Offline mode / 离线模式不可搭配 --project、--include、--remove 或 --all")
    if args.remove and (args.all or set(args.remove).intersection(args.include)):
        raise ValueError("Conflicting subscriptions / 同一来源不能同时订阅与取消")
    home = location(args.home)
    current = home / "current"
    state, files = read(current)
    result = {"mode": args.mode, "directory": str(current), "skills": {}}
    if args.mode == "rollback":
        if not state or not state["previous"]:
            raise ValueError("No earlier snapshot / 暂无可回退的版本")
        state = switch(home, state)
    old = state["sources"] if state else {}
    selected = set(SOURCES) if args.all else {DEFAULT, *old, *args.include}
    before = checkout() if args.project else None
    applying = args.mode == "apply"
    sources = dict(old)
    for name in SOURCES:
        local = old.get(name)
        remote = None
        if name in args.remove and local:
            action = "remove"
            if applying:
                del sources[name]
                for path in filenames(name):
                    del files[path]
        elif offline or name not in selected:
            action = "installed" if local else "optional" if name != DEFAULT else "missing"
        else:
            if not args.json and sys.stderr.isatty():
                print(f"Checking / 正在检查 {name} …", file=sys.stderr, flush=True)
            remote = revision(name)
            action = "current" if local and same_content(name, local, remote) else (
                "update" if local else "install")
            if applying and action != "current":
                files.update(download(name, remote))
                sources[name] = remote
        result["skills"][name] = {
            "action": action, "local": local, "upstream": remote,
            "files": sorted(filenames(name)), "metadata_only": name == REA,
        }
    if before:
        target = result["skills"][DEFAULT]["upstream"]["commit"]
        result["project"] = {"local": before, "upstream": target}
        if applying and target != before:
            advance(before, target)
    if applying and sources != old:
        state = switch(home, state, sources, files)
    result["rollback_available"] = bool(state and state["previous"])
    return result


def run(args):
    try:
        result = execute(args)
    except subprocess.TimeoutExpired as exc:
        raise ValueError("Git timeout / Git 请求超时") from exc
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return
    print(f"{args.mode} · {result['directory']}")
    if "project" in result:
        project = result["project"]
        print(f"main · {project['local'][:12]} -> {project['upstream'][:12]}")
    labels = {"current": "内容已最新", "install": "新增", "update": "更新", "remove": "取消订阅",
              "installed": "已安装", "optional": "可选", "missing": "未安装"}
    for name, item in result["skills"].items():
        action = item["action"]
        commits = [obj["commit"][:12] for obj in (item["local"], item["upstream"]) if obj]
        if action == "current":
            commits = commits[:1]
        suffix = " · metadata only / 仅版本信息" if item["metadata_only"] else ""
        print(f"{name} · {action} / {labels[action]} {' -> '.join(commits)}{suffix}")
    if args.mode == "check":
        print("Preview only. Add --apply to sync / 仅预览，使用 --apply 应用更新")
    if result["rollback_available"]:
        print("Rollback available / 可用 --rollback 回退 Skill")
