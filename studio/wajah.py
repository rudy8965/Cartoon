"""Gambar wajah stickman sebagai tekstur (PIL), lalu ditempel di depan kepala bola.

Wajah selalu digambar lengkap: alis, kelopak, bola mata dengan iris dan kilau,
hidung, mulut dengan gigi dan lidah, pipi, keriput sesuai usia. Tidak pernah
oval putih kosong.

Koordinat tekstur: (0,0) kiri atas, pusat 0.5,0.5 = titik tengah depan kepala
(diproyeksikan lurus dari depan, jadi tepi kiri/kanan tekstur = tepi kepala).
"""
from __future__ import annotations

import math
import os
from dataclasses import dataclass, field

from PIL import Image, ImageDraw, ImageFilter

UKURAN = 1024        # ukuran tekstur akhir
SS = 2               # supersampling agar garis halus

GARIS = (38, 26, 22, 255)
PUTIH_MATA = (250, 248, 240, 255)


@dataclass
class Ekspresi:
    """Parameter wajah. Semua nilai 0..1 kecuali disebut lain."""
    alis_marah: float = 0.0      # ujung dalam alis turun
    alis_sedih: float = 0.0      # ujung dalam alis naik
    alis_naik: float = 0.0       # kedua alis naik (kaget)
    buka_mata: float = 1.0       # 1 = terbuka biasa, 0 = terpejam
    mata_lebar: float = 0.0      # mata membelalak (kaget/takut)
    lirik: tuple = (0.0, 0.0)    # arah pupil (-1..1, -1..1) kiri/kanan, atas/bawah
    senyum: float = 0.0          # -1 cemberut .. 1 senyum lebar
    buka_mulut: float = 0.0      # 0 tertutup .. 1 terbuka lebar
    lebar_mulut: float = 1.0     # pengali lebar mulut
    mulut_o: float = 0.0         # bentuk "O" (kaget)
    gigi_rapat: float = 0.0      # marah: gigi terlihat dan dirapatkan
    pipi_merah: float = 0.0
    keringat: float = 0.0


EKSPRESI = {
    "netral": Ekspresi(),
    "senang": Ekspresi(senyum=0.9, buka_mulut=0.35, pipi_merah=0.6, alis_naik=0.15),
    "tertawa": Ekspresi(senyum=1.0, buka_mulut=0.8, buka_mata=0.35, pipi_merah=0.8, alis_naik=0.2),
    "marah": Ekspresi(alis_marah=1.0, senyum=-0.5, buka_mulut=0.55, gigi_rapat=1.0, buka_mata=0.8),
    "kaget": Ekspresi(alis_naik=1.0, mata_lebar=1.0, buka_mulut=0.7, mulut_o=1.0),
    "sedih": Ekspresi(alis_sedih=1.0, senyum=-0.7, buka_mata=0.75, lirik=(0, 0.5)),
    "takut": Ekspresi(alis_sedih=0.8, alis_naik=0.5, mata_lebar=0.7, senyum=-0.4,
                      buka_mulut=0.35, lebar_mulut=1.2, keringat=1.0),
    "curiga": Ekspresi(alis_marah=0.5, buka_mata=0.45, lirik=(0.8, 0), senyum=-0.15, lebar_mulut=0.7),
    "bicara": Ekspresi(buka_mulut=0.45, senyum=0.2),
}


@dataclass
class Rupa:
    """Ciri wajah tetap milik satu tokoh."""
    kulit: tuple = (246, 226, 206)
    iris: tuple = (92, 58, 36)
    usia: float = 0.0            # 0 muda .. 1 tua (keriput, kantung mata)
    kumis: float = 0.0           # 0 tanpa .. 1 tebal
    janggut_tipis: float = 0.0   # bintik cambang
    tahi_lalat: tuple | None = None   # (x, y) dalam 0..1
    alis_tebal: float = 1.0
    mata_besar: float = 1.0
    jarak_mata: float = 1.0
    hidung: str = "bulat"        # bulat / mancung / pesek
    bekas_luka: bool = False
    bulu_mata: bool = False
    gigi_ompong: bool = False


