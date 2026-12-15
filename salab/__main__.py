"""Create offline Markdown handoffs and repository maps / 离线生成项目交接材料。"""

import argparse
import csv
import sys
from pathlib import Path

from . import __version__, prompt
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
