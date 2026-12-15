"""Release metadata and aggregate contents for local application packages."""

import hashlib
import io
import plistlib
import re
import struct
import zipfile
import zlib
from collections import Counter
from pathlib import Path
from xml.etree.ElementTree import ParseError
from xml.parsers.expat import ExpatError

from .android_manifest import android, default_label, xml
from .inventory import linked
from .render import cell, table
from .windows_metadata import windows_exe

MB = 1024 * 1024
FORMATS = {"apk", "aar", "apks", "xapk", "ipa", "appx", "msix", "exe"}
LABELS = {
    "name": ("Application", "应用名称"), "identifier": ("Identifier", "应用标识"),
    "version": ("Version", "版本"), "build": ("Build", "构建号"),
    "company": ("Company (declared)", "声明公司"), "min_sdk": ("Min SDK", "最低 SDK"),
    "target_sdk": ("Target SDK", "目标 SDK"), "minimum_os": ("Minimum OS", "最低系统版本"),
    "architecture": ("Architecture", "架构"), "split": ("Split", "分包名称"),
    "base": ("Base APK", "基础 APK"), "label_ref": ("Label reference", "名称资源引用"),
    "parts": ("APK files", "APK 数量"),
}
GROUPS = {"assets": "素材", "resources": "资源", "native": "原生库", "code": "程序文件",
          "metadata": "元数据", "media": "图片与音视频", "packages": "子包", "other": "其他"}


def read_member(archive, name, limit=4 * MB):
    entry = archive.getinfo(name)
    if entry.file_size > limit:
        raise ValueError(f"Metadata exceeds {limit // MB} MiB / 文件过大")
    with archive.open(entry) as stream:
        data = stream.read(limit + 1)
    if len(data) != entry.file_size:
        raise ValueError("Unexpected member size")
    return data


def members(archive):
    files = [entry for entry in archive.infolist() if not entry.is_dir()]
    names = {entry.filename for entry in files}
    if len(files) != len(names) or len(files) > 100_000:
        raise ValueError("Duplicate entries or too many files / 文件重复或过多")
    return names


def android_info(archive, names):
    if "AndroidManifest.xml" not in names:
        raise ValueError("Missing AndroidManifest.xml")
    info = android(read_member(archive, "AndroidManifest.xml"))
    ref = info.get("name", "")
    if ref.startswith("@"):
        info["label_ref"] = info.pop("name")
        if re.fullmatch(r"@0x[0-9a-fA-F]{8}", ref) and "resources.arsc" in names:
            if archive.getinfo("resources.arsc").file_size <= 16 * MB:
                try:
                    label = default_label(read_member(archive, "resources.arsc", 16 * MB), int(ref[1:], 16))
                except (ValueError, IndexError, struct.error):
                    label = None
                if label:
                    info["name"] = label
    abis = {name.split("/")[1] for name in names
            if name.startswith(("lib/", "jni/")) and name.endswith(".so") and name.count("/") == 2}
    if abis:
        info["architecture"] = ", ".join(sorted(abis))
    return info


def split_info(archive, names):
    apks = sorted(n for n in names if n.lower().endswith(".apk"))
    if not apks:
        raise ValueError("No APK in split package / 分包内没有 APK")
    bases = [n for n in apks if n.rsplit("/", 1)[-1] in ("base.apk", "base-master.apk", "universal.apk")]
    if not bases:
        bases = [n for n in apks if not n.rsplit("/", 1)[-1].startswith(("split_", "config."))]
    info = {"parts": str(len(apks))}
    if len(bases) != 1 or archive.getinfo(bases[0]).file_size > 64 * MB:
        return info
    info["base"] = bases[0]
    with zipfile.ZipFile(io.BytesIO(read_member(archive, bases[0], 64 * MB))) as nested:
        info.update(android_info(nested, members(nested)))
    return info


def ios_info(archive, names):
    matches = [n for n in names if re.fullmatch(r"Payload/[^/]+\.app/Info\.plist", n)]
    if len(matches) != 1:
        raise ValueError("Expected one top-level app Info.plist / 需要唯一的主应用清单")
    values = plistlib.loads(read_member(archive, matches[0]))
    if not isinstance(values, dict):
        raise ValueError("Invalid Info.plist")
    return {"name": values.get("CFBundleDisplayName") or values.get("CFBundleName"),
            "identifier": values.get("CFBundleIdentifier"),
            "version": values.get("CFBundleShortVersionString"),
            "build": values.get("CFBundleVersion"), "minimum_os": values.get("MinimumOSVersion")}