SKALA = 1.45   # wajah diperbesar dari titik tengah agar terbaca jelas di kepala bola


def _p(x, y):
    """Ubah koordinat 0..1 ke piksel supersample (diskalakan dari tengah)."""
    x = 0.5 + (x - 0.5) * SKALA
    y = 0.5 + (y - 0.5) * SKALA
    return (x * UKURAN * SS, y * UKURAN * SS)


def _w(v):
    return max(1, int(v * SKALA * UKURAN * SS))


def _kurva(d: ImageDraw.ImageDraw, titik, lebar, warna=GARIS, n=24):
    """Garis lengkung bezier kuadrat/kubik dengan ujung bulat."""
    if len(titik) == 3:
        (x0, y0), (x1, y1), (x2, y2) = titik
        pts = []
        for i in range(n + 1):
            t = i / n
            x = (1 - t) ** 2 * x0 + 2 * (1 - t) * t * x1 + t * t * x2
            y = (1 - t) ** 2 * y0 + 2 * (1 - t) * t * y1 + t * t * y2
            pts.append(_p(x, y))
    else:
        (x0, y0), (x1, y1), (x2, y2), (x3, y3) = titik
        pts = []
        for i in range(n + 1):
            t = i / n
            a, b, c, e = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t * t, t ** 3
            pts.append(_p(a * x0 + b * x1 + c * x2 + e * x3, a * y0 + b * y1 + c * y2 + e * y3))
    w = _w(lebar)
    d.line(pts, fill=warna, width=w, joint="curve")
    r = w / 2
    for q in (pts[0], pts[-1]):
        d.ellipse((q[0] - r, q[1] - r, q[0] + r, q[1] + r), fill=warna)


def _alis(d, cx, cy, sisi, e: Ekspresi, r: Rupa):
    """sisi: -1 kiri gambar (mata kanan tokoh), +1 kanan gambar."""
    lebar = 0.11
    naik = -0.035 * e.alis_naik
    dalam_y = cy + naik + 0.05 * e.alis_marah - 0.028 * e.alis_sedih
    luar_y = cy + naik - 0.025 * e.alis_marah + 0.018 * e.alis_sedih
    x_dalam = cx - sisi * lebar * 0.45
    x_luar = cx + sisi * lebar * 0.55
    tengah = ((x_dalam + x_luar) / 2, min(dalam_y, luar_y) - 0.022)
    tebal = 0.022 * r.alis_tebal
    # alis = beberapa garis bertumpuk agar terlihat seperti bulu
    for k, off in enumerate((-0.004, 0.0, 0.004)):
        _kurva(d, [(x_dalam, dalam_y + off), (tengah[0], tengah[1] + off), (x_luar, luar_y + off)],
               tebal * (1.0 - 0.25 * abs(k - 1)))


