"""Wajah datar gaya kartun untuk koleksi tokoh (digambar dengan PIL, dipasang di depan kepala).

Ciri: kepala putih rata, mata kecil berkelopak tebal (setengah terpejam, tenang),
alis pendek tebal, mulut kecil. Variasi per tokoh: jenis mata, alis, mulut, kumis,
janggut, keriput, kacamata, bulu mata, pipi merah, tahi lalat, plester.
Tidak pernah oval kosong.
"""
from __future__ import annotations

import math
import os
import tempfile
from dataclasses import dataclass

from PIL import Image, ImageDraw

UK = 1024          # ukuran tekstur akhir
SS = 2             # gambar 2x lalu diperkecil (halus)
GARIS = (30, 22, 20, 255)
FOLDER = os.environ.get("FOLDER_WAJAH_KOLEKSI", os.path.join(tempfile.gettempdir(), "wajah_koleksi"))


@dataclass
class Muka:
    mata: str = "kelopak"       # kelopak, bulat, senyum, sipit, lebar, sayu, tajam
    alis: str = "datar"         # datar, naik, marah, tebal, tipis, sedih
    mulut: str = "datar"        # datar, senyum, lebar, o, cemberut, gigi, miring
    kumis: str | None = None    # tipis, tebal, lele, uban
    janggut: str | None = None  # tipis, dagu, lebat
    usia: float = 0.0           # 0..1 keriput
    kacamata: str | None = None  # bulat, kotak, hitam
    bulu_mata: bool = False
    pipi: bool = False
    tahi_lalat: tuple | None = None
    plester: bool = False
    jarak_mata: float = 1.0
    tinggi_mata: float = 0.0     # geser naik(+)/turun(-)
    warna_garis: tuple = GARIS
    uban: bool = False


def _p(x, y):
    """Koordinat 0..1 ke piksel kanvas besar."""
    S = UK * SS
    return (x * S, y * S)


def _w(t):
    return max(1, int(t * UK * SS))


def _kurva(d, titik, tebal, warna, n=24):
    """Kurva Bezier kuadrat/kubik halus lewat titik kendali, ujung bulat."""
    if len(titik) == 2:
        pts = titik
    else:
        pts = []
        for i in range(n + 1):
            t = i / n
            q = list(titik)
            while len(q) > 1:
                q = [((1 - t) * a[0] + t * b[0], (1 - t) * a[1] + t * b[1]) for a, b in zip(q, q[1:])]
            pts.append(q[0])
    px = [_p(*a) for a in pts]
    w = _w(tebal)
    d.line(px, fill=warna, width=w, joint="curve")
    r = w / 2
    for a in (px[0], px[-1]):
        d.ellipse((a[0] - r, a[1] - r, a[0] + r, a[1] + r), fill=warna)


def _elips(d, cx, cy, rx, ry, **kw):
    d.ellipse((*_p(cx - rx, cy - ry), *_p(cx + rx, cy + ry)), **kw)


