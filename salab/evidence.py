"""Parse and serialize the five-column evidence log shared by reports and bundles."""

import csv
import io
import re
from pathlib import Path

FIELDS = ["id", "grade", "claim", "source", "next_check"]


def iter_evidence(path: Path):
    """Validate as we read, retaining only IDs for duplicate detection."""
    seen = set()
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, delimiter="\t", strict=True)
        if next(reader, []) != FIELDS:
            raise ValueError("Expected TSV header / 需要表头: " + ", ".join(FIELDS))
        for row in reader:
            if not row:
                continue
            values = [value.strip() for value in row]
            if len(values) != len(FIELDS) or not all(values[:4]):
                raise ValueError(f"Row {reader.line_num}: expected id, grade, claim, source, next_check")
            key, grade, _, _, check = values
            if key in seen or not re.fullmatch(r"[A-Za-z0-9_-]+", key):
                raise ValueError(f"Row {reader.line_num}: invalid or duplicate ID / 编号重复或无效")
            if grade not in {"A", "B", "C"} or (grade == "C" and not check):
                raise ValueError(f"Row {reader.line_num}: use A/B/C. C needs next_check / C 级需验证方法")
            seen.add(key)
            yield values


def evidence(path: Path):
    return list(iter_evidence(path))


def encode_evidence(rows) -> bytes:
    """Serialize exactly the validated rows used to render the report."""
    buffer = io.StringIO(newline="")
    writer = csv.writer(buffer, delimiter="\t")
    writer.writerow(FIELDS)
    writer.writerows(rows)
    return buffer.getvalue().encode("utf-8")
