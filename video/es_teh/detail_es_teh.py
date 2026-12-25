"""Detail tambahan v6 (baru untuk video ini): noda dan serat di baju, rembesan dan lumut di dinding,
poster tempel, pipa, meteran listrik, unit AC, daun kering dan sampah kecil di jalan gang.

Tidak mengubah file studio: hanya menyisipkan simpul ke bahan yang sudah dibuat di adegan ini
dan menambah objek baru.
"""
import math
import os
import random
import tempfile

import bpy
from mathutils import Vector

from studio.koleksi.pembuat import _bola, _garis, _kosong, _kotak, _silinder, polos

RND = random.Random(77)


# ---------------------------------------------------------------- simpul bantu
def _ganti_sumber_warna(m, bangun):
    """Ambil sumber warna dasar bahan, lewatkan ke bangun(nt, soket) -> soket baru,
    lalu sambungkan ulang semua pemakai soket lama (BSDF dan emisi 'rata')."""
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    if bsdf is None:
        return
    inp = bsdf.inputs["Base Color"]
    if inp.links:
        lama = inp.links[0].from_socket
    else:
        rgb = nt.nodes.new("ShaderNodeRGB")
        rgb.outputs[0].default_value = inp.default_value
        lama = rgb.outputs[0]
        nt.links.new(lama, inp)
        for n in nt.nodes:
            if n.type == "EMISSION" and not n.inputs["Color"].links:
                nt.links.new(lama, n.inputs["Color"])
    pemakai = [l.to_socket for l in nt.links if l.from_socket == lama]
    baru = bangun(nt, lama)
    for s in pemakai:
        nt.links.new(baru, s)


def _campur(nt, a, b, fak, mode="MIX"):
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.blend_type = mode
    if isinstance(fak, float):
        mx.inputs["Factor"].default_value = fak
    else:
        nt.links.new(fak, mx.inputs["Factor"])
    if isinstance(a, tuple):
        mx.inputs["A"].default_value = a
    else:
        nt.links.new(a, mx.inputs["A"])
    if isinstance(b, tuple):
        mx.inputs["B"].default_value = b
    else:
        nt.links.new(b, mx.inputs["B"])
    return mx.outputs["Result"]


def _rentang(nt, s, a, b, ke0=0.0, ke1=1.0):
    r = nt.nodes.new("ShaderNodeMapRange")
    r.inputs["From Min"].default_value = a
    r.inputs["From Max"].default_value = b
    r.inputs["To Min"].default_value = ke0
    r.inputs["To Max"].default_value = ke1
    nt.links.new(s, r.inputs["Value"])
    return r.outputs["Result"]


def _derau(nt, vec, skala, detail=6.0, kasar=0.6, skala_vec=None):
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = skala
    n.inputs["Detail"].default_value = detail
    n.inputs["Roughness"].default_value = kasar
    if skala_vec is not None:
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = skala_vec
        nt.links.new(vec, mp.inputs["Vector"])
        vec = mp.outputs["Vector"]
    nt.links.new(vec, n.inputs["Vector"])
    return n.outputs["Fac"]


