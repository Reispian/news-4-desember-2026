#!/usr/bin/env python3
"""Kirim gambar berita 4 Desember 2026.

Gambarnya ("Sable Meridian" versi 4 Desember: satu gambar yang merangkum
berita dunia hari Jumat 4 Desember 2026) sudah ada di repo ini sebagai
entry.png. Program ini hanya memeriksa gambar itu lalu menyalinnya
apa adanya ke $MAKEFUN_OUTPUT_DIR/entry.png.

Hanya pustaka standar Python, tanpa jaringan, tanpa acak: dua kali jalan
menghasilkan byte yang persis sama.
"""

import os
import struct
import sys

EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
MAX_BYTES = 1 << 20
JPEG_START = b"\xff\xd8"
JPEG_END = b"\xff\xd9"


def fail(reason):
    print("error: " + reason, file=sys.stderr)
    raise SystemExit(1)


def jpeg_size(data):
    """Baca lebar dan tinggi dari segmen SOF pertama di JPEG."""
    offset = 2
    while offset + 9 <= len(data):
        if data[offset] != 0xFF:
            fail("marker rusak di offset %d" % offset)
        marker = data[offset + 1]
        if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7:
            offset += 2
            continue
        length = struct.unpack(">H", data[offset + 2:offset + 4])[0]
        if length < 2:
            fail("panjang segmen rusak di offset %d" % offset)
        if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
            height, width = struct.unpack(">HH", data[offset + 5:offset + 9])
            return width, height
        offset += 2 + length
    fail("segmen SOF tidak ditemukan")


def main():
    folder = os.path.dirname(os.path.abspath(__file__))
    source_path = os.path.join(folder, "entry.png")
    try:
        with open(source_path, "rb") as handle:
            blob = handle.read()
    except OSError as exc:
        fail("tidak bisa membaca entry.png: %s" % exc)
    if len(blob) > MAX_BYTES:
        fail("entry.png %d byte, melebihi batas 1 MiB" % len(blob))
    if not blob.startswith(JPEG_START) or not blob.endswith(JPEG_END):
        fail("entry.png bukan JPEG yang utuh")
    width, height = jpeg_size(blob)
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        fail("entry.png %dx%d, harusnya %dx%d"
             % (width, height, EXPECTED_WIDTH, EXPECTED_HEIGHT))
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        os.makedirs(out_dir, exist_ok=True)
    except OSError as exc:
        fail("tidak bisa membuat folder output: %s" % exc)
    target_path = os.path.join(out_dir, "entry.png")
    try:
        with open(target_path, "wb") as handle:
            handle.write(blob)
        os.chmod(target_path, 0o644)
    except OSError as exc:
        fail("tidak bisa menulis output: %s" % exc)
    try:
        with open(target_path, "rb") as handle:
            written = handle.read()
    except OSError as exc:
        fail("tidak bisa membaca kembali output: %s" % exc)
    if written != blob:
        fail("byte output berbeda dari entry.png")
    print("wrote %s (%d bytes, %dx%d)"
          % (target_path, len(blob), width, height))


if __name__ == "__main__":
    main()
