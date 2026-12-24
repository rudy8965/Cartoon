"""Barang bawaan tokoh koleksi (dipegang tangan). Semua dibuat dari bentuk dasar.

buat(jenis, nama, u) -> [(objek_akar, offset_dari_tangan)]
Titik asal tiap barang = titik pegangan.
"""
from __future__ import annotations

import math

from mathutils import Vector

from .pembuat import (_bahan, _bola, _garis, _kosong, _kotak, _putar, _silinder, _tabung, bahan_anyaman,
                      bahan_kaca, polos)


def _g(o, t, u):
    _garis(o, t * u)
    return o


def _akar(nama):
    return _kosong(nama)


def buat(jenis, nama, u, *opsi):
    f = globals().get(f"_b_{jenis}")
    if f is None:
        raise KeyError(f"barang tidak dikenal: {jenis}")
    return f(nama, u, *opsi)


def _b_kipas_sate(n, u):
    a = _akar(f"{n}_kipas")
    gg = _silinder(f"{n}_gagang_kipas", 0.008 * u, 0.12 * u, (0, 0, 0.0), a)
    _bahan(gg, polos("bambu", (200, 168, 100)))
    k = _kotak(f"{n}_daun_kipas", (0.16 * u, 0.012 * u, 0.14 * u), (0, 0, 0.12 * u), a, bevel=0.15)
    _g(_bahan(k, bahan_anyaman((214, 178, 110))), 0.006, u)
    return [(a, (0, -0.02, 0.0))]


def _b_sate(n, u):
    a = _akar(f"{n}_sate")
    for i in range(4):
        x = (i - 1.5) * 0.022 * u
        t = _silinder(f"{n}_tusuk", 0.003 * u, 0.24 * u, (x, 0, 0.06 * u), a, rot=(0, math.radians((i - 1.5) * 6), 0))
        _bahan(t, polos("bambu", (200, 168, 100)))
        for k in range(4):
            d = _bola(f"{n}_daging", 0.016 * u, (x + (i - 1.5) * 0.004 * k * u, 0, 0.09 * u + k * 0.035 * u), a,
                      skala=(1, 1, 0.85))
            _g(_bahan(d, polos("daging_sate", (130, 62, 30), kasar=0.5)), 0.004, u)
    return [(a, (0, -0.02, 0.02))]


def _b_botol_jamu(n, u):
    a = _akar(f"{n}_botol")
    b = _silinder(f"{n}_badan_botol", 0.03 * u, 0.16 * u, (0, 0, 0.04 * u), a)
    _g(_bahan(b, bahan_kaca((214, 150, 40))), 0.006, u)
    lh = _silinder(f"{n}_leher_botol", 0.012 * u, 0.06 * u, (0, 0, 0.15 * u), a)
    _g(_bahan(lh, bahan_kaca((214, 150, 40))), 0.004, u)
    tp = _silinder(f"{n}_tutup_botol", 0.014 * u, 0.02 * u, (0, 0, 0.19 * u), a)
    _bahan(tp, polos("tutup_merah", (200, 50, 40)))
    return [(a, (0, -0.02, 0.0))]


def _b_gelas(n, u):
    a = _akar(f"{n}_gelas")
    g = _silinder(f"{n}_badan_gelas", 0.03 * u, 0.08 * u, (0, 0, 0.02 * u), a, r_atas=0.036 * u)
    _g(_bahan(g, bahan_kaca((230, 200, 120))), 0.005, u)
    return [(a, (0, -0.03, 0.0))]


def _b_tongkat_lampu(n, u):
    a = _akar(f"{n}_tongkat_lampu")
    gg = _silinder(f"{n}_gagang_lampu", 0.018 * u, 0.1 * u, (0, 0, 0), a)
    _g(_bahan(gg, polos("hitam_plastik", (30, 30, 34), kasar=0.4)), 0.005, u)
    nyala = _silinder(f"{n}_nyala", 0.022 * u, 0.32 * u, (0, 0, 0.2 * u), a)
    m = polos("lampu_merah", (240, 60, 40), kasar=0.3, kuat=0.6)
    _g(_bahan(nyala, m), 0.006, u)
    for k in range(3):
        p = _silinder(f"{n}_pita_putih", 0.0225 * u, 0.03 * u, (0, 0, (0.1 + 0.1 * k) * u), a)
        _bahan(p, polos("putih_pantul", (245, 245, 240), kuat=0.5))
    return [(a, (0, -0.02, 0.0))]