def _mata(d, img, cx, cy, s, m: Muka):
    G = m.warna_garis
    j = m.mata
    if j == "senyum":
        _kurva(d, [(cx - 0.045, cy + 0.012), (cx, cy - 0.03), (cx + 0.045, cy + 0.012)], 0.016, G)
        return
    if j == "sipit":
        _kurva(d, [(cx - 0.045, cy), (cx, cy + 0.012), (cx + 0.045, cy)], 0.016, G)
        return
    if j == "bulat":
        _elips(d, cx, cy, 0.024, 0.03, fill=G)
        _elips(d, cx - 0.008, cy - 0.011, 0.007, 0.007, fill=(255, 255, 255, 255))
        return
    if j == "lebar":
        _elips(d, cx, cy, 0.04, 0.046, fill=(255, 255, 255, 255), outline=G, width=_w(0.011))
        _elips(d, cx + s * 0.004, cy + 0.006, 0.017, 0.02, fill=G)
        return
    # mata berkelopak: setengah lingkaran pupil di bawah garis kelopak tebal
    rx, ry = 0.042, 0.03
    if j == "sayu":
        tutup = 0.55
    elif j == "tajam":
        tutup = 0.45
    else:
        tutup = 0.38
    yk = cy - ry + tutup * 2 * ry          # tinggi garis kelopak
    # bola mata putih kecil + pupil
    S = UK * SS
    lap = Image.new("L", (S, S), 0)
    dl = ImageDraw.Draw(lap)
    dl.ellipse((*_p(cx - rx, cy - ry), *_p(cx + rx, cy + ry)), fill=255)
    dl.rectangle((0, 0, S, _p(0, yk)[1]), fill=0)
    putih = Image.new("RGBA", (S, S), (255, 255, 255, 255))
    img.paste(putih, (0, 0), lap)
    pup = Image.new("L", (S, S), 0)
    dp = ImageDraw.Draw(pup)
    pr = 0.024
    dp.ellipse((*_p(cx + s * 0.006 - pr, cy - pr * 0.9), *_p(cx + s * 0.006 + pr, cy + pr * 1.1)), fill=255)
    dp.rectangle((0, 0, S, _p(0, yk)[1]), fill=0)
    from PIL import ImageChops
    pup = ImageChops.multiply(pup, lap)
    img.paste(Image.new("RGBA", (S, S), G), (0, 0), pup)
    # garis bawah tipis bola mata
    d.arc((*_p(cx - rx, cy - ry), *_p(cx + rx, cy + ry)), 20, 160, fill=G, width=_w(0.006))
    # kelopak tebal (sedikit melengkung, ujung luar turun sedikit untuk 'tajam')
    luar = 0.008 if j == "tajam" else -0.002
    _kurva(d, [(cx - s * rx * 1.12, yk + (luar if s < 0 else 0)), (cx, yk - 0.006),
               (cx + s * rx * 1.12, yk + (0 if s < 0 else luar))], 0.017, G)
    if m.bulu_mata:
        bx = cx + s * rx * 1.1
        _kurva(d, [(bx, yk), (bx + s * 0.016, yk - 0.012), (bx + s * 0.026, yk - 0.02)], 0.009, G)
    if m.usia > 0:
        wk = (110, 84, 70, int(110 + 120 * m.usia))
        _kurva(d, [(cx - rx * 0.7, cy + ry * 1.5), (cx, cy + ry * 1.85), (cx + rx * 0.7, cy + ry * 1.5)], 0.005, wk)
        if m.usia > 0.4:
            ox = cx + s * rx * 1.45
            for k in range(2):
                _kurva(d, [(ox, cy - 0.006 + 0.016 * k), (ox + s * 0.02, cy - 0.01 + 0.022 * k)], 0.005, wk)


def _alis(d, cx, cy, s, m: Muka):
    G = (60, 56, 54, 255) if m.uban else m.warna_garis
    j = m.alis
    y = cy - 0.075
    tebal = {"tebal": 0.028, "tipis": 0.011}.get(j, 0.018)
    dalam, luar = (cx - s * 0.045, cx + s * 0.04)
    yd, yl = y, y
    if j == "naik":
        yd, yl = y - 0.008, y - 0.022
    elif j == "marah":
        yd, yl = y + 0.016, y - 0.012
    elif j == "sedih":
        yd, yl = y - 0.014, y + 0.008
    _kurva(d, [(dalam, yd), ((dalam + luar) / 2, min(yd, yl) - 0.006), (luar, yl)], tebal, G)


def _mulut(d, img, m: Muka, my):
    G = m.warna_garis
    j = m.mulut
    if j == "senyum":
        _kurva(d, [(0.455, my - 0.004), (0.5, my + 0.018), (0.545, my - 0.004)], 0.013, G)
    elif j == "lebar":
        d.chord((*_p(0.445, my - 0.03), *_p(0.555, my + 0.035)), 0, 180, fill=(120, 36, 36, 255), outline=G,
                width=_w(0.011))
        d.rectangle((*_p(0.46, my + 0.001), *_p(0.54, my + 0.012)), fill=(255, 255, 255, 255))
    elif j == "o":
        _elips(d, 0.5, my + 0.006, 0.016, 0.02, fill=(110, 34, 34, 255), outline=G, width=_w(0.01))
    elif j == "cemberut":
        _kurva(d, [(0.465, my + 0.01), (0.5, my - 0.006), (0.535, my + 0.01)], 0.012, G)
    elif j == "gigi":
        d.rounded_rectangle((*_p(0.46, my - 0.01), *_p(0.54, my + 0.016)), radius=_w(0.008),
                            fill=(255, 255, 255, 255), outline=G, width=_w(0.009))
        d.line((*_p(0.462, my + 0.003), *_p(0.538, my + 0.003)), fill=G, width=_w(0.005))
    elif j == "miring":
        _kurva(d, [(0.465, my + 0.004), (0.5, my + 0.004), (0.54, my - 0.008)], 0.012, G)
    else:
        _kurva(d, [(0.47, my), (0.5, my + 0.003), (0.53, my)], 0.012, G)


