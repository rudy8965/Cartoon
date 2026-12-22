"""Contoh adegan diam di Gang Kampung Senja.

ADEGAN=lebar  : establishing, Dimas berlari ke gerobak bakso Pak Darmo
ADEGAN=sedang : Pak Darmo marah di samping gerobaknya, kamera rendah
ADEGAN=dekat  : close-up Bu Narti curiga
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import bpy
from studio import render
from studio.tokoh import Tokoh, RESEP
from studio.dunia import gang_senja

adegan = os.environ.get("ADEGAN", "lebar")
render.kosongkan()
render.atur(1080, 1920, sampel=int(os.environ.get("SAMPEL", "16")), persen=int(os.environ.get("PERSEN", "100")))
gang_senja.bangun(seed=11)
gang_senja.perabot()
gerobak, lampu = gang_senja.gerobak_bakso((0.45, 1.8, 0), arah=-12)

darmo = Tokoh(RESEP["pak_darmo"], "pak_darmo")
dimas = Tokoh(RESEP["dimas"], "dimas")
tejo = Tokoh(RESEP["mas_tejo"], "mas_tejo").taruh((-0.75, 8.5, 0), arah=165)
tejo.pose("bawa_samping", "lurus").kepala(geleng=-30).wajah("curiga")
narti = Tokoh(RESEP["bu_narti"], "bu_narti").taruh((1.1, 13.0, 0), arah=200)
narti.pose("pegang_depan", "lurus").kepala(geleng=20).wajah("bicara")

if adegan == "lebar":
    gang_senja.latar_depan()
    darmo.taruh((1.6, 1.45, 0), arah=-35).pose("pegang_depan", "lambai").kepala(geleng=-10, angguk=4).wajah("senang")
    dimas.taruh((-0.65, 0.9, 0), arah=50).pose("angkat", ((0.1, 0.1, -0.22), (0.18, 0.2, -0.42)))
    dimas.kepala(geleng=12, angguk=-8, miring=6).wajah("tertawa")
    render.kamera((0.05, -4.2, 1.2), (0.25, 3.0, 1.8), lensa=24, fokus=(0.45, 1.8, 1.3), f_stop=2.4)
elif adegan == "dekat":
    # close-up: Bu Narti di depan gerobak, menoleh curiga ke kamera
    narti.taruh((-0.2, 0.9, 0), arah=-10).pose("pinggang", "dagu").kepala(geleng=-8, angguk=3).wajah("curiga")
    darmo.taruh((1.4, 2.6, 0), arah=-40).pose("pegang_depan", "lurus").kepala(geleng=-20).wajah("bicara")
    dimas.taruh((-1.0, 3.6, 0), arah=30).pose("lurus", "lambai").kepala(geleng=10).wajah("senang")
    render.kamera((0.2, -1.75, 1.5), (-0.45, 3.0, 1.75), lensa=35, fokus=(-0.2, 0.9, 1.6), f_stop=2.0)
else:
    darmo.taruh((-0.4, 1.1, 0), arah=-22).pose("pinggang", "angkat").kepala(geleng=-6, angguk=-4, miring=-4)
    darmo.wajah("marah")
    dimas.taruh((1.3, 4.2, 0), arah=200).pose("kaget", "kaget").kepala(geleng=20).wajah("takut")
    render.kamera((-0.3, -2.1, 1.0), (0.1, 3.0, 2.05), lensa=24, fokus=(-0.45, 1.35, 1.9), f_stop=2.8)

keluar = sys.argv[-1] if sys.argv[-1].endswith(".png") else f"out/adegan_{adegan}.png"
render.simpan(keluar)
