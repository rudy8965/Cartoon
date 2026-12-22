"""Contoh: lima tokoh berjajar di panggung sederhana dengan satu lampu hangat."""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import bpy
os.environ.setdefault("TAMPILAN", "Standard")
os.environ.setdefault("LOOK", "None")
from studio import render, bahan
from studio.tokoh import Tokoh, RESEP

persen = int(os.environ.get("PERSEN", "50"))
render.kosongkan()
render.atur(1920, 1080, persen=persen)
bahan.langit_senja(atas=(34, 58, 170), tengah=(126, 62, 150), bawah=(255, 128, 58), kuat=0.8)
# lantai
bpy.ops.mesh.primitive_plane_add(size=30)
lantai = bpy.context.active_object
lantai.data.materials.append(bahan.warna("lantai", (150, 120, 96), 0.9, noda=0.5, skala_noda=2))
urut = [("mbah_karto", "senang", ("lurus", "bawa_samping"), 12, -8),
        ("bu_narti", "curiga", ("pinggang", "lurus"), 6, -2),
        ("pak_darmo", "marah", ("pinggang", "tunjuk"), 0, 4),
        ("mas_tejo", "kaget", ("kaget", "kaget"), -6, 0),
        ("dimas", "tertawa", ("lambai", "lurus"), -14, 6)]
for i, (k, eks, pose, geleng, arah) in enumerate(urut):
    t = Tokoh(RESEP[k], k)
    t.taruh(((i - 2) * 1.25, 0, 0), arah=arah)
    t.pose(*pose)
    t.kepala(geleng=geleng, angguk=-3)
    t.wajah(eks)
# lampu hangat tunggal (bohlam terlihat)
l = bpy.data.lights.new("matahari", "SUN"); l.energy = 6.5; l.color = (1.0, 0.52, 0.24); l.angle = math.radians(2.5)
lo = bpy.data.objects.new("matahari", l); bpy.context.scene.collection.objects.link(lo)
lo.rotation_euler = (math.radians(70), 0, math.radians(-35))
render.kamera((0, -7.2, 1.55), (0, 0, 1.2), lensa=40)
render.simpan(sys.argv[-1] if sys.argv[-1].endswith(".png") else "/tmp/deretan.png")
