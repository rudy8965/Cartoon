"""Keramaian Gang Melati: warga latar, prop berlapis dan gerak latar (semua baru untuk video ini).

Dipanggil dari video.py: bangun_ramai() sekali, lalu ramai(f) tiap frame.
Warga latar berdiri di tepi gang (dekat dinding x = +-1.6) supaya jalur tokoh utama tetap kosong.
"""
import math

import bpy
from mathutils import Vector

from studio.koleksi import buat_tokoh
from studio.koleksi.pembuat import _bola, _garis, _kosong, _kotak, _silinder, polos

PUTIH = (248, 247, 242)

RESEP_RAMAI = {
    # Bu Warni: ibu menyapu, daster batik ungu, sanggul
    "bu_warni": dict(
        tipe="pir", lebar_badan=0.44, tinggi_badan=0.62, panjang_kaki=0.42,
        lebar_kepala=0.42, tinggi_kepala=0.84, bentuk_kepala=2.1,
        baju=(150, 96, 170), motif=("batik", (90, 50, 120), 7.0), celana=(150, 96, 170), batas=0.2,
        aksesori=[("rok", (150, 96, 170))], rambut="sanggul", warna_rambut=(30, 24, 22),
        muka=dict(usia=0.5, mata="kelopak", mulut="senyum", pipi=True),
        pose={"kanan": (20, 12, 40), "kiri": (20, 12, 40)}, alas_kaki="sandal", sepatu=(60, 140, 90)),
    # Mas Joko: pemuda kaos merah bergaris, memanggul galon
    "mas_joko": dict(
        tipe="kekar", lebar_badan=0.46, tinggi_badan=0.7, panjang_kaki=0.6,
        lebar_kepala=0.42, tinggi_kepala=0.84, bentuk_kepala=2.0,
        baju=(214, 56, 52), motif=("garis_h", (250, 236, 220), 8.0), celana=(56, 70, 96), batas=0.4,
        rambut="jambul", warna_rambut=(26, 22, 20),
        muka=dict(alis="tebal", mata="bulat", mulut="senyum"),
        pose={"kanan": (10, 12, 20), "kiri": (10, 12, 20)}, alas_kaki="sandal", sepatu=(40, 40, 44)),
    # Raka: anak laki-laki kaos kuning, celana pendek biru
    "raka": dict(
        anak=True, tipe="bulat", lebar_badan=0.34, tinggi_badan=0.42, panjang_kaki=0.36,
        lebar_kepala=0.42, tinggi_kepala=0.82, bentuk_kepala=2.0,
        baju=(252, 210, 60), celana=(60, 110, 190), batas=0.42,
        wilayah=[("bulat", 0.0, 0.66, 0.09, (230, 90, 40))],
        rambut="cepak", warna_rambut=(26, 22, 20),
        muka=dict(mata="bulat", mulut="lebar", pipi=True),
        pose={"kanan": (0, 14, 12), "kiri": (0, 14, 12)}, sepatu=(230, 230, 226)),
    # Sinta: anak perempuan baju hijau toska berbunga, poni
    "sinta": dict(
        anak=True, tipe="kurus", lebar_badan=0.32, tinggi_badan=0.44, panjang_kaki=0.38,
        lebar_kepala=0.42, tinggi_kepala=0.82, bentuk_kepala=2.0,
        baju=(70, 190, 180), motif=("bunga", (250, 240, 120), 8.0), celana=(70, 190, 180), batas=0.3,
        aksesori=[("rok", (60, 160, 150))], rambut="poni", warna_rambut=(36, 26, 22),
        muka=dict(bulu_mata=True, mata="bulat", mulut="senyum", pipi=True),
        pose={"kanan": (0, 14, 12), "kiri": (0, 14, 12)}, sepatu=(230, 90, 120)),
    # Pak Kusno: kakek bungkuk, kaos oblong putih, sarung cokelat, memegang gelas kopi
    "pak_kusno": dict(
        tipe="bungkuk", lebar_badan=0.42, tinggi_badan=0.64, panjang_kaki=0.42,
        lebar_kepala=0.44, tinggi_kepala=0.82, bentuk_kepala=2.2,
        baju=PUTIH, celana=(130, 86, 54), motif_celana=("kotak", (90, 56, 34), 6.0), batas=0.44,
        topi="blangkon", warna_topi=(110, 70, 40),
        muka=dict(usia=0.8, kumis="uban", uban=True, mata="kelopak", mulut="datar"),
        pose={"kanan": (30, 10, 70), "kiri": (10, 10, 20)}, alas_kaki="sandal", sepatu=(80, 60, 40)),
    # Bu Tinah: pemilik warung, kaos oranye, celemek hijau, ikat rambut
    "bu_tinah": dict(
        tipe="tong", lebar_badan=0.5, tinggi_badan=0.64, panjang_kaki=0.42,
        lebar_kepala=0.42, tinggi_kepala=0.84, bentuk_kepala=2.1,
        baju=(246, 140, 60), celana=(70, 60, 90), batas=0.3,
        wilayah=[("depan", 0.62, 0.08, 0.66, (90, 170, 110))],
        aksesori=[("rok", (70, 60, 90))], rambut="kuncir", warna_rambut=(30, 24, 22), warna_pita=(250, 240, 230),
        muka=dict(mata="senyum", mulut="lebar", pipi=True),
        pose={"kanan": (20, 12, 40), "kiri": (20, 12, 40)}, alas_kaki="sandal", sepatu=(200, 60, 60)),
    # Mas Udin: tukang sayur bertopi caping, kaos biru
    "mas_udin": dict(
        tipe="kurus", lebar_badan=0.4, tinggi_badan=0.72, panjang_kaki=0.6,
        lebar_kepala=0.42, tinggi_kepala=0.84, bentuk_kepala=2.0,
        baju=(70, 120, 200), celana=(40, 40, 46), batas=0.36,
        topi="caping", warna_topi=(214, 180, 110),
        aksesori=[("handuk", (240, 236, 220))],
        muka=dict(kumis="tipis", mata="kelopak", mulut="senyum"),
        pose={"kanan": (10, 12, 20), "kiri": (10, 12, 20)}, alas_kaki="sandal", sepatu=(40, 40, 44)),
}

