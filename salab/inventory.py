"""Inspect directory entries only. No project files are opened or executed."""

import os
import stat
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

SKIP = {
    "node_modules", "vendor", "__pycache__", "venv", "dist", "build",
    "target", "coverage", "samples", "out", "site-packages",
}
MANIFESTS = {
    "pyproject.toml": "Python", "requirements.txt": "Python",
    "package.json": "Node.js", "go.mod": "Go", "Cargo.toml": "Rust",
    "pom.xml": "Maven", "build.gradle": "Gradle", "build.gradle.kts": "Gradle",
    "Gemfile": "Ruby", "composer.json": "PHP", "Package.swift": "Swift",
    "CMakeLists.txt": "CMake", "Makefile": "Make", "Dockerfile": "Docker",
}
ENTRY = {
    "__main__.py", "main.py", "app.py", "main.go", "main.rs", "index.ts",
    "index.js", "main.ts", "main.js", "Main.java", "Program.cs", "main.c",
}
PACKAGE_FORMATS = {"apk", "aar", "apks", "xapk", "ipa", "appx", "msix", "exe"}
SOURCE = {
    ".py", ".go", ".rs", ".js", ".ts", ".tsx", ".jsx", ".java", ".kt",
    ".cs", ".c", ".cpp", ".swift", ".rb", ".php", ".sh", ".ps1",
}


@dataclass
class Inventory:
    modules: Counter = field(default_factory=Counter)
    sources: Counter = field(default_factory=Counter)
    manifests: dict[str, str] = field(default_factory=dict)
    entry: list[str] = field(default_factory=list)
    tests: list[str] = field(default_factory=list)
    workflows: list[str] = field(default_factory=list)
    has_package: bool = False

    def record(self, path: Path):
        name = path.name
        suffix = path.suffix.lower()
        relative = path.as_posix()
        self.modules[path.parts[0] if len(path.parts) > 1 else "."] += 1
        if name in MANIFESTS:
            self.manifests[relative] = MANIFESTS[name]
        if suffix in SOURCE:
            self.sources[suffix] += 1
            if (
                {"test", "tests", "__tests__"}.intersection(path.parts[:-1])
                or name.startswith("test_") or path.stem.endswith(("_test", ".test", ".spec", "Test"))
            ):
                self.tests.append(relative)
            elif name in ENTRY:
                self.entry.append(relative)
        if relative.startswith(".github/workflows/") and suffix in {".yml", ".yaml"}:
            self.workflows.append(relative)


def _linked(info: os.stat_result) -> bool:
    # Windows junctions can also point outside the requested tree.
    return stat.S_ISLNK(info.st_mode) or bool(
        getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
    )


def linked(path: Path) -> bool:
    return _linked(path.lstat())


def project_files(root: Path):
    if not root.is_dir():
        raise ValueError(f"Expected a project directory / 需要项目目录: {root}")
    pending = [Path()]
    while pending:
        relative = pending.pop()
        children = []
        files = []
        with os.scandir(root / relative) as entries:
            for item in entries:
                name = item.name
                if name.startswith(".") and name != ".github":
                    continue
                # Reuse directory metadata on Windows. Never follow a link to classify it.
                info = item.stat(follow_symlinks=False)
                if _linked(info):
                    continue
                if stat.S_ISDIR(info.st_mode):
                    if not name.endswith(".egg-info") and name.casefold() not in SKIP:
                        children.append(name)
                elif stat.S_ISREG(info.st_mode) and name != ".github" and not name.endswith((".pyc", ".env")):
                    files.append(name)
        # Match the previous walk order: local files first, then subtrees by name.
        for name in sorted(files):
            yield relative / name
        pending.extend(relative / name for name in sorted(children, reverse=True))


def scan(root: Path) -> Inventory:
    result = Inventory()
    venv_scripts = set()
    for path in project_files(root):
        # project_files yields a directory's files before its subdirectories.
        if path.name == "pyvenv.cfg":
            venv_scripts.add(path.parent / "Scripts")
        if path.suffix.lower()[1:] in PACKAGE_FORMATS and path.parent not in venv_scripts:
            result.has_package = True
        result.record(path)
    return result
