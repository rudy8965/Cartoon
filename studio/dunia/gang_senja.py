"""Dunia 1: Gang Kampung Senja.

Gang sempit di kampung kota saat matahari baru terbenam. Rumah-rumah petak berwarna
pudar di kiri-kanan, atap seng berkarat, kabel listrik dan jemuran melintang,
pot tanaman, selokan. Objek utama: gerobak bakso dengan satu bohlam hangat di
bawah atapnya (satu-satunya sumber cahaya hangat).

Semua dibangun dari kode. Panggil `bangun(seed)`; hasilnya kamus titik penting.
"""
from __future__ import annotations

import math
import random

import bmesh
import bpy
from mathutils import Vector

from .. import bahan
from ..tokoh import _bola, _garis, _kerucut, _kotak, _obj, _tabung

LEBAR_GANG = 4.2     # jarak antar dinding depan rumah
PANJANG = 34.0

PALET_DINDING = [(196, 176, 140), (150, 170, 150), (186, 140, 120), (130, 150, 170),
                 (210, 196, 160), (170, 120, 110), (160, 160, 130), (200, 170, 120)]
PALET_KAIN = [(200, 60, 50), (40, 90, 160), (230, 200, 70), (240, 240, 230), (90, 140, 80),
              (220, 120, 160), (60, 60, 70), (250, 150, 60)]


def _seng(nama, lebar, panjang, pos, miring, rot_z=0.0):
    """Atap seng bergelombang dengan karat."""
    me = bpy.data.meshes.new(nama)
    bm = bmesh.new()
    n = int(lebar / 0.08)
    m = 6
    vs = []
    for i in range(n + 1):
        x = -lebar / 2 + i * lebar / n
        z = 0.02 * math.sin(i * math.pi / 2)
        baris = []
        for j in range(m + 1):
            y = -panjang / 2 + j * panjang / m
            baris.append(bm.verts.new((x, y, z)))
        vs.append(baris)
    for i in range(n):
        for j in range(m):
            bm.faces.new((vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1]))
    bm.to_mesh(me)
    bm.free()
    o = _obj(nama, me)
    o.location = pos
    o.rotation_euler = (miring, 0, rot_z)
    o.modifiers.new("tebal", "SOLIDIFY").thickness = 0.01
    o.data.materials.append(bahan.logam_karat("seng_karat", (150, 150, 146), karat=0.8))
    return o


def _jendela(nama, pos, lebar, tinggi, arah_x, rnd):
    """Jendela kayu dengan kusen, kaca gelap, teralis atau daun jendela terbuka."""
    sisi = 1 if arah_x > 0 else -1   # normal dinding menghadap ke +x/-x
    x, y, z = pos
    kayu = bahan.papan_kayu("kusen_" + str(rnd.randint(0, 2)), rnd.choice([(110, 76, 50), (60, 90, 70), (140, 100, 60)]))
    kaca = bahan.warna("kaca_gelap", (30, 34, 40), 0.15)
    kc = _kotak(nama + "_kaca", (0.04, lebar, tinggi), (x - sisi * 0.02, y, z))
    kc.data.materials.append(kaca)
    # tirai di balik kaca kadang-kadang
    if rnd.random() < 0.6:
        tr = _kotak(nama + "_tirai", (0.02, lebar * 0.45, tinggi * 0.9), (x - sisi * 0.05, y - lebar * 0.25, z))
        tr.data.materials.append(bahan.warna("tirai" + str(rnd.randint(0, 3)), rnd.choice(PALET_KAIN), 0.9))
    t = 0.06
    for dy, dz, uk in ((0, tinggi / 2, (0.08, lebar + 2 * t, t)), (0, -tinggi / 2, (0.12, lebar + 2 * t, t * 1.4)),
                       (lebar / 2, 0, (0.08, t, tinggi)), (-lebar / 2, 0, (0.08, t, tinggi)), (0, 0, (0.06, t * 0.6, tinggi))):
        k = _kotak(nama + "_kusen", uk, (x + sisi * 0.02, y + dy, z + dz))
        k.data.materials.append(kayu)
        bahan.beri_garis_tepi(k, 0.006)
    if rnd.random() < 0.5:
        besi = bahan.warna("teralis", (40, 40, 44), 0.4, logam=0.8)
        for i in range(5):
            b = _tabung(nama + f"_teralis{i}", 0.01, tinggi, 8, bevel=0.002)
            b.location = (x + sisi * 0.07, y - lebar / 2 + (i + 0.5) * lebar / 5, z - tinggi / 2)
            b.data.materials.append(besi)
    else:
        for s in (-1, 1):
            d = _kotak(nama + f"_daun{s}", (0.03, lebar / 2, tinggi), (0, 0, 0))
            d.location = (x + sisi * (0.04 + lebar * 0.2), y + s * (lebar / 2 + lebar * 0.18), z)
            d.rotation_euler = (0, 0, s * sisi * 1.1)
            d.data.materials.append(kayu)
            bahan.beri_garis_tepi(d, 0.005)


def _pintu(nama, pos, arah_x, rnd):
    sisi = 1 if arah_x > 0 else -1
    x, y, z = pos
    warna = rnd.choice([(90, 60, 40), (40, 80, 90), (120, 60, 50), (70, 90, 60)])
    p = _kotak(nama, (0.06, 0.95, 2.05), (x - sisi * 0.01, y, z + 1.025))
    p.data.materials.append(bahan.papan_kayu("pintu" + str(warna), warna, 0.12))
    bahan.beri_garis_tepi(p, 0.007)
    for dz in (0.55, 1.45):
        pn = _kotak(nama + "_panel", (0.03, 0.7, 0.6), (x + sisi * 0.025, y, z + dz))
        pn.data.materials.append(bahan.warna("pintu_panel" + str(warna), tuple(int(c * 0.8) for c in warna), 0.7))
    gg = _bola(nama + "_gagang", 0.035, 12, 8)
    gg.location = (x + sisi * 0.06, y + 0.35, z + 1.0)
    gg.data.materials.append(bahan.warna("logam_kuning", (210, 176, 90), 0.3, logam=1.0))
    # keset
    ks = _kotak(nama + "_keset", (0.5, 0.8, 0.02), (x + sisi * 0.35, y, z + 0.01))
    ks.data.materials.append(bahan.warna("keset", (120, 90, 60), 1.0, noda=0.6, skala_noda=40))


