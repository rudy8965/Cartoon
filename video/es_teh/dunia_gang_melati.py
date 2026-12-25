"""Dunia baru "Gang Melati" siang terik + aset baru video es teh.

Gang lurus ke arah +Y, lebar 3,2 m (x -1,6..1,6). Rumah warna-warni di kiri dan kanan, jemuran,
kabel listrik, pot bunga, gapura nama gang di ujung. Gerobak es teh biru di sisi kanan.
Satu cahaya: matahari siang hangat dari kiri atas (cakram matahari terlihat di langit).
Semua aset di sini dibuat baru untuk video ini.
"""
from __future__ import annotations

import math
import os
import random
import tempfile

import bpy
import bmesh
from mathutils import Vector

from studio import bahan
from studio.koleksi.pembuat import (_bahan, _bola, _garis, _kosong, _kotak, _obj, _putar, _rata, _silinder,
                                    _halus, polos)

TMP = os.path.join(tempfile.gettempdir(), "gang_melati")
os.makedirs(TMP, exist_ok=True)
RND = random.Random(17)


# ------------------------------------------------------------------ bahan
def kain(nama, rgb, noda=0.18, kuat=0.2):
    k = f"gm_{nama}"
    if k in bahan._cache:
        return bahan._cache[k]
    m = bahan.warna(k, rgb, kasar=0.8, noda=noda, skala_noda=4.0)
    _rata(m, kuat)
    return m


def kaca(nama, rgb, alpha=0.35):
    k = f"gm_kaca_{nama}"
    if k in bahan._cache:
        return bahan._cache[k]
    m = bpy.data.materials.new(k)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = bahan._srgb(rgb)
    b.inputs["Roughness"].default_value = 0.08
    b.inputs["Alpha"].default_value = alpha
    b.inputs["Specular IOR Level"].default_value = 0.8
    try:
        m.surface_render_method = "BLENDED"
    except Exception:
        pass
    bahan._cache[k] = m
    return m


def gambar_bahan(nama, path, kuat=0.3, kasar=0.8, alpha=False):
    m = bpy.data.materials.new(f"gm_img_{nama}")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = kasar
    tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image = bpy.data.images.load(path, check_existing=False)
    tx.interpolation = "Cubic"
    nt.links.new(tx.outputs["Color"], b.inputs["Base Color"])
    if alpha:
        nt.links.new(tx.outputs["Alpha"], b.inputs["Alpha"])
    _rata(m, kuat)
    return m


