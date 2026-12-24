"""Koleksi tokoh stickman gaya kartun (lembar koleksi tokoh).

Semua tokoh di sini baru dan berdiri sendiri: tidak memakai atau mengubah tokoh lama
(tokoh.py, tokoh_desa.py). Pemakaian di video:

    from studio.koleksi import buat_tokoh, DAFTAR
    t = buat_tokoh("koki", lokasi=(0, 0, 0), arah=20)
    t.kepala(geleng=10)                    # poros kepala
    t.lengan("kanan", maju=40, keluar=5, siku=60)
    t.tampil_barang(False)                 # sembunyikan barang bawaan
"""
from .daftar import DAFTAR, URUTAN
from .pembuat import TokohKoleksi, buat_tokoh

__all__ = ["DAFTAR", "URUTAN", "TokohKoleksi", "buat_tokoh"]
