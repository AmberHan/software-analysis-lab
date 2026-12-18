"""Analyze source, compare products and export reports / 源码分析、竞品对比与报告交付。"""

import argparse
import csv
import json
import sys
from pathlib import Path

from . import __version__, prompt, skills, update
from .bundle import export_bundle, verify_bundle
from .evidence import FIELDS, evidence
from .inventory import scan
from .render import render


def write_new(path, text):
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(text)
    print(path)


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure") and not stream.isatty():
            stream.reconfigure(encoding="utf-8", errors=stream.errors)
    parser = argparse.ArgumentParser(prog="salab", description=__doc__)
    parser.add_argument("--version", action="version", version=f"salab {__version__}")
    commands = parser.add_subparsers(dest="command", required=True)
    prompt.add_commands(commands)
    skills.add_commands(commands)
    update.add_commands(commands)
    semantic = commands.add_parser("semantic", help="Read source and map calls / 源码语义与调用分析")
    semantic.add_argument("directory", type=Path, nargs="?", default=Path("."))
    semantic.add_argument("--focus", help="Qualified symbol for impact analysis / 指定符号分析影响")
    semantic.add_argument("--typescript", type=Path, metavar="COMPILER_JS",
                          help="Trusted typescript.js for JS/TS / 指定可信编译器以分析 JS/TS")
    compare = commands.add_parser("compare", help="Compare product documents / 自动竞品对比")
    compare.add_argument("products", nargs="+", metavar="NAME=SOURCE",
                         help="First product is the baseline / 第一个产品为基准")
    compare.add_argument("--feature", action="append", metavar="NAME|ALIAS")
    compare.add_argument("--online", action="store_true", help="Allow explicit public HTTPS pages / 允许指定的公开网页")
    package = commands.add_parser("package", help="Read local app metadata / 安装包元数据与内容统计")
    package.add_argument("file", type=Path, help="APK, AAR, APKS, XAPK, IPA, EXE, MSIX, APPX")
    for command in (semantic, compare, package):
        command.add_argument("--lang", choices=("en", "zh"), default="en")
        command.add_argument("--json", action="store_true", help="Structured results / 结构化结果")
        output = command.add_mutually_exclusive_group()
        output.add_argument("-o", "--out", type=Path)
        if command in (compare, package):
            output.add_argument("--bundle", type=Path)
            command.add_argument("--home", type=Path, help="Skill storage / 技能缓存目录")
            command.add_argument("--need", choices=skills.MATCHES, type=str.lower,
                                 help="Choose a guide to suggest / 指定需要的能力")
            command.add_argument("--no-skill-hints", action="store_true",
                                 help="Skip optional Skill suggestions / 本次跳过技能提醒")
    init = commands.add_parser("init", help="Create an evidence log / 新建证据日志")
    init.add_argument("directory", type=Path, nargs="?", default=Path(".salab"))
    verify = commands.add_parser("verify", help="Check an offline handoff / 校验离线交接包")
    verify.add_argument("directory", type=Path)
    verify.add_argument("--sha256", help="Expected manifest SHA-256 / 预期的清单摘要")
    for name, help_text in [
        ("takeover", "List handoff checks / 接手清单"),
        ("architecture", "Map directories / 目录地图"),
        ("report", "Combine map and evidence / 汇总报告"),
    ]:
        command = commands.add_parser(name, help=help_text)
        command.add_argument("directory", type=Path, nargs="?", default=Path("."))
        command.add_argument("--lang", choices=("en", "zh"), default="en")
        output = command.add_mutually_exclusive_group()
        output.add_argument("-o", "--out", type=Path, help="Write a new Markdown file / 写入新文件")
        if name == "report":
            output.add_argument("--bundle", type=Path, help="New handoff directory / 新建交接包目录")
            command.add_argument("--evidence", type=Path, help="UTF-8 TSV / 证据日志")
    args = parser.parse_args(argv)
    try:
        if args.command in ("semantic", "compare", "package"):
            if args.json and getattr(args, "bundle", None):
                parser.error("--json and --bundle are mutually exclusive")
            if args.command == "semantic":
                from .semantic import analyze, markdown
                result = analyze(args.directory, args.focus, args.typescript)
            elif args.command == "compare":
                from .compare import compare_products, markdown
                result = compare_products(args.products, args.feature, args.online, args.lang)
            else:
                from .packages import inspect, report
                result = inspect(args.file)
            if args.json:
                text = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
            elif args.command == "package":
                text, rows = report(result, args.lang)
            else:
                text = markdown(result, args.lang)
                rows = result.get("evidence")
            if getattr(args, "bundle", None):
                digest = export_bundle(args.bundle, text, args.lang, rows)
                print(f"{args.bundle} · manifest.json SHA-256 {digest}")
            elif args.out:
                write_new(args.out, text)
            else:
                sys.stdout.write(text)
            if args.command in skills.TASKS:
                sys.stdout.flush()
                skills.offer(args)
            return
        if args.command == "skill":
            skills.run(args)
            return
        if args.command == "update":
            update.run(args)
            return
        if args.command == "prompt":
            prompt.run(args)
            return
        if args.command == "init":
            args.directory.mkdir(parents=True, exist_ok=True)
            write_new(args.directory / "evidence.tsv", "\t".join(FIELDS) + "\n")
            return
        if args.command == "verify":
            digest = verify_bundle(args.directory, args.sha256)
            print(f"Verified / 校验通过 · manifest.json SHA-256 {digest}")
            return
        log = getattr(args, "evidence", None)
        rows = evidence(log) if log else []
        text = render(scan(args.directory), args.command, args.lang, rows)
        if args.command == "report" and args.bundle:
            digest = export_bundle(args.bundle, text, args.lang, rows if log else None)
            print(f"{args.bundle} · manifest.json SHA-256 {digest}")
        elif args.out:
            write_new(args.out, text)
        else:
            sys.stdout.write(text)
    except FileExistsError as exc:
        parser.error(f"Refusing to overwrite / 文件已存在: {exc.filename}")
    except (OSError, ValueError, csv.Error) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