def _b_peluit(n, u):
    a = _akar(f"{n}_peluit")
    p = _bola(f"{n}_bola_peluit", 0.02 * u, (0, 0, 0), a, skala=(1.4, 1, 1))
    _g(_bahan(p, polos("logam", (200, 200, 205), kasar=0.25)), 0.004, u)
    return [(a, (0, -0.03, 0.03))]


def _b_pemadam(n, u):
    a = _akar(f"{n}_pemadam")
    t = _silinder(f"{n}_tabung_pemadam", 0.06 * u, 0.3 * u, (0, 0, -0.12 * u), a)
    _g(_bahan(t, polos("merah_pemadam", (210, 40, 34), kasar=0.3)), 0.008, u)
    kp = _bola(f"{n}_kepala_pemadam", 0.06 * u, (0, 0, 0.03 * u), a, skala=(1, 1, 0.6))
    _g(_bahan(kp, polos("merah_pemadam", (210, 40, 34))), 0.006, u)
    gg = _kotak(f"{n}_gagang_pemadam", (0.09 * u, 0.02 * u, 0.025 * u), (0.02 * u, 0, 0.07 * u), a, bevel=0.3)
    _g(_bahan(gg, polos("hitam_plastik", (30, 30, 34))), 0.004, u)
    lb = _kotak(f"{n}_label_pemadam", (0.07 * u, 0.012 * u, 0.09 * u), (0, -0.058 * u, -0.1 * u), a, bevel=0.1)
    _bahan(lb, polos("putih_label", (240, 236, 226), kuat=0.4))
    sl = _putar(f"{n}_selang", [(0.012 * u, 0), (0.012 * u, -0.2 * u)], seg=12, induk=a)
    sl.location = (0.07 * u, 0, 0.05 * u)
    sl.rotation_euler = (0, math.radians(-20), 0)
    _bahan(sl, polos("hitam_plastik", (30, 30, 34)))
    return [(a, (0, -0.02, 0.0))]


def _b_kapak(n, u):
    a = _akar(f"{n}_kapak")
    gg = _silinder(f"{n}_gagang_kapak", 0.012 * u, 0.42 * u, (0, 0, 0.08 * u), a)
    _g(_bahan(gg, polos("kayu_terang", (180, 130, 70))), 0.005, u)
    mt = _kotak(f"{n}_mata_kapak", (0.13 * u, 0.02 * u, 0.07 * u), (-0.05 * u, 0, 0.27 * u), a, bevel=0.2)
    _g(_bahan(mt, polos("merah_pemadam", (210, 40, 34))), 0.005, u)
    return [(a, (0, -0.02, 0.0))]


def _b_amplop(n, u, warna=(236, 226, 196)):
    a = _akar(f"{n}_amplop")
    for k in range(3):
        e = _kotak(f"{n}_amplop", (0.16 * u, 0.008 * u, 0.1 * u), (0, k * 0.01 * u, 0.04 * u + k * 0.012 * u), a,
                   bevel=0.1)
        e.rotation_euler = (0, math.radians(k * 6 - 6), 0)
        _g(_bahan(e, polos(f"kertas_{k}", warna if k != 1 else (250, 248, 240), kuat=0.35)), 0.004, u)
    pr = _kotak(f"{n}_perangko", (0.03 * u, 0.004 * u, 0.03 * u), (0.05 * u, -0.006 * u, 0.06 * u), a, bevel=0)
    _bahan(pr, polos("perangko", (210, 60, 50)))
    return [(a, (0, -0.03, 0.0))]