def _pot(nama, pos, rnd, besar=1.0):
    x, y, z = pos
    p = _kerucut(nama, 0.16 * besar, 0.22 * besar, 0.34 * besar, 24)
    p.location = (x, y, z)
    p.data.materials.append(bahan.warna("pot_tanah", (170, 90, 60), 0.85, noda=0.5, skala_noda=10))
    bahan.beri_garis_tepi(p, 0.006)
    daun = bahan.warna("daun" + str(rnd.randint(0, 2)), rnd.choice([(60, 120, 60), (80, 140, 70), (50, 100, 70)]), 0.6)
    for i in range(rnd.randint(7, 12)):
        a = rnd.uniform(0, math.tau)
        d = _bola(nama + f"_daun{i}", 0.12 * besar, 12, 8)
        d.scale = (0.35, 1.0, 0.12)
        d.location = (x + math.cos(a) * 0.14 * besar, y + math.sin(a) * 0.14 * besar,
                      z + 0.42 * besar + rnd.uniform(-0.05, 0.12) * besar)
        d.rotation_euler = (rnd.uniform(-0.6, 0.6), rnd.uniform(-0.4, 0.4), a + math.pi / 2)
        d.data.materials.append(daun)
    return p


def _kain(nama, pos, lebar, tinggi, warna, rnd):
    """Pakaian di jemuran: lembar kain melengkung sedikit."""
    me = bpy.data.meshes.new(nama)
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=6, y_segments=8, size=0.5)
    for v in bm.verts:
        v.co.x *= lebar
        v.co.z = -(v.co.y + 0.5) * tinggi
        v.co.y = 0.04 * math.sin((v.co.x / lebar) * math.pi * 2 + rnd.random()) * (v.co.z / -tinggi)
    bm.to_mesh(me)
    bm.free()
    o = _obj(nama, me)
    o.location = pos
    o.rotation_euler = (0, 0, rnd.uniform(-0.15, 0.15))
    o.modifiers.new("tebal", "SOLIDIFY").thickness = 0.01
    o.modifiers.new("halus", "SUBSURF").levels = 1
    for p in me.polygons:
        p.use_smooth = True
    o.data.materials.append(bahan.warna("kain" + str(warna), warna, 0.9, noda=0.3, skala_noda=6))
    return o