# ---------------------------------------------------------------- baju: serat anyaman + noda + kotor bawah
def detail_baju():
    for m in bpy.data.materials:
        if not m.name.startswith("kol_badan") or m.node_tree is None:
            continue

        def bangun(nt, c):
            tc = nt.nodes.new("ShaderNodeTexCoord")
            obj = tc.outputs["Object"]
            gen = tc.outputs["Generated"]
            sep = nt.nodes.new("ShaderNodeSeparateXYZ")
            nt.links.new(gen, sep.inputs["Vector"])
            # serat anyaman: dua gelombang tegak lurus
            serat = []
            for arah in ("X", "Z"):
                w = nt.nodes.new("ShaderNodeTexWave")
                w.wave_type = "BANDS"
                w.bands_direction = arah
                w.inputs["Scale"].default_value = 140.0
                w.inputs["Distortion"].default_value = 0.6
                nt.links.new(obj, w.inputs["Vector"])
                serat.append(w.outputs["Fac"])
            mt = nt.nodes.new("ShaderNodeMath")
            mt.operation = "MULTIPLY"
            nt.links.new(serat[0], mt.inputs[0])
            nt.links.new(serat[1], mt.inputs[1])
            f_serat = _rentang(nt, mt.outputs[0], 0.0, 1.0, 0.0, 0.16)
            c = _campur(nt, c, (0.55, 0.52, 0.48, 1), f_serat, "MULTIPLY")
            # noda pudar (keringat, debu, bekas cucian)
            nz = _derau(nt, obj, 3.2, 8.0, 0.7)
            f_noda = _rentang(nt, nz, 0.56, 0.72, 0.0, 0.32)
            c = _campur(nt, c, (0.62, 0.52, 0.38, 1), f_noda, "MULTIPLY")
            # kotor dan kusam di bagian bawah (debu jalan)
            f_bawah = _rentang(nt, sep.outputs["Z"], 0.18, 0.0, 0.0, 0.3)
            c = _campur(nt, c, (0.5, 0.42, 0.34, 1), f_bawah, "MULTIPLY")
            # pudar matahari di bagian atas bahu
            f_atas = _rentang(nt, sep.outputs["Z"], 0.8, 1.0, 0.0, 0.12)
            c = _campur(nt, c, (1.0, 0.96, 0.88, 1), f_atas, "SCREEN")
            return c

        _ganti_sumber_warna(m, bangun)


# ---------------------------------------------------------------- dinding: rembesan air tegak + lumut di kaki
def detail_dinding():
    for m in bpy.data.materials:
        if not m.name.startswith("gm_dinding") or m.node_tree is None:
            continue

        def bangun(nt, c):
            tc = nt.nodes.new("ShaderNodeTexCoord")
            obj = tc.outputs["Object"]
            sep = nt.nodes.new("ShaderNodeSeparateXYZ")
            nt.links.new(obj, sep.inputs["Vector"])
            # rembesan: derau yang ditarik memanjang tegak, makin kuat ke atas (dari talang)
            rb = _derau(nt, obj, 2.0, 6.0, 0.6, skala_vec=(6.0, 6.0, 0.35))
            f_rb = _rentang(nt, rb, 0.55, 0.75, 0.0, 0.42)
            tinggi = _rentang(nt, sep.outputs["Z"], 0.6, 2.4, 0.3, 1.0)
            k = nt.nodes.new("ShaderNodeMath")
            k.operation = "MULTIPLY"
            nt.links.new(f_rb, k.inputs[0])
            nt.links.new(tinggi, k.inputs[1])
            c = _campur(nt, c, (0.42, 0.36, 0.3, 1), k.outputs[0], "MULTIPLY")
            # lumut hijau kehitaman di kaki dinding
            lm = _derau(nt, obj, 6.0, 8.0, 0.7)
            kaki = _rentang(nt, sep.outputs["Z"], 0.45, 0.05, 0.0, 1.0)
            k2 = nt.nodes.new("ShaderNodeMath")
            k2.operation = "MULTIPLY"
            nt.links.new(_rentang(nt, lm, 0.45, 0.65, 0.0, 0.7), k2.inputs[0])
            nt.links.new(kaki, k2.inputs[1])
            c = _campur(nt, c, (0.22, 0.3, 0.16, 1), k2.outputs[0], "MIX")
            return c

        _ganti_sumber_warna(m, bangun)