def _b_sapu_lidi(n, u):
    a = _akar(f"{n}_sapu")
    gg = _silinder(f"{n}_gagang_sapu", 0.012 * u, 0.62 * u, (0, 0, 0.06 * u), a)
    _g(_bahan(gg, polos("bambu", (200, 168, 100))), 0.005, u)
    ik = _silinder(f"{n}_ikat_sapu", 0.03 * u, 0.06 * u, (0, 0, -0.22 * u), a)
    _bahan(ik, polos("tali_merah", (180, 50, 40)))
    lidi = _putar(f"{n}_lidi", [(0.025 * u, 0), (0.11 * u, -0.28 * u), (0.12 * u, -0.3 * u), (0, -0.3 * u)],
                  seg=24, kedalaman=0.35, induk=a)
    lidi.location = (0, 0, -0.24 * u)
    _g(_bahan(lidi, bahan_anyaman((206, 170, 100))), 0.006, u)
    return [(a, (0, -0.02, 0.0))]


def _b_pengki(n, u):
    a = _akar(f"{n}_pengki")
    gg = _silinder(f"{n}_gagang_pengki", 0.012 * u, 0.5 * u, (0, 0, -0.2 * u), a)
    _g(_bahan(gg, polos("hijau_plastik", (60, 150, 80))), 0.005, u)
    w = _kotak(f"{n}_wadah_pengki", (0.2 * u, 0.14 * u, 0.06 * u), (0, -0.06 * u, -0.47 * u), a, bevel=0.2)
    _g(_bahan(w, polos("hijau_plastik", (60, 150, 80))), 0.006, u)
    return [(a, (0, -0.02, 0.0))]


def _b_bendera(n, u, warna=(240, 120, 30)):
    a = _akar(f"{n}_bendera")
    gg = _silinder(f"{n}_tiang", 0.007 * u, 0.4 * u, (0, 0, 0.12 * u), a)
    _bahan(gg, polos("logam", (200, 200, 205), kasar=0.25))
    kain = _kotak(f"{n}_kain_bendera", (0.18 * u, 0.006 * u, 0.12 * u), (0.09 * u, 0, 0.26 * u), a, bevel=0.1)
    _g(_bahan(kain, polos(f"bendera_{warna}", warna, kuat=0.35)), 0.005, u)
    return [(a, (0, -0.02, 0.0))]


def _b_koper(n, u):
    a = _akar(f"{n}_koper")
    gg = _silinder(f"{n}_gagang_koper", 0.009 * u, 0.32 * u, (0, 0, -0.14 * u), a)
    _bahan(gg, polos("logam", (190, 190, 196), kasar=0.25))
    k = _kotak(f"{n}_badan_koper", (0.3 * u, 0.16 * u, 0.42 * u), (0, 0.02 * u, -0.5 * u), a, bevel=0.12)
    _g(_bahan(k, polos("koper", (40, 44, 58), kasar=0.4)), 0.008, u)
    for s in (-1, 1):
        r = _bola(f"{n}_roda", 0.025 * u, (s * 0.11 * u, 0.04 * u, -0.73 * u), a)
        _bahan(r, polos("hitam_plastik", (30, 30, 34)))
    return [(a, (0, 0.03, 0.0))]


def _b_wajan(n, u):
    a = _akar(f"{n}_wajan")
    w = _putar(f"{n}_wajan_mangkuk", [(0, -0.04 * u), (0.1 * u, -0.03 * u), (0.15 * u, 0.0), (0.155 * u, 0.004 * u),
                                      (0.14 * u, 0.0), (0.09 * u, -0.02 * u), (0, -0.03 * u)], seg=40, induk=a)
    w.location = (-0.2 * u, -0.06 * u, 0.0)
    _g(_bahan(w, polos("besi_hitam", (40, 40, 44), kasar=0.35)), 0.007, u)
    gg = _silinder(f"{n}_gagang_wajan", 0.012 * u, 0.16 * u, (-0.06 * u, -0.03 * u, 0.0), a,
                   rot=(0, math.radians(90), math.radians(15)))
    _g(_bahan(gg, polos("kayu_gelap", (110, 70, 40))), 0.005, u)
    for k in range(5):
        b = _bola(f"{n}_nasi", 0.03 * u, (-0.2 * u + (k - 2) * 0.03 * u, -0.06 * u + (k % 2) * 0.02 * u, 0.0), a)
        _bahan(b, polos("nasi_goreng", (220, 160, 80)))
    return [(a, (0, -0.02, 0.0))]


