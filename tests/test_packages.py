import io
import json
import os
import plistlib
import struct
import sys
import tempfile
import unittest
import zipfile
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from salab.__main__ import main
from salab.android_manifest import ANDROID, android, default_label
from salab.bundle import verify_bundle
from salab.evidence import evidence
from salab.packages import inspect, report

MANIFEST = f'''<manifest xmlns:android="{ANDROID}" package="org.example.demo"
 android:versionCode="25" android:versionName="2.5">
 <uses-sdk android:minSdkVersion="26" android:targetSdkVersion="34"/>
 <application android:label="测试相册"/>
</manifest>'''


def archive(items):
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as z:
        for key, value in items.items():
            z.writestr(key, value)
    return output.getvalue()


def pool(values, utf8=True):
    data = b""
    offsets = b""
    for value in values:
        offsets += struct.pack("<I", len(data))
        if utf8:
            encoded = value.encode()
            data += bytes([len(value), len(encoded)]) + encoded + b"\0"
        else:
            data += struct.pack("<H", len(value)) + value.encode("utf-16le") + b"\0\0"
    start = 28 + len(offsets)
    return struct.pack("<HHIIIIII", 1, 28, start + len(data), len(values), 0,
                       256 if utf8 else 0, start, 0) + offsets + data


def binary_manifest(utf8):
    null = 0xFFFFFFFF
    strings = pool(["manifest", "package", "org.test", ANDROID, "versionCode"], utf8)
    attrs = struct.pack("<IIIHBBI", null, 1, null, 8, 0, 3, 2)
    attrs += struct.pack("<IIIHBBI", 3, 4, null, 8, 0, 16, 17)
    tag = struct.pack("<HHIIIIIHHHHHH", 0x102, 16, 36 + len(attrs), 1, null,
                      null, 0, 20, 20, 2, 0, 0, 0)
    end = struct.pack("<HHIIIII", 0x103, 16, 24, 1, null, null, 0)
    data = strings + tag + attrs + end
    return struct.pack("<HHI", 3, 8, 8 + len(data)) + data


class PackageTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def put(self, name, data):
        path = self.root / name
        path.write_bytes(data)
        return path

    def test_binary_xml_and_default_label(self):
        for utf8 in (False, True):
            self.assertEqual(android(binary_manifest(utf8)), {"identifier": "org.test", "build": "17"})
        strings = pool(["相册"])
        entry = struct.pack("<HHIHBBI", 8, 0, 0, 8, 0, 3, 0)
        block = struct.pack("<HHIB3xIIII", 0x201, 24, 28 + len(entry), 2, 1, 28, 4, 0) + entry
        group = struct.pack("<HHII", 0x200, 12, 12 + len(block), 0x7F) + block
        data = struct.pack("<HHII", 2, 12, 12 + len(strings + group), 1) + strings + group
        self.assertEqual(default_label(data, 0x7F020000), "相册")
        self.assertIsNone(default_label(data, 0x7F030000))

    def test_android_counts_and_no_unpack(self):
        apk = self.put("demo.APK", archive({"AndroidManifest.xml": MANIFEST, "res/a.png": b"img",
                            "assets/a.txt": "private text", "lib/arm64-v8a/demo.so": b"sample"}))
        result = inspect(apk)
        self.assertEqual(result["metadata"]["name"], "测试相册")
        self.assertEqual(result["metadata"]["architecture"], "arm64-v8a")
        self.assertIn(["media", 1, 3], result["contents"])
        self.assertEqual([apk], list(self.root.iterdir()))
        text, rows = report(result, "zh")
        self.assertIn("最低 SDK", text)
        self.assertNotIn("private text", text)
        self.assertNotIn(str(self.root), text)
        self.assertTrue(all(row[1] == "A" for row in rows))

    def test_split_and_library(self):
        base = archive({"AndroidManifest.xml": MANIFEST})
        for suffix in ("apks", "xapk"):
            result = inspect(self.put("demo." + suffix, archive({"splits/base-master.apk": base,
                                                                "config.en.apk": b""})))
            self.assertEqual(result["metadata"]["version"], "2.5")
            self.assertEqual(result["metadata"]["parts"], "2")
        self.assertEqual(inspect(self.put("demo.aar", base))["metadata"]["target_sdk"], "34")
        mixed = inspect(self.put("mixed.apks", archive({"a.apk": base, "b.apk": base})))
        self.assertEqual(mixed["metadata"], {"parts": "2"})
        self.assertIn("Outer inventory", report(mixed, "en")[0])

    def test_ipa(self):
        for fmt in (plistlib.FMT_BINARY, plistlib.FMT_XML):
            raw = plistlib.dumps({"CFBundleDisplayName": "Gallery", "CFBundleIdentifier": "org.demo",
                                  "CFBundleShortVersionString": "2.5", "MinimumOSVersion": "14"}, fmt=fmt)
            result = inspect(self.put("demo.ipa", archive({"Payload/Gallery.app/Info.plist": raw})))
            self.assertEqual(result["metadata"]["minimum_os"], "14")
            self.assertEqual(result["metadata"]["name"], "Gallery")

    def test_windows_package_and_exe(self):
        text = ('<Package xmlns="urn:test"><Identity Name="Example" Version="1.2.3.4"/>'
                '<Properties><DisplayName>Example App</DisplayName></Properties></Package>')
        for fmt in ("appx", "msix"):
            path = self.put("test." + fmt, archive({"AppxManifest.xml": text}))
            self.assertEqual(inspect(path)["metadata"]["version"], "1.2.3.4")
        if os.name == "nt":
            found = inspect(Path(sys.executable))["metadata"]
            self.assertIn("architecture", found)
        else:
            stub = b"MZ" + bytes(58) + struct.pack("<I", 64) + b"PE\0\0\x64\x86"
            self.assertEqual(inspect(self.put("sample.exe", stub))["metadata"]["architecture"], "x64")

    def test_invalid_inputs(self):
        for name, data in [("sample.txt", b"unsupported"), ("fake.exe", b"MZ"),
                           ("file.apk", b"bad"), ("empty.apk", archive({"misc.txt": "junk"})),
                           ("empty.ipa", archive({})), ("fake.msix", archive({})),
                           ("broken.apk", archive({"AndroidManifest.xml": binary_manifest(True)[:-1]})),
                           ("large.apk", archive({"AndroidManifest.xml": b"x" * 4194305})),
                           ("xml.aar", archive({"AndroidManifest.xml": "<!DOCTYPE manifest><manifest/>"}))]:
            with self.subTest(name=name), self.assertRaises(ValueError):
                inspect(self.put(name, data))

    def test_json_bundle_and_preservation(self):
        source = self.put("sample.apk", archive({"AndroidManifest.xml": MANIFEST}))
        cmd = ["package", str(source), "--lang", "zh"]
        directory = self.root / "review"
        with redirect_stdout(io.StringIO()) as stdout:
            main(cmd + ["--json"])
            self.assertEqual(json.loads(stdout.getvalue())["metadata"]["build"], "25")
            main(cmd + ["--bundle", str(directory)])
        self.assertTrue(evidence(directory / "evidence.tsv"))
        digest = verify_bundle(directory)
        with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            main(cmd + ["-o", str(directory / "report.md")])
        self.assertEqual(digest, verify_bundle(directory))