def _pakaian(nama, pos, jenis, warna, rnd):
    """Pakaian di jemuran dengan bentuk yang berbeda-beda: kaus, celana, sarung, handuk."""
    x, y, z = pos
    if jenis == "kaus":
        bd = _kain(nama, (x, y, z), 0.42, 0.55, warna, rnd)
        for s in (-1, 1):
            lg = _kain(nama + f"_lengan{s}", (x + s * 0.27, y, z), 0.16, 0.2, warna, rnd)
            lg.rotation_euler = (0, s * 0.5, 0)
        kr = _garis(nama + "_kerah", [(x - 0.09, y - 0.012, z - 0.005), (x, y - 0.015, z - 0.07), (x + 0.09, y - 0.012, z - 0.005)],
                    0.01, bahan.warna("kerah_kaus", tuple(int(c * 0.7) for c in warna), 0.8))
        return bd
    if jenis == "celana":
        for s in (-1, 1):
            k = _kain(nama + f"_kaki{s}", (x + s * 0.1, y, z - 0.12), 0.18, 0.55, warna, rnd)
            k.rotation_euler = (0, s * 0.06, 0)
        return _kain(nama, (x, y, z), 0.4, 0.16, warna, rnd)
    if jenis == "sarung":
        o = _kain(nama, (x, y, z), 0.55, 0.95, warna, rnd)
        m = o.data.materials[0]
        o.data.materials.clear()
        mm = bahan.warna("sarung" + str(warna), warna, 0.9)
        if not any(n.type == "TEX_CHECKER" for n in mm.node_tree.nodes):
            ck = mm.node_tree.nodes.new("ShaderNodeTexChecker")
            ck.inputs["Scale"].default_value = 12
            ck.inputs["Color1"].default_value = bahan._srgb(warna)
            ck.inputs["Color2"].default_value = bahan._srgb(tuple(int(c * 0.5) for c in warna))
            mm.node_tree.links.new(ck.outputs["Color"], mm.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
        o.data.materials.append(mm)
        return o
    o = _kain(nama, (x, y, z), 0.32, 0.5, warna, rnd)
    for k in range(3):
        _garis(nama + f"_rumbai{k}", [(x - 0.14 + k * 0.14, y, z - 0.5), (x - 0.14 + k * 0.14, y, z - 0.55)], 0.006,
               bahan.warna("rumbai" + str(warna), warna, 0.9))
    return o


def _rumah_deret(sisi, rnd, y_awal=-6.0, y_akhir=PANJANG):
    """Deretan rumah di satu sisi gang. sisi -1 = kiri (x negatif), +1 = kanan."""
    x_muka = sisi * LEBAR_GANG / 2
    arah = -sisi            # muka rumah menghadap ke tengah gang
    y = y_awal
    i = 0
    titik_jendela = []
    while y < y_akhir:
        lebar = rnd.uniform(2.6, 4.0)
        tinggi = rnd.uniform(2.9, 3.6) + (1.6 if rnd.random() < 0.25 else 0)
        yc = y + lebar / 2
        warna = rnd.choice(PALET_DINDING)
        d = _kotak(f"rumah{sisi}_{i}", (3.0, lebar - 0.04, tinggi), (x_muka + sisi * 1.5, yc, tinggi / 2))
        d.data.materials.append(bahan.dinding_plester(f"dinding{warna}", warna, kelupas=rnd.uniform(0.2, 0.6)))
        bahan.beri_garis_tepi(d, 0.01)
        # plint bawah lebih gelap (cipratan hujan)
        pl = _kotak(f"plint{sisi}_{i}", (0.06, lebar - 0.04, 0.45), (x_muka - sisi * 0.0, yc, 0.225))
        pl.data.materials.append(bahan.warna(f"plint{warna}", tuple(int(c * 0.62) for c in warna), 0.95, noda=0.6))
        # pintu + jendela
        if rnd.random() < 0.8:
            yp = yc + rnd.uniform(-lebar * 0.25, lebar * 0.25)
            _pintu(f"pintu{sisi}_{i}", (x_muka - sisi * 0.03, yp, 0.0), arah, rnd)
            yj = yp + (1.2 if yp < yc else -1.2)
        else:
            yj = yc
        _jendela(f"jendela{sisi}_{i}", (x_muka - sisi * 0.02, yj, 1.55), rnd.uniform(0.8, 1.1), 1.0, arah, rnd)
        titik_jendela.append((x_muka, yj, 1.55))
        if tinggi > 4.0:
            _jendela(f"jendelaatas{sisi}_{i}", (x_muka - sisi * 0.02, yc, 3.9), 0.9, 0.8, arah, rnd)
        # atap seng: emperan menjorok ke gang
        if rnd.random() < 0.75:
            # lebar seng sepanjang gang (y), miring turun ke tengah gang
            em = _seng(f"emperan{sisi}_{i}", lebar + 0.1, 1.2,
                       (x_muka - sisi * 0.5, yc, min(tinggi, 3.0) - 0.15), 0.0)
            em.rotation_euler = (-sisi * 0.22, 0, math.pi / 2)
            # tiang penyangga
            tg = _tabung(f"tiang{sisi}_{i}", 0.04, min(tinggi, 3.0) - 0.3, 10, bevel=0.005)
            tg.location = (x_muka - sisi * 0.95, yc - lebar / 2 + 0.2, 0)
            tg.data.materials.append(bahan.warna("kayu_tua", (120, 84, 52), 0.8, noda=0.4, skala_noda=12))
        # atap genteng/seng di puncak
        _seng(f"atap{sisi}_{i}", lebar + 0.2, 3.4, (x_muka + sisi * 1.4, yc, tinggi + 0.3), 0.0).rotation_euler = \
            (-sisi * 0.3, 0, math.pi / 2)
        # pot tanaman di depan rumah
        for k in range(rnd.randint(0, 3)):
            _pot(f"pot{sisi}_{i}_{k}", (x_muka - sisi * rnd.uniform(0.25, 0.45),
                                        y + rnd.uniform(0.3, lebar - 0.3), 0.0), rnd, rnd.uniform(0.7, 1.2))
        y += lebar
        i += 1
    return titik_jendela


def _genangan(rnd):
    """Genangan air sisa hujan yang memantulkan langit senja."""
    air = bahan.warna("genangan", (24, 28, 36), 0.03)
    for k, (x, y, sx, sy) in enumerate(((-1.0, 2.9, 0.4, 0.7), (0.9, 4.6, 0.7, 1.1), (-0.3, 9.5, 0.6, 1.3))):
        me = bpy.data.meshes.new(f"genangan{k}")
        bm = bmesh.new()
        n = 28
        vs = []
        for i in range(n):
            a = i * math.tau / n
            r = 1 + 0.25 * math.sin(a * 3 + k) + 0.12 * math.sin(a * 7 + 2 * k)
            vs.append(bm.verts.new((math.cos(a) * r * sx, math.sin(a) * r * sy, 0)))
        bm.faces.new(vs)
        bm.to_mesh(me)
        bm.free()
        o = _obj(f"genangan{k}", me)
        o.location = (x, y, 0.004)
        o.data.materials.append(air)


def _sampah(rnd):
    """Daun kering, tutup botol dan kertas kecil berserakan supaya jalan tidak polos."""
    daun = [bahan.warna(f"daun_kering{i}", c, 0.8) for i, c in enumerate(((150, 96, 44), (176, 126, 60), (110, 76, 40)))]
    for k in range(70):
        d = _bola(f"daun_kering_{k}", 0.05, 8, 6)
        d.scale = (0.45, 1.0, 0.08)
        d.location = (rnd.uniform(-1.6, 1.6), rnd.uniform(-2.5, 16), 0.008)
        d.rotation_euler = (rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3), rnd.uniform(0, math.tau))
        d.data.materials.append(rnd.choice(daun))
    for k in range(10):
        t = _tabung(f"tutup_botol_{k}", 0.016, 0.006, 12, bevel=0.002)
        t.location = (rnd.uniform(-1.5, 1.5), rnd.uniform(-2, 10), 0.0)
        t.data.materials.append(bahan.warna(f"tutup{k % 3}", ((200, 40, 30), (230, 200, 60), (60, 120, 200))[k % 3], 0.3, logam=0.7))
    for k in range(6):
        kt = _kotak(f"kertas_{k}", (0.12, 0.09, 0.003), (rnd.uniform(-1.4, 1.4), rnd.uniform(-1.5, 12), 0.003))
        kt.rotation_euler = (0, 0, rnd.uniform(0, math.tau))
        kt.data.materials.append(bahan.warna("kertas", (230, 222, 200), 0.9, noda=0.5, skala_noda=20))


