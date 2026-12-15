"""Read a small allowlist of release fields from text or compiled Android XML."""

from functools import lru_cache
from struct import unpack_from
from xml.etree import ElementTree as ET

ANDROID = "http://schemas.android.com/apk/res/android"
FIELDS = {
    "manifest": {"package": "identifier", "versionCode": "build", "versionName": "version",
                 "split": "split"},
    "application": {"label": "name"},
    "uses-sdk": {"minSdkVersion": "min_sdk", "targetSdkVersion": "target_sdk"},
}


def xml(data):
    if b"<!DOCTYPE" in data.replace(b"\0", b"").upper():
        raise ValueError("Unsupported XML declaration")
    return ET.fromstring(data)


def string_pool(chunk):
    header, count, _, flags, start = unpack_from("<H4xIIII", chunk, 2)
    if header < 28 or header + 4 * count > start or start > len(chunk):
        raise ValueError("Invalid string pool")
    utf8 = flags & 256

    def length(pos):
        fmt, width, bits = ("<B", 1, 7) if utf8 else ("<H", 2, 15)
        first = unpack_from(fmt, chunk, pos)[0]
        pos += width
        if first >= 1 << bits:
            first = ((first - (1 << bits)) << (bits + 1)) | unpack_from(fmt, chunk, pos)[0]
            pos += width
        return first, pos

    @lru_cache(maxsize=256)
    def read(index):
        if index >= count:
            raise ValueError("Invalid string index")
        offset = unpack_from("<I", chunk, header + 4 * index)[0]
        size, pos = length(start + offset)
        if utf8:
            size, pos = length(pos)
        else:
            size *= 2
        if pos + size > len(chunk) or size > 8192:
            raise ValueError("Invalid manifest string length")
        return bytes(chunk[pos:pos + size]).decode("utf-8" if utf8 else "utf-16le")
    return read


def selected(attrs, tag, namespace, key, value):
    if key not in FIELDS[tag]:
        return
    if namespace != ("" if key in {"package", "split"} else ANDROID):
        return
    attrs[FIELDS[tag][key]] = value


def compiled(data):
    _, offset, size = unpack_from("<HHI", data)
    if offset < 8 or size != len(data):
        raise ValueError("Invalid binary XML")
    strings = None
    stack = []
    attrs = {}
    root = False
    while offset < size:
        kind, header, length = unpack_from("<HHI", data, offset)
        if header < 8 or length < header or offset + length > size:
            raise ValueError("Invalid XML chunk")
        chunk = memoryview(data)[offset:offset + length]
        offset += length
        if kind == 1:
            strings = string_pool(chunk)
        elif kind == 0x102:
            if not strings or header < 16:
                raise ValueError("Missing string pool")
            _, index, start, width, count = unpack_from("<IIHHH", chunk, header)
            tag = strings(index)
            if not stack:
                if root or tag != "manifest":
                    raise ValueError("Expected Android manifest")
                root = True
            stack.append(index)
            if len(stack) > 2 or tag not in FIELDS:
                continue
            if start < 20 or width < 20 or header + start + count * width > length:
                raise ValueError("Invalid attributes")
            for i in range(count):
                ns, name, raw, _, _, dtype, value = unpack_from(
                    "<IIIHBBI", chunk, header + start + i * width)
                key = strings(name)
                if key not in FIELDS[tag]:
                    continue
                if raw != 0xFFFFFFFF or dtype == 3:
                    text = strings(raw if raw != 0xFFFFFFFF else value)
                elif dtype in (16, 17):
                    text = str(value)
                elif dtype == 1:
                    text = f"@0x{value:08x}"
                else:
                    continue
                selected(attrs, tag, "" if ns == 0xFFFFFFFF else strings(ns), key, text)
        elif kind == 0x103:
            if not stack or stack.pop() != unpack_from("<I", chunk, header + 4)[0]:
                raise ValueError("Mismatched XML tags")
    if not root or stack:
        raise ValueError("Incomplete Android manifest")
    return attrs


def android(data):
    if data[:2] == b"\x03\x00":
        return compiled(data)
    root = xml(data)
    if root.tag != "manifest":
        raise ValueError("Expected Android manifest")
    attrs = {}
    for node in (root, *root):
        if node.tag in FIELDS:
            for name, value in node.attrib.items():
                ns, _, key = name.rpartition("}")
                selected(attrs, node.tag, ns.lstrip("{"), key, value)
    return attrs


def chunks(data, offset):
    while offset < len(data):
        kind, header, length = unpack_from("<HHI", data, offset)
        if header < 8 or length < header or offset + length > len(data):
            raise ValueError("Invalid resource chunk")
        yield kind, header, data[offset:offset + length]
        offset += length


def default_label(data, resource_id):
    """Resolve only a plain string in the default Android resource configuration."""
    kind, header, length = unpack_from("<HHI", data)
    if kind != 2 or header < 12 or length != len(data):
        return None
    strings = None
    entry = resource_id & 0xFFFF
    for kind, size, group in chunks(memoryview(data), header):
        if kind == 1:
            strings = string_pool(group)
        if kind != 0x200 or unpack_from("<I", group, 8)[0] != resource_id >> 24:
            continue
        for typ, base, block in chunks(group, size):
            if typ != 0x201 or block[8] != (resource_id >> 16) & 255:
                continue
            flags = block[9]
            count, start, config = unpack_from("<III", block, 12)
            if entry >= count or flags & 1 or 20 + config > base or any(block[24:20 + config]):
                continue
            if flags & 2:
                delta = unpack_from("<H", block, base + entry * 2)[0] * 4
                if delta == 0xFFFF * 4:
                    continue
            else:
                delta = unpack_from("<I", block, base + entry * 4)[0]
                if delta == 0xFFFFFFFF:
                    continue
            pos = start + delta
            width, mode = unpack_from("<HH", block, pos)
            if mode & 1 or not strings:
                continue
            if mode & 8:
                dtype, index = mode >> 8, unpack_from("<I", block, pos + 4)[0]
            else:
                dtype, index = unpack_from("<3xBI", block, pos + width)
            if dtype == 3:
                return strings(index)
    return None
