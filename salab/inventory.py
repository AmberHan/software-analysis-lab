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


def linked(path: Path) -> bool:
    info = path.lstat()
    # Windows junctions can also point outside the requested tree.
    return stat.S_ISLNK(info.st_mode) or bool(
        getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
    )


def unavailable(error):
    raise error


def scan(root: Path) -> Inventory:
    if not root.is_dir():
        raise ValueError(f"Expected a project directory / 需要项目目录: {root}")
    result = Inventory()
    for current, dirs, files in os.walk(root, onerror=unavailable):
        base = Path(current)
        dirs[:] = sorted(
            d for d in dirs
            if (not d.startswith(".") or d == ".github")
            and not d.endswith(".egg-info")
            and d.casefold() not in SKIP and not linked(base / d)
        )
        for name in sorted(files):
            path = base / name
            if name.startswith(".") or name.endswith((".pyc", ".env")) or linked(path):
                continue
            if path.is_file():
                result.record(path.relative_to(root))
    return result