def _mata(d, cx, cy, sisi, e: Ekspresi, r: Rupa, kulit):
    rx = 0.058 * r.mata_besar * (1 + 0.12 * e.mata_lebar)
    ry = 0.07 * r.mata_besar * (1 + 0.28 * e.mata_lebar)
    buka = max(0.0, min(1.0, e.buka_mata))
    kotak = (*_p(cx - rx, cy - ry), *_p(cx + rx, cy + ry))
    if buka < 0.08:
        # terpejam: garis lengkung saja + bulu mata
        _kurva(d, [(cx - rx, cy), (cx, cy + ry * 0.45), (cx + rx, cy)], 0.012)
        return
    # bola mata putih
    d.ellipse(kotak, fill=PUTIH_MATA)
    # iris + pupil
    lx, ly = e.lirik
    ix = cx + lx * rx * 0.42
    iy = cy + ly * ry * 0.35 + 0.006
    ir = rx * (0.62 - 0.12 * e.mata_lebar)
    d.ellipse((*_p(ix - ir, iy - ir * 1.12), *_p(ix + ir, iy + ir * 1.12)), fill=(*r.iris, 255))
    # cincin iris lebih gelap
    d.ellipse((*_p(ix - ir, iy - ir * 1.12), *_p(ix + ir, iy + ir * 1.12)),
              outline=(max(0, r.iris[0] - 50), max(0, r.iris[1] - 40), max(0, r.iris[2] - 30), 255),
              width=_w(0.006))
    pr = ir * (0.5 - 0.15 * e.mata_lebar)
    d.ellipse((*_p(ix - pr, iy - pr), *_p(ix + pr, iy + pr)), fill=(16, 12, 12, 255))
    # kilau
    kr = ir * 0.28
    d.ellipse((*_p(ix - ir * 0.35 - kr, iy - ir * 0.45 - kr), *_p(ix - ir * 0.35 + kr, iy - ir * 0.45 + kr)),
              fill=(255, 255, 255, 255))
    kr2 = ir * 0.12
    d.ellipse((*_p(ix + ir * 0.35 - kr2, iy + ir * 0.3 - kr2), *_p(ix + ir * 0.35 + kr2, iy + ir * 0.3 + kr2)),
              fill=(255, 255, 255, 230))
    # kelopak atas menutup sesuai "buka" dan marah (miring ke dalam)
    tutup = (1 - buka) * 2 * ry
    miring = 0.03 * e.alis_marah - 0.02 * e.alis_sedih
    y_dalam = cy - ry + tutup + (miring if True else 0)
    y_luar = cy - ry + tutup - miring * 0.3
    x_dalam = cx - sisi * rx * 1.15
    x_luar = cx + sisi * rx * 1.15
    poli = [_p(x_dalam, cy - ry - 0.03), _p(x_luar, cy - ry - 0.03), _p(x_luar, y_luar), _p(x_dalam, y_dalam)]
    lapis = Image.new("L", d.im.size if hasattr(d, "im") else (UKURAN * SS, UKURAN * SS), 0)
    ImageDraw.Draw(lapis).polygon(poli, fill=255)
    mask_mata = Image.new("L", lapis.size, 0)
    ImageDraw.Draw(mask_mata).ellipse(kotak, fill=255)
    from PIL import ImageChops
    m = ImageChops.multiply(lapis, mask_mata)
    d._kulit_tempel.append((m, kulit))
    # garis kelopak bawah (kelopak atas digambar setelah kulit kelopak ditempel)
    _kurva(d, [(cx - rx * 0.9, cy + ry * 0.35), (cx, cy + ry * 1.12), (cx + rx * 0.9, cy + ry * 0.35)], 0.006)
    if r.bulu_mata:
        for k in range(3):
            bx = cx + sisi * rx * (0.55 + 0.22 * k)
            by = cy - ry * (0.75 - 0.2 * k) + tutup * 0.8
            _kurva(d, [(bx, by), (bx + sisi * 0.018, by - 0.012), (bx + sisi * 0.03, by - 0.02)], 0.006)
    # kantung mata / keriput usia
    if r.usia > 0:
        _kurva(d, [(cx - rx * 0.8, cy + ry * 1.35), (cx, cy + ry * 1.75), (cx + rx * 0.8, cy + ry * 1.35)],
               0.004 + 0.003 * r.usia, (110, 80, 66, int(150 + 90 * r.usia)))
        for k in range(int(1 + 2 * r.usia)):
            ox = cx + sisi * (rx * 1.25 + 0.006 * k)
            oy = cy - 0.01 + 0.018 * k
            _kurva(d, [(ox, oy), (ox + sisi * 0.02, oy - 0.006 + 0.008 * k), (ox + sisi * 0.04, oy - 0.01 + 0.014 * k)],
                   0.004, (110, 80, 66, 200))


