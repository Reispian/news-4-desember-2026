#!/usr/bin/env python3
"""Sable Meridian — salin gambar berita 4 Desember 2026 ke folder output.

Gambar sudah dirender sebelumnya dan tersimpan sebagai entry.png di folder
yang sama dengan skrip ini. Tugas skrip ini hanya: periksa gambar itu masih
utuh, lalu letakkan salinan byte-demi-byte di folder output make.fun.
Tidak ada library luar, hanya modul bawaan Python.
"""

import hashlib
import os
import shutil
import sys

NAMA_GAMBAR = "entry.png"
BATAS_BYTE = 1024 * 1024  # 1 MiB


def gagal(pesan):
    """Cetak pesan kesalahan ke stderr lalu berhenti dengan kode 1."""
    print("kesalahan: " + pesan, file=sys.stderr)
    raise SystemExit(1)


def folder_skrip():
    """Folder tempat skrip ini disimpan."""
    return os.path.dirname(os.path.abspath(__file__))


def baca_gambar(jalur):
    """Baca gambar dan pastikan isinya JPEG yang lengkap."""
    if not os.path.isfile(jalur):
        gagal("gambar tidak ditemukan: " + jalur)
    ukuran = os.path.getsize(jalur)
    if ukuran == 0:
        gagal("gambar kosong: " + jalur)
    if ukuran > BATAS_BYTE:
        gagal("gambar %d byte, melebihi batas %d byte" % (ukuran, BATAS_BYTE))
    with open(jalur, "rb") as berkas:
        isi = berkas.read()
    if len(isi) < 4 or isi[0] != 0xFF or isi[1] != 0xD8:
        gagal("gambar bukan JPEG (penanda awal tidak cocok)")
    if isi[-2] != 0xFF or isi[-1] != 0xD9:
        gagal("gambar JPEG tidak lengkap (penanda akhir hilang)")
    return isi


def folder_output():
    """Folder tujuan: dari env MAKEFUN_OUTPUT_DIR, kalau tidak ada pakai /output."""
    tujuan = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(tujuan, exist_ok=True)
    return tujuan


def utama():
    sumber = os.path.join(folder_skrip(), NAMA_GAMBAR)
    isi = baca_gambar(sumber)
    tujuan = os.path.join(folder_output(), NAMA_GAMBAR)
    with open(tujuan, "wb") as berkas:
        berkas.write(isi)
    os.chmod(tujuan, 0o644)
    with open(tujuan, "rb") as berkas:
        tersalin = berkas.read()
    if tersalin != isi:
        gagal("salinan di output tidak sama dengan gambar sumber")
    sidik = hashlib.sha256(isi).hexdigest()
    print("disalin: %s (%d byte, sha256 %s)" % (tujuan, len(isi), sidik))
    return 0


if __name__ == "__main__":
    raise SystemExit(utama())
