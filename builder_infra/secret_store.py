"""Windows-local encrypted secret persistence helpers."""

from __future__ import annotations

import base64
import ctypes
from ctypes import wintypes
from dataclasses import dataclass
from pathlib import Path


class DATA_BLOB(ctypes.Structure):
    _fields_ = [
        ("cbData", wintypes.DWORD),
        ("pbData", ctypes.POINTER(ctypes.c_char)),
    ]


crypt32 = ctypes.windll.crypt32
kernel32 = ctypes.windll.kernel32


def _bytes_to_blob(data: bytes) -> DATA_BLOB:
    buffer = ctypes.create_string_buffer(data)
    return DATA_BLOB(len(data), ctypes.cast(buffer, ctypes.POINTER(ctypes.c_char)))


def protect_bytes(data: bytes) -> bytes:
    input_blob = _bytes_to_blob(data)
    output_blob = DATA_BLOB()
    if not crypt32.CryptProtectData(
        ctypes.byref(input_blob),
        "builder-secret",
        None,
        None,
        None,
        0,
        ctypes.byref(output_blob),
    ):
        raise OSError("CryptProtectData failed")

    try:
        return ctypes.string_at(output_blob.pbData, output_blob.cbData)
    finally:
        kernel32.LocalFree(output_blob.pbData)


def unprotect_bytes(data: bytes) -> bytes:
    input_blob = _bytes_to_blob(data)
    output_blob = DATA_BLOB()
    if not crypt32.CryptUnprotectData(
        ctypes.byref(input_blob),
        None,
        None,
        None,
        None,
        0,
        ctypes.byref(output_blob),
    ):
        raise OSError("CryptUnprotectData failed")

    try:
        return ctypes.string_at(output_blob.pbData, output_blob.cbData)
    finally:
        kernel32.LocalFree(output_blob.pbData)


@dataclass
class LocalSecretStore:
    path: Path

    def save_text(self, secret: str) -> None:
        encrypted = protect_bytes(secret.encode("utf-8"))
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(base64.b64encode(encrypted).decode("ascii"), encoding="utf-8")

    def load_text(self) -> str | None:
        if not self.path.exists():
            return None
        encrypted = base64.b64decode(self.path.read_text(encoding="utf-8"))
        return unprotect_bytes(encrypted).decode("utf-8")