def windows_app(archive, names):
    if "AppxManifest.xml" not in names:
        raise ValueError("Missing AppxManifest.xml")
    root = xml(read_member(archive, "AppxManifest.xml"))
    identity = root.find("{*}Identity")
    if identity is None:
        raise ValueError("Missing app identity")
    return {"identifier": identity.get("Name"), "version": identity.get("Version"),
            "architecture": identity.get("ProcessorArchitecture"),
            "name": root.findtext("{*}Properties/{*}DisplayName"),
            "company": root.findtext("{*}Properties/{*}PublisherDisplayName")}


def category(path):
    name = path.lower()
    if name.endswith(".apk"):
        return "packages"
    if name.endswith((".so", ".dll", ".dylib")):
        return "native"
    if name.endswith((".dex", ".jar", ".exe")):
        return "code"
    if name.endswith((".png", ".jpeg", ".jpg", ".gif", ".webp", ".mp3", ".mp4", ".svg")):
        return "media"
    if name.startswith("assets/"):
        return "assets"
    if name.startswith("res/") or name.endswith((".arsc", ".car")):
        return "resources"
    if name.startswith("meta-inf/") or name.endswith(("manifest.xml", "info.plist")):
        return "metadata"
    return "other"


def inspect(path):
    fmt = path.suffix.lower().lstrip(".")
    if fmt not in FORMATS or linked(path) or not path.is_file():
        raise ValueError("Expected a local package / 需要本地文件: " + ", ".join(sorted(FORMATS)))
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        while block := stream.read(MB):
            digest.update(block)
    counts, sizes = Counter(), Counter()
    try:
        if fmt == "exe":
            info = windows_exe(path)
        else:
            reader = {"ipa": ios_info, "appx": windows_app, "msix": windows_app,
                      "xapk": split_info, "apks": split_info}.get(fmt, android_info)
            with zipfile.ZipFile(path) as archive:
                info = reader(archive, members(archive))
                for entry in archive.infolist():
                    if not entry.is_dir():
                        group = category(entry.filename)
                        counts[group] += 1
                        sizes[group] += entry.file_size
    except (zipfile.BadZipFile, plistlib.InvalidFileException, struct.error, ParseError, ExpatError,
            RuntimeError, EOFError, IndexError, zlib.error, OverflowError, TypeError) as exc:
        raise ValueError(f"Unreadable {fmt} / 清单损坏或格式不支持: {type(exc).__name__}") from exc
    fields = {k: " ".join(str(v).split())[:256] for k, v in info.items()
              if isinstance(v, (str, int)) and str(v).strip()}
    return {"file": path.name, "format": fmt, "bytes": path.stat().st_size, "sha256": digest.hexdigest(),
            "metadata": fields, "contents": [[k, counts[k], sizes[k]] for k in sorted(counts)]}


def report(result, lang):
    zh = lang == "zh"
    rows = [[LABELS[k][zh], result["metadata"][k]] for k in LABELS if k in result["metadata"]]
    summary = [["格式" if zh else "Format", result["format"].upper()],
               ["文件大小（字节）" if zh else "Bytes", result["bytes"]], ["SHA-256", result["sha256"]]]
    lines = ["# " + ("安装包概览" if zh else "Package summary") + " · " + cell(result["file"]), "",
             ("仅记录发布元数据和文件统计，未运行应用。缺失字段不代表缺少功能，不验证发布者身份。" if zh else
              "Release metadata and counts only. No execution, feature checks or publisher verification."), ""]
    lines += table(["字段", "值"] if zh else ["Field", "Value"], summary + rows)
    if result["contents"]:
        lines += table(["外层内容", "文件数", "声明字节数"] if zh else ["Outer contents", "Files", "Declared bytes"],
                       [(GROUPS[k] if zh else k, n, size) for k, n, size in result["contents"]])
    if "parts" in result["metadata"] and "base" not in result["metadata"]:
        lines.append("未找到唯一且不超过 64 MiB 的基础 APK，仅统计外层文件。" if zh else
                     "No unique base APK within 64 MiB. Outer inventory only.")
    if result["format"] == "exe" and "version" not in result["metadata"]:
        lines.append("未读取到版本。版本字段需要 Windows 和文件版本资源。" if zh else
                     "No version available. Requires Windows and a file version resource.")
    evidence = [[f"P{i:02}", "A", f"{name} = {value}", "SHA-256 " + result["sha256"], ""]
                for i, (name, value) in enumerate(summary[:2] + rows, 1)]
    return "\n".join(lines).rstrip() + "\n", evidence