# ---------------------------------------------------------------- poster tempel
POSTER = [
    ("SEDOT WC", "24 JAM", "HUB. PAK NUR", (250, 230, 60), (30, 30, 30)),
    ("LES PRIVAT", "SD - SMP", "BU RINI", (255, 255, 255), (30, 60, 170)),
    ("TERIMA", "JAHIT", "& PERMAK", (240, 120, 160), (255, 255, 255)),
    ("DIJUAL", "MOTOR", "TANYA DALAM", (230, 50, 50), (255, 255, 255)),
    ("PIJAT", "REFLEKSI", "PAK GITO", (120, 200, 120), (20, 50, 20)),
    ("SERVIS", "KIPAS", "& RADIO", (255, 160, 40), (30, 30, 30)),
    ("PENGAJIAN", "MALAM JUMAT", "MUSHOLA", (90, 160, 220), (255, 255, 255)),
    ("ISI ULANG", "AIR", "GALON", (60, 140, 230), (255, 255, 255)),
]


def _gambar_poster(i, judul, tengah, bawah, latar, tinta):
    from PIL import Image, ImageDraw, ImageFont
    W, H = 300, 420
    im = Image.new("RGB", (W, H), latar)
    d = ImageDraw.Draw(im)

    def font(n):
        try:
            return ImageFont.load_default(size=n)
        except TypeError:
            return ImageFont.load_default()
    for teks, y, n in ((judul, 40, 58), (tengah, 170, 64), (bawah, 320, 34)):
        f = font(n)
        b = d.textbbox((0, 0), teks, font=f)
        d.text(((W - (b[2] - b[0])) / 2, y), teks, fill=tinta, font=f)
    d.rectangle((8, 8, W - 8, H - 8), outline=tinta, width=6)
    # pudar dan sobek sedikit
    rnd = random.Random(i)
    for _ in range(40):
        x, y = rnd.randint(0, W), rnd.randint(0, H)
        r = rnd.randint(3, 14)
        d.ellipse((x - r, y - r, x + r, y + r), fill=tuple(int(c * 0.85 + 30) for c in latar))
    p = os.path.join(tempfile.gettempdir(), f"es_teh_poster_{i}.png")
    im.save(p)
    return p


def poster(i, lok, sisi, ukuran=(0.42, 0.58), miring=0.0):
    judul, tengah, bawah, latar, tinta = POSTER[i % len(POSTER)]
    p = _gambar_poster(i, judul, tengah, bawah, latar, tinta)
    bpy.ops.mesh.primitive_plane_add(size=1.0)
    o = bpy.context.active_object
    o.name = f"poster{i}"
    o.scale = (ukuran[0], ukuran[1], 1)
    o.location = lok
    o.rotation_euler = (math.radians(90), math.radians(miring), math.radians(-90 * sisi))
    m = bpy.data.materials.new(f"r_poster{i}")
    m.use_nodes = True
    nt = m.node_tree
    img = nt.nodes.new("ShaderNodeTexImage")
    img.image = bpy.data.images.load(p, check_existing=False)
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = 0.85
    nt.links.new(img.outputs["Color"], bsdf.inputs["Base Color"])
    o.data.materials.append(m)
    return o


def meteran(nama, lok, sisi):
    a = _kosong(nama, None, lok)
    a.rotation_euler = (0, 0, math.radians(-90 * sisi))
    k = _kotak(f"{nama}_kotak", (0.22, 0.1, 0.3), (0, 0, 0), a, bevel=0.1)
    k.data.materials.append(polos("r_meteran", (200, 204, 200), kasar=0.5, kuat=0.2))
    _garis(k, 0.006)
    kaca = _kotak(f"{nama}_kaca", (0.12, 0.02, 0.08), (0, -0.05, 0.05), a, bevel=0.2)
    kaca.data.materials.append(polos("r_meteran_kaca", (40, 50, 60), kasar=0.1, kuat=0.1))
    kab = _silinder(f"{nama}_kabel", 0.008, 0.8, (0.05, 0, 0.55), a, seg=6)
    kab.data.materials.append(polos("r_kabel_hitam", (20, 20, 20)))
    return a