# posisi dasar (x, y, arah)
TEMPAT = {
    "bu_warni": (-1.15, 8.2, 80),
    "mas_joko": (1.05, 13.0, 180),
    "raka": (0.4, 10.6, 0),
    "sinta": (-0.3, 11.4, 0),
    "pak_kusno": (1.2, 6.0, -100),
    "bu_tinah": (-1.25, -2.6, 90),
    "mas_udin": (1.0, -4.2, -110),
}

WARGA = {}
PROP = {}
_GERAK = []   # benda yang digerakkan tiap frame: (fungsi)


def _warna(o, rgb, kasar=0.75, kuat=0.22, nama=None):
    o.data.materials.append(polos(nama or f"r_{o.name}", rgb, kasar=kasar, kuat=kuat))
    return o


def bangku(nama, lok, arah=0):
    a = _kosong(nama, None, lok)
    a.rotation_euler = (0, 0, math.radians(arah))
    dudukan = _warna(_kotak(f"{nama}_papan", (1.0, 0.3, 0.05), (0, 0, 0.42), a, bevel=0.02), (150, 96, 56))
    _garis(dudukan, 0.008)
    for sx in (-0.42, 0.42):
        for sy in (-0.1, 0.1):
            k = _warna(_kotak(f"{nama}_kaki{sx}{sy}", (0.05, 0.05, 0.42), (sx, sy, 0.21), a, bevel=0.1), (110, 70, 40))
            _garis(k, 0.006)
    return a


def kursi_plastik(nama, lok, arah, rgb):
    a = _kosong(nama, None, lok)
    a.rotation_euler = (0, 0, math.radians(arah))
    d = _warna(_kotak(f"{nama}_duduk", (0.42, 0.42, 0.05), (0, 0, 0.44), a, bevel=0.3), rgb, kasar=0.4, kuat=0.3)
    s = _warna(_kotak(f"{nama}_sandar", (0.42, 0.05, 0.4), (0, 0.19, 0.66), a, bevel=0.3), rgb, kasar=0.4, kuat=0.3)
    for o in (d, s):
        _garis(o, 0.007)
    for sx in (-0.17, 0.17):
        for sy in (-0.17, 0.17):
            _warna(_silinder(f"{nama}_k{sx}{sy}", 0.02, 0.44, (sx, sy, 0.22), a, seg=10), rgb, kasar=0.4, kuat=0.3)
    return a


def galon(nama, lok, rgb=(120, 190, 240)):
    a = _kosong(nama, None, lok)
    g = _warna(_silinder(f"{nama}_badan", 0.14, 0.42, (0, 0, 0.21), a, seg=24), rgb, kasar=0.15, kuat=0.45)
    _garis(g, 0.006)
    _warna(_silinder(f"{nama}_tutup", 0.05, 0.06, (0, 0, 0.45), a, seg=16), (60, 120, 220))
    return a