def _b_sutil(n, u):
    a = _akar(f"{n}_sutil")
    gg = _silinder(f"{n}_gagang_sutil", 0.008 * u, 0.22 * u, (0, 0, 0.04 * u), a)
    _g(_bahan(gg, polos("kayu_gelap", (110, 70, 40))), 0.004, u)
    m = _kotak(f"{n}_mata_sutil", (0.07 * u, 0.008 * u, 0.08 * u), (0, 0, 0.18 * u), a, bevel=0.2)
    _g(_bahan(m, polos("logam", (200, 200, 205), kasar=0.25)), 0.004, u)
    return [(a, (0, -0.02, 0.0))]


def _b_gunting(n, u):
    a = _akar(f"{n}_gunting")
    for s in (-1, 1):
        bl = _kotak(f"{n}_bilah", (0.012 * u, 0.006 * u, 0.13 * u), (s * 0.01 * u, 0, 0.09 * u), a, bevel=0.3)
        bl.rotation_euler = (0, math.radians(s * 8), 0)
        _g(_bahan(bl, polos("logam", (200, 200, 205), kasar=0.25)), 0.003, u)
        cc = _putar(f"{n}_cincin", [(0.016 * u, -0.006 * u), (0.022 * u, 0), (0.016 * u, 0.006 * u), (0.012 * u, 0)],
                    seg=20, induk=a)
        cc.location = (s * 0.02 * u, 0, 0.0)
        cc.rotation_euler = (math.radians(90), 0, 0)
        _bahan(cc, polos("gagang_merah", (200, 50, 50)))
    return [(a, (0, -0.03, 0.0))]


def _b_sisir(n, u):
    a = _akar(f"{n}_sisir")
    s = _kotak(f"{n}_badan_sisir", (0.03 * u, 0.006 * u, 0.15 * u), (0, 0, 0.06 * u), a, bevel=0.2)
    _g(_bahan(s, polos("sisir_hitam", (34, 34, 40))), 0.004, u)
    return [(a, (0, -0.03, 0.0))]


def _b_kamera(n, u):
    a = _akar(f"{n}_kamera")
    b = _kotak(f"{n}_badan_kamera", (0.16 * u, 0.08 * u, 0.1 * u), (0.08 * u, -0.05 * u, 0.04 * u), a, bevel=0.15)
    _g(_bahan(b, polos("kamera_hitam", (32, 32, 36), kasar=0.35)), 0.006, u)
    ls = _silinder(f"{n}_lensa", 0.035 * u, 0.08 * u, (0.08 * u, -0.12 * u, 0.04 * u), a, rot=(math.radians(90), 0, 0))
    _g(_bahan(ls, polos("kamera_hitam", (32, 32, 36))), 0.005, u)
    kc = _silinder(f"{n}_kaca_lensa", 0.026 * u, 0.006 * u, (0.08 * u, -0.162 * u, 0.04 * u), a,
                   rot=(math.radians(90), 0, 0))
    _bahan(kc, polos("kaca_lensa", (60, 90, 140), kasar=0.05, kuat=0.3))
    tm = _kotak(f"{n}_tombol", (0.03 * u, 0.03 * u, 0.02 * u), (0.03 * u, -0.05 * u, 0.1 * u), a, bevel=0.2)
    _bahan(tm, polos("logam", (200, 200, 205)))
    return [(a, (0, -0.02, 0.0))]


