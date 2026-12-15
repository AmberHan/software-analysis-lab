"""Read Windows release information. Never start the application."""

import os
import struct


def version_strings(path):
    import ctypes as c
    from ctypes import wintypes as w

    api = c.WinDLL("version.dll")
    size = api.GetFileVersionInfoSizeW
    size.argtypes = (w.LPCWSTR, c.POINTER(w.DWORD))
    read = api.GetFileVersionInfoW
    read.argtypes = (w.LPCWSTR, w.DWORD, w.DWORD, w.LPVOID)
    lookup = api.VerQueryValueW
    lookup.argtypes = (w.LPCVOID, w.LPCWSTR, c.POINTER(w.LPVOID), c.POINTER(w.UINT))
    filename = str(path.resolve())
    length = size(filename, None)
    if not 0 < length <= 4 * 1024 * 1024:
        return {}
    block = c.create_string_buffer(length)
    if not read(filename, 0, length, block):
        return {}
    result = {}
    ptr, count = w.LPVOID(), w.UINT()
    if not lookup(block, r"\VarFileInfo\Translation", c.byref(ptr), c.byref(count)) or count.value < 4:
        return {}
    lang, codepage = struct.unpack("<HH", c.string_at(ptr, 4))
    for name, field in (("ProductName", "name"), ("FileVersion", "build"),
                        ("ProductVersion", "version"), ("CompanyName", "company")):
        sub = f"\\StringFileInfo\\{lang:04x}{codepage:04x}\\{name}"
        if lookup(block, sub, c.byref(ptr), c.byref(count)) and 0 < count.value <= 1024:
            result[field] = c.wstring_at(ptr, count.value).rstrip("\0")
    return result


def windows_exe(path):
    with path.open("rb") as stream:
        if stream.read(2) != b"MZ":
            raise ValueError("Expected Windows EXE")
        stream.seek(60)
        offset, = struct.unpack("<I", stream.read(4))
        stream.seek(offset)
        if offset < 64 or stream.read(4) != b"PE\0\0":
            raise ValueError("Expected Windows PE file")
        machine, = struct.unpack("<H", stream.read(2))
    info = version_strings(path) if os.name == "nt" else {}
    info["architecture"] = {0x14C: "x86", 0x8664: "x64", 0xAA64: "ARM64",
                            0x1C4: "ARM"}.get(machine, f"0x{machine:04x}")
    return info