def _mulut(d, cx, cy, e: Ekspresi, r: Rupa):
    lebar = 0.1 * e.lebar_mulut * (1 + 0.35 * max(0, e.senyum)) * (1 - 0.45 * e.mulut_o)
    buka = e.buka_mulut * (0.15 + 0.03 * e.mulut_o)
    lengkung = -0.04 * e.senyum           # negatif = sudut naik (senyum)
    kiri = (cx - lebar, cy + lengkung)
    kanan = (cx + lebar, cy + lengkung)
    if buka < 0.01:
        _kurva(d, [kiri, (cx, cy - lengkung * 0.6 + 0.012 * max(0, e.senyum)), kanan], 0.012)
        # lekuk sudut mulut
        for s, ujung in ((-1, kiri), (1, kanan)):
            _kurva(d, [(ujung[0] + s * 0.006, ujung[1] - 0.012), (ujung[0] + s * 0.012, ujung[1]),
                       (ujung[0] + s * 0.004, ujung[1] + 0.01)], 0.005)
        return
    atas = cy - buka * (0.25 + 0.2 * e.mulut_o) + max(0, -lengkung) * 0.3
    bawah = cy + buka * (0.75 + 0.3 * e.mulut_o) + max(0, e.senyum) * 0.02
    n = 40
    pts = []
    for i in range(n + 1):  # bibir atas
        t = i / n
        x = kiri[0] + (kanan[0] - kiri[0]) * t
        y = (1 - t) ** 2 * kiri[1] + 2 * (1 - t) * t * (atas - lengkung * 0.4 - 0.01 * e.gigi_rapat) + t * t * kanan[1]
        pts.append(_p(x, y))
    for i in range(n + 1):  # bibir bawah
        t = i / n
        x = kanan[0] + (kiri[0] - kanan[0]) * t
        y = (1 - t) ** 2 * kanan[1] + 2 * (1 - t) * t * (bawah + 0.02 * e.mulut_o) + t * t * kiri[1]
        pts.append(_p(x, y))
    dalam = (92, 30, 34, 255)
    d.polygon(pts, fill=dalam)
    # lidah dan gigi dipotong mengikuti bentuk mulut
    mask = Image.new("L", (UKURAN * SS, UKURAN * SS), 0)
    ImageDraw.Draw(mask).polygon(pts, fill=255)
    isi = Image.new("RGBA", mask.size, (0, 0, 0, 0))
    di = ImageDraw.Draw(isi)
    tinggi = bawah - atas
    di.ellipse((*_p(cx - lebar * 0.6, bawah - tinggi * 0.45), *_p(cx + lebar * 0.6, bawah + tinggi * 0.4)),
               fill=(206, 92, 96, 255))
    gigi_h = tinggi * (0.28 + 0.3 * e.gigi_rapat)
    di.rectangle((*_p(cx - lebar, atas - 0.03), *_p(cx + lebar, atas + gigi_h)), fill=(252, 250, 238, 255))
    if e.gigi_rapat > 0.5:
        di.rectangle((*_p(cx - lebar, bawah - gigi_h * 0.9), *_p(cx + lebar, bawah + 0.03)), fill=(248, 246, 232, 255))
        y_tengah = (atas + gigi_h + bawah - gigi_h * 0.9) / 2
        di.line([_p(cx - lebar, y_tengah), _p(cx + lebar, y_tengah)], fill=(60, 30, 30, 255), width=_w(0.004))
    # garis antar gigi
    for k in range(-3, 4):
        gx = cx + k * lebar * 0.27
        di.line([_p(gx, atas - 0.01), _p(gx, atas + gigi_h)], fill=(180, 170, 150, 255), width=_w(0.003))
    if r.gigi_ompong:
        di.rectangle((*_p(cx + lebar * 0.1, atas - 0.01), *_p(cx + lebar * 0.35, atas + gigi_h)), fill=dalam)
    d._lapisan.append((isi, mask))
    d.line(pts + [pts[0]], fill=GARIS, width=_w(0.011), joint="curve")