def papan_teks(nama, baris, ukuran_px=(1024, 400), latar=(240, 70, 60), warna=(255, 250, 236), tepi=(30, 24, 22),
               besar=150):
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new("RGBA", ukuran_px, latar + (255,))
    d = ImageDraw.Draw(im)
    fp = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    if not os.path.exists(fp):
        import glob
        c = glob.glob("/usr/share/fonts/**/*Bold*.ttf", recursive=True)
        fp = c[0] if c else None
    W, H = ukuran_px
    d.rounded_rectangle((8, 8, W - 8, H - 8), radius=26, outline=tepi + (255,), width=14)
    y = H / 2 - (len(baris) * besar * 1.05) / 2
    for i, t in enumerate(baris):
        ukur = besar if i == 0 else int(besar * 0.55)
        f = ImageFont.truetype(fp, ukur) if fp else ImageFont.load_default()
        tw = d.textlength(t, font=f)
        d.text(((W - tw) / 2, y), t, font=f, fill=warna + (255,), stroke_width=max(2, ukur // 18), stroke_fill=tepi + (255,))
        y += ukur * 1.12
    p = os.path.join(TMP, f"{nama}.png")
    im.save(p)
    return p


def papan(nama, baris, lebar, tinggi, lokasi, rot=(math.radians(90), 0, 0), induk=None, **kw):
    """Papan nama bergaris tepi (bidang tipis bertekstur tulisan)."""
    p = papan_teks(nama, baris, (1024, int(1024 * tinggi / lebar)), **kw)
    o = _kotak(f"papan_{nama}", (lebar, 0.03, tinggi), lokasi, induk, bevel=0.1)
    o.rotation_euler = rot
    # tekstur hanya di muka depan: pakai proyeksi koordinat generated
    m = gambar_bahan(nama, p)
    nt = m.node_tree
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    cmb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(mp.outputs["Vector"], sep.inputs["Vector"])
    inv = nt.nodes.new("ShaderNodeMath")
    inv.operation = "SUBTRACT"
    inv.inputs[0].default_value = 1.0
    nt.links.new(sep.outputs["X"], inv.inputs[1])
    nt.links.new(inv.outputs[0], cmb.inputs["X"])
    nt.links.new(sep.outputs["Z"], cmb.inputs["Y"])
    tx = [n for n in nt.nodes if n.type == "TEX_IMAGE"][0]
    nt.links.new(cmb.outputs["Vector"], tx.inputs["Vector"])
    o.data.materials.append(m)
    _garis(o, 0.008)
    return o


# ------------------------------------------------------------------ langit dan matahari
def langit():
    w = bpy.data.worlds.new("langit_siang")
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes["Background"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = bahan._srgb((255, 226, 180))
    ramp.color_ramp.elements[1].position = 0.32
    ramp.color_ramp.elements[1].color = bahan._srgb((96, 170, 236))
    nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = float(os.environ.get("LANGIT", "0.4"))
    bpy.context.scene.world = w
    # matahari: satu cahaya hangat dari kiri atas
    sun = bpy.data.lights.new("matahari", "SUN")
    sun.energy = float(os.environ.get("SURYA", "8.0"))
    sun.angle = math.radians(1.2)
    sun.color = (1.0, 0.8, 0.55)
    o = bpy.data.objects.new("matahari", sun)
    bpy.context.scene.collection.objects.link(o)
    o.rotation_euler = Vector((0.35, -0.75, -0.5)).normalized().to_track_quat("-Z", "Y").to_euler()
    # cakram matahari yang terlihat di langit (arah berlawanan sinar), dengan pendar
    arah = -Vector((0.35, -0.75, -0.5)).normalized()
    pos = arah * 120
    cakram = _bola("cakram_matahari", 4.2, tuple(pos))
    m = bpy.data.materials.new("cakram_matahari")
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type == "BSDF_PRINCIPLED":
            nt.nodes.remove(n)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = bahan._srgb((255, 246, 214))
    em.inputs["Strength"].default_value = 6.0
    nt.links.new(em.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    cakram.data.materials.append(m)
    cakram.visible_shadow = False
    pendar = _bola("pendar_matahari", 9.0, tuple(pos))
    m2 = bpy.data.materials.new("pendar_matahari")
    m2.use_nodes = True
    nt = m2.node_tree
    for n in list(nt.nodes):
        if n.type == "BSDF_PRINCIPLED":
            nt.nodes.remove(n)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = bahan._srgb((255, 220, 150))
    em.inputs["Strength"].default_value = 1.2
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader")
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.6
    nt.links.new(lw.outputs["Facing"], mx.inputs["Fac"])
    nt.links.new(em.outputs[0], mx.inputs[1])
    nt.links.new(tr.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    pendar.data.materials.append(m2)
    pendar.visible_shadow = False
    # awan kartun
    putih = polos("awan", (252, 250, 246), kuat=0.6)
    for i, (x, y, z, s) in enumerate(((-30, 90, 40, 5), (18, 110, 52, 6), (-60, 120, 30, 4), (45, 95, 24, 4))):
        a = _kosong(f"awan{i}", None, (x, y, z))
        for k in range(5):
            b = _bola(f"awan{i}_{k}", s * RND.uniform(0.6, 1.0), (k * s * 0.8 - s * 1.6, 0, RND.uniform(-0.3, 0.6) * s), a,
                      skala=(1.2, 0.6, 0.8))
            b.data.materials.append(putih)
            b.visible_shadow = False
    return o


# ------------------------------------------------------------------ jalan gang
def lantai():
    # paving semen dengan nat garis (tekstur bata kecil)
    o = _kotak("jalan_gang", (3.2, 40, 0.1), (0, 14, -0.05), bevel=0)
    m = bpy.data.materials.new("gm_paving")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.95
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.inputs["Color1"].default_value = bahan._srgb((196, 180, 160))
    br.inputs["Color2"].default_value = bahan._srgb((178, 160, 142))
    br.inputs["Mortar"].default_value = bahan._srgb((120, 104, 92))
    br.inputs["Scale"].default_value = 3.0
    br.inputs["Mortar Size"].default_value = 0.012
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(tc.outputs["Object"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
    _rata(m, 0.12)
    o.data.materials.append(m)
    # got kecil di kedua sisi
    for s in (-1, 1):
        g = _kotak(f"got_{s}", (0.18, 40, 0.06), (s * 1.5, 14, 0.005), bevel=0)
        g.data.materials.append(polos("got", (110, 112, 104), kuat=0.1))
        _garis(g, 0.006)
    return o


def _jendela(nama, induk, x, y, z, w, h, sisi, kusen, gorden):
    """Jendela pada dinding yang menghadap gang (sisi=+1 dinding kiri menghadap +x)."""
    k = _kotak(f"{nama}_kusen", (0.06, w + 0.1, h + 0.1), (x, y, z), induk, bevel=0.1)
    k.data.materials.append(polos(f"kusen{kusen}", kusen, kuat=0.2))
    _garis(k, 0.008)
    kc = _kotak(f"{nama}_kaca", (0.04, w, h), (x + sisi * 0.015, y, z), induk, bevel=0)
    kc.data.materials.append(polos("kaca_gelap", (60, 74, 90), kasar=0.15, kuat=0.15))
    for t in (-1, 1):
        gd = _kotak(f"{nama}_gorden{t}", (0.02, w * 0.38, h * 0.92), (x + sisi * 0.03, y + t * w * 0.3, z), induk, bevel=0.2)
        gd.data.materials.append(kain(f"gorden{gorden}", gorden))
    pal = _kotak(f"{nama}_palang", (0.07, 0.04, h), (x + sisi * 0.04, y, z), induk, bevel=0)
    pal.data.materials.append(polos(f"kusen{kusen}", kusen, kuat=0.2))
    ten = _kotak(f"{nama}_tenda", (0.34, w + 0.3, 0.04), (x + sisi * 0.16, y, z + h / 2 + 0.12), induk, bevel=0)
    ten.rotation_euler = (0, sisi * math.radians(-22), 0)
    ten.data.materials.append(polos("seng_tenda", (150, 170, 176), kuat=0.15))
    _garis(ten, 0.006)


def _pot(nama, lokasi, warna_pot, warna_daun, bunga=None, besar=1.0):
    a = _kosong(nama, None, lokasi)
    p = _putar(f"{nama}_pot", [(0, 0), (0.1 * besar, 0), (0.14 * besar, 0.2 * besar), (0.15 * besar, 0.22 * besar),
                               (0, 0.22 * besar)], seg=24, induk=a)
    p.data.materials.append(polos(f"pot{warna_pot}", warna_pot, kuat=0.2))
    _garis(p, 0.006)
    for k in range(7):
        dn = _bola(f"pot_daun_{nama}_{k}", 0.08 * besar, (0, 0, 0), a, skala=(0.45, 0.2, 1.3))
        sud = 2 * math.pi * k / 7
        dn.location = (math.cos(sud) * 0.05 * besar, math.sin(sud) * 0.05 * besar, 0.3 * besar)
        dn.rotation_euler = (math.radians(25) * math.sin(sud), math.radians(25) * math.cos(sud), sud)
        dn.data.materials.append(polos(f"daun{warna_daun}", warna_daun, kuat=0.22))
        _garis(dn, 0.004)
        dn["goyang"] = 1.0
    if bunga:
        for k in range(3):
            b = _bola(f"pot_bunga_{nama}_{k}", 0.035 * besar, (RND.uniform(-0.06, 0.06) * besar,
                                                             RND.uniform(-0.06, 0.06) * besar, 0.42 * besar), a)
            b.data.materials.append(polos(f"bunga{bunga}", bunga, kuat=0.35))
            _garis(b, 0.004)
            b["goyang"] = 1.0
    return a


def genteng(k):
    kunci = f"gm_genteng{k}"
    if kunci in bahan._cache:
        return bahan._cache[kunci]
    w = ((176, 84, 56), (150, 70, 52), (190, 100, 64))[k]
    m = bpy.data.materials.new(kunci)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.7
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.inputs["Color1"].default_value = bahan._srgb(w)
    br.inputs["Color2"].default_value = bahan._srgb(tuple(int(c * 0.86) for c in w))
    br.inputs["Mortar"].default_value = bahan._srgb(tuple(int(c * 0.45) for c in w))
    br.inputs["Scale"].default_value = 4.0
    br.inputs["Mortar Size"].default_value = 0.02
    br.inputs["Brick Width"].default_value = 0.6
    br.inputs["Row Height"].default_value = 0.3
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(tc.outputs["Object"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
    _rata(m, 0.15)
    bahan._cache[kunci] = m
    return m


RUMAH_KIRI = [  # (y0, y1, warna dinding, kusen, gorden, pintu)
    (-6.0, -2.2, (248, 196, 140), (250, 246, 236), (226, 90, 80), (60, 120, 160)),
    (-2.2, 1.6, (150, 206, 186), (250, 246, 236), (250, 210, 90), (180, 80, 60)),
    (1.6, 5.4, (244, 222, 120), (90, 120, 170), (120, 170, 220), (90, 120, 170)),
    (5.4, 9.2, (236, 160, 170), (250, 246, 236), (250, 240, 220), (70, 70, 80)),
    (9.2, 13.0, (180, 190, 236), (250, 246, 236), (240, 140, 80), (200, 120, 60)),
    (13.0, 18.0, (246, 206, 170), (120, 80, 60), (110, 180, 140), (120, 80, 60)),
    (18.0, 26.0, (200, 226, 160), (250, 246, 236), (240, 120, 140), (60, 100, 150)),
]
RUMAH_KANAN = [
    (-6.0, -1.0, (190, 220, 236), (250, 246, 236), (240, 170, 90), (150, 70, 60)),
    (-1.0, 3.4, (250, 238, 210), (60, 140, 120), (230, 100, 110), (60, 140, 120)),
    (3.4, 7.6, (246, 176, 120), (250, 246, 236), (130, 190, 230), (80, 80, 90)),
    (7.6, 11.4, (170, 214, 150), (250, 246, 236), (250, 220, 120), (170, 90, 60)),
    (11.4, 16.0, (230, 200, 236), (250, 246, 236), (120, 190, 170), (80, 110, 170)),
    (16.0, 26.0, (248, 214, 150), (120, 80, 60), (220, 120, 90), (120, 80, 60)),
]


def rumah(sisi, daftar):
    """sisi -1: deretan kiri (dinding di x=-1.6 menghadap +x), +1: kanan."""
    x_d = sisi * 1.6
    hadap = -sisi
    for i, (y0, y1, wd, kusen, gorden, pintu) in enumerate(daftar):
        n = f"rumah{'K' if sisi < 0 else 'N'}{i}"
        a = _kosong(n)
        L = y1 - y0
        t = RND.uniform(3.0, 3.8)
        d = _kotak(f"{n}_dinding", (1.2, L - 0.04, t), (x_d + sisi * 0.6, (y0 + y1) / 2, t / 2), a, bevel=0.01)
        m = bahan.dinding_plester(f"gm_dinding_{i}_{sisi}", wd, kelupas=0.22, skala=1.4)
        _rata(m, 0.14)
        d.data.materials.append(m)
        _garis(d, 0.01)
        # pondasi / plint bawah
        pl = _kotak(f"{n}_plint", (1.22, L - 0.02, 0.3), (x_d + sisi * 0.6, (y0 + y1) / 2, 0.15), a, bevel=0.02)
        pl.data.materials.append(polos("plint", (130, 120, 112), kuat=0.12))
        _garis(pl, 0.006)
        # atap genteng menjorok
        at = _kotak(f"{n}_atap", (1.6, L + 0.1, 0.14), (x_d + sisi * 0.35, (y0 + y1) / 2, t + 0.12), a, bevel=0.05)
        at.rotation_euler = (0, sisi * math.radians(14), 0)
        at.data.materials.append(genteng(i % 3))
        _garis(at, 0.01)
        # pintu
        yp = y0 + L * 0.3
        pt = _kotak(f"{n}_pintu", (0.06, 0.82, 1.95), (x_d + hadap * 0.02, yp, 0.98 + 0.25), a, bevel=0.06)
        pt.data.materials.append(bahan.papan_kayu(f"gm_pintu_{i}_{sisi}", pintu, lebar_papan=0.12))
        _garis(pt, 0.008)
        gg = _bola(f"{n}_gagang", 0.03, (x_d + hadap * 0.06, yp - 0.3, 1.2), a)
        gg.data.materials.append(polos("kuningan", (220, 180, 70), kasar=0.3, kuat=0.2))
        # jendela
        _jendela(f"{n}_jdl", a, x_d + hadap * 0.01, y0 + L * 0.68, 1.55, min(1.2, L * 0.32), 0.95, hadap, kusen, gorden)
        if t > 3.3:
            _jendela(f"{n}_jdl2", a, x_d + hadap * 0.01, y0 + L * 0.3, 2.75, 0.7, 0.5, hadap, kusen, gorden)
        # pot bunga di depan rumah
        for k in range(RND.randint(1, 3)):
            _pot(f"pot_{n}_{k}", (x_d + hadap * 0.25, y0 + L * RND.uniform(0.5, 0.95), 0.0),
                 RND.choice(((200, 90, 60), (90, 130, 190), (230, 220, 210), (60, 140, 110))),
                 RND.choice(((60, 150, 70), (90, 170, 80), (40, 120, 70))),
                 bunga=RND.choice((None, (240, 80, 100), (250, 210, 60), (250, 250, 250))), besar=RND.uniform(0.9, 1.5))
        # nomor rumah
        nb = papan(f"no_{n}", [str(10 + i * 2 + (sisi > 0))], 0.22, 0.16, (x_d + hadap * 0.02, yp + 0.62, 2.0),
                   rot=(math.radians(90), 0, math.radians(90 * hadap)), induk=a, latar=(40, 70, 130), besar=230)


def gapura():
    """Gapura bertuliskan GANG MELATI di ujung gang (latar)."""
    a = _kosong("gapura", None, (0, 21.5, 0))
    for s in (-1, 1):
        t = _kotak(f"gapura_tiang{s}", (0.3, 0.3, 3.6), (s * 1.45, 0, 1.8), a, bevel=0.05)
        t.data.materials.append(polos("gapura_putih", (244, 240, 230), kuat=0.2))
        _garis(t, 0.01)
        mk = _kotak(f"gapura_mahkota{s}", (0.42, 0.42, 0.2), (s * 1.45, 0, 3.7), a, bevel=0.2)
        mk.data.materials.append(polos("gapura_merah", (200, 50, 50), kuat=0.2))
        _garis(mk, 0.01)
    papan("gang_melati", ["GANG MELATI", "RT 05 / RW 03"], 2.6, 0.7, (0, 21.5, 3.4),
          latar=(200, 50, 50), warna=(255, 248, 230), besar=150)


def kabel_dan_tiang():
    tiang = []
    for i, (x, y) in enumerate(((-1.45, 3.0), (1.45, 12.0), (-1.45, 19.0))):
        t = _silinder(f"tiang_listrik{i}", 0.08, 7.0, (x, y, 3.5))
        t.data.materials.append(polos("tiang", (120, 122, 126), kuat=0.15))
        _garis(t, 0.008)
        lp = _kotak(f"tiang_palang{i}", (0.9, 0.08, 0.08), (x, y, 6.6), bevel=0.2)
        lp.data.materials.append(polos("tiang", (120, 122, 126), kuat=0.15))
        tiang.append(Vector((x, y, 6.6)))
    # kabel melengkung antar tiang dan ke rumah
    gelap = polos("kabel", (30, 30, 34), kuat=0.05)
    pasang = [(tiang[0], tiang[1]), (tiang[1], tiang[2]), (tiang[0] + Vector((0.4, 0, 0)), tiang[1] + Vector((-0.4, 0, 0))),
              (tiang[0], Vector((1.6, -3, 3.4))), (tiang[1], Vector((-1.6, 7, 3.2))), (tiang[2], Vector((1.6, 24, 3.4)))]
    for k, (p0, p1) in enumerate(pasang):
        cu = bpy.data.curves.new(f"kabel{k}", "CURVE")
        cu.dimensions = "3D"
        cu.bevel_depth = 0.012
        sp = cu.splines.new("POLY")
        N = 16
        sp.points.add(N)
        for i in range(N + 1):
            t = i / N
            p = p0.lerp(p1, t)
            p.z -= 0.9 * math.sin(math.pi * t)
            sp.points[i].co = (p.x, p.y, p.z, 1)
        o = _obj(f"kabel{k}", cu)
        o.data.materials.append(gelap)


def jemuran(nama, y, z, x0=-1.6, x1=1.6, kuat=1.0):
    """Tali jemuran melintang gang dengan baju warna-warni (bergoyang angin)."""
    cu = bpy.data.curves.new(f"tali_{nama}", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = 0.008
    sp = cu.splines.new("POLY")
    sp.points.add(10)
    for i in range(11):
        t = i / 10
        sp.points[i].co = (x0 + (x1 - x0) * t, y, z - 0.25 * math.sin(math.pi * t), 1)
    o = _obj(f"tali_{nama}", cu)
    o.data.materials.append(polos("tali", (240, 236, 226), kuat=0.3))
    warna = ((230, 70, 70), (70, 130, 220), (250, 200, 60), (250, 250, 246), (90, 180, 120), (240, 140, 180))
    n = 0
    x = x0 + 0.35
    while x < x1 - 0.4:
        t = (x - x0) / (x1 - x0)
        zt = z - 0.25 * math.sin(math.pi * t)
        a = _kosong(f"jemur_{nama}_{n}", None, (x, y, zt))
        jenis = RND.choice(("kaos", "kain", "celana"))
        w = RND.choice(warna)
        if jenis == "kaos":
            b = _kotak(f"jemur_{nama}_{n}_badan", (0.34, 0.02, 0.4), (0, 0, -0.22), a, bevel=0.15)
            for s in (-1, 1):
                l = _kotak(f"jemur_{nama}_{n}_lengan{s}", (0.14, 0.02, 0.14), (s * 0.21, 0, -0.08), a, bevel=0.2)
                l.rotation_euler = (0, s * math.radians(30), 0)
                l.data.materials.append(kain(f"jemur{w}", w))
            lb = 0.34
        elif jenis == "celana":
            b = _kotak(f"jemur_{nama}_{n}_badan", (0.3, 0.02, 0.5), (0, 0, -0.27), a, bevel=0.1)
            lb = 0.3
        else:
            b = _kotak(f"jemur_{nama}_{n}_badan", (0.5, 0.02, 0.55), (0, 0, -0.29), a, bevel=0.05)
            lb = 0.5
        b.data.materials.append(kain(f"jemur{w}", w))
        _garis(b, 0.006)
        jp = _kotak(f"jemur_{nama}_{n}_jepit", (0.03, 0.04, 0.06), (0, 0, 0), a, bevel=0.2)
        jp.data.materials.append(polos("jepit", (240, 90, 120), kuat=0.3))
        a["kibar"] = kuat
        n += 1
        x += lb + RND.uniform(0.12, 0.3)


# ------------------------------------------------------------------ aset: gerobak es teh
def gerobak_es_teh(lokasi=(0.78, 2.0, 0), arah=-90):
    """Gerobak biru menghadap gang (-x). Payung belang, termos teh, etalase gelas, papan ES TEH MANIS."""
    a = _kosong("gerobak", None, lokasi)
    a.rotation_euler = (0, 0, math.radians(arah))
    biru = polos("gerobak_biru", (44, 130, 210), kuat=0.22)
    putih = polos("gerobak_putih", (248, 246, 238), kuat=0.25)
    badan = _kotak("gerobak_badan", (1.3, 0.62, 0.62), (0, 0, 0.62), a, bevel=0.06)
    badan.data.materials.append(biru)
    _garis(badan, 0.01)
    lis = _kotak("gerobak_lis", (1.34, 0.66, 0.07), (0, 0, 0.95), a, bevel=0.2)
    lis.data.materials.append(putih)
    _garis(lis, 0.008)
    # papan tulisan di depan gerobak (menghadap -y lokal = ke gang)
    papan("es_teh_manis", ["ES TEH MANIS", "Seger! Rp 3.000"], 1.1, 0.42, (0, -0.33, 0.62),
          rot=(math.radians(90), 0, 0), induk=a, latar=(250, 214, 60), warna=(214, 50, 40), besar=140)
    # meja atas (nampan)
    meja = _kotak("gerobak_meja", (1.3, 0.62, 0.04), (0, 0, 0.99), a, bevel=0.2)
    meja.data.materials.append(polos("seng_meja", (210, 214, 216), kasar=0.35, kuat=0.18))
    _garis(meja, 0.008)
    # etalase kaca kecil di kanan
    et = _kotak("etalase", (0.4, 0.5, 0.36), (0.58, 0.03, 1.19), a, bevel=0.03)
    et.data.materials.append(kaca("etalase", (220, 236, 240), 0.25))
    _garis(et, 0.008)
    for i in range(3):
        for j in range(2):
            g = gelas_kosong(f"gelas_tumpuk{i}{j}", (0.48 + i * 0.1, 0.0 + j * 0.12, 1.03), a)
    # termos teh besar (dispenser) di kiri
    tm = _putar("termos_teh", [(0, 0), (0.17, 0), (0.18, 0.05), (0.18, 0.42), (0.15, 0.47), (0.0, 0.47)], seg=36, induk=a)
    tm.location = (-0.55, 0.06, 1.01)
    tm.data.materials.append(kaca("termos", (230, 230, 220), 0.3))
    _garis(tm, 0.008)
    teh = _putar("termos_isi", [(0, 0), (0.165, 0), (0.165, 0.36), (0, 0.36)], seg=36, induk=a)
    teh.location = (-0.55, 0.06, 1.03)
    teh.data.materials.append(polos("teh_pekat", (176, 82, 22), kasar=0.2, kuat=0.35))
    tutup = _silinder("termos_tutup", 0.16, 0.06, (-0.55, 0.06, 1.5), a)
    tutup.data.materials.append(polos("tutup_merah", (220, 50, 50), kuat=0.25))
    _garis(tutup, 0.008)
    kr = _kotak("termos_kran", (0.04, 0.08, 0.04), (-0.55, -0.14, 1.08), a, bevel=0.3)
    kr.data.materials.append(polos("tutup_merah", (220, 50, 50), kuat=0.25))
    # kotak es (styrofoam) di bawah
    ks = _kotak("kotak_es", (0.5, 0.4, 0.3), (-0.75, -0.05, 0.15), a, bevel=0.08)
    ks.data.materials.append(polos("styrofoam", (246, 246, 240), kuat=0.3))
    _garis(ks, 0.008)
    # roda dan kaki
    for s in (-1, 1):
        r = bpy.data.meshes.new("roda_gerobak")
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=0.22, radius2=0.22, depth=0.06)
        bm.to_mesh(r)
        bm.free()
        ro = _obj(f"roda_gerobak{s}", r, a)
        ro.location = (0.45, s * 0.34, 0.22)
        ro.rotation_euler = (math.radians(90), 0, 0)
        ro.data.materials.append(polos("ban", (40, 40, 44), kuat=0.08))
        _garis(ro, 0.008)
        vel = _silinder(f"velg{s}", 0.1, 0.07, (0.45, s * 0.35, 0.22), a, rot=(math.radians(90), 0, 0))
        vel.data.materials.append(polos("velg", (220, 50, 50), kuat=0.2))
    for x in (-0.55,):
        for s in (-1, 1):
            k = _silinder(f"kaki_gerobak{s}", 0.025, 0.32, (x, s * 0.26, 0.16), a)
            k.data.materials.append(polos("besi", (90, 90, 96), kuat=0.12))
    pg = _silinder("pegangan_gerobak", 0.022, 0.7, (-0.85, 0, 0.9), a, rot=(0, 0, 0))
    pg.rotation_euler = (math.radians(90), 0, 0)
    pg.data.materials.append(polos("besi", (90, 90, 96), kuat=0.12))
    # payung belang merah-putih
    py = _kosong("payung", a, (-0.62, 0.27, 1.0))
    tiang = _silinder("payung_tiang", 0.02, 1.4, (0, 0, 0.7), py)
    tiang.data.materials.append(polos("besi", (90, 90, 96), kuat=0.12))
    kanopi = _kosong("payung_kanopi", py, (0, 0, 1.38))
    N = 12
    for k in range(N):
        bm = bmesh.new()
        a0 = 2 * math.pi * k / N
        a1 = 2 * math.pi * (k + 1) / N
        R = 1.0
        v0 = bm.verts.new((0, 0, 0.34))
        v1 = bm.verts.new((R * math.cos(a0), R * math.sin(a0), 0))
        v2 = bm.verts.new((R * math.cos(a1), R * math.sin(a1), 0))
        vm = bm.verts.new((R * 0.95 * math.cos((a0 + a1) / 2), R * 0.95 * math.sin((a0 + a1) / 2), -0.04))
        bm.faces.new((v0, v1, vm))
        bm.faces.new((v0, vm, v2))
        me = bpy.data.meshes.new(f"payung_{k}")
        bm.to_mesh(me)
        bm.free()
        o = _obj(f"payung_kain{k}", me, kanopi)
        sol = o.modifiers.new("tebal", "SOLIDIFY")
        sol.thickness = 0.01
        o.data.materials.append(kain(f"payung{k % 2}", ((222, 50, 56), (250, 246, 236))[k % 2], noda=0.05, kuat=0.25))
        _garis(o, 0.006)
    kanopi["kibar"] = 1.0
    return a


def gelas_kosong(nama, lokasi, induk):
    g = _putar(nama, [(0, 0), (0.035, 0), (0.045, 0.12), (0.0, 0.12)], seg=20, induk=induk)
    g.location = lokasi
    g.data.materials.append(kaca("gelas_plastik", (236, 240, 240), 0.35))
    return g


def gelas_es_teh(nama="gelas_es_teh", lokasi=(0, 0, 0), induk=None, skala=1.0):
    """Objek utama: gelas plastik es teh bersegel bergambar, berisi teh amber, es batu, sedotan, embun."""
    u = skala
    a = _kosong(nama, induk, lokasi)
    luar = _putar(f"{nama}_plastik", [(0, 0), (0.04 * u, 0), (0.042 * u, 0.004 * u), (0.052 * u, 0.13 * u),
                                      (0.054 * u, 0.135 * u), (0.0, 0.135 * u)], seg=40, induk=a)
    luar.data.materials.append(kaca("gelas_es_teh", (240, 244, 246), 0.28))
    _garis(luar, 0.0035 * u)
    isi = _putar(f"{nama}_teh", [(0, 0.003 * u), (0.038 * u, 0.003 * u), (0.0485 * u, 0.115 * u), (0, 0.115 * u)],
                 seg=40, induk=a)
    m = bahan.warna("gm_teh_amber", (222, 118, 30), kasar=0.15)
    _rata(m, 0.55)
    isi.data.materials.append(m)
    # es batu: kubus bening kebiruan di atas permukaan dan terlihat di dalam
    es = kaca("es_batu", (226, 244, 252), 0.6)
    for k, (x, y, z, r) in enumerate(((0.012, 0.01, 0.112, 20), (-0.016, -0.006, 0.108, -35), (0.004, -0.02, 0.1, 50),
                                      (-0.01, 0.018, 0.09, 10), (0.02, -0.012, 0.075, -15))):
        c = _kotak(f"{nama}_es{k}", (0.026 * u, 0.026 * u, 0.024 * u), (x * u, y * u, z * u), a, bevel=0.25)
        c.rotation_euler = (math.radians(r), math.radians(r * 0.6), math.radians(r * 1.3))
        c.data.materials.append(es)
        _garis(c, 0.002 * u)
    # segel plastik bergambar di atas
    seg = _silinder(f"{nama}_segel", 0.054 * u, 0.003 * u, (0, 0, 0.136 * u), a)
    p = os.path.join(TMP, "segel.png")
    if not os.path.exists(p):
        from PIL import Image, ImageDraw
        im = Image.new("RGBA", (512, 512), (250, 250, 250, 140))
        d = ImageDraw.Draw(im)
        for i in range(0, 512, 64):
            d.ellipse((i + 8, (i * 3) % 512, i + 48, (i * 3) % 512 + 40), fill=(240, 90, 110, 200))
            d.ellipse(((i * 5) % 512, i + 12, (i * 5) % 512 + 34, i + 46), fill=(250, 200, 60, 200))
        im.save(p)
    ms = gambar_bahan("segel", p, kuat=0.3, alpha=True)
    try:
        ms.surface_render_method = "BLENDED"
    except Exception:
        pass
    seg.data.materials.append(ms)
    # sedotan merah-putih menembus segel
    sd = _silinder(f"{nama}_sedotan", 0.006 * u, 0.2 * u, (0.012 * u, 0.0, 0.16 * u), a, rot=(0, math.radians(12), 0))
    sd.data.materials.append(polos("sedotan_merah", (226, 50, 60), kasar=0.3, kuat=0.3))
    _garis(sd, 0.002 * u)
    # embun di dinding gelas
    embun = polos("embun", (252, 254, 255), kasar=0.05, kuat=0.6)
    for k in range(70):
        t = RND.uniform(0.02, 0.12)
        r = (0.041 + (0.052 - 0.041) * t / 0.13) * u
        sud = RND.uniform(-2.4, 0.8)
        b = _bola(f"{nama}_embun{k}", RND.uniform(0.0007, 0.0015) * u,
                  (math.cos(sud) * r * 1.01, math.sin(sud) * r * 1.01, t * u), a, skala=(1, 1, 1.4))
        b.data.materials.append(embun)
    return a


def ember_es_teh(nama="ember", lokasi=(0, 0, 0), induk=None):
    a = _kosong(nama, induk, lokasi)
    e = _putar(f"{nama}_badan", [(0, 0), (0.15, 0), (0.19, 0.3), (0.2, 0.31), (0.185, 0.31), (0.175, 0.03),
                                 (0, 0.03)], seg=40, induk=a)
    e.data.materials.append(polos("ember_hijau", (60, 180, 150), kasar=0.4, kuat=0.25))
    _garis(e, 0.008)
    isi = _putar(f"{nama}_teh", [(0, 0.03), (0.175, 0.03), (0.183, 0.27), (0, 0.27)], seg=40, induk=a)
    isi.data.materials.append(bahan._cache.get("gm_teh_amber") or polos("teh2", (196, 96, 26), kuat=0.4))
    es = kaca("es_batu", (226, 244, 252), 0.6)
    for k in range(14):
        sud = RND.uniform(0, 2 * math.pi)
        r = RND.uniform(0, 0.13)
        c = _kotak(f"{nama}_es{k}", (0.05, 0.05, 0.045), (math.cos(sud) * r, math.sin(sud) * r, 0.275), a, bevel=0.25)
        c.rotation_euler = (RND.uniform(-0.6, 0.6), RND.uniform(-0.6, 0.6), RND.uniform(0, 3))
        c.data.materials.append(es)
        _garis(c, 0.003)
    gg = bpy.data.curves.new(f"{nama}_gagang", "CURVE")
    gg.dimensions = "3D"
    gg.bevel_depth = 0.008
    sp = gg.splines.new("POLY")
    sp.points.add(12)
    for i in range(13):
        t = math.pi * i / 12
        sp.points[i].co = (0.19 * math.cos(t), 0, 0.3 + 0.18 * math.sin(t), 1)
    o = _obj(f"{nama}_gagang", gg, a)
    o.data.materials.append(polos("besi", (90, 90, 96), kuat=0.12))
    return a


def sepeda(nama="sepeda", lokasi=(0, 0, 0), arah=0):
    """Sepeda ontel hijau tua dengan keranjang surat di depan. Maju ke arah +x lokal."""
    a = _kosong(nama, None, lokasi)
    a.rotation_euler = (0, 0, math.radians(arah))
    hijau = polos("sepeda_hijau", (40, 110, 80), kasar=0.35, kuat=0.2)
    hitam = polos("ban", (40, 40, 44), kuat=0.08)
    R = 0.33
    roda = []
    for k, x in enumerate((-0.52, 0.52)):
        r = _kosong(f"{nama}_roda{k}", a, (x, 0, R))
        bm = bmesh.new()
        bmesh.ops.create_circle(bm, cap_ends=False, segments=40, radius=R)
        me = bpy.data.meshes.new(f"{nama}_ban{k}")
        bm.to_mesh(me)
        bm.free()
        ban = _obj(f"{nama}_ban{k}", me, r)
        ban.rotation_euler = (math.radians(90), 0, 0)
        sk = ban.modifiers.new("kulit", "SKIN")
        for v in ban.data.skin_vertices[0].data:
            v.radius = (0.022, 0.022)
        ban.modifiers.new("halus", "SUBSURF").levels = 1
        ban.data.materials.append(hitam)
        for j in range(8):
            jr = _silinder(f"{nama}_jari{k}{j}", 0.003, R * 2 * 0.95, (0, 0, 0), r,
                           rot=(0, math.radians(j * 22.5), 0))
            jr.data.materials.append(polos("jari_jari", (200, 200, 206), kasar=0.3, kuat=0.2))
        roda.append(r)

    def batang(n, p0, p1, rr=0.018, mat=hijau):
        p0, p1 = Vector(p0), Vector(p1)
        d = p1 - p0
        o = _silinder(f"{nama}_{n}", rr, d.length, tuple((p0 + p1) / 2), a)
        o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
        o.data.materials.append(mat)
        _garis(o, 0.005)
        return o
    sad = Vector((-0.18, 0, 0.82))
    stang = Vector((0.4, 0, 0.98))
    ped = Vector((0.0, 0, 0.32))
    batang("rangka1", sad, ped)
    batang("rangka2", ped, (0.4, 0, 0.84))
    batang("rangka3", (-0.16, 0, 0.78), (0.4, 0, 0.88))
    batang("garpu", (0.4, 0, 0.98), (0.52, 0, R))
    batang("belakang1", sad, (-0.52, 0, R))
    batang("belakang2", ped, (-0.52, 0, R))
    batang("stang", (0.38, -0.24, 1.0), (0.38, 0.24, 1.0), mat=polos("krom", (200, 200, 206), kasar=0.25, kuat=0.2))
    sd = _kotak(f"{nama}_sadel", (0.2, 0.12, 0.05), (sad.x - 0.02, 0, sad.z + 0.04), a, bevel=0.4)
    sd.data.materials.append(polos("sadel", (60, 40, 30), kuat=0.15))
    _garis(sd, 0.005)
    # keranjang depan berisi surat dan paket
    kr = _kotak(f"{nama}_keranjang", (0.26, 0.32, 0.18), (0.6, 0, 0.9), a, bevel=0.1)
    kr.data.materials.append(bahan.papan_kayu("gm_rotan", (196, 150, 90), lebar_papan=0.03))
    _garis(kr, 0.005)
    for k, w in enumerate(((236, 226, 196), (250, 250, 244), (200, 150, 100))):
        p = _kotak(f"{nama}_surat{k}", (0.16, 0.02, 0.12), (0.58 + k * 0.03, -0.06 + k * 0.05, 1.02), a, bevel=0.1)
        p.rotation_euler = (math.radians(RND.uniform(-12, 12)), 0, math.radians(90 + RND.uniform(-15, 15)))
        p.data.materials.append(polos(f"surat{k}", w, kuat=0.3))
        _garis(p, 0.004)
    # bel sepeda
    bel = _bola(f"{nama}_bel", 0.03, (0.38, -0.17, 1.03), a, skala=(1, 1, 0.6))
    bel.data.materials.append(polos("krom", (200, 200, 206), kasar=0.25, kuat=0.2))
    # pedal (berputar)
    engkol = _kosong(f"{nama}_engkol", a, tuple(ped))
    for s in (-1, 1):
        lg = _silinder(f"{nama}_lengan_pedal{s}", 0.012, 0.16, (0, s * 0.06, s * 0.08), engkol)
        lg.data.materials.append(polos("krom", (200, 200, 206), kasar=0.25, kuat=0.2))
        pd = _kotak(f"{nama}_pedal{s}", (0.08, 0.06, 0.02), (0, s * 0.1, s * 0.16), engkol, bevel=0.3)
        pd.data.materials.append(hitam)
    a["roda"] = [r.name for r in roda]
    return a


def koran(nama="koran", lokasi=(0, 0, 0), induk=None):
    from PIL import Image, ImageDraw, ImageFont
    p = os.path.join(TMP, "koran.png")
    im = Image.new("RGB", (800, 560), (238, 234, 222))
    d = ImageDraw.Draw(im)
    fp = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    f = ImageFont.truetype(fp, 64) if os.path.exists(fp) else ImageFont.load_default()
    d.text((30, 20), "WARTA KAMPUNG", fill=(30, 30, 30), font=f)
    d.rectangle((30, 100, 770, 106), fill=(30, 30, 30))
    d.rectangle((30, 125, 360, 330), fill=(150, 150, 150))
    for y in range(130, 540, 22):
        for x0 in (390, 590):
            d.rectangle((x0, y, x0 + 180, y + 8), fill=(110, 110, 110))
    for y in range(350, 540, 22):
        d.rectangle((30, y, 360, y + 8), fill=(110, 110, 110))
    im.save(p)
    a = _kosong(nama, induk, lokasi)
    for s in (-1, 1):
        h = _kotak(f"{nama}_hal{s}", (0.22, 0.004, 0.3), (s * 0.11, 0, 0), a, bevel=0)
        h.rotation_euler = (0, 0, math.radians(-s * 12))
        mk = gambar_bahan("koran", p, kuat=0.3)
        nt = mk.node_tree
        tc = nt.nodes.new("ShaderNodeTexCoord")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        cmb = nt.nodes.new("ShaderNodeCombineXYZ")
        nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
        sx = nt.nodes.new("ShaderNodeMath")
        sx.operation = "MULTIPLY_ADD"
        nt.links.new(sep.outputs["X"], sx.inputs[0])
        sx.inputs[1].default_value = 0.5
        sx.inputs[2].default_value = 0.5 if s > 0 else 0.0
        nt.links.new(sx.outputs[0], cmb.inputs["X"])
        nt.links.new(sep.outputs["Z"], cmb.inputs["Y"])
        tx = [n for n in nt.nodes if n.type == "TEX_IMAGE"][0]
        nt.links.new(cmb.outputs["Vector"], tx.inputs["Vector"])
        h.data.materials.append(mk)
        _garis(h, 0.003)
    return a


def kucing(nama="kucing", lokasi=(0, 0, 0), arah=0):
    """Kucing oranye tidur melingkar (napas pelan, ekor bergoyang)."""
    a = _kosong(nama, None, lokasi)
    a.rotation_euler = (0, 0, math.radians(arah))
    jingga = polos("bulu_kucing", (240, 150, 60), kuat=0.25)
    b = _bola(f"{nama}_badan", 0.16, (0, 0, 0.1), a, skala=(1.4, 1.0, 0.65))
    b.data.materials.append(jingga)
    _garis(b, 0.006)
    k = _bola(f"{nama}_kepala", 0.09, (0.2, -0.05, 0.12), a, skala=(1.1, 1.0, 0.9))
    k.data.materials.append(jingga)
    _garis(k, 0.006)
    for s in (-1, 1):
        t = _putar(f"{nama}_telinga{s}", [(0, 0), (0.035, 0), (0, 0.06)], seg=8, induk=a)
        t.location = (0.2 + s * 0.04, -0.05, 0.19)
        t.rotation_euler = (0, s * math.radians(-15), 0)
        t.data.materials.append(jingga)
        _garis(t, 0.004)
    mata = polos("mata_kucing", (40, 30, 30), kuat=0.1)
    for s in (-1, 1):
        m = _kotak(f"{nama}_mata{s}", (0.03, 0.004, 0.006), (0.2 + s * 0.035, -0.135, 0.13), a, bevel=0)
        m.data.materials.append(mata)
    ek = _kosong(f"{nama}_ekor", a, (-0.2, 0, 0.06))
    e = _silinder(f"{nama}_ekor_mesh", 0.025, 0.3, (0, -0.15, 0), ek, rot=(math.radians(90), 0, 0))
    e.data.materials.append(jingga)
    _garis(e, 0.005)
    return a


def bangun():
    langit()
    lantai()
    rumah(-1, RUMAH_KIRI)
    rumah(1, RUMAH_KANAN)
    gapura()
    kabel_dan_tiang()
    jemuran("j1", 5.0, 3.0)
    jemuran("j2", 9.8, 3.2)
    jemuran("j3", 15.5, 3.1)
    jemuran("j0", 0.6, 3.25)
    gb = gerobak_es_teh()
    kc = kucing(lokasi=(0.7, 2.9, 0.0), arah=200)
    return dict(gerobak=gb, kucing=kc)


def angin(f, kuat=0.25, fps=30):
    """Angin siang santai: jemuran dan payung berkibar pelan, daun pot bergoyang."""
    s = f / fps
    for o in bpy.data.objects:
        if "kibar" in o:
            d = o.get("rot_dasar")
            if d is None:
                o["rot_dasar"] = tuple(o.rotation_euler)
                d = o["rot_dasar"]
            fase = (hash(o.name) % 97) / 13.0
            k = kuat * o["kibar"]
            o.rotation_euler = (d[0] + k * 0.32 * math.sin(s * 1.6 + fase) + k * 0.1 * math.sin(s * 4.1 + fase),
                                d[1] + k * 0.06 * math.sin(s * 2.3 + fase), d[2])
        elif "goyang" in o:
            d = o.get("rot_dasar")
            if d is None:
                o["rot_dasar"] = tuple(o.rotation_euler)
                d = o["rot_dasar"]
            fase = (hash(o.name) % 89) / 11.0
            o.rotation_euler = (d[0] + kuat * 0.25 * math.sin(s * 2.2 + fase), d[1], d[2])
