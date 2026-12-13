"""Offline checks for this repository's Markdown links, skills and upstream table."""

import os
import re
import subprocess
import sys
from datetime import date
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]


def check_links(path, text, files):
    # Only inline file links. Skip examples, external URLs and same-page anchors.
    fenced = False
    for number, line in enumerate(text.splitlines(), 1):
        if line.lstrip().startswith(("```", "~~~")):
            fenced = not fenced
        if fenced:
            continue
        for target in re.findall(r"\[[^\]]*\]\(([^)\s]+)\)", line):
            url = urlsplit(target)
            if url.scheme or url.netloc or not url.path:
                continue
            # Keep the spelling from Markdown even on case-insensitive systems.
            dest = Path(os.path.abspath(path.parent / unquote(url.path)))
            if not dest.is_relative_to(ROOT) or dest.relative_to(ROOT).as_posix() not in files:
                yield f"{path.relative_to(ROOT)}:{number}: missing local target {target}"


def check_registry(text):
    seen = set()
    for number, line in enumerate(text.splitlines(), 1):
        if not line or line.startswith("#"):
            continue
        try:
            fields = line.split("\t")
            if len(fields) == 5:
                fields.append("HEAD")
            name, repo, commit, checked, note, ref = fields
            if ref != "HEAD" and (
                not ref.startswith("refs/heads/")
                or subprocess.run(["git", "check-ref-format", ref]).returncode
            ):
                raise ValueError("expected HEAD or a full branch ref")
            if not name.strip() or not note.strip() or not re.fullmatch(r"[\w.-]+/[\w.-]+", repo):
                raise ValueError("invalid name, owner/repo or note")
            if not re.fullmatch(r"[0-9a-f]{40}", commit):
                raise ValueError("expected a full commit hash")
            if date.fromisoformat(checked).isoformat() != checked:
                raise ValueError("expected YYYY-MM-DD")
            if repo.lower() in seen:
                raise ValueError("duplicate upstream")
            seen.add(repo.lower())
        except ValueError as exc:
            yield f"registry/upstreams.tsv:{number}: {exc}"
    if not seen:
        yield "registry/upstreams.tsv: no valid records"


def main():
    raw = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT)
    tracked = {name for name in raw.decode().split("\0") if name}
    files = set()
    errors = []
    for name in tracked:
        path = ROOT / name
        if not path.is_file():
            errors.append(f"{name}: missing tracked file")
            continue
        files.add(name)
        files.update(parent.as_posix() for parent in Path(name).parents)
    docs = sorted(name for name in tracked if name.endswith(".md") and name in files)
    for name in docs:
        path = ROOT / name
        text = path.read_text(encoding="utf-8")
        errors.extend(check_links(path, text, files))
        if path.name == "SKILL.md":
            header = text.split("---\n", 2)
            if (
                len(header) != 3
                or header[0]
                or f"name: {path.parent.name}" not in header[1].splitlines()
                or not re.search(r"^description: \S", header[1], re.MULTILINE)
            ):
                errors.append(f"{name}: expected matching skill name and description")
    registry = (ROOT / "registry/upstreams.tsv").read_bytes() if "registry/upstreams.tsv" in files else b""
    if not registry.endswith(b"\n"):
        errors.append("registry/upstreams.tsv: missing final newline for Bash read")
    errors.extend(check_registry(registry.decode("utf-8")))
    if errors:
        sys.exit("\n".join(errors))
    print(f"OK: {len(docs)} Markdown files, skill metadata and upstream records")


if __name__ == "__main__":
    main()
