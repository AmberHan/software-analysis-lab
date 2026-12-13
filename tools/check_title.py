"""Check the first line of a Git message or a pull request title."""

import argparse
import re
from pathlib import Path

TITLE = re.compile(
    r"(feat|fix|docs|style|refactor|perf|test|build|ci|chore|revert)"
    r"(\([a-z0-9][a-z0-9._/-]*\))?!?: \S(?:[^\r\n]*\S)?"
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--file", type=Path)
    source.add_argument("--title")
    args = parser.parse_args()
    if args.file:
        with args.file.open(encoding="utf-8-sig") as message:
            title = message.readline().rstrip("\r\n")
    else:
        title = args.title
    if not TITLE.fullmatch(title):
        parser.error("Expected type(scope): summary, e.g. docs(cases): add an export example")


if __name__ == "__main__":
    main()
