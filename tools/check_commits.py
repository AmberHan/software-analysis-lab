"""Check commit attribution and scan added lines for leaked secrets.

Rules (from AGENTS.md): commits use the han signature (the GitHub account
name AmberHan is the same person via the connector channel), commit messages
carry no assistant attribution or co-author trailers, and secrets never enter
the repository. Secret patterns are high-confidence shapes only; discussion
of tokens in prose is not flagged.
"""

import argparse
import re
import subprocess
import sys
from pathlib import Path

ALLOWED_AUTHORS = {"han", "AmberHan"}
ATTRIBUTION = re.compile(
    r"(?im)^\s*(co-authored-by|generated[- ](?:with|by)|signed-off-by:.*(?:claude|codex|chatgpt|copilot|gemini))\b"
    r"|🤖\s*generated"
)
SECRET_PATTERNS = [
    ("private key", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |PGP )?PRIVATE KEY-----")),
    ("aws access key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("github token", re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{50,})\b")),
    ("openai-style key", re.compile(r"\bsk-(?:ant-)?[A-Za-z0-9_-]{32,}\b")),
    ("slack token", re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b")),
    ("google api key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
    (
        "assigned secret",
        re.compile(
            r"(?i)\b(?:api[_-]?key|secret|token|password)\s*[:=]\s*['\"]([A-Za-z0-9_\-./+]{16,})['\"]"
        ),
    ),
]
PLACEHOLDER = re.compile(r"(?i)example|placeholder|your[-_]|xxx|redacted|change[-_]?me|dummy|fake")


def secret_hits(line):
    for name, pattern in SECRET_PATTERNS:
        match = pattern.search(line)
        if match and not PLACEHOLDER.search(line):
            yield name


def git(*args):
    return subprocess.check_output(["git", *args], encoding="utf-8", errors="replace")


def revision_range(before):
    if before and set(before) != {"0"}:
        try:
            git("rev-parse", "--verify", "--quiet", f"{before}^{{commit}}")
            return f"{before}..HEAD"
        except subprocess.CalledProcessError:
            pass
    if git("rev-list", "--count", "HEAD").strip() != "1":
        return "HEAD^..HEAD"
    # First commit: diff against the empty tree so added lines are scanned.
    return "4b825dc642cb6eb9a060e54bf8d69288fbee4904..HEAD"


def check_commits(before):
    errors = []
    rng = revision_range(before)
    log = git("log", "--no-merges", "--format=%H%x00%an%x00%B%x1e", "HEAD" if rng.startswith("4b825dc") else rng)
    for record in log.split("\x1e"):
        if not record.strip():
            continue
        sha, author, message = record.strip("\n").split("\x00", 2)
        if author not in ALLOWED_AUTHORS:
            errors.append(f"{sha[:7]}: author {author!r} is not the han signature")
        if ATTRIBUTION.search(message):
            errors.append(f"{sha[:7]}: commit message carries assistant attribution")
    return errors


def check_added_lines(before):
    errors = []
    diff = git("diff", "--unified=0", "--no-color", revision_range(before))
    path = "?"
    for line in diff.splitlines():
        if line.startswith("+++ b/"):
            path = line[6:]
        elif line.startswith("+") and not line.startswith("+++"):
            for name in secret_hits(line[1:]):
                errors.append(f"{path}: possible {name} in added line")
    return errors


def check_all_files():
    errors = []
    for name in git("ls-files").splitlines():
        path = Path(name)
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        for number, line in enumerate(text.splitlines(), 1):
            for hit in secret_hits(line):
                errors.append(f"{name}:{number}: possible {hit}")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--since", help="base commit SHA; checks commits and added lines after it")
    parser.add_argument("--all", action="store_true", help="scan every tracked file instead")
    args = parser.parse_args()
    errors = check_all_files() if args.all else check_commits(args.since) + check_added_lines(args.since)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print("OK: commit attribution and secret scan")
    return 0


if __name__ == "__main__":
    sys.exit(main())
