"""Sampul (thumbnail) "Es Teh Gelas Terakhir": ilustrasi khusus, bukan potongan video.

Pak Harun di tengah mengangkat gelas es teh terakhir dengan bangga, Pak Darto dan Dinda melongo
di kiri-kanan, Mbak Sri tertawa di balik gerobak. Judul font Special Elite, tokoh bergaris tepi
putih tipis yang bercahaya.

1) python -I video/es_teh/sampul.py --render keluar/      -> penuh.png + tokoh.png (topeng tokoh)
2) python -I video/es_teh/sampul.py --teks keluar/ SpecialElite-Regular.ttf video/es_teh/sampul.png
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def render(keluar):
    sys.argv = [sys.argv[0]]
    sys.path.insert(0, HERE)
    import bpy
    from mathutils import Vector
    import video as V
    from studio import render as R

    os.makedirs(keluar, exist_ok=True)
    f = 700
    V.atur_frame(f)
    V.sembunyi_obj(V.koran, V.peci_tangan, V.kipas, V.ember)
    V.taruh_obj(V.sepeda, (-1.0, 0.6, 0), (0, 0, math.radians(-60)))
    # pose sampul
    V.harun.taruh((-0.1, 1.2, 0), 0)
    V.kaki_lurus(V.harun)
    V.harun.lengan("kanan", 165, 12, 10)
    V.harun.lengan("kiri", 40, 35, 80)
    V.harun.kepala(0, -12, 6)
    V.wajah("harun", "segar")
    V.darto.taruh((-0.68, 1.85, 0), 25)
    V.darto.lengan("kiri", 60, 30, 40)
    V.darto.lengan("kanan", 20, 20, 30)
    V.darto.kepala(-20, -15, 0)
    V.wajah("darto", "kaget")
    V.dinda.taruh((0.42, 1.0, 0), -30)
    V.dinda.lengan("kanan", 70, 30, 40)
    V.dinda.lengan("kiri", 20, 20, 30)
    V.dinda.kepala(25, -15, 0)
    V.wajah("dinda", "kaget")
    V.sri.taruh((1.3, 2.0, 0), -90)
    V.sri.lengan("kiri", 40, 30, 110)
    V.sri.lengan("kanan", 40, 30, 100)
    V.sri.kepala(0, -10, 6)
    V.wajah("sri", "tawa")
    if V.PECI_KEPALA:
        V.PECI_KEPALA.hide_render = False
    bpy.context.view_layer.update()
    V.di_tangan(V.harun, "kanan", V.gelas, (0, 0, 0.0), (0, 0, 0))
    V.gelas.scale = (1.9, 1.9, 1.9)
    V.kamera((0.0, -1.55, 1.05), (0.1, 2.0, 1.62), 22)
    V.tebal_garis_kepala()
    sc = bpy.context.scene
    R.simpan(os.path.join(keluar, "penuh.png"))
    # topeng tokoh: hanya tokoh dan gelas, latar transparan
    simpan = {}
    milik = set()
    for k, t in V.TOKOH.items():
        if k == "sri":   # Mbak Sri sebagian tertutup gerobak: tanpa garis putih
            continue
        milik.add(t.akar)
        milik.update(t.akar.children_recursive)
    milik.add(V.gelas)
    milik.update(V.gelas.children_recursive)
    for o in bpy.data.objects:
        if o.type in ("MESH", "CURVE") and o not in milik:
            simpan[o.name] = o.hide_render
            o.hide_render = True
    sc.render.film_transparent = True
    sc.render.use_freestyle = False
    sc.render.image_settings.color_mode = "RGBA"
    R.simpan(os.path.join(keluar, "tokoh.png"))


def teks(keluar, font, tujuan):
    from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops
    penuh = Image.open(os.path.join(keluar, "penuh.png")).convert("RGB")
    topeng = Image.open(os.path.join(keluar, "tokoh.png")).split()[-1]
    W, H = penuh.size
    s = W / 1080
    # garis tepi putih tipis di sekeliling tokoh + cahaya lembut
    lebar = topeng.filter(ImageFilter.MaxFilter(int(9 * s) | 1))
    tepi = ImageChops.subtract(lebar, topeng)
    cahaya = lebar.filter(ImageFilter.MaxFilter(int(13 * s) | 1)).filter(ImageFilter.GaussianBlur(14 * s))
    hasil = penuh.copy()
    putih = Image.new("RGB", (W, H), (255, 255, 255))
    hangat = Image.new("RGB", (W, H), (255, 246, 214))
    hasil = Image.composite(hangat, hasil, cahaya.point(lambda v: int(v * 0.55)))
    hasil.paste(penuh, (0, 0), topeng)
    hasil = Image.composite(putih, hasil, tepi)
    # gelap halus di atas dan bawah supaya judul terbaca
    grad = Image.new("L", (1, H))
    for y in range(H):
        t = y / H
        grad.putpixel((0, y), int(170 * max(0.0, 1 - t / 0.3) ** 1.6 + 150 * max(0.0, (t - 0.8) / 0.2) ** 1.6))
    hasil = Image.composite(Image.new("RGB", (W, H), (20, 12, 8)), hasil, grad.resize((W, H)))
    d = ImageDraw.Draw(hasil)

    def tulis(txt, y, ukuran, warna):
        f = ImageFont.truetype(font, int(ukuran * s))
        tw = d.textlength(txt, font=f)
        d.text(((W - tw) / 2, y), txt, font=f, fill=warna, stroke_width=int(7 * s), stroke_fill=(22, 14, 10))

    tulis("ES TEH", 70 * s, 190, (255, 214, 70))
    tulis("GELAS TERAKHIR", 270 * s, 112, (255, 250, 240))
    tulis("Siapa yang dapat?", H - 170 * s, 72, (255, 250, 240))
    hasil.save(tujuan)
    print(tujuan)


if __name__ == "__main__":
    if sys.argv[1] == "--render":
        render(os.path.abspath(sys.argv[2]))
    else:
        teks(os.path.abspath(sys.argv[2]), sys.argv[3], sys.argv[4])
