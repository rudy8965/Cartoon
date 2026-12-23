"""Sampul (thumbnail) "Ayam Jago Pak Sobri": ilustrasi khusus, bukan potongan video.

Pak Sobri berdiri di tiang pagar berkokok dengan tangan di mulut, Si Jago tidur pulas di atas
kepala botaknya, matahari terbit di belakang. Tokoh diberi garis tepi putih tipis bercahaya,
judul dengan font Special Elite.

1) Render (Blender):  python -I video/ayam_jago/sampul.py --render keluar_sampul/
   -> penuh.png (adegan) dan tokoh.png (hanya tokoh, latar transparan, untuk garis tepi)
2) Teks + garis tepi: python -I video/ayam_jago/sampul.py --teks keluar_sampul/ FONT.ttf video/ayam_jago/sampul.png
"""
import importlib.util
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def render(folder):
    sys.argv = [sys.argv[0]]
    spec = importlib.util.spec_from_file_location("video_ayam", os.path.join(HERE, "video.py"))
    v = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(v)
    import bpy
    from mathutils import Vector
    from studio import render as rd
    from studio.wajah import Ekspresi

    os.makedirs(folder, exist_ok=True)
    f = 40
    v.sembunyikan_semua()
    v.desa.cahaya("fajar", azimut=330, elevasi=9)
    puncak = v.TIT["puncak_tiang"]
    v.sobri.taruh(puncak, arah=18)
    v.sobri.pose(v.TANGAN_MULUT, ((0.3, -0.06, 0.02), (0.42, -0.14, 0.3)))
    v.HIDUP["pak_sobri"].terapkan(f, geleng=0, angguk=-18, ekspresi=v.KOKOK)
    v.sobri.wajah(Ekspresi(alis_naik=1.0, buka_mata=0.15, buka_mulut=1.0, mulut_o=1.0, lebar_mulut=1.15,
                           pipi_merah=1.0, keringat=0.6))
    # Si Jago tidur di atas kepala Pak Sobri
    bpy.context.view_layer.update()
    kepala = v.sobri.kepala_obj.matrix_world.translation.copy()
    v.jago.taruh(kepala + Vector((0.0, 0.05, v.sobri.r.besar_kepala * 0.86)), arah=118).gaya(f, tidur=True)
    v.kamera((1.0, -5.8, 2.2), (-1.05, -1.7, 3.35), lensa=30, fokus=puncak + Vector((0, 0, 1.4)), f_stop=4.0)
    v.desa.angin(f, 0.25)
    sc = bpy.context.scene
    rd.simpan(os.path.join(folder, "penuh.png"))
    # pass kedua: hanya tokoh, latar transparan
    tokoh = set()
    for akar in (v.sobri.akar, v.jago.akar):
        tokoh.add(akar)
        tokoh.update(akar.children_recursive)
    for o in bpy.data.objects:
        if o.type in ("MESH", "CURVE", "FONT") and o not in tokoh:
            o.hide_render = True
    sc.render.film_transparent = True
    sc.cycles.samples = 4
    rd.simpan(os.path.join(folder, "tokoh.png"))


def teks(folder, font_path, keluar):
    from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

    img = Image.open(os.path.join(folder, "penuh.png")).convert("RGBA")
    tk = Image.open(os.path.join(folder, "tokoh.png")).convert("RGBA")
    W, H = img.size
    a = tk.split()[3].point(lambda x: 255 if x > 40 else 0)
    tebal = max(3, W // 180)
    luar = a.filter(ImageFilter.MaxFilter(tebal * 2 + 1))
    tepi = ImageChops.subtract(luar, a)
    cahaya = luar.filter(ImageFilter.GaussianBlur(tebal * 3))
    lap = Image.new("RGBA", (W, H), (255, 255, 255, 0))
    lap.putalpha(cahaya.point(lambda x: int(x * 0.55)))
    img = Image.alpha_composite(img, lap)
    putih = Image.new("RGBA", (W, H), (255, 255, 255, 0))
    putih.putalpha(tepi)
    img = Image.alpha_composite(img, putih)
    img = Image.alpha_composite(img, Image.composite(tk, Image.new("RGBA", (W, H), (0, 0, 0, 0)), a))

    d = ImageDraw.Draw(img)
    baris = [("AYAM JAGO", 0.115), ("KESIANGAN!", 0.125)]
    y = int(H * 0.045)
    for teks_, uk in baris:
        f = ImageFont.truetype(font_path, int(W * uk))
        w = d.textlength(teks_, font=f)
        x = (W - w) / 2
        bayang = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        db = ImageDraw.Draw(bayang)
        db.text((x + W * 0.008, y + W * 0.01), teks_, font=f, fill=(30, 16, 10, 200))
        img = Image.alpha_composite(img, bayang.filter(ImageFilter.GaussianBlur(W * 0.006)))
        d = ImageDraw.Draw(img)
        warna = (255, 236, 170) if teks_.startswith("AYAM") else (255, 200, 60)
        d.text((x, y), teks_, font=f, fill=warna, stroke_width=max(4, W // 160), stroke_fill=(60, 26, 14))
        y += int(W * uk * 1.15)
    fk = ImageFont.truetype(font_path, int(W * 0.055))
    sub = "gara-gara nonton bola"
    w = d.textlength(sub, font=fk)
    d.text(((W - w) / 2, y + W * 0.01), sub, font=fk, fill=(255, 255, 255), stroke_width=max(3, W // 220),
           stroke_fill=(50, 24, 14))
    img.convert("RGB").save(keluar)
    print("sampul", keluar, img.size)


if __name__ == "__main__":
    if "--render" in sys.argv:
        sys.path.insert(0, os.path.join(HERE, "..", ".."))
        render(sys.argv[sys.argv.index("--render") + 1])
    elif "--teks" in sys.argv:
        i = sys.argv.index("--teks")
        teks(sys.argv[i + 1], sys.argv[i + 2], sys.argv[i + 3])