def pipa(nama, x, y, tinggi):
    p = _silinder(nama, 0.03, tinggi, (x, y, tinggi / 2), None, seg=12)
    p.data.materials.append(polos("r_pipa", (170, 176, 174), kasar=0.4, kuat=0.2))
    _garis(p, 0.005)
    for z in (0.6, 1.6, 2.4):
        if z < tinggi:
            k = _silinder(f"{nama}_klem{z}", 0.036, 0.03, (x, y, z), None, seg=12)
            k.data.materials.append(polos("r_klem", (90, 90, 96)))
    return p


def unit_ac(nama, lok, sisi):
    a = _kosong(nama, None, lok)
    a.rotation_euler = (0, 0, math.radians(-90 * sisi))
    b = _kotak(f"{nama}_badan", (0.7, 0.26, 0.5), (0, 0, 0), a, bevel=0.06)
    b.data.materials.append(polos("r_ac", (236, 234, 226), kasar=0.5, kuat=0.25))
    _garis(b, 0.007)
    kipas = _silinder(f"{nama}_kipas", 0.17, 0.02, (-0.12, -0.13, 0), a, seg=24, rot=(math.radians(90), 0, 0))
    kipas.data.materials.append(polos("r_ac_kipas", (60, 60, 64)))
    kipas["putar_ac"] = 1.0
    return a


def daun_dan_sampah():
    warna = [(150, 100, 40), (190, 140, 50), (120, 80, 36), (210, 170, 70), (100, 120, 50)]
    for i in range(230):
        x = RND.uniform(-1.4, 1.4)
        y = RND.uniform(-6.0, 20.0)
        if abs(y - 8.2) < 0.8 and x < -0.6:
            continue   # sudah disapu Bu Warni
        if 1.4 < y < 4.4 and -0.3 < x < 1.1:
            continue   # area aksi utama tetap bersih
        d = _bola(f"daun_kering{i}", 0.05, (x, y, 0.004), skala=(1.0, 0.55, 0.06))
        d.rotation_euler = (0, 0, RND.uniform(0, 6.28))
        d.data.materials.append(polos(f"r_daun_kering{i % 5}", warna[i % 5], kuat=0.15))
    # sampah kecil di pinggir got: gelas plastik penyok, tutup botol, bungkus jajan
    for i in range(18):
        s = RND.choice((-1, 1))
        x = s * RND.uniform(1.3, 1.45)
        y = RND.uniform(-5.5, 18.0)
        jenis = i % 3
        if jenis == 0:
            o = _silinder(f"sampah_gelas{i}", 0.03, 0.08, (x, y, 0.03), None, seg=12,
                          rot=(math.radians(90), 0, RND.uniform(0, 6.28)))
            o.data.materials.append(polos("r_sampah_gelas", (230, 236, 240), kasar=0.3, kuat=0.3))
        elif jenis == 1:
            o = _silinder(f"sampah_tutup{i}", 0.014, 0.008, (x, y, 0.004), None, seg=10)
            o.data.materials.append(polos("r_sampah_tutup", RND.choice([(220, 40, 40), (40, 120, 220)])))
        else:
            o = _kotak(f"sampah_bungkus{i}", (0.09, 0.06, 0.004), (x, y, 0.004), None, bevel=0.1)
            o.rotation_euler = (0, 0, RND.uniform(0, 6.28))
            o.data.materials.append(polos("r_sampah_bungkus", RND.choice([(250, 200, 40), (240, 90, 40), (60, 170, 90)])))