def gerobak_bakso(lokasi=(0, 0, 0), arah=0.0, nama="gerobak"):
    """Objek utama yang detail: gerobak bakso dengan etalase kaca, dandang, mangkuk,
    botol saus, roda jari-jari, atap seng kecil, dan bohlam hangat di bawah atap."""
    akar = bpy.data.objects.new(nama, None)
    bpy.context.scene.collection.objects.link(akar)

    def anak(o):
        o.parent = akar
        return o

    cat = bahan.logam_karat("cat_gerobak", (40, 128, 124), karat=0.25)
    putih = bahan.warna("cat_putih", (236, 228, 206), 0.5, noda=0.3)
    kayu = bahan.papan_kayu("kayu_gerobak", (150, 100, 60), 0.1)
    alu = bahan.warna("aluminium", (196, 198, 200), 0.28, logam=1.0)
    kaca = bahan.warna("kaca_bening", (220, 235, 240), 0.05)
    kaca.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = 0.95

    P, L, T = 1.5, 0.62, 0.78      # panjang (x), lebar (y), tinggi badan
    z0 = 0.32
    b = anak(_kotak(nama + "_badan", (P, L, T), (0, 0, z0 + T / 2)))
    b.modifiers.new("bevel", "BEVEL").width = 0.02
    b.data.materials.append(cat)
    bahan.beri_garis_tepi(b, 0.01)
    # list putih dan panel depan
    for dz in (0.03, T - 0.03):
        lst = anak(_kotak(nama + "_list", (P + 0.02, L + 0.02, 0.05), (0, 0, z0 + dz)))
        lst.data.materials.append(putih)
    for i, dx in enumerate((-0.45, 0.0, 0.45)):
        pn = anak(_kotak(nama + f"_panel{i}", (0.36, 0.02, T - 0.22), (dx, -L / 2 - 0.01, z0 + T / 2)))
        pn.data.materials.append(putih if i == 1 else bahan.warna("panel_kuning", (232, 190, 80), 0.55))
        bahan.beri_garis_tepi(pn, 0.005)
    # tulisan di panel tengah
    tx = bpy.data.curves.new(nama + "_tulisan", "FONT")
    tx.body = "BAKSO"
    tx.size = 0.15
    tx.extrude = 0.008
    tx.align_x = "CENTER"
    tx.align_y = "CENTER"
    to = anak(_obj(nama + "_tulisan", tx))
    to.location = (0, -L / 2 - 0.03, z0 + T / 2 + 0.08)
    to.rotation_euler = (math.pi / 2, 0, 0)
    to.data.materials.append(bahan.warna("tulisan_merah", (190, 40, 36), 0.5))
    tx2 = bpy.data.curves.new(nama + "_tulisan2", "FONT")
    tx2.body = "MAS DARMO"
    tx2.size = 0.06
    tx2.extrude = 0.005
    tx2.align_x = "CENTER"
    to2 = anak(_obj(nama + "_tulisan2", tx2))
    to2.location = (0, -L / 2 - 0.03, z0 + T / 2 - 0.12)
    to2.rotation_euler = (math.pi / 2, 0, 0)
    to2.data.materials.append(bahan.warna("tulisan_gelap", (40, 40, 50), 0.5))
    # gambar mangkuk sederhana di panel kiri/kanan (lingkaran merah putih)
    for dx in (-0.45, 0.45):
        mk = anak(_tabung(nama + "_logo", 0.1, 0.01, 24, bevel=0.003))
        mk.location = (dx, -L / 2 - 0.02, z0 + T / 2)
        mk.rotation_euler = (math.pi / 2, 0, 0)
        mk.data.materials.append(bahan.warna("logo_merah", (210, 60, 50), 0.5))

    # roda jari-jari
    ban = bahan.warna("ban", (26, 26, 28), 0.8)
    for s in (-1, 1):
        cx, cy = -P * 0.18, s * (L / 2 + 0.06)
        bpy.ops.mesh.primitive_torus_add(major_radius=0.3, minor_radius=0.03, location=(0, 0, 0))
        tr = bpy.context.active_object
        tr.name = nama + f"_ban{s}"
        anak(tr)
        tr.location = (cx, cy, 0.31)
        tr.rotation_euler = (math.pi / 2, 0, 0)
        tr.data.materials.append(ban)
        for k in range(12):
            a = k * math.tau / 12
            j = anak(_garis(nama + f"_jari{s}{k}", [(cx, cy, 0.31), (cx + math.cos(a) * 0.28, cy, 0.31 + math.sin(a) * 0.28)],
                            0.004, alu))
        hub = anak(_bola(nama + f"_hub{s}", 0.04, 12, 8))
        hub.location = (cx, cy, 0.31)
        hub.data.materials.append(alu)
    # kaki penyangga + pegangan dorong
    kk = anak(_tabung(nama + "_kaki", 0.025, 0.34, 10, bevel=0.005))
    kk.location = (P * 0.42, 0, 0)
    kk.data.materials.append(kayu)
    for s in (-1, 1):
        pg = anak(_garis(nama + f"_pegangan{s}", [(P / 2, s * 0.22, z0 + T * 0.75), (P / 2 + 0.45, s * 0.24, z0 + T * 0.95),
                                                    (P / 2 + 0.6, s * 0.24, z0 + T * 0.98)], 0.02, kayu))
    # etalase kaca di atas
    zt = z0 + T
    E, Lb, Te = P * 0.62, L * 0.9, 0.5
    ex = -P * 0.17
    for dy in (-Lb / 2, Lb / 2):
        g = anak(_kotak(nama + "_kaca", (E, 0.01, Te), (ex, dy, zt + Te / 2)))
        g.data.materials.append(kaca)
    for dx in (-E / 2, E / 2):
        g = anak(_kotak(nama + "_kacasisi", (0.01, Lb, Te), (ex + dx, 0, zt + Te / 2)))
        g.data.materials.append(kaca)
    for dx in (-E / 2, E / 2):
        for dy in (-Lb / 2, Lb / 2):
            r = anak(_kotak(nama + "_rangka", (0.03, 0.03, Te), (ex + dx, dy, zt + Te / 2)))
            r.data.materials.append(alu)
    for dz in (0.0, Te):
        r = anak(_kotak(nama + "_rangkah", (E + 0.03, Lb + 0.03, 0.025), (ex, 0, zt + dz)))
        r.data.materials.append(alu)
    # isi etalase: mi kuning, bihun, bakso, mangkuk bertumpuk
    mi = bahan.warna("mi_kuning", (236, 196, 90), 0.6, noda=0.3, skala_noda=40)
    bihun = bahan.warna("bihun", (240, 236, 226), 0.6, noda=0.2, skala_noda=40)
    for i, (dx, m) in enumerate(((-0.2, mi), (0.0, bihun))):
        for k in range(5):
            gu = anak(_bola(nama + f"_mi{i}{k}", 0.06, 12, 8))
            gu.scale = (1.2, 1.0, 0.5)
            gu.location = (ex + dx + (k % 2) * 0.05, -0.1 + k * 0.05, zt + 0.06 + (k // 3) * 0.04)
            gu.data.materials.append(m)
    nampan = anak(_tabung(nama + "_nampan", 0.13, 0.03, 24, bevel=0.005))
    nampan.location = (ex + 0.2, 0.0, zt + 0.02)
    nampan.data.materials.append(alu)
    bkso = bahan.warna("bakso", (150, 120, 100), 0.6, noda=0.4, skala_noda=30)
    rnd = random.Random(3)
    for k in range(14):
        a, rr = rnd.uniform(0, math.tau), rnd.uniform(0, 0.09)
        bb = anak(_bola(nama + f"_bakso{k}", 0.028, 12, 8))
        bb.location = (ex + 0.2 + math.cos(a) * rr, math.sin(a) * rr, zt + 0.07 + (k // 8) * 0.04)
        bb.data.materials.append(bkso)
    putih_k = bahan.warna("keramik", (240, 238, 232), 0.2)
    motif = bahan.warna("keramik_ayam", (200, 60, 50), 0.3)
    for k in range(4):
        mg = anak(_kerucut(nama + f"_mangkuk{k}", 0.06, 0.1, 0.07, 24))
        mg.location = (ex + E / 2 - 0.12, 0.12, zt + 0.01 + k * 0.045)
        mg.data.materials.append(putih_k)
        bahan.beri_garis_tepi(mg, 0.003)
        if k == 3:
            ln = anak(_tabung(nama + "_motif", 0.098, 0.012, 24, bevel=0.002))
            ln.location = (ex + E / 2 - 0.12, 0.12, zt + 0.17)
            ln.data.materials.append(motif)
    # dandang aluminium besar di ujung + tutup + uap tipis
    dd = anak(_tabung(nama + "_dandang", 0.24, 0.5, 40, bevel=0.02))
    dd.location = (P * 0.3, 0, zt)
    dd.data.materials.append(alu)
    bahan.beri_garis_tepi(dd, 0.008)
    tp = anak(_kerucut(nama + "_tutup", 0.25, 0.08, 0.1, 40))
    tp.location = (P * 0.3, 0, zt + 0.5)
    tp.data.materials.append(alu)
    pg = anak(_bola(nama + "_pegangantutup", 0.04, 12, 8))
    pg.location = (P * 0.3, 0, zt + 0.62)
    pg.data.materials.append(bahan.warna("hitam_kilap", (18, 18, 22), 0.25))
    # botol saus, kecap, sambal, cuka
    for k, (w, h) in enumerate((((190, 40, 30), 0.2), ((60, 30, 20), 0.22), ((220, 80, 30), 0.16), ((230, 220, 180), 0.2))):
        bt = anak(_tabung(nama + f"_botol{k}", 0.035, h, 16, bevel=0.01))
        bt.location = (P * 0.07 + (k % 2) * 0.08, -0.2 + (k // 2) * 0.09, zt)
        bt.data.materials.append(bahan.warna(f"botol{k}", w, 0.15))
        bahan.beri_garis_tepi(bt, 0.003)
        tt = anak(_kerucut(nama + f"_tutupbotol{k}", 0.03, 0.008, 0.05, 12))
        tt.location = (bt.location.x, bt.location.y, zt + h)
        tt.data.materials.append(bahan.warna("tutup_botol", (240, 240, 240), 0.4))
    # atap kecil di atas gerobak (tiang + seng)
    for dx in (-P / 2 + 0.05, P / 2 - 0.05):
        for dy in (-L / 2 + 0.03, L / 2 - 0.03):
            tg = anak(_tabung(nama + "_tiangatap", 0.018, 1.15, 10, bevel=0.004))
            tg.location = (dx, dy, zt)
            tg.data.materials.append(kayu)
    at = _seng(nama + "_atap", P + 0.35, L + 0.4, (0, 0, zt + 1.2), 0.0)
    anak(at)
    at.rotation_euler = (0.12, 0, 0)
    at.data.materials.clear()
    at.data.materials.append(bahan.warna("seng_hijau", (70, 130, 110), 0.5, logam=0.3, noda=0.6, skala_noda=4))
    # bohlam hangat menggantung dengan kap seng
    kabel = anak(_garis(nama + "_kabel", [(0, 0, zt + 1.18), (0.02, 0, zt + 1.0), (0, 0, zt + 0.92)], 0.006,
                        bahan.warna("kabel", (20, 20, 22), 0.5)))
    kap = anak(_kerucut(nama + "_kap", 0.16, 0.04, 0.09, 32))
    kap.location = (0, 0, zt + 0.86)
    kap.modifiers.new("tebal", "SOLIDIFY").thickness = 0.008
    kap.data.materials.append(bahan.warna("kap_enamel", (230, 226, 210), 0.35))
    bahan.beri_garis_tepi(kap, 0.005)
    bh = anak(_bola(nama + "_bohlam", 0.05, 16, 12))
    bh.scale = (1, 1, 1.25)
    bh.location = (0, 0, zt + 0.84)
    bh.data.materials.append(bahan.warna("bohlam_nyala", (255, 190, 110), 0.2, emisi=60))
    lampu = bpy.data.lights.new(nama + "_lampu", "POINT")
    lampu.energy = 160
    lampu.color = (1.0, 0.62, 0.32)
    lampu.shadow_soft_size = 0.06
    lo = anak(_obj(nama + "_lampu", lampu))
    lo.location = (0, 0, zt + 0.78)

    akar.location = lokasi
    akar.rotation_euler = (0, 0, math.radians(arah))
    return akar, lo


def bangun(seed: int = 11):
    """Bangun seluruh gang. Kembalikan kamus titik penting."""
    rnd = random.Random(seed)
    bahan.langit_senja(atas=(34, 58, 170), tengah=(126, 62, 150), bawah=(255, 128, 58), kuat=1.1)
    # matahari senja rendah: satu-satunya cahaya kunci hangat
    sun = bpy.data.lights.new("matahari", "SUN")
    sun.energy = 7.5
    sun.color = (1.0, 0.5, 0.22)
    sun.angle = math.radians(2.5)
    so = _obj("matahari", sun)
    so.rotation_euler = (math.radians(72), 0, math.radians(8))

    # jalan cor dengan retakan + selokan di kedua sisi
    jalan = _kotak("jalan", (LEBAR_GANG - 0.6, PANJANG + 12, 0.1), (0, PANJANG / 2 - 2, -0.05))
    mj = bahan.warna("cor_jalan", (150, 140, 128), 0.92, noda=0.6, skala_noda=1.2)
    nt = mj.node_tree
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.feature = "DISTANCE_TO_EDGE"
    vor.inputs["Scale"].default_value = 1.4
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.4
    bump.invert = True
    rr = nt.nodes.new("ShaderNodeMapRange")
    rr.inputs["From Max"].default_value = 0.03
    nt.links.new(vor.outputs["Distance"], rr.inputs["Value"])
    nt.links.new(rr.outputs["Result"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], nt.nodes["Principled BSDF"].inputs["Normal"])
    jalan.data.materials.append(mj)
    for s in (-1, 1):
        sl = _kotak(f"selokan{s}", (0.3, PANJANG + 12, 0.1), (s * (LEBAR_GANG / 2 - 0.15), PANJANG / 2 - 2, -0.12))
        sl.data.materials.append(bahan.warna("air_selokan", (40, 46, 44), 0.08, noda=0.4))
        tb = _kotak(f"bibirselokan{s}", (0.08, PANJANG + 12, 0.12), (s * (LEBAR_GANG / 2 - 0.34), PANJANG / 2 - 2, 0.0))
        tb.data.materials.append(bahan.warna("bibir_selokan", (120, 116, 108), 0.9, noda=0.5))

    jendela = _rumah_deret(-1, rnd) + _rumah_deret(1, rnd)
    # kabut senja di sepanjang gang (berkas cahaya matahari terlihat di udara)
    bahan.kabut((LEBAR_GANG + 1.0, PANJANG + 14, 7.5), (0, PANJANG / 2 + 1, 3.75), kerapatan=0.011)
    _genangan(rnd)
    _sampah(rnd)

    # tiang listrik + kabel melintang yang melendut
    kabel = bahan.warna("kabel", (20, 20, 22), 0.5)
    for k, y in enumerate((5.0, 14.0, 24.0)):
        x = (-1 if k % 2 else 1) * (LEBAR_GANG / 2 - 0.5)
        tg = _tabung(f"tiang_listrik{k}", 0.08, 6.5, 16, bevel=0.01)
        tg.location = (x, y, 0)
        tg.data.materials.append(bahan.warna("beton_tiang", (170, 168, 160), 0.8, noda=0.5))
        bahan.beri_garis_tepi(tg, 0.008)
        lengan = _kotak(f"palang{k}", (1.0, 0.08, 0.08), (x, y, 6.2))
        lengan.data.materials.append(bahan.warna("besi_karat", (96, 80, 72), 0.55, logam=0.6, noda=0.6))
        for j in range(4):
            ujung = (-x + rnd.uniform(-0.3, 0.3), y + rnd.uniform(-6, 6), rnd.uniform(4.0, 5.2))
            awal = (x + rnd.uniform(-0.4, 0.4), y, 6.15)
            tengah = ((awal[0] + ujung[0]) / 2, (awal[1] + ujung[1]) / 2, min(awal[2], ujung[2]) - rnd.uniform(0.3, 0.7))
            _garis(f"kabel{k}_{j}", [awal, tengah, ujung], 0.008, kabel)
        # sepanjang gang
        if k < 2:
            _garis(f"kabelpanjang{k}", [(x, y, 6.1), ((x + x) / 2, y + 4.5, 5.4), (x, y + 9.0 if k == 0 else 24.0, 6.1)],
                   0.01, kabel)

    # jemuran melintang di dua tempat, dengan pakaian
    tali = bahan.warna("tali_jemuran", (220, 210, 190), 0.8)
    for k, y in enumerate((4.6, 11.0)):
        z = 3.35 + k * 0.15
        _garis(f"jemuran{k}", [(-LEBAR_GANG / 2, y, z), (0, y + 0.1, z - 0.25), (LEBAR_GANG / 2, y + 0.2, z)], 0.006, tali)
        n = rnd.randint(4, 6)
        for j in range(n):
            t = (j + 0.7) / (n + 0.4)
            x = -LEBAR_GANG / 2 + t * LEBAR_GANG
            zz = z - 0.25 * (1 - (2 * t - 1) ** 2)
            _pakaian(f"pakaian{k}_{j}", (x, y + 0.1 * t, zz), rnd.choice(["kaus", "celana", "sarung", "handuk", "kaus"]),
                     rnd.choice(PALET_KAIN), rnd)

    # latar jauh: kubah musala + pepohonan + rumah gelap
    km = _bola("kubah", 1.3, 32, 16)
    km.scale = (1, 1, 1.15)
    km.location = (1.5, PANJANG + 4, 5.2)
    km.data.materials.append(bahan.warna("kubah_hijau", (60, 110, 96), 0.4, logam=0.3))
    mr = _tabung("menara", 0.35, 9.0, 16, bevel=0.02)
    mr.location = (-2.6, PANJANG + 6, 0)
    mr.data.materials.append(bahan.warna("menara", (210, 200, 180), 0.8, noda=0.4))
    ujm = _kerucut("ujung_menara", 0.5, 0.02, 1.2, 16)
    ujm.location = (-2.6, PANJANG + 6, 9.0)
    ujm.data.materials.append(bahan.warna("kubah_hijau", (60, 110, 96), 0.4, logam=0.3))
    rumah_l = _kotak("rumah_latar", (14, 3, 4.2), (0, PANJANG + 4, 2.1))
    rumah_l.data.materials.append(bahan.warna("latar_gelap", (90, 70, 80), 0.9, noda=0.5))
    for k in range(9):
        p = _bola(f"pohon_latar{k}", rnd.uniform(1.0, 1.8), 16, 10)
        p.location = (rnd.uniform(-8, 8), PANJANG + rnd.uniform(6, 10), rnd.uniform(4.5, 6.5))
        p.data.materials.append(bahan.warna("pohon_jauh", (50, 70, 60), 0.9, noda=0.5, skala_noda=3))

    return {"jendela": jendela}


def latar_depan(rnd_seed=5):
    """Benda di lapisan depan (dekat kamera, biasanya kabur karena kedalaman bidang)."""
    rnd = random.Random(rnd_seed)
    _pot("pot_depan_kiri", (-0.95, -1.45, 0), rnd, 1.4)
    kr = _kotak("krat_depan", (0.55, 0.4, 0.35), (0.72, -1.75, 0.175))
    kr.rotation_euler = (0, 0, 0.3)
    kr.data.materials.append(bahan.warna("krat_merah", (180, 50, 40), 0.6, noda=0.3))
    bahan.beri_garis_tepi(kr, 0.008)
    for i in range(6):
        bt = _tabung(f"botol_krat{i}", 0.04, 0.3, 12, bevel=0.01)
        bt.location = (0.59 + (i % 3) * 0.13, -1.83 + (i // 3) * 0.16, 0.3)
        bt.data.materials.append(bahan.warna("botol_hijau", (40, 110, 60), 0.1))
    ember = _kerucut("ember_depan", 0.16, 0.2, 0.3, 24)
    ember.location = (1.05, -1.0, 0)
    ember.data.materials.append(bahan.warna("ember_biru", (40, 120, 190), 0.4))
    bahan.beri_garis_tepi(ember, 0.006)


def drum(nama, pos, warna=(60, 110, 150), miring=0.0):
    """Drum minyak bekas berkarat dengan cincin penguat."""
    d = _tabung(nama, 0.29, 0.88, 40, bevel=0.015)
    d.location = pos
    d.rotation_euler = (miring, 0, 0)
    d.data.materials.append(bahan.logam_karat(f"drum{warna}", warna, 0.6))
    bahan.beri_garis_tepi(d, 0.01)
    for z in (0.29, 0.59):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.295, minor_radius=0.012, location=(0, 0, 0))
        r = bpy.context.active_object
        r.name = nama + "_cincin"
        r.parent = d
        r.location = (0, 0, z)
        r.data.materials.append(bahan.logam_karat(f"drum{warna}", warna, 0.6))
    return d


def karung(nama, pos, rnd):
    me = bpy.data.meshes.new(nama)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bm.to_mesh(me)
    bm.free()
    o = _obj(nama, me)
    o.location = pos
    o.scale = (0.32, 0.22, 0.38)
    o.rotation_euler = (0, rnd.uniform(-0.2, 0.2), rnd.uniform(0, 3))
    o.modifiers.new("halus", "SUBSURF").levels = 3
    tx = bpy.data.textures.new(nama + "_tx", "CLOUDS")
    tx.noise_scale = 0.4
    dp = o.modifiers.new("kerut", "DISPLACE")
    dp.texture = tx
    dp.strength = 0.08
    for p in me.polygons:
        p.use_smooth = True
    m = bahan.warna("karung_goni", (196, 170, 120), 0.95, noda=0.5, skala_noda=60)
    o.data.materials.append(m)
    bahan.beri_garis_tepi(o, 0.01)
    return o


def krat_kayu(nama, pos, rot=0.0, ukuran=(0.6, 0.45, 0.4)):
    akar = bpy.data.objects.new(nama, None)
    bpy.context.scene.collection.objects.link(akar)
    kayu = bahan.papan_kayu("krat_kayu", (170, 130, 80), 0.09)
    px, py, pz = ukuran
    for i in range(3):
        z = 0.03 + i * pz / 3 + pz / 8
        for s in (-1, 1):
            a = _kotak(f"{nama}_bilah{i}{s}", (px, 0.02, pz / 4.2), (0, s * py / 2, z))
            a.parent = akar
            a.data.materials.append(kayu)
            b = _kotak(f"{nama}_bilahs{i}{s}", (0.02, py, pz / 4.2), (s * px / 2, 0, z))
            b.parent = akar
            b.data.materials.append(kayu)
    for sx in (-1, 1):
        for sy in (-1, 1):
            t = _kotak(f"{nama}_tiang", (0.04, 0.04, pz), (sx * (px / 2 - 0.02), sy * (py / 2 - 0.02), pz / 2))
            t.parent = akar
            t.data.materials.append(kayu)
            bahan.beri_garis_tepi(t, 0.005)
    dasar = _kotak(f"{nama}_dasar", (px, py, 0.02), (0, 0, 0.01))
    dasar.parent = akar
    dasar.data.materials.append(kayu)
    akar.location = pos
    akar.rotation_euler = (0, 0, rot)
    return akar


def bangku(nama, pos, rot=0.0, panjang=1.4):
    akar = bpy.data.objects.new(nama, None)
    bpy.context.scene.collection.objects.link(akar)
    kayu = bahan.papan_kayu("bangku_kayu", (128, 86, 52), 0.12, arah="X")
    d = _kotak(nama + "_dudukan", (panjang, 0.3, 0.05), (0, 0, 0.45))
    d.parent = akar
    d.data.materials.append(kayu)
    bahan.beri_garis_tepi(d, 0.006)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k = _kotak(nama + "_kaki", (0.05, 0.05, 0.45), (sx * (panjang / 2 - 0.08), sy * 0.1, 0.225))
            k.parent = akar
            k.rotation_euler = (sy * 0.08, 0, 0)
            k.data.materials.append(kayu)
    akar.location = pos
    akar.rotation_euler = (0, 0, rot)
    return akar


def sangkar(nama, pos):
    """Sangkar burung bambu menggantung, dengan burung kecil."""
    akar = bpy.data.objects.new(nama, None)
    bpy.context.scene.collection.objects.link(akar)
    bambu = bahan.warna("bambu", (200, 170, 110), 0.7)
    for k in range(16):
        a = k * math.tau / 16
        g = _garis(f"{nama}_jeruji{k}", [(math.cos(a) * 0.17, math.sin(a) * 0.17, 0),
                                          (math.cos(a) * 0.17, math.sin(a) * 0.17, 0.34),
                                          (math.cos(a) * 0.04, math.sin(a) * 0.04, 0.44)], 0.004, bambu, akar)
    alas = _tabung(nama + "_alas", 0.19, 0.04, 24, bevel=0.01)
    alas.parent = akar
    alas.data.materials.append(bahan.warna("alas_sangkar", (140, 60, 40), 0.5))
    _garis(nama + "_gantung", [(0, 0, 0.44), (0, 0, 0.9)], 0.004, bahan.warna("kabel", (20, 20, 22), 0.5), akar)
    brg = _bola(nama + "_burung", 0.05, 16, 10)
    brg.parent = akar
    brg.scale = (0.8, 1.3, 0.9)
    brg.location = (0, 0, 0.14)
    brg.data.materials.append(bahan.warna("burung", (210, 170, 60), 0.5))
    kp = _bola(nama + "_kepalaburung", 0.035, 12, 8)
    kp.parent = akar
    kp.location = (0, -0.06, 0.2)
    kp.data.materials.append(bahan.warna("burung", (210, 170, 60), 0.5))
    pr = _kerucut(nama + "_paruh", 0.012, 0.0, 0.03, 8)
    pr.parent = akar
    pr.location = (0, -0.09, 0.2)
    pr.rotation_euler = (math.pi / 2, 0, 0)
    pr.data.materials.append(bahan.warna("paruh", (230, 120, 40), 0.4))
    akar.location = pos
    return akar


def papan_nama(nama, pos, teks, warna=(200, 50, 40), rot_z=0.0):
    akar = bpy.data.objects.new(nama, None)
    bpy.context.scene.collection.objects.link(akar)
    p = _kotak(nama + "_papan", (1.1, 0.04, 0.42), (0, 0, 0))
    p.parent = akar
    p.data.materials.append(bahan.logam_karat("papan" + str(warna), warna, 0.35))
    bahan.beri_garis_tepi(p, 0.008)
    tx = bpy.data.curves.new(nama + "_teks", "FONT")
    tx.body = teks
    tx.size = 0.17
    tx.extrude = 0.006
    tx.align_x = "CENTER"
    tx.align_y = "CENTER"
    t = _obj(nama + "_teks", tx)
    t.parent = akar
    t.location = (0, -0.03, 0)
    t.rotation_euler = (math.pi / 2, 0, 0)
    t.data.materials.append(bahan.warna("teks_putih", (245, 240, 225), 0.5))
    akar.location = pos
    akar.rotation_euler = (0, 0, rot_z)
    return akar


def perabot(rnd_seed=9):
    """Benda-benda rapat di sekitar gerobak supaya gang terasa ramai dan hidup."""
    rnd = random.Random(rnd_seed)
    xk = -LEBAR_GANG / 2 + 0.55
    xn = LEBAR_GANG / 2 - 0.55
    drum("drum1", (xk, 2.6, 0), (60, 110, 150))
    drum("drum2", (xk + 0.05, 3.25, 0), (170, 60, 40))
    krat_kayu("krat1", (xk + 0.1, 4.0, 0), 0.2)
    krat_kayu("krat2", (xk + 0.12, 4.0, 0.4), 0.05, (0.5, 0.4, 0.35))
    karung("karung1", (xk + 0.2, 1.7, 0.3), rnd)
    karung("karung2", (xk + 0.45, 1.95, 0.25), rnd)
    bangku("bangku1", (xn - 0.15, 0.6, 0), math.pi / 2, 1.3)
    sangkar("sangkar1", (xn - 0.3, 1.2, 2.15))
    papan_nama("papan1", (xk - 0.25, 5.6, 2.55), "WARUNG BU NARTI", (40, 90, 140), -math.pi / 2)
    drum("drum3", (xn, 6.5, 0), (90, 130, 80))
    krat_kayu("krat3", (xn - 0.05, 7.3, 0), -0.3)
    for k in range(3):
        _pot(f"pot_gantung{k}", (xk - 0.1, 7.5 + k * 0.6, 0), rnd, 0.9)
