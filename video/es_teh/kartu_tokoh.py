"""Kartu pratinjau 4 tokoh baru video es teh. python -I video/es_teh/kartu_tokoh.py keluar"""
import os, sys
AKAR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, AKAR)
sys.path.insert(0, os.path.join(AKAR, "contoh"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from studio import render
from studio.koleksi import buat_tokoh
import lembar_koleksi as L
from tokoh_es_teh import RESEP, URUTAN, rapikan

keluar = os.path.abspath(sys.argv[1])
os.makedirs(os.path.join(keluar, "kartu"), exist_ok=True)
pilih = os.environ.get("TOKOH")
for n in URUTAN:
    if pilih and n not in pilih.split(","):
        continue
    render.kosongkan()
    s = render.atur(lebar=560, tinggi=1000, sampel=int(os.environ.get("SAMPEL", "24")))
    s.view_settings.view_transform = "Standard"
    L.latar(); L.cahaya(); L.kamera(560, 1000)
    rapikan(buat_tokoh(n, (0, 0, 0), 0, resep=RESEP[n]))
    render.simpan(os.path.join(keluar, "kartu", f"{n}.png"))
    print("ok", n, flush=True)