def bangun_detail():
    from dunia_gang_melati import RUMAH_KIRI, RUMAH_KANAN
    detail_baju()
    detail_dinding()
    bata_di_dinding()
    kayu_di_dunia(RUMAH_KIRI, RUMAH_KANAN)
    titik_poster = [(-1, 2.2, 1.45, 4), (-1, 6.0, 1.55, -3), (1, 5.5, 1.5, 2), (1, 9.8, 1.4, -5), (-1, 10.6, 1.6, 3),
                    (1, 13.8, 1.5, 0), (-1, -1.4, 1.5, -4), (1, -2.6, 1.6, 5), (-1, 14.2, 1.45, 6), (1, 2.8, 1.75, -2),
                    (-1, -4.6, 1.5, 2), (1, 7.2, 1.45, -6)]
    for i, (s, y, z, mir) in enumerate(titik_poster):
        poster(i, (s * 1.595, y, z), s, miring=mir)
    for i, (s, y) in enumerate([(-1, 3.6), (1, 8.2), (-1, 12.0), (1, -0.6), (-1, -3.4)]):
        meteran(f"meteran{i}", (s * 1.54, y, 2.05), s)
    for i, (s, y) in enumerate([(-1, 1.55), (1, 3.35), (-1, 5.35), (1, 7.55), (-1, 9.15), (1, 11.35), (-1, -2.25),
                                (1, -1.05)]):
        pipa(f"pipa{i}", s * 1.55, y, 3.1)
    for i, (s, y) in enumerate([(1, 4.6), (-1, 13.2), (1, -4.0)]):
        unit_ac(f"unit_ac{i}", (s * 1.45, y, 2.55), s)
    daun_dan_sampah()


def gerak_detail(f):
    for o in bpy.data.objects:
        if "putar_ac" in o:
            o.rotation_euler = (math.radians(90), f * 0.9, 0)