def _hidung(d, cx, cy, r: Rupa):
    if r.hidung == "mancung":
        _kurva(d, [(cx - 0.006, cy - 0.07), (cx - 0.024, cy - 0.01), (cx - 0.012, cy + 0.012)], 0.009)
        _kurva(d, [(cx - 0.03, cy + 0.006), (cx, cy + 0.022), (cx + 0.026, cy + 0.006)], 0.008)
    elif r.hidung == "pesek":
        _kurva(d, [(cx - 0.032, cy), (cx - 0.02, cy + 0.02), (cx, cy + 0.016)], 0.008)
        _kurva(d, [(cx + 0.032, cy), (cx + 0.02, cy + 0.02), (cx, cy + 0.016)], 0.008)
    else:
        _kurva(d, [(cx - 0.022, cy - 0.02), (cx - 0.034, cy + 0.012), (cx - 0.008, cy + 0.018)], 0.009)
        _kurva(d, [(cx + 0.01, cy + 0.018), (cx + 0.03, cy + 0.014), (cx + 0.02, cy - 0.01)], 0.008)
    # lubang hidung kecil
    for s in (-1, 1):
        x = cx + s * 0.012
        d.ellipse((*_p(x - 0.005, cy + 0.006), *_p(x + 0.005, cy + 0.013)), fill=(70, 40, 34, 220))