def _b_palet(n, u):
    a = _akar(f"{n}_palet")
    p = _silinder(f"{n}_papan_palet", 0.11 * u, 0.012 * u, (0, -0.05 * u, 0.0), a, rot=(math.radians(70), 0, 0))
    p.scale = (1.25, 1, 1)
    _g(_bahan(p, polos("kayu_terang", (196, 150, 96))), 0.005, u)
    for k, w in enumerate([(220, 50, 50), (240, 200, 40), (50, 110, 210), (60, 170, 80), (250, 250, 250)]):
        a_ = 2 * math.pi * k / 5
        c = _bola(f"{n}_cat", 0.016 * u, (0.07 * u * math.cos(a_), -0.06 * u - 0.02 * u * math.sin(a_) * 0.3,
                                          0.05 * u * math.sin(a_)), a, skala=(1, 0.5, 1))
        _bahan(c, polos(f"cat_{k}", w, kasar=0.2, kuat=0.3))
    return [(a, (0, -0.02, 0.0))]


def _b_kuas(n, u):
    a = _akar(f"{n}_kuas")
    gg = _silinder(f"{n}_gagang_kuas", 0.006 * u, 0.2 * u, (0, 0, 0.05 * u), a)
    _g(_bahan(gg, polos("kayu_merah", (170, 60, 40))), 0.003, u)
    uj = _bola(f"{n}_bulu_kuas", 0.012 * u, (0, 0, 0.16 * u), a, skala=(1, 1, 1.8))
    _bahan(uj, polos("cat_biru", (50, 110, 210)))
    return [(a, (0, -0.02, 0.0))]


def _b_papan_klip(n, u):
    a = _akar(f"{n}_papan")
    p = _kotak(f"{n}_papan_klip", (0.17 * u, 0.012 * u, 0.24 * u), (0, -0.04 * u, 0.06 * u), a, bevel=0.1)
    p.rotation_euler = (math.radians(-12), 0, 0)
    _g(_bahan(p, polos("papan_coklat", (150, 100, 60))), 0.005, u)
    k = _kotak(f"{n}_kertas_klip", (0.14 * u, 0.004 * u, 0.18 * u), (0, -0.048 * u, 0.05 * u), a, bevel=0)
    k.rotation_euler = (math.radians(-12), 0, 0)
    _bahan(k, polos("kertas_putih", (250, 248, 242), kuat=0.45))
    jp = _kotak(f"{n}_jepit", (0.06 * u, 0.016 * u, 0.025 * u), (0, -0.05 * u, 0.17 * u), a, bevel=0.3)
    _bahan(jp, polos("logam", (200, 200, 205)))
    return [(a, (0, -0.02, 0.0))]


def _b_botol_minum(n, u, warna=(60, 160, 220)):
    a = _akar(f"{n}_botol_minum")
    b = _silinder(f"{n}_badan_botol_minum", 0.03 * u, 0.15 * u, (0, 0, 0.0), a)
    _g(_bahan(b, polos(f"botol_minum_{warna}", warna, kasar=0.3)), 0.005, u)
    t = _silinder(f"{n}_tutup_botol_minum", 0.026 * u, 0.04 * u, (0, 0, 0.09 * u), a)
    _bahan(t, polos("tutup_putih", (245, 245, 240)))
    return [(a, (0, -0.02, 0.0))]


def _b_buku(n, u, warna=(60, 120, 200)):
    a = _akar(f"{n}_buku")
    for k, w in enumerate((warna, (230, 90, 60))):
        b = _kotak(f"{n}_buku", (0.15 * u, 0.025 * u, 0.2 * u), (0, -0.04 * u - k * 0.027 * u, 0.04 * u), a, bevel=0.1)
        _g(_bahan(b, polos(f"sampul_{w}", w)), 0.005, u)
    return [(a, (0.02, -0.0, 0.0))]


def _b_laptop(n, u):
    a = _akar(f"{n}_laptop")
    b = _kotak(f"{n}_badan_laptop", (0.3 * u, 0.2 * u, 0.018 * u), (0.12 * u, -0.08 * u, 0.0), a, bevel=0.1)
    _g(_bahan(b, polos("laptop_abu", (170, 172, 178), kasar=0.35)), 0.005, u)
    lay = _kotak(f"{n}_layar_laptop", (0.3 * u, 0.015 * u, 0.2 * u), (0.12 * u, -0.18 * u, 0.1 * u), a, bevel=0.1)
    lay.rotation_euler = (math.radians(-12), 0, 0)
    _g(_bahan(lay, polos("laptop_abu", (170, 172, 178))), 0.005, u)
    gm = _kotak(f"{n}_gambar_layar", (0.26 * u, 0.004 * u, 0.16 * u), (0.12 * u, -0.19 * u, 0.1 * u), a, bevel=0)
    gm.rotation_euler = (math.radians(-12), 0, 0)
    _bahan(gm, polos("layar_biru", (60, 130, 220), kasar=0.2, kuat=0.6))
    return [(a, (0, 0.0, 0.0))]


