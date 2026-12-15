"""Portable, offline report bundles. Only fixed file names are opened."""

import csv
import hashlib
import io
import json
from pathlib import Path

from . import __version__
from .inventory import linked
from .render import FIELDS, evidence

REPORT = "report.md"
LOG = "evidence.tsv"
MANIFEST = "manifest.json"


def fingerprint(content: bytes):
    return {"bytes": len(content), "sha256": hashlib.sha256(content).hexdigest()}


def check_file(path: Path, entry):
    size = path.stat().st_size
    if not isinstance(entry, dict) or type(entry.get("bytes")) is not int or entry["bytes"] != size:
        raise ValueError(f"Size mismatch / 大小不符: {path.name}")
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        while chunk := stream.read(65536):
            digest.update(chunk)
    if digest.hexdigest() != entry.get("sha256"):
        raise ValueError(f"SHA-256 mismatch / 摘要不符: {path.name}")


def export_bundle(directory: Path, report: str, lang: str, rows):
    files = {REPORT: report.encode("utf-8")}
    if rows is not None:
        # Use exactly the validated rows rendered in the report, never reopen the input.
        buffer = io.StringIO(newline="")
        writer = csv.writer(buffer, delimiter="\t")
        writer.writerow(FIELDS)
        writer.writerows(rows)
        files[LOG] = buffer.getvalue().encode("utf-8")
    manifest = {
        "schema": 1,
        "salab": __version__,
        "lang": lang,
        "files": {name: fingerprint(data) for name, data in files.items()},
    }
    # Write the manifest last so an interrupted export cannot pass verification.
    files[MANIFEST] = (json.dumps(manifest, indent=2) + "\n").encode("utf-8")
    directory.mkdir()
    for name, content in files.items():
        with (directory / name).open("xb") as stream:
            stream.write(content)
    return hashlib.sha256(files[MANIFEST]).hexdigest()


def verify_bundle(directory: Path, expected: str | None = None):
    if linked(directory) or not directory.is_dir():
        raise ValueError("Expected a plain directory / 需要非链接目录")
    names = {path.name for path in directory.iterdir()}
    required = {MANIFEST, REPORT}
    if names not in (required, required | {LOG}):
        raise ValueError("Missing or unexpected bundle files / 交接包文件缺失或多余")
    for name in names:
        path = directory / name
        if linked(path) or not path.is_file():
            raise ValueError(f"Expected a regular file / 需要普通文件: {name}")

    with (directory / MANIFEST).open("rb") as stream:
        raw = stream.read(8193)
    if len(raw) > 8192:
        raise ValueError("Manifest too large / 清单过大")
    digest = hashlib.sha256(raw).hexdigest()
    if expected is not None and digest != expected.lower():
        raise ValueError("Manifest SHA-256 mismatch / 清单摘要不符")
    try:
        manifest = json.loads(raw.decode("utf-8"))
    except (ValueError, RecursionError) as exc:
        raise ValueError("Invalid manifest / 清单格式错误") from exc
    if (
        not isinstance(manifest, dict)
        or type(manifest.get("schema")) is not int or manifest["schema"] != 1
        or not isinstance(manifest.get("salab"), str) or not manifest["salab"]
        or manifest.get("lang") not in ("en", "zh")
        or not isinstance(manifest.get("files"), dict)
        or set(manifest["files"]) != names - {MANIFEST}
    ):
        raise ValueError("Invalid or incompatible manifest / 清单格式或文件列表不符")
    for name in sorted(names - {MANIFEST}):
        check_file(directory / name, manifest["files"][name])
    if LOG in names:
        evidence(directory / LOG)
    return digest
