"""Render lembar koleksi tokoh (kartu per tokoh) lalu susun jadi lembar.

python -I contoh/lembar_koleksi.py keluar/koleksi
Env: TOKOH=koki,pilot (sebagian saja), SAMPEL=32, LEBAR=560
Hasil: keluar/koleksi/kartu/<nama>.png dan keluar/koleksi/lembar-1.png, lembar-2.png, ...
"""
from __future__ import annotations

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import bpy  # noqa: E402
import bmesh  # noqa: E402,F811
import bpy  # noqa: E402

from studio import bahan, render  # noqa: E402
from studio.koleksi import DAFTAR, URUTAN, buat_tokoh  # noqa: E402
from studio.koleksi.pembuat import _rata  # noqa: E402

KRIM = (236, 224, 204)


def latar():
    """Latar krem melengkung (lantai menyatu dengan dinding) seperti studio foto."""
    bm = bmesh.new()
    prof = [(-6.0, 0.0), (0.2, 0.0)]
    R = 0.9
    for i in range(1, 13):
        a = math.pi / 2 * i / 12
        prof.append((0.2 + R * math.sin(a), R - R * math.cos(a)))
    prof.append((0.2 + R, 6.0))
    for x in (-6, 6):
        pass
    kiri = [bm.verts.new((-6, y, z)) for y, z in prof]
    kanan = [bm.verts.new((6, y, z)) for y, z in prof]
    for i in range(len(prof) - 1):
        bm.faces.new((kiri[i], kanan[i], kanan[i + 1], kiri[i + 1]))
    me = bpy.data.meshes.new("latar")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("latar", me)
    bpy.context.scene.collection.objects.link(o)
    for p in me.polygons:
        p.use_smooth = True
    m = bahan.warna("latar_krem", KRIM, kasar=1.0)
    _rata(m, 0.12)
    me.materials.append(m)
    return o


def cahaya():
    w = bpy.data.worlds.new("dunia")
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = bahan._srgb((242, 238, 234))
    bg.inputs["Strength"].default_value = 0.85
    bpy.context.scene.world = w
    sun = bpy.data.lights.new("matahari", "SUN")
    sun.energy = 2.6
    sun.angle = math.radians(1.5)
    sun.color = (1.0, 0.985, 0.96)
    o = bpy.data.objects.new("matahari", sun)
    bpy.context.scene.collection.objects.link(o)
    # sinar dari kiri-depan-atas: bayangan jatuh ke kanan-belakang
    from mathutils import Vector
    o.rotation_euler = Vector((0.62, 0.5, -0.62)).normalized().to_track_quat("-Z", "Y").to_euler()


def kamera(lebar, tinggi):
    cam = bpy.data.cameras.new("kamera")
    cam.type = "ORTHO"
    cam.ortho_scale = 2.0
    cam.sensor_fit = "VERTICAL"
    o = bpy.data.objects.new("kamera", cam)
    bpy.context.scene.collection.objects.link(o)
    o.location = (0, -8, 0.93 + 8 * math.tan(math.radians(11)))
    o.rotation_euler = (math.radians(79), 0, 0)
    bpy.context.scene.camera = o


def kartu(nama, keluar, lebar, tinggi, sampel):
    render.kosongkan()
    s = render.atur(lebar=lebar, tinggi=tinggi, sampel=sampel)
    s.view_settings.view_transform = "Standard"
    latar()
    cahaya()
    kamera(lebar, tinggi)
    t = buat_tokoh(nama, (0, 0, 0), arah=0)
    path = os.path.join(keluar, "kartu", f"{nama}.png")
    render.simpan(path)
    return path


def susun(keluar, nama_list, lebar_k, per_lembar=12, kolom=6):
    from PIL import Image, ImageDraw, ImageFont
    fp = "/usr/share/fonts/opentype/inter/Inter-Medium.otf"
    if not os.path.exists(fp):
        fp = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    hasil = []
    for li in range(0, len(nama_list), per_lembar):
        grup = nama_list[li:li + per_lembar]
        kw, kh = 300, 536
        lab = 40
        baris = math.ceil(len(grup) / kolom)
        pad = 24
        W = kolom * kw + pad * 2
        H = baris * (kh + lab) + pad * 2
        img = Image.new("RGB", (W, H), (14, 14, 16))
        panel = Image.new("RGB", (kolom * kw, baris * (kh + lab)), (250, 244, 232))
        d = ImageDraw.Draw(panel)
        font = ImageFont.truetype(fp, 19)
        for i, n in enumerate(grup):
            cx, cy = (i % kolom) * kw, (i // kolom) * (kh + lab)
            k = Image.open(os.path.join(keluar, "kartu", f"{n}.png")).convert("RGB").resize((kw, kh), Image.LANCZOS)
            panel.paste(k, (cx, cy))
            d.rectangle((cx, cy + kh, cx + kw, cy + kh + lab), fill=(250, 246, 238))
            teks = DAFTAR[n].get("label", n.replace("_", " "))
            tw = d.textlength(teks, font=font)
            d.text((cx + (kw - tw) / 2, cy + kh + 9), teks, fill=(40, 36, 34), font=font)
        for c in range(1, kolom):
            d.line((c * kw, 0, c * kw, panel.height), fill=(60, 54, 50), width=2)
        for b in range(1, baris):
            d.line((0, b * (kh + lab), panel.width, b * (kh + lab)), fill=(60, 54, 50), width=2)
        for b in range(baris):
            d.line((0, b * (kh + lab) + kh, panel.width, b * (kh + lab) + kh), fill=(160, 150, 140), width=1)
        mask = Image.new("L", panel.size, 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, panel.width - 1, panel.height - 1), radius=22, fill=255)
        img.paste(panel, (pad, pad), mask)
        p = os.path.join(keluar, f"lembar-{li // per_lembar + 1}.png")
        img.save(p)
        hasil.append(p)
    return hasil


def main():
    keluar = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else "keluar/koleksi")
    pilih = os.environ.get("TOKOH")
    nama_list = [n for n in URUTAN if not pilih or n in pilih.split(",")]
    lebar = int(os.environ.get("LEBAR", "560"))
    tinggi = int(lebar * 1000 / 560)
    sampel = int(os.environ.get("SAMPEL", "32"))
    if not os.environ.get("SUSUN_SAJA"):
        for n in nama_list:
            kartu(n, keluar, lebar, tinggi, sampel)
    print(susun(keluar, nama_list, lebar))


if __name__ == "__main__":
    main()