# ---------------------------------------------------------------- v7: bata dan kayu yang kaya
def _m(nt, op, a, b=None, c=None):
    n = nt.nodes.new("ShaderNodeMath")
    n.operation = op
    for i, v in enumerate((a, b, c)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        else:
            nt.links.new(v, n.inputs[i])
    return n.outputs[0]


def _ramp(nt, fac, titik):
    r = nt.nodes.new("ShaderNodeValToRGB")
    el = r.color_ramp.elements
    el[0].position, el[0].color = titik[0][0], tuple(c / 255 for c in titik[0][1]) + (1,)
    el[1].position, el[1].color = titik[-1][0], tuple(c / 255 for c in titik[-1][1]) + (1,)
    for pos, rgb in titik[1:-1]:
        e = el.new(pos)
        e.color = tuple(c / 255 for c in rgb) + (1,)
    nt.links.new(fac, r.inputs["Fac"])
    return r.outputs["Color"]


def _bata(nt, vec, sumbu=("Y", "Z"), p=0.34, t=0.105, nat=0.011):
    """Bata satu per satu: warna tiap bata beda, nat cekung, tepi gompal, permukaan berpasir, jelaga.
    Mengembalikan (warna, nat 0..1, tinggi untuk bump)."""
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(vec, sep.inputs["Vector"])
    u = _m(nt, "DIVIDE", sep.outputs[sumbu[0]], p)
    v = _m(nt, "DIVIDE", sep.outputs[sumbu[1]], t)
    baris = _m(nt, "FLOOR", v)
    geser = _m(nt, "MULTIPLY", _m(nt, "FLOORED_MODULO", baris, 2.0), 0.5)
    uu = _m(nt, "ADD", u, geser)
    kolom = _m(nt, "FLOOR", uu)
    fu = _m(nt, "SUBTRACT", uu, kolom)
    fv = _m(nt, "SUBTRACT", v, baris)
    du = _m(nt, "MULTIPLY", _m(nt, "MINIMUM", fu, _m(nt, "SUBTRACT", 1.0, fu)), p)
    dv = _m(nt, "MULTIPLY", _m(nt, "MINIMUM", fv, _m(nt, "SUBTRACT", 1.0, fv)), t)
    # tepi gompal: jarak ke nat diganggu derau
    gompal = _derau(nt, vec, 22.0, 4.0, 0.7)
    gg = _m(nt, "MULTIPLY", _m(nt, "SUBTRACT", gompal, 0.5), 0.009)
    d = _m(nt, "ADD", _m(nt, "MINIMUM", du, dv), gg)
    nat_f = _rentang(nt, d, nat, nat * 0.55, 0.0, 1.0)
    # acak per bata
    cb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(kolom, cb.inputs["X"])
    nt.links.new(baris, cb.inputs["Y"])
    wn = nt.nodes.new("ShaderNodeTexWhiteNoise")
    wn.noise_dimensions = "3D"
    nt.links.new(cb.outputs["Vector"], wn.inputs["Vector"])
    acak = wn.outputs["Value"]
    warna = _ramp(nt, acak, [(0.0, (150, 56, 32)), (0.22, (190, 82, 44)), (0.45, (214, 104, 56)),
                             (0.68, (232, 132, 72)), (0.86, (200, 92, 50)), (1.0, (164, 68, 40))])
    # pasir dan bintik di permukaan bata
    pasir = _derau(nt, vec, 140.0, 2.0, 0.5)
    warna = _campur(nt, warna, (0.72, 0.62, 0.54, 1), _rentang(nt, pasir, 0.45, 0.75, 0.0, 0.35), "MULTIPLY")
    belang = _derau(nt, vec, 9.0, 6.0, 0.6)
    warna = _campur(nt, warna, (1.0, 0.86, 0.72, 1), _rentang(nt, belang, 0.4, 0.7, 0.0, 0.25), "SCREEN")
    # jelaga/lumut gelap tidak rata
    jl = _derau(nt, vec, 2.4, 8.0, 0.65)
    warna = _campur(nt, warna, (0.3, 0.26, 0.22, 1), _rentang(nt, jl, 0.55, 0.75, 0.0, 0.5), "MULTIPLY")
    # nat semen abu kusam
    nat_w = _campur(nt, (0.62, 0.58, 0.52, 1), (0.42, 0.4, 0.36, 1), _rentang(nt, pasir, 0.3, 0.7), "MIX")
    warna = _campur(nt, warna, nat_w, nat_f, "MIX")
    tinggi = _m(nt, "ADD", _m(nt, "SUBTRACT", 1.0, nat_f), _m(nt, "MULTIPLY", pasir, 0.15))
    return warna, nat_f, tinggi


def bata_di_dinding(ekspos=("gm_dinding_3_-1", "gm_dinding_1_1", "gm_dinding_5_1")):
    """Ganti bata datar di balik plester dengan bata satu per satu; lebih banyak plester mengelupas;
    beberapa rumah dibiarkan bata ekspos (belum diplester), seperti kampung di Render AI."""
    for m in bpy.data.materials:
        if not m.name.startswith("gm_dinding") or m.node_tree is None:
            continue
        nt = m.node_tree
        brick = [n for n in nt.nodes if n.type == "TEX_BRICK"]
        if not brick:
            continue
        brick = brick[0]
        tc = nt.nodes.new("ShaderNodeTexCoord")
        warna, nat_f, tinggi = _bata(nt, tc.outputs["Object"])
        for l in list(nt.links):
            if l.from_node == brick and l.from_socket.name == "Color":
                nt.links.new(warna, l.to_socket)
            elif l.from_node == brick and l.from_socket.name == "Fac":
                nt.links.new(nat_f, l.to_socket)
        # topeng kelupas: lebih banyak bata terlihat
        for n in nt.nodes:
            if n.type == "MAP_RANGE" and n.inputs["Value"].links and n.inputs["Value"].links[0].from_node.type == "TEX_NOISE" \
                    and abs(n.inputs["From Max"].default_value - n.inputs["From Min"].default_value) < 0.05 \
                    and n.inputs["From Min"].default_value > 0.4:
                if m.name in ekspos:
                    n.inputs["From Min"].default_value = 0.3
                    n.inputs["From Max"].default_value = 0.33
                else:
                    n.inputs["From Min"].default_value -= 0.07
                    n.inputs["From Max"].default_value -= 0.05
        for n in nt.nodes:
            if n.type == "BUMP":
                n.inputs["Strength"].default_value = 0.9
                n.inputs["Distance"].default_value = 0.03


def _kayu(nt, vec, dasar=(150, 100, 58), cat=None, lebar_papan=0.12, sumbu_papan="Y", aus=0.45):
    """Kayu papan: serat memanjang, cincin tahun, simpul, celah antar papan, cat kusam mengelupas."""
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(vec, sep.inputs["Vector"])
    # serat memanjang (ditarik sepanjang Z)
    serat = _derau(nt, vec, 3.0, 10.0, 0.7, skala_vec=(26.0, 26.0, 1.2))
    cincin = nt.nodes.new("ShaderNodeTexWave")
    cincin.wave_type = "RINGS"
    cincin.inputs["Scale"].default_value = 3.0
    cincin.inputs["Distortion"].default_value = 9.0
    cincin.inputs["Detail"].default_value = 4.0
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (6.0, 6.0, 0.5)
    nt.links.new(vec, mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], cincin.inputs["Vector"])
    gab = _m(nt, "ADD", _m(nt, "MULTIPLY", serat, 0.6), _m(nt, "MULTIPLY", cincin.outputs["Fac"], 0.4))
    d = tuple(dasar)
    gelap = tuple(int(c * 0.55) for c in d)
    terang = tuple(min(255, int(c * 1.25)) for c in d)
    warna = _ramp(nt, gab, [(0.2, gelap), (0.5, d), (0.8, terang)])
    # simpul kayu
    vr = nt.nodes.new("ShaderNodeTexVoronoi")
    vr.inputs["Scale"].default_value = 4.0
    mp2 = nt.nodes.new("ShaderNodeMapping")
    mp2.inputs["Scale"].default_value = (1.0, 1.0, 0.35)
    nt.links.new(vec, mp2.inputs["Vector"])
    nt.links.new(mp2.outputs["Vector"], vr.inputs["Vector"])
    simpul = _rentang(nt, vr.outputs["Distance"], 0.06, 0.02, 0.0, 0.85)
    warna = _campur(nt, warna, tuple(c / 255 for c in gelap) + (1,), simpul, "MIX")
    # celah antar papan + warna tiap papan sedikit beda
    u = _m(nt, "DIVIDE", sep.outputs[sumbu_papan], lebar_papan)
    fu = _m(nt, "FRACT", u)
    jarak = _m(nt, "MINIMUM", fu, _m(nt, "SUBTRACT", 1.0, fu))
    celah = _rentang(nt, jarak, 0.04, 0.015, 0.0, 1.0)
    cb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(_m(nt, "FLOOR", u), cb.inputs["X"])
    wn = nt.nodes.new("ShaderNodeTexWhiteNoise")
    nt.links.new(cb.outputs["Vector"], wn.inputs["Vector"])
    warna = _campur(nt, warna, (0.78, 0.72, 0.66, 1), _m(nt, "MULTIPLY", wn.outputs["Value"], 0.5), "MULTIPLY")
    # lapuk: abu keperakan di sebagian permukaan
    lp = _derau(nt, vec, 1.6, 6.0, 0.6)
    warna = _campur(nt, warna, (0.62, 0.6, 0.56, 1), _rentang(nt, lp, 0.55, 0.75, 0.0, 0.35), "MIX")
    tinggi = _m(nt, "SUBTRACT", _m(nt, "MULTIPLY", serat, 0.35), _m(nt, "MULTIPLY", celah, 1.0))
    if cat is not None:
        # cat kusam mengelupas memperlihatkan kayu, terutama di tepi bawah
        tutup = _derau(nt, vec, 5.0, 12.0, 0.7)
        bawah = _rentang(nt, sep.outputs["Z"], -0.9, 0.2, 0.25, 0.0)
        ambang = _m(nt, "ADD", tutup, bawah)
        ada_cat = _rentang(nt, ambang, aus + 0.02, aus, 1.0, 0.0)
        c = tuple(x / 255 for x in cat) + (1,)
        catw = _campur(nt, c, (0.8, 0.76, 0.7, 1), _rentang(nt, tutup, 0.3, 0.8, 0.0, 0.3), "MULTIPLY")
        catw = _campur(nt, catw, (0.45, 0.4, 0.34, 1), celah, "MULTIPLY")
        warna = _campur(nt, warna, catw, ada_cat, "MIX")
        tinggi = _m(nt, "ADD", tinggi, _m(nt, "MULTIPLY", ada_cat, 0.4))
    warna = _campur(nt, warna, (0.25, 0.2, 0.16, 1), celah, "MIX")
    return warna, tinggi