def _b_bola(n, u):
    a = _akar(f"{n}_bola")
    b = _bola(f"{n}_bola_kaki", 0.11 * u, (0, -0.06 * u, -0.02 * u), a)
    import bpy
    from .pembuat import _rata
    from .. import bahan as BH
    m = bpy.data.materials.new(f"kol_bola_{n}")
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vr = nt.nodes.new("ShaderNodeTexVoronoi")
    vr.inputs["Scale"].default_value = 17.0
    vr.inputs["Randomness"].default_value = 0.0
    nt.links.new(tc.outputs["Object"], vr.inputs["Vector"])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.44
    mr.inputs["From Max"].default_value = 0.4
    nt.links.new(vr.outputs["Distance"], mr.inputs["Value"])
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.inputs["A"].default_value = BH._srgb((248, 248, 244))
    mx.inputs["B"].default_value = BH._srgb((30, 30, 34))
    nt.links.new(mr.outputs["Result"], mx.inputs["Factor"])
    nt.links.new(mx.outputs["Result"], bsdf.inputs["Base Color"])
    _rata(m, 0.25)
    _g(_bahan(b, m), 0.007, u)
    return [(a, (0, 0, 0.0))]


def _b_kipas_tari(n, u, warna=(220, 40, 70)):
    a = _akar(f"{n}_kipas_tari")
    k = _putar(f"{n}_kipas_buka", [(0, 0), (0.18 * u, 0)], seg=40, induk=a)
    # potong jadi setengah lingkaran: pakai skala sumbu dan rotasi menghadap depan
    k.rotation_euler = (math.radians(90), 0, 0)
    k.location = (0, -0.03 * u, 0.04 * u)
    k.scale = (1, 1, 1)
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(k.data)
    buang = [v for v in bm.verts if v.co.y < -1e-4]
    bmesh.ops.delete(bm, geom=buang, context="VERTS")
    bm.to_mesh(k.data)
    bm.free()
    sol = k.modifiers.new("tebal", "SOLIDIFY")
    sol.thickness = 0.006 * u
    from .pembuat import _Simpul, _motif, _rata
    import bpy
    m = bpy.data.materials.new(f"kol_kipas_{n}")
    m.use_nodes = True
    nt = m.node_tree
    S = _Simpul(nt, (0.36, 0.36, 0.36))
    nt.links.new(_motif(S, warna, ("bunga", (250, 210, 80), 14.0)), nt.nodes["Principled BSDF"].inputs["Base Color"])
    _rata(m, 0.3)
    _g(_bahan(k, m), 0.006, u)
    return [(a, (0, -0.01, 0.02))]


def _b_selendang_tari(n, u, warna=(250, 200, 60)):
    a = _akar(f"{n}_selendang_tari")
    s = _kotak(f"{n}_kain_tari", (0.07 * u, 0.01 * u, 0.4 * u), (0, -0.01 * u, -0.18 * u), a, bevel=0.3)
    s.rotation_euler = (0, math.radians(14), 0)
    _g(_bahan(s, polos(f"selendang_{warna}", warna, kuat=0.3)), 0.005, u)
    return [(a, (0, 0, 0.0))]


def _b_gergaji(n, u):
    a = _akar(f"{n}_gergaji")
    gg = _kotak(f"{n}_gagang_gergaji", (0.05 * u, 0.025 * u, 0.1 * u), (0, 0, 0.0), a, bevel=0.35)
    _g(_bahan(gg, polos("kayu_merah", (170, 60, 40))), 0.005, u)
    bl = _kotak(f"{n}_bilah_gergaji", (0.34 * u, 0.004 * u, 0.09 * u), (0.2 * u, 0, -0.02 * u), a, bevel=0.05)
    bl.rotation_euler = (0, math.radians(8), 0)
    _g(_bahan(bl, polos("logam", (200, 200, 205), kasar=0.25)), 0.004, u)
    return [(a, (0, -0.02, 0.0))]


