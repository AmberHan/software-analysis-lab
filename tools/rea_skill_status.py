"""Compare public Git object IDs only. No upstream instructions or binaries are fetched."""

import argparse
import json
import os
import re
import sys
from pathlib import Path
from urllib.request import urlopen

BASELINE = Path(__file__).resolve().parents[1] / "registry" / "rea-skill.json"
REPO = "morluto/rea"
DIRECTORY = ".agents/skills/reverse-engineer-anything"


def sha(value):
    if not isinstance(value, str) or not re.fullmatch("[0-9a-f]{40}", value):
        raise ValueError("Invalid Git object ID")
    return value


def query(route):
    with urlopen(f"https://api.github.com/repos/{REPO}/{route}", timeout=25) as response:
        return json.load(response)


def current(fetch=query):
    commit = sha(fetch("git/ref/heads/main")["object"]["sha"])
    data = fetch(f"git/trees/{commit}?recursive=1")
    if data.get("truncated") is not False:
        raise ValueError("Incomplete upstream tree")
    objects = {item["path"]: item for item in data["tree"]}
    folder = objects.get(DIRECTORY, {})
    entry = objects.get(DIRECTORY + "/SKILL.md", {})
    if (folder.get("type") != "tree" or entry.get("type") != "blob"
            or entry.get("mode") not in ("100644", "100755")):
        raise ValueError("Skill path missing or changed type. Review manually.")
    return {"repository": REPO, "commit": commit, "path": DIRECTORY,
            "tree": sha(folder["sha"]), "entry": sha(entry["sha"])}


def status(old, new):
    if old["repository"] != REPO or old["path"] != DIRECTORY:
        raise ValueError("Unexpected baseline")
    for key in ("commit", "tree", "entry"):
        sha(old[key])
    if old["entry"] != new["entry"]:
        return "Skill entry changed / 入口文档有更新"
    if old["tree"] != new["tree"]:
        return "Skill directory changed / 配套文件有更新"
    return "Skill unchanged / Skill 内容无变化"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    old = json.loads(BASELINE.read_text(encoding="utf-8"))
    new = current()
    message = status(old, new)
    with args.out.open("x", encoding="utf-8", newline="\n") as handle:
        handle.write(json.dumps(new, indent=2) + "\n")
    summary = (f"### REA · {message}\n\n"
               f"Commit {old['commit'][:10]} → {new['commit'][:10]}\n\n"
               f"Directory {old['tree'][:10]} → {new['tree'][:10]}\n\n"
               f"SKILL.md {old['entry'][:10]} → {new['entry'][:10]}\n")
    print(summary)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with Path(os.environ["GITHUB_STEP_SUMMARY"]).open("a", encoding="utf-8") as out:
            out.write(summary)


if __name__ == "__main__":
    try:
        main()
    except (KeyError, OSError, ValueError) as error:
        sys.exit(f"REA metadata check failed: {error}")