def pot(nama, lok, rgb_pot, rgb_daun, besar=1.0):
    a = _kosong(nama, None, lok)
    p = _warna(_silinder(f"{nama}_pot", 0.13 * besar, 0.22 * besar, (0, 0, 0.11 * besar), a, seg=20,
                         r_atas=0.16 * besar), rgb_pot)
    _garis(p, 0.007)
    for i in range(5):
        sud = i * 72
        d = _bola(f"{nama}_daun{i}", 0.09 * besar, (0.06 * besar * math.cos(math.radians(sud)),
                                                     0.06 * besar * math.sin(math.radians(sud)),
                                                     (0.3 + 0.06 * (i % 2)) * besar), a, skala=(0.6, 0.35, 1.5))
        d.rotation_euler = (math.radians(20 * math.cos(math.radians(sud))), math.radians(20 * math.sin(math.radians(sud))), 0)
        _warna(d, rgb_daun, nama=f"r_daun_{nama}")
        d["goyang"] = 1.0
    return a


def warung(nama, y0, sisi=-1):
    """Warung kecil menempel dinding: etalase kaca, rak jajanan, renteng kopi sachet bergantung, papan nama."""
    x = sisi * 1.3
    a = _kosong(nama, None, (x, y0, 0))
    meja = _warna(_kotak(f"{nama}_meja", (0.5, 1.6, 0.9), (0, 0, 0.45), a, bevel=0.03), (200, 150, 96))
    _garis(meja, 0.009)
    kaca = _kotak(f"{nama}_etalase", (0.44, 1.4, 0.36), (0, 0, 1.08), a, bevel=0.02)
    kaca.data.materials.append(polos("r_kaca_warung", (220, 240, 246), kasar=0.1, kuat=0.25))
    _garis(kaca, 0.007)
    warna_jajan = [(240, 70, 60), (250, 200, 50), (60, 160, 220), (250, 130, 40), (120, 200, 90), (230, 90, 160)]
    for i in range(12):
        j = _kotak(f"{nama}_jajan{i}", (0.1, 0.09, 0.14), (-0.05 + 0.1 * (i % 2), -0.6 + 0.11 * (i // 2) * 2, 1.0 + 0.04 * (i % 3)), a, bevel=0.1)
        _warna(j, warna_jajan[i % 6], kasar=0.4, kuat=0.35, nama=f"r_jajan{i % 6}")
    # atap seng warung
    atap = _kotak(f"{nama}_atap", (0.9, 1.9, 0.04), (sisi * -0.05, 0, 2.15), a, bevel=0.02)
    atap.rotation_euler = (0, math.radians(-12 * sisi), 0)
    _warna(atap, (90, 140, 120), kasar=0.5)
    _garis(atap, 0.008)
    # renteng kopi sachet: tali panjang bergantung dari atap, bergoyang angin
    for r in range(5):
        rt = _kosong(f"{nama}_renteng{r}", a, (sisi * -0.32, -0.7 + 0.35 * r, 2.05))
        rt["kibar"] = 0.8
        rgb = [(150, 80, 40), (240, 190, 40), (220, 50, 50), (40, 40, 40), (60, 140, 220)][r]
        for s in range(7):
            sc = _kotak(f"{nama}_sachet{r}_{s}", (0.012, 0.09, 0.11), (0, 0, -0.06 - 0.12 * s), rt, bevel=0.05)
            _warna(sc, rgb, kasar=0.3, kuat=0.4, nama=f"r_sachet{r}")
    # papan nama warung
    papan = _kotak(f"{nama}_papan", (0.04, 1.3, 0.34), (sisi * 0.24, 0, 2.45), a, bevel=0.05)
    _warna(papan, (250, 214, 60), kasar=0.4, kuat=0.3)
    _garis(papan, 0.01)
    tulis = bpy.data.curves.new(f"{nama}_tulisan", "FONT")
    tulis.body = "WARUNG BU TINAH"
    tulis.size = 0.13
    tulis.align_x = "CENTER"
    tulis.align_y = "CENTER"
    to = bpy.data.objects.new(f"{nama}_tulisan", tulis)
    bpy.context.scene.collection.objects.link(to)
    to.parent = a
    to.location = (sisi * 0.215, 0, 2.45)
    to.rotation_euler = (math.radians(90), 0, math.radians(-90 * sisi))
    tulis.extrude = 0.004
    to.data.materials.append(polos("r_tulis_merah", (200, 40, 40), kuat=0.3))
    return a


def sangkar(nama, lok):
    """Sangkar burung bergantung, burung kecil meloncat-loncat."""
    a = _kosong(nama, None, lok)
    a["kibar"] = 0.3
    for i in range(10):
        sud = i * 36
        j = _silinder(f"{nama}_jeruji{i}", 0.006, 0.3, (0.13 * math.cos(math.radians(sud)), 0.13 * math.sin(math.radians(sud)), -0.15),
                      a, seg=6)
        _warna(j, (200, 160, 90), nama="r_jeruji")
    dasar = _warna(_silinder(f"{nama}_dasar", 0.15, 0.03, (0, 0, -0.3), a, seg=20), (150, 100, 50))
    atap = _warna(_bola(f"{nama}_atap", 0.15, (0, 0, 0), a, skala=(1, 1, 0.45)), (150, 100, 50))
    for o in (dasar, atap):
        _garis(o, 0.006)
    burung = _bola(f"{nama}_burung", 0.045, (0, 0, -0.24), a, skala=(1.3, 0.9, 1))
    _warna(burung, (250, 200, 40), kasar=0.5, kuat=0.3)
    _garis(burung, 0.004)
    return a, burung


def layangan(nama, lok, rgb1, rgb2):
    a = _kosong(nama, None, lok)
    b = _kotak(f"{nama}_badan", (0.7, 0.02, 0.9), (0, 0, 0), a, bevel=0.0)
    b.rotation_euler = (0, math.radians(45), 0)
    b.scale = (1, 1, 1)
    _warna(b, rgb1, kasar=0.5, kuat=0.35)
    _garis(b, 0.02)
    t = _kotak(f"{nama}_tengah", (0.35, 0.025, 0.45), (0, 0, 0), a, bevel=0.0)
    t.rotation_euler = (0, math.radians(45), 0)
    _warna(t, rgb2, kasar=0.5, kuat=0.35)
    ekor = _kotak(f"{nama}_ekor", (0.05, 0.01, 1.2), (0, 0, -1.1), a, bevel=0)
    _warna(ekor, rgb2)
    return a


def burung_terbang(nama, n=5):
    kel = []
    for i in range(n):
        b = _kosong(f"{nama}{i}")
        badan = _bola(f"{nama}{i}_badan", 0.12, (0, 0, 0), b, skala=(1.4, 0.5, 0.4))
        _warna(badan, (40, 40, 46), nama="r_burung_langit")
        sayap = []
        for s in (-1, 1):
            sy = _kotak(f"{nama}{i}_sayap{s}", (0.08, 0.35, 0.015), (0, s * 0.18, 0), b, bevel=0)
            _warna(sy, (40, 40, 46), nama="r_burung_langit")
            sayap.append((sy, s))
        kel.append((b, sayap))
    return kel


def motor(nama, lok, arah, rgb):
    a = _kosong(nama, None, lok)
    a.rotation_euler = (0, 0, math.radians(arah))
    for sy in (-0.55, 0.55):
        r = _silinder(f"{nama}_roda{sy}", 0.26, 0.09, (0, sy, 0.26), a, seg=24, rot=(0, math.radians(90), 0))
        _warna(r, (30, 30, 32), nama="r_ban")
        _garis(r, 0.008)
    badan = _warna(_kotak(f"{nama}_badan", (0.3, 0.9, 0.36), (0, 0, 0.6), a, bevel=0.3), rgb, kasar=0.3, kuat=0.4)
    _garis(badan, 0.009)
    jok = _warna(_kotak(f"{nama}_jok", (0.28, 0.6, 0.1), (0, 0.12, 0.82), a, bevel=0.4), (30, 30, 32))
    _garis(jok, 0.008)
    stang = _warna(_kotak(f"{nama}_stang", (0.62, 0.04, 0.04), (0, -0.5, 1.05), a, bevel=0.2), (60, 60, 66))
    depan = _warna(_kotak(f"{nama}_depan", (0.26, 0.14, 0.5), (0, -0.48, 0.78), a, bevel=0.3), rgb, kasar=0.3, kuat=0.4)
    _garis(depan, 0.009)
    lampu = _warna(_bola(f"{nama}_lampu", 0.06, (0, -0.56, 0.95), a), (250, 246, 220))
    return a


def bendera(nama, lok):
    a = _kosong(nama, None, lok)
    tiang = _warna(_silinder(f"{nama}_tiang", 0.015, 1.6, (0, 0, 0.8), a, seg=8), (230, 230, 226))
    kain = _kosong(f"{nama}_kain", a, (0, 0, 1.45))
    kain["kibar"] = 1.0
    m = _kotak(f"{nama}_merah", (0.01, 0.5, 0.16), (0, 0.25, 0.08), kain, bevel=0)
    _warna(m, (220, 30, 40), nama="r_merah_bendera")
    p = _kotak(f"{nama}_putih", (0.01, 0.5, 0.16), (0, 0.25, -0.08), kain, bevel=0)
    _warna(p, (250, 250, 248), nama="r_putih_bendera")
    return a


def bangun_ramai():
    for k, r in RESEP_RAMAI.items():
        x, y, arah = TEMPAT[k]
        WARGA[k] = buat_tokoh(k, (x, y, 0), arah, resep=r)
        WARGA[k].bagian["kepala"].scale = (1.0, 1.2, 1.0)
    # prop baru berlapis: depan, tengah, belakang
    PROP["sapu"] = _kosong("sapu_lidi")
    gagang = _warna(_silinder("sapu_gagang", 0.012, 0.9, (0, 0, -0.45), PROP["sapu"], seg=8), (190, 150, 90))
    lidi = _warna(_silinder("sapu_lidi_ujung", 0.02, 0.35, (0, 0, -1.0), PROP["sapu"], seg=12, r_atas=0.12), (214, 186, 110))
    PROP["bola"] = _warna(_bola("bola_plastik", 0.1, (0, 0, 0)), (240, 60, 60), kasar=0.3, kuat=0.4)
    _garis(PROP["bola"], 0.006)
    PROP["galon_panggul"] = galon("galon_panggul", (0, 0, 0))
    PROP["kopi"] = _warna(_silinder("gelas_kopi_kusno", 0.035, 0.09, (0, 0, 0), None, seg=16), (250, 250, 246))
    bangku("bangku_kusno", (1.32, 6.0, 0), 90)
    kursi_plastik("kursi_merah", (-1.25, 3.0, 0), 70, (220, 50, 50))
    kursi_plastik("kursi_biru", (1.3, 9.0, 0), -100, (60, 120, 210))
    for i, (x, y) in enumerate([(-1.35, 6.6), (-1.35, 6.95), (1.38, 12.0), (1.38, 12.35), (-1.35, -0.6), (-1.35, -0.25)]):
        galon(f"galon_tumpuk{i}", (x, y, 0), rgb=((120, 190, 240) if i % 2 else (150, 210, 236)))
    warna_pot = [(200, 100, 60), (230, 230, 226), (90, 150, 210), (220, 80, 80)]
    warna_daun = [(70, 160, 70), (110, 180, 60), (40, 130, 80)]
    titik_pot = [(-1.4, 4.6), (-1.4, 5.0), (1.42, 4.3), (1.42, 7.6), (-1.42, 9.6), (-1.42, 10.0), (1.42, 10.6),
                 (-1.42, 13.6), (1.42, 15.2), (-1.42, 16.4), (1.42, -2.0), (-1.42, -3.8), (1.42, -5.0), (-1.42, 1.0)]
    for i, (x, y) in enumerate(titik_pot):
        pot(f"pot_ramai{i}", (x, y, 0), warna_pot[i % 4], warna_daun[i % 3], besar=0.9 + 0.3 * (i % 3))
    warung("warung_tinah", -2.6, sisi=-1)
    PROP["sangkar1"] = sangkar("sangkar1", (1.3, 5.2, 2.3))
    PROP["sangkar2"] = sangkar("sangkar2", (-1.3, 11.0, 2.4))
    motor("motor_merah", (1.2, 14.4, 0), 10, (200, 40, 50))
    motor("motor_biru", (-1.15, -4.8, 0), -15, (50, 110, 200))
    for i, (x, y) in enumerate([(-1.45, 7.6), (1.45, 11.4), (-1.45, 14.6), (1.45, -3.2)]):
        bendera(f"bendera{i}", (x, y, 1.6))
    PROP["layangan1"] = layangan("layangan1", (2.6, -1.2, 6.2), (230, 60, 60), (250, 230, 90))
    PROP["layangan1"].scale = (1.5, 1.5, 1.5)
    PROP["layangan2"] = layangan("layangan2", (-0.9, -3.6, 8.4), (60, 140, 230), (250, 250, 250))
    PROP["layangan2"].scale = (1.8, 1.8, 1.8)
    PROP["layangan3"] = layangan("layangan3", (-1.5, 9.0, 7.5), (250, 200, 50), (220, 60, 140))
    PROP["layangan3"].scale = (1.5, 1.5, 1.5)
    PROP["burung"] = burung_terbang("burung_langit", 6)
    return WARGA


def _idle(t, f, fase, angguk=0.0, geleng=0.0):
    s = f / 30.0 + fase
    t.kepala(geleng + 6.0 * math.sin(s * 0.8) + 2.0 * math.sin(s * 2.1), angguk + 3.0 * math.sin(s * 1.2 + 1),
             2.0 * math.sin(s * 0.6 + 2))


def _kaki(t, ayun, fase):
    for sisi, s in (("kiri", 0.0), ("kanan", math.pi)):
        p = t.bagian[f"pinggul_{sisi}"]
        a = ayun * math.sin(fase + s)
        p.rotation_euler = (math.radians(-a), p.rotation_euler[1], 0)
        t.bagian[f"lutut_{sisi}"].rotation_euler = (math.radians(1.4 * ayun * max(0.0, math.sin(fase + s + 1.2))), 0, 0)


def _di_tangan(t, sisi, o, geser=(0, 0, 0), rot=(0, 0, 0)):
    bpy.context.view_layer.update()
    o.location = t.bagian[f"telapak_{sisi}"].matrix_world.translation + Vector(geser)
    o.rotation_euler = rot


def ramai(f):
    s = f / 30.0
    w = WARGA
    # Bu Warni menyapu: badan menunduk, sapu bergerak kiri-kanan
    x, y, arah = TEMPAT["bu_warni"]
    t = w["bu_warni"]
    t.taruh((x, y + 0.25 * math.sin(s * 0.35), 0), arah + 10 * math.sin(s * 2.6))
    t.lengan("kanan", 55 + 15 * math.sin(s * 5.2), 10, 50)
    t.lengan("kiri", 45 + 15 * math.sin(s * 5.2), 10, 60)
    _idle(t, f, 0.3, angguk=18)
    _di_tangan(t, "kanan", PROP["sapu"], (0, 0, 0.05), (math.radians(30 * math.sin(s * 5.2)), math.radians(25), 0))
    # Mas Joko berjalan bolak-balik memanggul galon
    t = w["mas_joko"]
    u = (s * 0.09) % 2.0
    maju = u < 1.0
    q = u if maju else 2.0 - u
    yj = 15.5 - 7.5 * q
    t.taruh((1.0, yj, 0.02 * abs(math.sin(s * 7))), 180 if maju else 0)
    _kaki(t, 22, s * 7)
    t.lengan("kanan", 170, 10, 40)
    t.lengan("kiri", 25 * math.sin(s * 7), 10, 20)
    _idle(t, f, 1.1)
    bpy.context.view_layer.update()
    kp = t.bagian["kepala"].matrix_world.translation
    PROP["galon_panggul"].location = kp + Vector((0.28 if maju else -0.28, 0, 0.1))
    PROP["galon_panggul"].rotation_euler = (0, math.radians(90 if maju else -90), 0)
    # Raka dan Sinta bermain bola: berlari kecil, bola melambung di antara mereka
    for k, fase, cx, cy in (("raka", 0.0, 0.45, 10.4), ("sinta", math.pi, -0.35, 11.6)):
        t = w[k]
        lari = math.sin(s * 1.3 + fase)
        t.taruh((cx + 0.2 * lari, cy + 0.15 * math.cos(s * 1.3 + fase), 0.04 * abs(math.sin(s * 9 + fase))),
                (0 if k == "raka" else 180) + 25 * lari)
        _kaki(t, 28, s * 9 + fase)
        t.lengan("kanan", 40 + 60 * max(0, math.sin(s * 1.3 + fase)), 25, 30)
        t.lengan("kiri", 30 * math.sin(s * 9 + fase), 20, 30)
        _idle(t, f, fase, angguk=-8)
    bpy.context.view_layer.update()
    pr = w["raka"].bagian["badan"].matrix_world.translation
    ps = w["sinta"].bagian["badan"].matrix_world.translation
    v = (s * 0.65) % 2.0
    q = v if v < 1.0 else 2.0 - v
    PROP["bola"].location = pr.lerp(ps, q) + Vector((0, 0, 0.3 + 1.1 * math.sin(math.pi * q)))
    PROP["bola"].rotation_euler = (s * 6, s * 3, 0)
    # Pak Kusno duduk di bangku menyeruput kopi, menoleh pelan
    t = w["pak_kusno"]
    x, y, arah = TEMPAT["pak_kusno"]
    t.taruh((x, y, -0.18), arah)
    for sisi in ("kiri", "kanan"):
        t.bagian[f"pinggul_{sisi}"].rotation_euler = (math.radians(-80), 0, 0)
        t.bagian[f"lutut_{sisi}"].rotation_euler = (math.radians(80), 0, 0)
    minum = max(0.0, math.sin(s * 0.8)) ** 3
    t.lengan("kanan", 60 + 60 * minum, 15, 90 + 30 * minum)
    t.lengan("kiri", 20, 15, 40)
    _idle(t, f, 2.2, geleng=25 * math.sin(s * 0.3), angguk=-10 * minum)
    _di_tangan(t, "kanan", PROP["kopi"], (0, 0, 0.03))
    # Bu Tinah melayani di warung: tangan menata jajanan, kepala menoleh
    t = w["bu_tinah"]
    x, y, arah = TEMPAT["bu_tinah"]
    t.taruh((x + 0.6, y, 0), arah)
    t.lengan("kanan", 70 + 20 * math.sin(s * 2.0), 20, 60)
    t.lengan("kiri", 50 + 15 * math.sin(s * 1.6 + 1), 20, 70)
    _idle(t, f, 3.0, geleng=20 * math.sin(s * 0.5))
    # Mas Udin melambai-lambai menawarkan sayur
    t = w["mas_udin"]
    x, y, arah = TEMPAT["mas_udin"]
    t.taruh((x, y, 0), arah + 15 * math.sin(s * 0.4))
    t.lengan("kanan", 150, 20 + 25 * math.sin(s * 6), 30)
    t.lengan("kiri", 20, 10, 30)
    _idle(t, f, 4.0, geleng=10 * math.sin(s * 0.7))
    # burung di sangkar meloncat
    for kunci in ("sangkar1", "sangkar2"):
        _, br = PROP[kunci]
        loncat = abs(math.sin(s * 3.1 + (0 if kunci == "sangkar1" else 1.3)))
        br.location = (0.04 * math.sin(s * 1.7), 0, -0.24 + 0.06 * loncat)
        br.rotation_euler = (0, 0, math.radians(180 * (int(s * 1.1) % 2)))
    # layangan meliuk di langit
    for kunci, fase in (("layangan1", 0.0), ("layangan2", 2.0), ("layangan3", 4.0)):
        a = PROP[kunci]
        if "dasar" not in a:
            a["dasar"] = tuple(a.location)
        d = a["dasar"]
        a.location = (d[0] + 0.6 * math.sin(s * 0.7 + fase), d[1], d[2] + 0.4 * math.sin(s * 1.1 + fase))
        a.rotation_euler = (math.radians(70), math.radians(18 * math.sin(s * 1.3 + fase)), math.radians(180))
    # kawanan burung melintas di langit (lingkaran besar di atas gang)
    for i, (b, sayap) in enumerate(PROP["burung"]):
        sud = s * 0.35 + i * 0.12
        b.location = (0.5 + 5.0 * math.cos(sud), -2.0 + 4.0 * math.sin(sud), 7.5 + 0.4 * i + 0.2 * math.sin(s * 2 + i))
        b.rotation_euler = (0, 0, sud + math.pi / 2)
        kepak = math.radians(35 * math.sin(s * 12 + i))
        for sy, sg in sayap:
            sy.rotation_euler = (sg * kepak, 0, 0)


# ---------------------------------------------------------------- cahaya dramatis (v5)
def _emisi(nama, rgb, kuat):
    m = bpy.data.materials.new(nama)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type == "BSDF_PRINCIPLED":
            nt.nodes.remove(n)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = tuple(c / 255.0 for c in rgb) + (1.0,)
    em.inputs["Strength"].default_value = kuat
    nt.links.new(em.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m


def bohlam(nama, lok, rgb=(255, 176, 88), daya=60.0, kuat=14.0, kabel=0.25):
    """Bohlam menyala yang terlihat: kaca emisi + lampu titik hangat + kabel gantung."""
    a = _kosong(nama, None, lok)
    k = _silinder(f"{nama}_kabel", 0.006, kabel, (0, 0, kabel / 2 + 0.06), a, seg=6)
    _warna(k, (30, 30, 30), nama="r_kabel_bohlam")
    fit = _silinder(f"{nama}_fiting", 0.025, 0.05, (0, 0, 0.05), a, seg=12)
    _warna(fit, (40, 40, 40), nama="r_fiting")
    b = _bola(f"{nama}_kaca", 0.045, (0, 0, 0), a, skala=(1, 1, 1.25))
    b.data.materials.append(_emisi(f"r_emisi_{nama}", rgb, kuat))
    b.visible_shadow = False
    kap = _silinder(f"{nama}_kap", 0.04, 0.07, (0, 0, 0.06), a, seg=24, r_atas=0.035)
    kap.scale = (3.2, 3.2, 1.0)
    _warna(kap, (70, 140, 90), kasar=0.4, kuat=0.2, nama="r_kap_lampu")
    _garis(kap, 0.006)
    L = bpy.data.lights.new(f"{nama}_cahaya", "POINT")
    L.energy = daya
    L.color = tuple(c / 255.0 for c in rgb)
    L.shadow_soft_size = 0.05
    lo = bpy.data.objects.new(f"{nama}_cahaya", L)
    bpy.context.scene.collection.objects.link(lo)
    lo.parent = a
    lo.location = (0, 0, -0.06)
    return a


def lampu_hias(nama, p0, p1, n=16):
    """Untaian bohlam warna-warni melintang di atas gang (lampu hias kampung)."""
    warna = [(255, 80, 70), (255, 210, 60), (90, 220, 120), (90, 160, 255), (255, 140, 220)]
    p0, p1 = Vector(p0), Vector(p1)
    cu = bpy.data.curves.new(f"{nama}_tali", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = 0.006
    sp = cu.splines.new("POLY")
    sp.points.add(n)
    titik = []
    for i in range(n + 1):
        u = i / n
        p = p0.lerp(p1, u) + Vector((0, 0, -0.35 * math.sin(math.pi * u)))
        sp.points[i].co = (p.x, p.y, p.z, 1)
        titik.append(p)
    o = bpy.data.objects.new(f"{nama}_tali", cu)
    bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(polos("r_tali_hias", (30, 30, 30)))
    for i, p in enumerate(titik[1:-1]):
        rgb = warna[i % len(warna)]
        b = _bola(f"{nama}_b{i}", 0.035, tuple(p + Vector((0, 0, -0.05))), skala=(1, 1, 1.3))
        b.data.materials.append(_emisi(f"r_hias_{i % len(warna)}", rgb, 2.2))
        b.visible_shadow = False


def genangan(nama, lok, ukuran, rot=0.0):
    """Genangan bekas siraman jalan: cermin air tipis yang memantulkan dinding dan langit."""
    o = _bola(nama, 1.0, lok, skala=(ukuran[0], ukuran[1], 0.004))
    o.rotation_euler = (0, 0, math.radians(rot))
    m = bpy.data.materials.new(f"r_air_{nama}")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.05, 0.05, 0.06, 1)
    b.inputs["Roughness"].default_value = 0.03
    b.inputs["Metallic"].default_value = 0.0
    if "Specular IOR Level" in b.inputs:
        b.inputs["Specular IOR Level"].default_value = 1.0
    o.data.materials.append(m)
    return o


DEBU_SINAR = []


def bangun_cahaya():
    # bohlam teras dan warung yang menyala
    for i, (x, y, z) in enumerate([(-1.35, -2.6, 2.05), (-1.4, 4.2, 2.5), (1.4, 6.6, 2.5), (-1.4, 9.2, 2.45),
                                   (1.4, 12.6, 2.5), (-1.4, 15.0, 2.5), (1.4, 1.0, 2.5), (1.4, -3.6, 2.5)]):
        bohlam(f"bohlam{i}", (x, y, z), daya=45.0 if i else 70.0)
    # untaian lampu hias melintang gang
    for i, y in enumerate([4.6, 8.4, 12.2, 16.0, -1.6, -4.4]):
        lampu_hias(f"lampu_hias{i}", (-1.55, y, 3.1), (1.55, y + 0.4, 3.1))
    # debu berkilau di sinar matahari (diletakkan di depan kamera tiap frame)
    m = _emisi("r_debu_sinar", (255, 236, 190), 1.6)
    for i in range(34):
        d = _bola(f"debu_sinar{i}", 0.0025 + 0.0015 * (i % 3), (0, 0, -50))
        d.data.materials.append(m)
        d.visible_shadow = False
        DEBU_SINAR.append(d)


def debu_sinar(f, kam):
    """Butir debu melayang pelan di depan kamera, berkilau terkena matahari."""
    s = f / 30.0
    mw = kam.matrix_world
    for i, d in enumerate(DEBU_SINAR):
        h = (i * 0.618034) % 1.0
        g = (i * 0.414214) % 1.0
        jarak = 1.2 + 3.0 * ((i * 0.27) % 1.0)
        x = (h - 0.5) * 1.1 * jarak + 0.05 * math.sin(s * 0.7 + i)
        y = ((g + s * 0.02 * (1 + i % 3)) % 1.0 - 0.5) * 1.9 * jarak
        lok = mw @ Vector((x, y, -jarak))
        d.location = lok