def gambar_wajah(rupa: Rupa, ekspresi: Ekspresi | str = "netral") -> Image.Image:
    """Kembalikan tekstur RGBA (UKURAN x UKURAN). Area transparan = warna kulit kepala."""
    e = EKSPRESI[ekspresi] if isinstance(ekspresi, str) else ekspresi
    S = UKURAN * SS
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d._kulit_tempel = []
    d._lapisan = []
    kulit = (*rupa.kulit, 255)

    gelap = tuple(max(0, int(c * 0.78)) for c in rupa.kulit)
    # pipi kemerahan (lembut, diburamkan)
    pipi = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    dp = ImageDraw.Draw(pipi)
    a = int(40 + 110 * e.pipi_merah)
    for s in (-1, 1):
        x = 0.5 + s * 0.2
        dp.ellipse((*_p(x - 0.06, 0.56), *_p(x + 0.06, 0.62)), fill=(232, 120, 110, a))
    pipi = pipi.filter(ImageFilter.GaussianBlur(_w(0.02)))
    img.alpha_composite(pipi)

    jm = 0.135 * rupa.jarak_mata
    ym = 0.47
    for s in (-1, 1):
        _mata(d, 0.5 + s * jm, ym, s, e, rupa, kulit)
    # tempel kelopak (kulit) di atas bola mata
    for m, warna in d._kulit_tempel:
        img.paste(Image.new("RGBA", (S, S), warna), (0, 0), m)
    d = ImageDraw.Draw(img)
    d._kulit_tempel = []
    d._lapisan = []
    # gambar ulang garis kelopak di atas tempelan (panggil ulang, lalu buang tempelan baru)
    for s in (-1, 1):
        cx = 0.5 + s * jm
        rx = 0.058 * rupa.mata_besar * (1 + 0.12 * e.mata_lebar)
        ry = 0.07 * rupa.mata_besar * (1 + 0.28 * e.mata_lebar)
        if e.buka_mata >= 0.08:
            tutup = (1 - e.buka_mata) * 2 * ry
            miring = 0.03 * e.alis_marah - 0.02 * e.alis_sedih
            x_dalam = cx - s * rx * 1.02
            x_luar = cx + s * rx * 1.02
            y_dalam = ym - ry + tutup + miring
            y_luar = ym - ry + tutup - miring * 0.3
            if tutup > 0.002 or abs(miring) > 0.002:
                _kurva(d, [(x_dalam, max(y_dalam, ym - ry * 0.95)), (cx, (y_dalam + y_luar) / 2 - 0.004),
                           (x_luar, max(y_luar, ym - ry * 0.95))], 0.014)
            _kurva(d, [(cx - rx * 1.05, ym + 0.004), (cx - rx * 0.6, ym - ry * 1.15),
                       (cx + rx * 0.6, ym - ry * 1.15), (cx + rx * 1.05, ym + 0.004)], 0.013)
        _alis(d, cx, ym - 0.115, s, e, rupa)

    _hidung(d, 0.5, 0.585, rupa)
    _mulut(d, 0.5, 0.69, e, rupa)
    for isi, mask in d._lapisan:
        img.paste(isi, (0, 0), Image.composite(isi.split()[3], Image.new("L", mask.size, 0), mask))
    d = ImageDraw.Draw(img)
    # gambar ulang garis bibir setelah isi mulut
    if e.buka_mulut >= 0.01:
        pass

    if rupa.kumis > 0:
        t = 0.012 + 0.02 * rupa.kumis
        for s in (-1, 1):
            _kurva(d, [(0.5 + s * 0.006, 0.635), (0.5 + s * 0.05, 0.628), (0.5 + s * 0.1, 0.655 + 0.01 * rupa.kumis)],
                   t, (52, 40, 34, 255))
    if rupa.janggut_tipis > 0:
        import random
        rnd = random.Random(7)
        for _ in range(int(260 * rupa.janggut_tipis)):
            ang = rnd.uniform(0.15 * math.pi, 0.85 * math.pi)
            rad = rnd.uniform(0.26, 0.37)
            x = 0.5 + math.cos(ang) * rad * 0.95
            y = 0.5 + math.sin(ang) * rad * 0.82
            if y < 0.62:
                continue
            rr = 0.0025
            d.ellipse((*_p(x - rr, y - rr), *_p(x + rr, y + rr)), fill=(80, 64, 58, 150))
    if rupa.usia > 0:
        wk = (118, 86, 70, int(120 + 110 * rupa.usia))
        # garis dahi
        for k in range(int(1 + 2.5 * rupa.usia)):
            y = 0.25 + 0.03 * k
            _kurva(d, [(0.36, y + 0.008), (0.5, y - 0.01), (0.64, y + 0.008)], 0.005, wk)
        # garis senyum (nasolabial)
        for s in (-1, 1):
            _kurva(d, [(0.5 + s * 0.06, 0.6), (0.5 + s * 0.11, 0.65), (0.5 + s * 0.1, 0.72)], 0.006, wk)
    if rupa.tahi_lalat:
        x, y = rupa.tahi_lalat
        d.ellipse((*_p(x - 0.007, y - 0.007), *_p(x + 0.007, y + 0.007)), fill=(70, 46, 38, 255))
    if rupa.bekas_luka:
        _kurva(d, [(0.6, 0.38), (0.63, 0.44), (0.66, 0.5)], 0.006, (150, 80, 76, 230))
        for k in range(3):
            y = 0.4 + k * 0.035
            _kurva(d, [(0.6 + k * 0.016, y + 0.01), (0.625 + k * 0.016, y), (0.65 + k * 0.016, y - 0.01)],
                   0.004, (150, 80, 76, 230))
    if e.keringat > 0:
        for x, y, s in ((0.74, 0.33, 1.0), (0.28, 0.38, 0.7)):
            r = 0.018 * s
            d.polygon([_p(x, y - r * 2.2), _p(x - r, y), _p(x + r, y)], fill=(170, 214, 240, 230))
            d.ellipse((*_p(x - r, y - r), *_p(x + r, y + r)), fill=(170, 214, 240, 230))
            d.ellipse((*_p(x - r * 0.4, y - r * 0.6), *_p(x - r * 0.05, y - r * 0.2)), fill=(255, 255, 255, 240))

    return img.resize((UKURAN, UKURAN), Image.LANCZOS)


def simpan_wajah(rupa: Rupa, ekspresi, path: str) -> str:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    gambar_wajah(rupa, ekspresi).save(path)
    return path
