"""Gambar diam semua shot sekali jalan: python -I video/es_teh/diam_semua.py keluar/ [1a,2b]"""
import os, sys
sys.argv, args = [sys.argv[0]], sys.argv[1:]
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import video as V
from studio import render
keluar = os.path.abspath(args[0])
pilih = args[1].split(",") if len(args) > 1 else V.URUT
pos = float(os.environ.get("POSISI", "0.6"))
for k in pilih:
    t0, t1 = V.WAKTU[k]
    f = int(round((t0 + (t1 - t0) * pos) * V.FPS)) + 1
    V.atur_frame(f)
    render.simpan(os.path.join(keluar, f"{k}.png"))
    print("ok", k, flush=True)