def gambar(m: Muka) -> Image.Image:
    S = UK * SS
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cy = 0.47 - m.tinggi_mata
    dx = 0.115 * m.jarak_mata
    for s in (-1, 1):
        _mata(d, img, 0.5 + s * dx, cy, s, m)
        d = ImageDraw.Draw(img)
        _alis(d, 0.5 + s * dx, cy, s, m)
    my = cy + 0.13
    G = m.warna_garis
    # hidung kecil: lengkung pendek
    _kurva(d, [(0.49, cy + 0.06), (0.502, cy + 0.072), (0.512, cy + 0.064)], 0.008, (90, 70, 62, 255))
    if m.pipi:
        for s in (-1, 1):
            _elips(d, 0.5 + s * 0.16, cy + 0.075, 0.032, 0.018, fill=(250, 160, 150, 150))
    if m.janggut == "lebat":
        d.chord((*_p(0.36, my - 0.09), *_p(0.64, my + 0.11)), 0, 180, fill=G)
        _elips(d, 0.5, my + 0.004, 0.06, 0.03, fill=(250, 247, 240, 255))
    elif m.janggut == "dagu":
        d.chord((*_p(0.46, my + 0.01), *_p(0.54, my + 0.08)), 0, 180, fill=G)
    elif m.janggut == "tipis":
        for k in range(36):
            a = math.pi * (0.1 + 0.8 * k / 35)
            x = 0.5 + 0.12 * math.cos(a)
            y = my + 0.02 + 0.06 * math.sin(a)
            _elips(d, x, y, 0.004, 0.004, fill=(70, 60, 56, 200))
    _mulut(d, img, m, my)
    kum = (232, 228, 222, 255) if m.uban else G
    if m.kumis == "tipis":
        _kurva(d, [(0.455, my - 0.018), (0.5, my - 0.03), (0.545, my - 0.018)], 0.012, kum)
    elif m.kumis in ("tebal", "uban"):
        if m.kumis == "uban":
            kum = (232, 228, 222, 255)
        d.chord((*_p(0.43, my - 0.06), *_p(0.57, my + 0.004)), 180, 360, fill=kum,
                outline=G if kum[0] > 200 else None, width=_w(0.006))
    elif m.kumis == "lele":
        _kurva(d, [(0.5, my - 0.026), (0.44, my - 0.03), (0.41, my - 0.004)], 0.011, kum)
        _kurva(d, [(0.5, my - 0.026), (0.56, my - 0.03), (0.59, my - 0.004)], 0.011, kum)
    if m.tahi_lalat:
        _elips(d, m.tahi_lalat[0], m.tahi_lalat[1], 0.007, 0.007, fill=(50, 36, 30, 255))
    if m.plester:
        x, y = 0.63, cy + 0.07
        d.polygon([_p(x - 0.04, y - 0.006), _p(x + 0.03, y - 0.03), _p(x + 0.04, y - 0.006), _p(x - 0.03, y + 0.018)],
                  fill=(236, 196, 150, 255), outline=G)
    if m.kacamata:
        for s in (-1, 1):
            cx = 0.5 + s * dx
            if m.kacamata == "hitam":
                d.rounded_rectangle((*_p(cx - 0.06, cy - 0.04), *_p(cx + 0.06, cy + 0.04)), radius=_w(0.02),
                                    fill=(24, 24, 28, 255), outline=G, width=_w(0.01))
            elif m.kacamata == "kotak":
                d.rounded_rectangle((*_p(cx - 0.06, cy - 0.042), *_p(cx + 0.06, cy + 0.042)), radius=_w(0.012),
                                    outline=G, width=_w(0.011))
            else:
                _elips(d, cx, cy, 0.06, 0.055, outline=G, width=_w(0.011))
        d.line((*_p(0.5 - dx + 0.06, cy - 0.01), *_p(0.5 + dx - 0.06, cy - 0.01)), fill=G, width=_w(0.01))
    return img.resize((UK, UK), Image.LANCZOS)


def simpan(nama: str, m: Muka) -> str:
    os.makedirs(FOLDER, exist_ok=True)
    p = os.path.join(FOLDER, f"{nama}.png")
    gambar(m).save(p)
    return p