def bahan_kayu(nama, dasar=(150, 100, 58), cat=None, lebar_papan=0.12, sumbu_papan="Y", aus=0.45, rata=0.12):
    m = bpy.data.materials.new(nama)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = 0.75
    tc = nt.nodes.new("ShaderNodeTexCoord")
    warna, tinggi = _kayu(nt, tc.outputs["Object"], dasar, cat, lebar_papan, sumbu_papan, aus)
    nt.links.new(warna, bsdf.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.7
    bp.inputs["Distance"].default_value = 0.01
    nt.links.new(tinggi, bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    # sedikit emisi warna sendiri (seperti bahan lain) supaya tidak terlalu gelap di bayangan
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(warna, em.inputs["Color"])
    mx = nt.nodes.new("ShaderNodeMixShader")
    mx.inputs["Fac"].default_value = rata
    nt.links.new(bsdf.outputs["BSDF"], mx.inputs[1])
    nt.links.new(em.outputs["Emission"], mx.inputs[2])
    out = nt.nodes["Material Output"]
    nt.links.new(mx.outputs["Shader"], out.inputs["Surface"])
    return m


def kayu_di_dunia(rumah_kiri, rumah_kanan):
    """Pintu: papan kayu bercat kusam mengelupas; kusen: kayu bercat; bangku, meja warung, gagang: kayu mentah lapuk."""
    for sisi, daftar in ((-1, rumah_kiri), (1, rumah_kanan)):
        for i, row in enumerate(daftar):
            pintu = row[5]
            kusen = row[3]
            o = bpy.data.objects.get(f"rumah{'K' if sisi < 0 else 'N'}{i}_pintu")
            if o is not None:
                o.data.materials[0] = bahan_kayu(f"r_kayu_pintu_{i}_{sisi}", (138, 92, 54), cat=pintu, lebar_papan=0.12,
                                                 sumbu_papan="Y", aus=0.42)
            mk = bahan_kayu(f"r_kayu_kusen_{i}_{sisi}", (150, 104, 62), cat=kusen, lebar_papan=10.0, aus=0.4)
            awal = f"rumah{'K' if sisi < 0 else 'N'}{i}_"
            for ob in bpy.data.objects:
                if ob.name.startswith(awal) and ("_kusen" in ob.name or "_palang" in ob.name) and ob.type == "MESH":
                    ob.data.materials[0] = mk
    mentah = bahan_kayu("r_kayu_mentah", (152, 104, 60), lebar_papan=0.1, sumbu_papan="Y")
    tua = bahan_kayu("r_kayu_tua", (120, 82, 50), lebar_papan=0.09, sumbu_papan="X")
    for ob in bpy.data.objects:
        if ob.type != "MESH":
            continue
        if ob.name.startswith("bangku_kusno_papan") or ob.name.startswith("warung_tinah_meja"):
            ob.data.materials[0] = mentah
        elif ob.name.startswith("bangku_kusno_kaki") or ob.name.startswith("sapu_gagang"):
            ob.data.materials[0] = tua