def _b_palu(n, u):
    a = _akar(f"{n}_palu")
    gg = _silinder(f"{n}_gagang_palu", 0.01 * u, 0.26 * u, (0, 0, 0.06 * u), a)
    _g(_bahan(gg, polos("kayu_terang", (180, 130, 70))), 0.004, u)
    kp = _kotak(f"{n}_kepala_palu", (0.11 * u, 0.035 * u, 0.04 * u), (0, 0, 0.19 * u), a, bevel=0.2)
    _g(_bahan(kp, polos("besi_hitam", (60, 60, 66))), 0.005, u)
    return [(a, (0, -0.02, 0.0))]


def _b_tang(n, u):
    a = _akar(f"{n}_tang")
    for s in (-1, 1):
        gg = _kotak(f"{n}_gagang_tang", (0.016 * u, 0.012 * u, 0.12 * u), (s * 0.012 * u, 0, 0.0), a, bevel=0.4)
        gg.rotation_euler = (0, math.radians(s * 8), 0)
        _g(_bahan(gg, polos("gagang_kuning", (240, 190, 30))), 0.004, u)
    mt = _kotak(f"{n}_mulut_tang", (0.03 * u, 0.014 * u, 0.06 * u), (0, 0, 0.09 * u), a, bevel=0.3)
    _g(_bahan(mt, polos("logam", (200, 200, 205), kasar=0.25)), 0.004, u)
    return [(a, (0, -0.03, 0.0))]


def _b_gulungan_kabel(n, u):
    a = _akar(f"{n}_kabel")
    import bpy
    bpy.ops.mesh.primitive_torus_add(major_radius=0.1 * u, minor_radius=0.03 * u, major_segments=40, minor_segments=12)
    t = bpy.context.active_object
    t.name = f"{n}_gulungan"
    t.parent = a
    t.location = (0, -0.05 * u, -0.04 * u)
    t.rotation_euler = (math.radians(90), 0, 0)
    for p in t.data.polygons:
        p.use_smooth = True
    _g(_bahan(t, polos("kabel_hitam", (30, 30, 34), kasar=0.4)), 0.006, u)
    return [(a, (0, 0, 0.0))]


def _b_wayang(n, u):
    a = _akar(f"{n}_wayang")
    gg = _silinder(f"{n}_cempurit", 0.006 * u, 0.5 * u, (0, 0, 0.12 * u), a)
    _bahan(gg, polos("tanduk", (60, 40, 30)))
    import bmesh
    import bpy
    # gunungan: bentuk daun runcing pipih
    prof = []
    for i in range(21):
        t = i / 20
        lebar = math.sin(math.pi * min(1, t * 1.15)) * (1 - t) ** 0.3 * 0.13 * u
        prof.append((lebar, t * 0.34 * u))
    bm = bmesh.new()
    kiri = [bm.verts.new((-w, 0, z)) for w, z in prof]
    kanan = [bm.verts.new((w, 0, z)) for w, z in prof]
    for i in range(len(prof) - 1):
        try:
            bm.faces.new((kiri[i], kanan[i], kanan[i + 1], kiri[i + 1]))
        except ValueError:
            pass
    me = bpy.data.meshes.new(f"{n}_gunungan")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(f"{n}_gunungan", me)
    bpy.context.scene.collection.objects.link(o)
    o.parent = a
    o.location = (0, -0.01 * u, 0.24 * u)
    sol = o.modifiers.new("tebal", "SOLIDIFY")
    sol.thickness = 0.008 * u
    from .pembuat import _Simpul, _motif, _rata
    m = bpy.data.materials.new(f"kol_gunungan_{n}")
    m.use_nodes = True
    nt = m.node_tree
    S = _Simpul(nt, (0.3, 0.3, 0.3))
    nt.links.new(_motif(S, (196, 70, 40), ("batik", (240, 196, 80), 16.0)), nt.nodes["Principled BSDF"].inputs["Base Color"])
    _rata(m, 0.3)
    _g(_bahan(o, m), 0.006, u)
    return [(a, (0, -0.02, 0.0))]


