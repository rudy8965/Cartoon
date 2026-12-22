"""Video uji 3 detik: Pak Darmo menoleh dan berkedip di samping gerobaknya, gang senja.

python -I video/uji_gerak/video.py --awal 1 --akhir 90 --keluar frame/
"""
import argparse, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import bpy
from studio import render, animasi
from studio.animasi import Hidup, kunci, angin
from studio.tokoh import Tokoh, RESEP
from studio.dunia import gang_senja

ap = argparse.ArgumentParser()
ap.add_argument("--awal", type=int, default=1)
ap.add_argument("--akhir", type=int, default=90)
ap.add_argument("--keluar", default="frame")
a = ap.parse_args(sys.argv[sys.argv.index("--awal"):] if "--awal" in sys.argv else [])

render.kosongkan()
render.atur(1080, 1920, sampel=int(os.environ.get("SAMPEL", "16")), persen=int(os.environ.get("PERSEN", "100")))
bpy.context.scene.frame_start, bpy.context.scene.frame_end = 1, 90
gang_senja.bangun(seed=11)
gang_senja.perabot()
gang_senja.gerobak_bakso((0.45, 1.8, 0), arah=-12)
darmo = Tokoh(RESEP["pak_darmo"], "pak_darmo").taruh((-0.4, 1.1, 0), arah=-22).pose("pinggang", "pegang_depan")
dimas = Tokoh(RESEP["dimas"], "dimas").taruh((1.3, 4.2, 0), arah=200).pose("lurus", "lambai")
hd, hm = Hidup(darmo, seed=3), Hidup(dimas, seed=8)
kam = render.kamera((-0.3, -2.1, 1.0), (0.1, 3.0, 2.05), lensa=24, fokus=(-0.45, 1.35, 1.9), f_stop=2.8)

def atur_frame(f):
    # Pak Darmo melirik ke gerobak lalu menoleh ke arah Dimas yang memanggil
    g = kunci([(1, -25.0), (30, -25.0), (55, 12.0), (90, 14.0)], f)
    eks = "netral" if f < 40 else "senang"
    hd.terapkan(f, geleng=g, angguk=kunci([(1, 4.0), (55, -3.0)], f), ekspresi=eks)
    hm.terapkan(f, geleng=15, ekspresi="tertawa")
    angin(f, kuat=0.2)
    # dorongan kamera pelan
    kam.location = kunci([(1, (-0.3, -2.1, 1.0)), (90, (-0.28, -1.85, 1.02))], f)

animasi.render_rentang(atur_frame, a.awal, a.akhir, os.path.abspath(a.keluar))
