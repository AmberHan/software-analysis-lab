"""Validate a pull request title, a local commit message or a push to main."""

import argparse
import re
import subprocess
from pathlib import Path

TITLE = re.compile(
    r"(feat|fix|docs|style|refactor|perf|test|build|ci|chore|revert)"
    r"(\([a-z0-9][a-z0-9._/-]*\))?!?: \S(?:[^\r\n]*\S)?"
)


def invalid_subjects(before):
    if not re.fullmatch("[a-f0-9]{40}", before):
        raise ValueError("Expected a full base commit SHA")
    revision = "HEAD" if before == "0" * 40 else f"{before}..HEAD"
    log = subprocess.check_output(
        ["git", "log", "--no-merges", "--format=%h %s", revision], encoding="utf-8"
    )
    for record in log.splitlines():
        _, _, title = record.partition(" ")
        if not TITLE.fullmatch(title) and not title.startswith('Revert "'):
            yield record


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--file", type=Path)
    source.add_argument("--title")
    source.add_argument("--since", help="base SHA for commits through HEAD")
    args = parser.parse_args()
    if args.since is not None:
        bad = list(invalid_subjects(args.since))
        if bad:
            parser.error("Invalid commit titles:\n" + "\n".join(bad))
        return
    if args.file:
        with args.file.open(encoding="utf-8-sig") as message:
            title = message.readline().rstrip("\r\n")
    else:
        title = args.title
    if not TITLE.fullmatch(title):
        parser.error("Expected type(scope): summary, e.g. docs(cases): add an export example")


if __name__ == "__main__":
    main()