def _b_stik_game(n, u):
    a = _akar(f"{n}_stik")
    b = _kotak(f"{n}_badan_stik", (0.16 * u, 0.05 * u, 0.06 * u), (0.04 * u, -0.06 * u, 0.0), a, bevel=0.4)
    _g(_bahan(b, polos("stik_hitam", (40, 40, 48), kasar=0.35)), 0.005, u)
    for k, w in enumerate([(220, 60, 60), (60, 160, 230), (240, 200, 40), (70, 190, 90)]):
        x = 0.08 * u + (0.014 if k % 2 else -0.014) * u
        z = (0.014 if k < 2 else -0.014) * u
        t = _bola(f"{n}_tombol_stik", 0.008 * u, (x, -0.088 * u, z), a)
        _bahan(t, polos(f"tombol_{k}", w, kuat=0.4))
    return [(a, (0, 0, 0.0))]


def _b_kunci(n, u):
    a = _akar(f"{n}_kunci")
    c = _putar(f"{n}_ring_kunci", [(0.02 * u, -0.004 * u), (0.026 * u, 0), (0.02 * u, 0.004 * u), (0.014 * u, 0)],
               seg=20, induk=a)
    c.rotation_euler = (math.radians(90), 0, 0)
    c.location = (0, -0.03 * u, -0.03 * u)
    _bahan(c, polos("logam", (200, 200, 205), kasar=0.25))
    k = _kotak(f"{n}_batang_kunci", (0.014 * u, 0.006 * u, 0.07 * u), (0.0, -0.03 * u, -0.08 * u), a, bevel=0.2)
    _g(_bahan(k, polos("emas", (230, 186, 70), kasar=0.35, kuat=0.3)), 0.003, u)
    return [(a, (0, 0, 0.0))]


def _b_es_teh(n, u):
    a = _akar(f"{n}_es_teh")
    g = _silinder(f"{n}_gelas_plastik", 0.04 * u, 0.15 * u, (0, -0.02 * u, 0.04 * u), a, r_atas=0.048 * u)
    _g(_bahan(g, bahan_kaca((200, 110, 40))), 0.005, u)
    sd = _silinder(f"{n}_sedotan", 0.006 * u, 0.12 * u, (0.012 * u, -0.02 * u, 0.15 * u), a,
                   rot=(0, math.radians(10), 0))
    _bahan(sd, polos("sedotan", (230, 60, 80)))
    return [(a, (0, -0.02, 0.0))]


def _b_mikrofon(n, u):
    a = _akar(f"{n}_mik")
    gg = _silinder(f"{n}_gagang_mik", 0.014 * u, 0.12 * u, (0, 0, 0.02 * u), a, r_atas=0.018 * u)
    _g(_bahan(gg, polos("stik_hitam", (40, 40, 48))), 0.004, u)
    kp = _bola(f"{n}_kepala_mik", 0.028 * u, (0, 0, 0.1 * u), a)
    _g(_bahan(kp, polos("logam", (180, 180, 186), kasar=0.4)), 0.004, u)
    return [(a, (0, -0.02, 0.0))]


def _b_cangkul(n, u):
    a = _akar(f"{n}_cangkul")
    gg = _silinder(f"{n}_gagang_cangkul", 0.013 * u, 0.9 * u, (0, 0, 0.05 * u), a)
    _g(_bahan(gg, polos("kayu_terang", (180, 130, 70))), 0.005, u)
    mt = _kotak(f"{n}_mata_cangkul", (0.16 * u, 0.12 * u, 0.012 * u), (0, -0.07 * u, 0.5 * u), a, bevel=0.15)
    mt.rotation_euler = (math.radians(-60), 0, 0)
    _g(_bahan(mt, polos("besi_hitam", (70, 70, 74))), 0.005, u)
    return [(a, (0, -0.02, 0.0))]
