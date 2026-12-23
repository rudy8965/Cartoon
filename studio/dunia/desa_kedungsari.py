"""Dunia 2: Desa Kedungsari (video "Ayam Jago Pak Sobri").

Desa di kaki gunung: rumah kayu beratap genteng, pagar bambu dengan tiang tinggi tempat
ayam berkokok, kandang bambu, sumur bata dengan kerekan, pohon pisang dan kelapa,
jalan tanah, sawah dan gunung di latar. Lokasi lain di dunia yang sama:
- kamar Pak Sobri (x = 60), dengan jendela tempat sinar pagi masuk
- warung kopi Mbok Darsih (x = 120), teras kayu, bohlam menyala, TV tabung

Semua dibangun dari kode. Panggil `bangun()` sekali, lalu `cahaya(...)` per shot.
"""
from __future__ import annotations

import math
import os
import random
import tempfile

import bmesh
import bpy
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFont, ImageFilter

from .. import bahan
from ..tokoh import _bola, _garis, _kerucut, _kotak, _obj, _tabung

FOLDER = os.path.join(tempfile.gettempdir(), "desa_kedungsari")
KAMAR = Vector((60, 0, 0))
WARUNG = Vector((120, 0, 0))


def _akar(nama, pos=(0, 0, 0), rot=0.0):
    a = bpy.data.objects.new(nama, None)
    bpy.context.scene.collection.objects.link(a)
    a.location = pos
    a.rotation_euler = (0, 0, math.radians(rot))
    return a


def _anak(akar, o):
    o.parent = akar
    return o


def _gambar_bahan(nama, path, kasar=0.5, emisi=0.0):
    m = bpy.data.materials.new(nama)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    img = nt.nodes.new("ShaderNodeTexImage")
    img.image = bpy.data.images.load(path, check_existing=False)
    nt.links.new(img.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = kasar
    if emisi:
        nt.links.new(img.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emisi
    return m, img


def _bidang(nama, lebar, tinggi, pos, rot=(0, 0, 0)):
    """Bidang tegak (menghadap -Y) dengan UV penuh 0..1."""
    me = bpy.data.meshes.new(nama)
    bm = bmesh.new()
    vs = [bm.verts.new(v) for v in ((-lebar / 2, 0, -tinggi / 2), (lebar / 2, 0, -tinggi / 2),
                                     (lebar / 2, 0, tinggi / 2), (-lebar / 2, 0, tinggi / 2))]
    f = bm.faces.new(vs)
    uv = bm.loops.layers.uv.new()
    for l, c in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        l[uv].uv = c
    bm.to_mesh(me)
    bm.free()
    o = _obj(nama, me)
    o.location = pos
    o.rotation_euler = rot
    return o


# ---------------------------------------------------------------- bahan khas desa
def genteng(nama="genteng"):
    """Genteng tanah liat: baris lengkung jingga kecokelatan dengan lumut dan belang."""
    if nama in bahan._cache:
        return bahan._cache[nama]
    m = bahan.warna(nama, (178, 84, 46), 0.8, noda=0.55, skala_noda=3)
    nt = m.node_tree
    tc = nt.nodes.new("ShaderNodeTexCoord")
    w1 = nt.nodes.new("ShaderNodeTexWave")
    w1.wave_type = "BANDS"
    w1.bands_direction = "X"
    w1.wave_profile = "SIN"
    w1.inputs["Scale"].default_value = 2.2
    w2 = nt.nodes.new("ShaderNodeTexWave")
    w2.wave_type = "BANDS"
    w2.bands_direction = "Y"
    w2.wave_profile = "SAW"
    w2.inputs["Scale"].default_value = 1.6
    for w in (w1, w2):
        nt.links.new(tc.outputs["Object"], w.inputs["Vector"])
    ad = nt.nodes.new("ShaderNodeMath")
    ad.operation = "ADD"
    nt.links.new(w1.outputs["Fac"], ad.inputs[0])
    nt.links.new(w2.outputs["Fac"], ad.inputs[1])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.8
    bp.inputs["Distance"].default_value = 0.05
    nt.links.new(ad.outputs[0], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], nt.nodes["Principled BSDF"].inputs["Normal"])
    return m


def bambu(nama="bambu_desa", rgb=(196, 168, 96)):
    """Bambu dengan ruas gelap melingkar dan belang hijau pudar."""
    if nama in bahan._cache:
        return bahan._cache[nama]
    m = bahan.warna(nama, rgb, 0.5, noda=0.45, skala_noda=14)
    nt = m.node_tree
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.wave_type = "BANDS"
    wv.bands_direction = "Z"
    wv.wave_profile = "SAW"
    wv.inputs["Scale"].default_value = 1.1
    nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
    rr = nt.nodes.new("ShaderNodeMapRange")
    rr.inputs["From Min"].default_value = 0.93
    rr.inputs["From Max"].default_value = 0.97
    nt.links.new(wv.outputs["Fac"], rr.inputs["Value"])
    bs = nt.nodes["Principled BSDF"]
    src = bs.inputs["Base Color"].links[0].from_socket
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    nt.links.new(src, mx.inputs["A"])
    mx.inputs["B"].default_value = bahan._srgb((96, 76, 40))
    nt.links.new(rr.outputs["Result"], mx.inputs["Factor"])
    nt.links.new(mx.outputs["Result"], bs.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.4
    nt.links.new(rr.outputs["Result"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    return m


def tanah_rumput(nama="tanah_rumput"):
    """Halaman: tanah cokelat dengan petak rumput hijau dan kerikil."""
    if nama in bahan._cache:
        return bahan._cache[nama]
    m = bpy.data.materials.new(nama)
    m.use_nodes = True
    nt = m.node_tree
    bs = nt.nodes["Principled BSDF"]
    bs.inputs["Roughness"].default_value = 0.95
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 0.35
    nz.inputs["Detail"].default_value = 8
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    rr = nt.nodes.new("ShaderNodeMapRange")
    rr.inputs["From Min"].default_value = 0.47
    rr.inputs["From Max"].default_value = 0.55
    nt.links.new(nz.outputs["Fac"], rr.inputs["Value"])
    halus = nt.nodes.new("ShaderNodeTexNoise")
    halus.inputs["Scale"].default_value = 60
    nt.links.new(tc.outputs["Object"], halus.inputs["Vector"])
    tanah = nt.nodes.new("ShaderNodeMix")
    tanah.data_type = "RGBA"
    tanah.inputs["A"].default_value = bahan._srgb((150, 110, 74))
    tanah.inputs["B"].default_value = bahan._srgb((112, 80, 54))
    nt.links.new(halus.outputs["Fac"], tanah.inputs["Factor"])
    rumput = nt.nodes.new("ShaderNodeMix")
    rumput.data_type = "RGBA"
    rumput.inputs["A"].default_value = bahan._srgb((96, 140, 60))
    rumput.inputs["B"].default_value = bahan._srgb((66, 110, 46))
    nt.links.new(halus.outputs["Fac"], rumput.inputs["Factor"])
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    nt.links.new(rr.outputs["Result"], mx.inputs["Factor"])
    nt.links.new(tanah.outputs["Result"], mx.inputs["A"])
    nt.links.new(rumput.outputs["Result"], mx.inputs["B"])
    nt.links.new(mx.outputs["Result"], bs.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.6
    nt.links.new(halus.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    bahan._cache[nama] = m
    return m


# ---------------------------------------------------------------- langit dan cahaya
def langit(mode="fajar"):
    """mode fajar: jingga di cakrawala, biru tua di atas. siang: biru cerah berawan."""
    if mode == "fajar":
        atas, tengah, bawah, kuat = (48, 78, 160), (220, 130, 126), (255, 176, 96), 1.25
    else:
        atas, tengah, bawah, kuat = (70, 130, 210), (150, 196, 236), (236, 236, 220), 1.0
    w = bpy.context.scene.world or bpy.data.worlds.new("dunia")
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    cr = ramp.color_ramp
    cr.elements[0].position = 0.0
    cr.elements[0].color = bahan._srgb(bawah)
    cr.elements[1].position = 0.6
    cr.elements[1].color = bahan._srgb(atas)
    cr.elements.new(0.12).color = bahan._srgb(tengah)
    nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 2.6
    nz.inputs["Detail"].default_value = 8
    nz.inputs["Roughness"].default_value = 0.62
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.0, 1.0, 5.0)
    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    aw = nt.nodes.new("ShaderNodeValToRGB")
    aw.color_ramp.elements[0].position = 0.52
    aw.color_ramp.elements[1].position = 0.7
    nt.links.new(nz.outputs["Fac"], aw.inputs["Fac"])
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.inputs["B"].default_value = bahan._srgb((255, 190, 150) if mode == "fajar" else (250, 250, 250))
    nt.links.new(aw.outputs["Color"], mx.inputs["Factor"])
    nt.links.new(ramp.outputs["Color"], mx.inputs["A"])
    nt.links.new(mx.outputs["Result"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = kuat
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    return w


def cahaya(mode="fajar", azimut=200.0, elevasi=6.0, cakram=True):
    """Satu matahari hangat. azimut derajat (0 = dari +Y, 90 = dari +X), elevasi derajat di atas cakrawala.
    Cakram matahari yang terlihat ditaruh jauh di arah itu (bila cakram=True)."""
    langit(mode)
    sun = bpy.data.objects.get("matahari_desa")
    if sun is None:
        ld = bpy.data.lights.new("matahari_desa", "SUN")
        sun = _obj("matahari_desa", ld)
        ck = _bola("cakram_matahari", 6.0, 32, 16)
        ck.data.materials.append(bahan.warna("cakram_matahari", (255, 214, 150), 0.2, emisi=25))
        ck.visible_shadow = False
        hl = _bola("halo_matahari", 16.0, 32, 16)
        mh = bpy.data.materials.new("halo_matahari")
        mh.use_nodes = True
        nt = mh.node_tree
        nt.nodes.clear()
        o = nt.nodes.new("ShaderNodeOutputMaterial")
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Color"].default_value = bahan._srgb((255, 180, 110))
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        lw = nt.nodes.new("ShaderNodeLayerWeight")
        lw.inputs["Blend"].default_value = 0.2
        mx = nt.nodes.new("ShaderNodeMixShader")
        pw = nt.nodes.new("ShaderNodeMath")
        pw.operation = "POWER"
        pw.inputs[1].default_value = 3.0
        inv = nt.nodes.new("ShaderNodeMath")
        inv.operation = "SUBTRACT"
        inv.inputs[0].default_value = 1.0
        nt.links.new(lw.outputs["Facing"], inv.inputs[1])
        nt.links.new(inv.outputs[0], pw.inputs[0])
        st = nt.nodes.new("ShaderNodeMath")
        st.operation = "MULTIPLY"
        st.inputs[1].default_value = 0.8
        nt.links.new(pw.outputs[0], st.inputs[0])
        nt.links.new(st.outputs[0], mx.inputs["Fac"])
        nt.links.new(tr.outputs["BSDF"], mx.inputs[1])
        nt.links.new(em.outputs["Emission"], mx.inputs[2])
        nt.links.new(mx.outputs["Shader"], o.inputs["Surface"])
        mh.blend_method = "BLEND" if hasattr(mh, "blend_method") else None
        hl.data.materials.append(mh)
        hl.visible_shadow = False
        for ob in (ck, hl):
            ob.visible_diffuse = False
            ob.visible_glossy = False
    ld = sun.data
    if mode == "fajar":
        ld.energy, ld.color = 5.2, (1.0, 0.62, 0.34)
    else:
        ld.energy, ld.color = 5.0, (1.0, 0.86, 0.66)
    ld.angle = math.radians(1.5)
    az, el = math.radians(azimut), math.radians(elevasi)
    arah = Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)))
    sun.rotation_euler = (-arah).to_track_quat("-Z", "Y").to_euler()
    for n, jarak in (("cakram_matahari", 420.0), ("halo_matahari", 415.0)):
        o = bpy.data.objects[n]
        o.location = arah * jarak
        o.hide_render = not cakram
    return sun


# ---------------------------------------------------------------- benda-benda
def rumah_kayu(nama, pos, rot=0.0, lebar=6.0, dalam=4.0, tinggi=2.7, warna=(156, 112, 72), rnd=None,
               jendela_buka=False):
    """Rumah kayu panggung rendah dengan atap genteng pelana, pintu, dua jendela, teras kecil.
    Muka rumah menghadap -Y (lokal)."""
    rnd = rnd or random.Random(hash(nama) & 0xffff)
    a = _akar(nama, pos, rot)
    kayu = bahan.papan_kayu(f"{nama}_papan", warna, 0.16, arah="Z")
    gelap = bahan.papan_kayu(f"{nama}_kusen", tuple(int(c * 0.6) for c in warna), 0.1)
    d = _anak(a, _kotak(nama + "_dinding", (lebar, dalam, tinggi), (0, 0, tinggi / 2 + 0.3)))
    d.data.materials.append(kayu)
    bahan.beri_garis_tepi(d, 0.012)
    um = _anak(a, _kotak(nama + "_umpak", (lebar + 0.2, dalam + 0.2, 0.3), (0, 0, 0.15)))
    um.data.materials.append(bahan.dinding_plester("umpak_desa", (190, 184, 170), kelupas=0.5))
    bahan.beri_garis_tepi(um, 0.008)
    # atap pelana genteng
    tinggi_atap = 1.5
    sisi_miring = math.hypot(dalam / 2 + 0.6, tinggi_atap)
    sudut = math.atan2(tinggi_atap, dalam / 2 + 0.6)
    for s in (-1, 1):
        at = _anak(a, _kotak(nama + f"_atap{s}", (lebar + 0.8, sisi_miring, 0.08), (0, 0, 0)))
        at.location = (0, s * (dalam / 2 + 0.6) / 2, tinggi + 0.3 + tinggi_atap / 2)
        at.rotation_euler = (-s * sudut, 0, 0)
        at.data.materials.append(genteng())
        bahan.beri_garis_tepi(at, 0.012)
    bub = _anak(a, _kotak(nama + "_bubungan", (lebar + 0.85, 0.22, 0.16), (0, 0, tinggi + 0.3 + tinggi_atap + 0.02)))
    bub.data.materials.append(bahan.warna("bubungan", (150, 66, 40), 0.8, noda=0.5))
    # segitiga tebeng depan-belakang
    for s in (-1, 1):
        me = bpy.data.meshes.new(nama + "tebeng")
        bm = bmesh.new()
        v = [bm.verts.new(p) for p in ((-lebar / 2, 0, 0), (lebar / 2, 0, 0), (0, 0, tinggi_atap))]
        bm.faces.new(v)
        bm.to_mesh(me)
        bm.free()
        tb = _anak(a, _obj(nama + f"_tebeng{s}", me))
        tb.location = (0, 0, tinggi + 0.3)
        tb.rotation_euler = (0, 0, math.pi / 2)
        tb.location = (s * lebar / 2, 0, tinggi + 0.3)
        tb.scale = (dalam / lebar, 1, 1)
        tb.data.materials.append(kayu)
        tb.modifiers.new("t", "SOLIDIFY").thickness = 0.05
    # pintu
    pt = _anak(a, _kotak(nama + "_pintu", (0.95, 0.06, 2.0), (-lebar * 0.12, -dalam / 2 - 0.02, 1.3)))
    pt.data.materials.append(bahan.papan_kayu(f"{nama}_pintuw", (110, 70, 44), 0.12))
    bahan.beri_garis_tepi(pt, 0.008)
    gg = _anak(a, _bola(nama + "_gagang", 0.035, 12, 8))
    gg.location = (-lebar * 0.12 + 0.35, -dalam / 2 - 0.07, 1.3)
    gg.data.materials.append(bahan.warna("kuningan", (200, 160, 80), 0.3, logam=1.0))
    # jendela (kaca gelap + kusen + daun jendela)
    jendela = []
    for k, x in enumerate((lebar * 0.22, -lebar * 0.38)):
        cx, cz = x, 1.65
        kc = _anak(a, _kotak(nama + f"_kaca{k}", (0.9, 0.04, 0.9), (cx, -dalam / 2 - 0.01, cz)))
        kc.data.materials.append(bahan.warna("ruang_gelap", (40, 32, 28), 0.9))
        for dx, dz, uk in ((0, 0.47, (1.04, 0.1, 0.08)), (0, -0.47, (1.1, 0.14, 0.1)),
                           (0.48, 0, (0.08, 0.1, 1.0)), (-0.48, 0, (0.08, 0.1, 1.0))):
            kk = _anak(a, _kotak(nama + f"_kusen{k}", uk, (cx + dx, -dalam / 2 - 0.05, cz + dz)))
            kk.data.materials.append(gelap)
            bahan.beri_garis_tepi(kk, 0.005)
        for s in (-1, 1):
            dj = _anak(a, _kotak(nama + f"_daunjendela{k}{s}", (0.45, 0.04, 0.9), (0, 0, 0)))
            buka = 1.2 if (jendela_buka or rnd.random() < 0.5) else 0.0
            dj.location = (cx + s * (0.45 + 0.225 * math.cos(buka) - 0.225), -dalam / 2 - 0.05 - 0.225 * math.sin(buka), cz)
            dj.rotation_euler = (0, 0, -s * buka)
            dj.data.materials.append(bahan.papan_kayu("daun_jendela_hijau", (70, 120, 96), 0.1))
            bahan.beri_garis_tepi(dj, 0.005)
        jendela.append(Vector((cx, -dalam / 2, cz)))
    # teras: lantai papan + 2 tiang + emperan
    tr = _anak(a, _kotak(nama + "_teras", (lebar, 1.4, 0.12), (0, -dalam / 2 - 0.7, 0.24)))
    tr.data.materials.append(bahan.papan_kayu(f"{nama}_lantai", (140, 100, 64), 0.18, arah="X"))
    bahan.beri_garis_tepi(tr, 0.006)
    for x in (-lebar / 2 + 0.15, lebar / 2 - 0.15):
        tg = _anak(a, _tabung(nama + "_tiang", 0.07, tinggi, 12, bevel=0.01))
        tg.location = (x, -dalam / 2 - 1.3, 0.3)
        tg.data.materials.append(gelap)
        bahan.beri_garis_tepi(tg, 0.006)
    em = _anak(a, _kotak(nama + "_emperan", (lebar + 0.4, 1.7, 0.06), (0, -dalam / 2 - 0.75, tinggi + 0.25)))
    em.rotation_euler = (0.25, 0, 0)
    em.data.materials.append(genteng())
    bahan.beri_garis_tepi(em, 0.008)
    return a, jendela


def pagar_bambu(nama, x0, x1, y, tinggi=1.0, celah=None):
    """Pagar bambu: tiang tiap 1 m + dua palang + bilah anyaman. celah=(xa, xb) untuk pintu pagar."""
    a = _akar(nama)
    m = bambu()
    x = x0
    k = 0
    while x <= x1 + 1e-6:
        if not (celah and celah[0] < x < celah[1]):
            t = _anak(a, _tabung(f"{nama}_tiang{k}", 0.045, tinggi + 0.1, 12, bevel=0.01))
            t.location = (x, y, 0)
            t.data.materials.append(m)
            bahan.beri_garis_tepi(t, 0.006)
        x += 1.0
        k += 1
    for z in (tinggi * 0.35, tinggi * 0.85):
        segmen = [(x0, x1)] if not celah else [(x0, celah[0]), (celah[1], x1)]
        for j, (xa, xb) in enumerate(segmen):
            p = _anak(a, _garis(f"{nama}_palang{z:.2f}{j}", [(xa, y - 0.05, z), (xb, y - 0.05, z)], 0.028, m))
            bahan.beri_garis_tepi(p, 0.005)
    xb_ = x0 + 0.15
    k = 0
    while xb_ < x1:
        if not (celah and celah[0] - 0.1 < xb_ < celah[1] + 0.1):
            b = _anak(a, _kotak(f"{nama}_bilah{k}", (0.07, 0.02, tinggi * 0.75 + 0.05 * math.sin(k * 1.7)),
                                (xb_, y - 0.09, tinggi * 0.45)))
            b.rotation_euler = (0, 0.05 * math.sin(k * 3.1), 0)
            b.data.materials.append(m)
        xb_ += 0.16
        k += 1
    return a


def tiang_kokok(nama, pos, tinggi=1.55):
    """Tiang bambu tinggi di pagar, tempat Si Jago berkokok tiap subuh (puncaknya datar)."""
    a = _akar(nama, pos)
    t = _anak(a, _tabung(nama + "_batang", 0.09, tinggi, 20, bevel=0.015))
    t.data.materials.append(bambu())
    bahan.beri_garis_tepi(t, 0.008)
    tp = _anak(a, _tabung(nama + "_tutup", 0.13, 0.05, 24, bevel=0.01))
    tp.location = (0, 0, tinggi)
    tp.data.materials.append(bahan.papan_kayu("papan_tiang", (130, 94, 60), 0.1))
    bahan.beri_garis_tepi(tp, 0.006)
    return a, Vector(pos) + Vector((0, 0, tinggi + 0.05))


def kandang(nama, pos, rot=0.0):
    """Kandang ayam bambu beratap rumbia di atas kaki, pintu kecil terbuka, jerami."""
    a = _akar(nama, pos, rot)
    m = bambu("bambu_kandang", (176, 146, 84))
    L, D, H, kaki = 1.4, 1.0, 0.9, 0.45
    lt = _anak(a, _kotak(nama + "_lantai", (L, D, 0.06), (0, 0, kaki)))
    lt.data.materials.append(m)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k = _anak(a, _tabung(nama + "_kaki", 0.04, kaki + H, 10, bevel=0.005))
            k.location = (sx * (L / 2 - 0.05), sy * (D / 2 - 0.05), 0)
            k.data.materials.append(m)
            bahan.beri_garis_tepi(k, 0.005)
    # jeruji tiap sisi, kecuali celah pintu di depan
    k = 0
    for i in range(14):
        x = -L / 2 + 0.05 + i * (L - 0.1) / 13
        for sy in (-1, 1):
            if sy < 0 and -0.2 < x < 0.25:
                continue
            j = _anak(a, _garis(f"{nama}_jeruji{k}", [(x, sy * D / 2, kaki), (x, sy * D / 2, kaki + H)], 0.014, m))
            k += 1
    for i in range(10):
        y = -D / 2 + 0.05 + i * (D - 0.1) / 9
        for sx in (-1, 1):
            _anak(a, _garis(f"{nama}_jeruji{k}", [(sx * L / 2, y, kaki), (sx * L / 2, y, kaki + H)], 0.014, m))
            k += 1
    # atap miring rumbia (daun kering)
    at = _anak(a, _kotak(nama + "_atap", (L + 0.4, D + 0.5, 0.1), (0, 0.05, kaki + H + 0.12)))
    at.rotation_euler = (0.25, 0, 0)
    rumbia = bahan.warna("rumbia", (160, 126, 70), 0.95, noda=0.6, skala_noda=40)
    at.data.materials.append(rumbia)
    bahan.beri_garis_tepi(at, 0.008)
    # pintu kecil terbuka miring
    pt = _anak(a, _kotak(nama + "_pintu", (0.42, 0.03, 0.5), (0, 0, 0)))
    pt.location = (0.25, -D / 2 - 0.2, kaki + 0.3)
    pt.rotation_euler = (0, 0, 1.0)
    pt.data.materials.append(m)
    bahan.beri_garis_tepi(pt, 0.005)
    # jerami di lantai + tempat minum
    jr = bahan.warna("jerami", (220, 186, 110), 0.95)
    rnd = random.Random(4)
    for i in range(40):
        p = (rnd.uniform(-L / 2 + 0.1, L / 2 - 0.1), rnd.uniform(-D / 2 + 0.1, D / 2 - 0.1), kaki + 0.04)
        q = (p[0] + rnd.uniform(-0.15, 0.15), p[1] + rnd.uniform(-0.15, 0.15), kaki + 0.05)
        _anak(a, _garis(f"{nama}_jerami{i}", [p, q], 0.004, jr))
    tm = _anak(a, _tabung(nama + "_tempatminum", 0.12, 0.08, 20, bevel=0.01))
    tm.location = (-0.4, 0.15, kaki + 0.03)
    tm.data.materials.append(bahan.logam_karat("kaleng_minum", (150, 160, 170), 0.5))
    return a, Vector(pos) + Vector((0, -D / 2, kaki + 0.4))


def sumur(nama, pos):
    """Sumur bata berplester dengan dua tiang kayu, kerekan, tali, timba seng."""
    a = _akar(nama, pos)
    me = bpy.data.meshes.new(nama)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=False, segments=48, radius1=0.62, radius2=0.62, depth=0.8)
    bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, 0.4))
    bm.to_mesh(me)
    bm.free()
    bibir = _anak(a, _obj(nama + "_bibir", me))
    sol = bibir.modifiers.new("t", "SOLIDIFY")
    sol.thickness = 0.16
    bibir.data.materials.append(bahan.dinding_plester("sumur_plester", (180, 176, 160), kelupas=0.7, skala=1.8))
    bahan.beri_garis_tepi(bibir, 0.01)
    # dalam sumur: tabung gelap memanjang ke bawah + air
    me2 = bpy.data.meshes.new(nama + "_dalam")
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=False, segments=48, radius1=0.6, radius2=0.6, depth=4.0)
    bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(me2)
    bm.free()
    dl = _anak(a, _obj(nama + "_dalam", me2))
    dl.location = (0, 0, -1.6)
    dl.data.materials.append(bahan.dinding_plester("sumur_dalam", (110, 116, 100), kelupas=0.9, skala=2.5))
    air = _anak(a, _tabung(nama + "_air", 0.59, 0.02, 48, bevel=0.0))
    air.location = (0, 0, -3.2)
    air.data.materials.append(bahan.warna("air_sumur", (30, 44, 40), 0.05))
    kayu = bahan.papan_kayu("tiang_sumur", (120, 86, 54), 0.1)
    for s in (-1, 1):
        t = _anak(a, _kotak(nama + f"_tiang{s}", (0.1, 0.1, 1.9), (s * 0.72, 0, 0.95)))
        t.data.materials.append(kayu)
        bahan.beri_garis_tepi(t, 0.006)
    pl = _anak(a, _kotak(nama + "_palang", (1.6, 0.1, 0.1), (0, 0, 1.85)))
    pl.data.materials.append(kayu)
    bahan.beri_garis_tepi(pl, 0.006)
    kr = _anak(a, _tabung(nama + "_kerekan", 0.11, 0.06, 24, bevel=0.01))
    kr.location = (0, 0.03, 1.75)
    kr.rotation_euler = (math.pi / 2, 0, 0)
    kr.data.materials.append(bahan.warna("besi_hitam", (40, 38, 36), 0.4, logam=0.8))
    tali = bahan.warna("tali_ijuk", (90, 70, 50), 0.9)
    timba_poros = _akar(nama + "_timba_poros")
    timba_poros.parent = a
    timba_poros.location = (0, 0, 1.68)
    _anak(timba_poros, _garis(nama + "_tali", [(0.1, 0, 0), (0.1, 0, -0.9)], 0.008, tali))
    tb = _anak(timba_poros, _kerucut(nama + "_timba", 0.11, 0.14, 0.22, 24))
    tb.location = (0.1, 0, -1.12)
    tb.data.materials.append(bahan.logam_karat("timba_seng", (170, 176, 180), 0.4))
    bahan.beri_garis_tepi(tb, 0.005)
    return a, timba_poros


def tangga(nama, pos, rot=0.0, panjang=3.4, miring=0.28):
    """Tangga bambu bersandar."""
    a = _akar(nama, pos, rot)
    m = bambu()
    for s in (-1, 1):
        t = _anak(a, _garis(f"{nama}_ibu{s}", [(s * 0.22, 0, 0), (s * 0.22, panjang * math.sin(miring), panjang * math.cos(miring))],
                            0.03, m))
        bahan.beri_garis_tepi(t, 0.005)
    for i in range(1, int(panjang / 0.32)):
        z = i * 0.32 * math.cos(miring)
        y = i * 0.32 * math.sin(miring)
        _anak(a, _garis(f"{nama}_anak{i}", [(-0.22, y, z), (0.22, y, z)], 0.02, m))
    return a


def pohon_pisang(nama, pos, rnd, tinggi=2.6):
    a = _akar(nama, pos, rnd.uniform(0, 360))
    btg = _anak(a, _kerucut(nama + "_batang", 0.16, 0.1, tinggi, 20))
    btg.data.materials.append(bahan.warna("batang_pisang", (130, 150, 80), 0.7, noda=0.6, skala_noda=10))
    bahan.beri_garis_tepi(btg, 0.008)
    daun = bahan.warna("daun_pisang", (78, 140, 56), 0.55, noda=0.35, skala_noda=4)
    kering = bahan.warna("daun_pisang_kering", (150, 120, 60), 0.9)
    for k in range(7):
        ang = k * math.tau / 7 + rnd.uniform(-0.2, 0.2)
        p = _akar(f"{nama}_daun{k}")
        p.parent = a
        p.location = (0, 0, tinggi - 0.05)
        p.rotation_euler = (0, 0, ang)
        me = bpy.data.meshes.new(nama + "daun")
        bm = bmesh.new()
        L = rnd.uniform(1.4, 1.9)
        n = 10
        prev = None
        for i in range(n + 1):
            t = i / n
            y = t * L
            z = 0.6 * t - 1.1 * t * t
            w = 0.32 * math.sin(math.pi * min(1, t * 1.05)) + 0.02
            v1 = bm.verts.new((-w, y, z - 0.05 * t))
            v2 = bm.verts.new((w, y, z - 0.05 * t))
            vc = bm.verts.new((0, y, z + 0.03))
            if prev:
                bm.faces.new((prev[0], v1, vc, prev[2]))
                bm.faces.new((prev[2], vc, v2, prev[1]))
            prev = (v1, v2, vc)
        bm.to_mesh(me)
        bm.free()
        dn = _anak(p, _obj(f"{nama}_helai{k}", me))
        dn.data.materials.append(kering if k == 6 else daun)
        dn.modifiers.new("t", "SOLIDIFY").thickness = 0.01
        dn.rotation_euler = (rnd.uniform(-0.25, 0.1), 0, 0)
        bahan.beri_garis_tepi(dn, 0.005)
    return a


def pohon_kelapa(nama, pos, rnd, tinggi=7.0):
    a = _akar(nama, pos, rnd.uniform(0, 360))
    lengkung = rnd.uniform(0.4, 0.9)
    pts = [(0, 0, 0), (lengkung * 0.3, 0, tinggi * 0.4), (lengkung, 0, tinggi)]
    b = _anak(a, _garis(nama + "_batang", pts, 0.16, bahan.warna("batang_kelapa", (130, 110, 90), 0.9, noda=0.6, skala_noda=12)))
    b.data.bevel_resolution = 6
    bahan.beri_garis_tepi(b, 0.01)
    daun = bahan.warna("daun_kelapa", (76, 124, 50), 0.6, noda=0.4)
    for k in range(9):
        ang = k * math.tau / 9
        p = _akar(f"{nama}_pelepah{k}")
        p.parent = a
        p.location = (lengkung, 0, tinggi)
        p.rotation_euler = (0, 0, ang)
        L = rnd.uniform(2.4, 3.2)
        pel = _anak(p, _garis(f"{nama}_tulang{k}", [(0, 0, 0), (0, L * 0.5, 0.5), (0, L, -0.6)], 0.025, daun))
        for j in range(12):
            t = 0.15 + j * 0.07
            y = L * t
            z = 0.5 * math.sin(math.pi * t) * 1.0 - 0.6 * t * t
            for s in (-1, 1):
                _anak(p, _garis(f"{nama}_anakdaun{k}{j}{s}", [(0, y, z), (s * 0.55 * (1 - t * 0.6), y + 0.2, z - 0.35)],
                                0.012, daun))
    for k in range(4):
        bh = _anak(a, _bola(f"{nama}_buah{k}", 0.14, 16, 12))
        bh.location = (lengkung + 0.15 * math.cos(k * 1.6), 0.15 * math.sin(k * 1.6), tinggi - 0.25)
        bh.data.materials.append(bahan.warna("buah_kelapa", (110, 130, 50), 0.5))
    return a


def gerobak_sayur(nama, pos, rot=0.0):
    """Gerobak sayur dorong: bak kayu biru berisi kol, wortel, tomat, kangkung; dua roda, gagang."""
    a = _akar(nama, pos, rot)
    biru = bahan.papan_kayu("gerobak_biru", (80, 146, 206), 0.12, arah="X")
    bak = _anak(a, _kotak(nama + "_bak", (1.4, 0.8, 0.4), (0, 0, 0.75)))
    bak.data.materials.append(biru)
    bahan.beri_garis_tepi(bak, 0.008)
    rnd = random.Random(7)
    warna = {"kol": (170, 200, 120), "tomat": (210, 50, 40), "terong": (90, 40, 110), "cabe": (220, 40, 30)}
    for i in range(26):
        jenis = rnd.choice(list(warna))
        b = _anak(a, _bola(f"{nama}_{jenis}{i}", 0.09 if jenis == "kol" else 0.05, 14, 10))
        b.location = (rnd.uniform(-0.6, 0.6), rnd.uniform(-0.32, 0.32), 0.97 + rnd.uniform(0, 0.08))
        if jenis in ("terong", "cabe"):
            b.scale = (0.6, 1.8, 0.6)
            b.rotation_euler = (0, 0, rnd.uniform(0, 3))
        b.data.materials.append(bahan.warna(f"sayur_{jenis}", warna[jenis], 0.35))
    wt = bahan.warna("wortel", (240, 120, 30), 0.5)
    for i in range(8):
        w = _anak(a, _kerucut(f"{nama}_wortel{i}", 0.03, 0.0, 0.22, 10))
        w.location = (rnd.uniform(-0.6, 0.6), rnd.uniform(-0.3, 0.3), 1.0)
        w.rotation_euler = (math.pi / 2 + rnd.uniform(-0.3, 0.3), 0, rnd.uniform(0, 6))
        w.data.materials.append(wt)
    kg = bahan.warna("kangkung", (70, 150, 60), 0.6)
    for i in range(14):
        x = 0.5 + rnd.uniform(-0.1, 0.1)
        y = rnd.uniform(-0.3, 0.3)
        _anak(a, _garis(f"{nama}_kangkung{i}", [(x, y, 0.95), (x + rnd.uniform(-0.1, 0.1), y, 1.25),
                                                  (x + rnd.uniform(-0.25, 0.25), y + rnd.uniform(-0.1, 0.1), 1.3)], 0.008, kg))
    self_roda = []
    for s in (-1, 1):
        r = _anak(a, _tabung(f"{nama}_roda{s}", 0.28, 0.06, 32, bevel=0.01))
        r.location = (0.2, s * 0.46, 0.28)
        r.rotation_euler = (math.pi / 2, 0, 0)
        r.data.materials.append(bahan.warna("ban_karet", (30, 30, 32), 0.7))
        bahan.beri_garis_tepi(r, 0.006)
        self_roda.append(r)
    for s in (-1, 1):
        _anak(a, _garis(f"{nama}_gagang{s}", [(-0.7, s * 0.3, 0.8), (-1.3, s * 0.3, 0.95)], 0.02,
                        bahan.warna("besi_hitam", (40, 38, 36), 0.4, logam=0.8)))
    payung = _anak(a, _kerucut(nama + "_payung", 0.85, 0.02, 0.35, 32))
    payung.location = (0, 0, 2.0)
    payung.data.materials.append(bahan.warna("payung_merah", (220, 60, 50), 0.6, noda=0.3))
    bahan.beri_garis_tepi(payung, 0.008)
    _anak(a, _garis(nama + "_tiang_payung", [(0, 0, 0.95), (0, 0, 2.05)], 0.015, bahan.warna("besi_hitam", (40, 38, 36), 0.4)))
    return a, self_roda


def _gambar_jam(path, jam=8, menit=0):
    S = 512
    im = Image.new("RGB", (S, S), (246, 240, 222))
    d = ImageDraw.Draw(im)
    d.ellipse((10, 10, S - 10, S - 10), outline=(40, 30, 26), width=14)
    for k in range(12):
        a = k * math.tau / 12
        r0, r1 = S * 0.36, S * 0.43
        d.line((S / 2 + math.sin(a) * r0, S / 2 - math.cos(a) * r0, S / 2 + math.sin(a) * r1, S / 2 - math.cos(a) * r1),
               fill=(40, 30, 26), width=10)
    a_j = (jam % 12 + menit / 60) * math.tau / 12
    a_m = menit * math.tau / 60
    d.line((S / 2, S / 2, S / 2 + math.sin(a_j) * S * 0.22, S / 2 - math.cos(a_j) * S * 0.22), fill=(30, 24, 20), width=18)
    d.line((S / 2, S / 2, S / 2 + math.sin(a_m) * S * 0.34, S / 2 - math.cos(a_m) * S * 0.34), fill=(30, 24, 20), width=10)
    d.ellipse((S / 2 - 16, S / 2 - 16, S / 2 + 16, S / 2 + 16), fill=(200, 40, 30))
    im.save(path)


def jam_beker(nama, pos, rot=0.0, jam=8):
    os.makedirs(FOLDER, exist_ok=True)
    path = os.path.join(FOLDER, f"{nama}.png")
    _gambar_jam(path, jam)
    a = _akar(nama, pos, rot)
    bd = _anak(a, _tabung(nama + "_badan", 0.12, 0.08, 40, bevel=0.02))
    bd.location = (0, 0.04, 0.15)
    bd.rotation_euler = (math.pi / 2, 0, 0)
    bd.data.materials.append(bahan.warna("jam_merah", (200, 50, 40), 0.3))
    bahan.beri_garis_tepi(bd, 0.005)
    mk, _ = _gambar_bahan(nama + "_muka", path, 0.3)
    mu = _anak(a, _bidang(nama + "_mukajam", 0.19, 0.19, (0, -0.041, 0.15)))
    mu.data.materials.append(mk)
    for s in (-1, 1):
        lc = _anak(a, _bola(nama + f"_lonceng{s}", 0.055, 16, 10))
        lc.location = (s * 0.08, 0.04, 0.29)
        lc.scale = (1, 1, 0.7)
        lc.data.materials.append(bahan.warna("logam_lonceng", (210, 200, 180), 0.25, logam=1.0))
        kk = _anak(a, _garis(nama + f"_kaki{s}", [(s * 0.06, 0.04, 0.06), (s * 0.1, 0.04, 0.0)], 0.01,
                             bahan.warna("besi_hitam", (40, 38, 36), 0.4)))
    return a


def kamar(pos=KAMAR):
    """Kamar Pak Sobri: dinding papan, jendela kayu terbuka di dinding kiri (+X lokal = -X dunia ditukar),
    dipan kayu, kasur bergaris, bantal, guling, sarung selimut, meja kecil dengan jam beker dan gelas."""
    a = _akar("kamar", pos)
    L, D, H = 4.0, 4.0, 2.8
    papan = bahan.papan_kayu("kamar_papan", (176, 134, 90), 0.16)
    lantai = _anak(a, _kotak("kamar_lantai", (L, D, 0.1), (0, 0, -0.05)))
    lantai.data.materials.append(bahan.papan_kayu("kamar_lantai_papan", (120, 84, 56), 0.2, arah="X"))
    for nama, uk, p in (("kamar_belakang", (L, 0.1, H), (0, D / 2, H / 2)), ("kamar_kanan", (0.1, D, H), (L / 2, 0, H / 2)),
                        ("kamar_atap", (L, D, 0.1), (0, 0, H))):
        w = _anak(a, _kotak(nama, uk, p))
        w.data.materials.append(papan)
    # dinding kiri dengan lubang jendela (4 potong)
    x = -L / 2
    for nama, uk, p in (("kamar_kiri_a", (0.1, 1.3, H), (x, -1.35, H / 2)), ("kamar_kiri_b", (0.1, 1.3, H), (x, 1.35, H / 2)),
                        ("kamar_kiri_c", (0.1, 1.4, 1.1), (x, 0, 0.55)), ("kamar_kiri_d", (0.1, 1.4, 0.6), (x, 0, H - 0.3))):
        w = _anak(a, _kotak(nama, uk, p))
        w.data.materials.append(papan)
    kus = bahan.papan_kayu("kamar_kusen", (90, 60, 40), 0.1)
    for s in (-1, 1):
        dj = _anak(a, _kotak(f"kamar_daunjendela{s}", (0.04, 0.7, 1.1), (0, 0, 0)))
        dj.location = (x - 0.3, s * 1.0, 1.65)
        dj.rotation_euler = (0, 0, s * 0.9)
        dj.data.materials.append(kus)
        bahan.beri_garis_tepi(dj, 0.005)
    # cahaya pagi yang masuk lewat jendela (bagian dari sinar matahari, menerangi kamar lembut)
    cj = bpy.data.lights.new("cahaya_jendela", "AREA")
    cj.energy = 420
    cj.color = (1.0, 0.78, 0.55)
    cj.shape = "RECTANGLE"
    cj.size, cj.size_y = 1.4, 1.1
    oj = _anak(a, _obj("cahaya_jendela", cj))
    oj.location = (x + 0.05, 0, 1.65)
    oj.rotation_euler = (0, math.radians(-90), 0)
    # dipan + kasur bergaris + bantal + guling + sarung
    dp = _anak(a, _kotak("kamar_dipan", (2.1, 1.5, 0.35), (0.6, 0.9, 0.2)))
    dp.data.materials.append(bahan.papan_kayu("dipan_kayu", (110, 72, 44), 0.14, arah="X"))
    bahan.beri_garis_tepi(dp, 0.008)
    ks = _anak(a, _kotak("kamar_kasur", (2.0, 1.4, 0.2), (0.6, 0.9, 0.47)))
    ks.modifiers.new("b", "BEVEL").width = 0.06
    mk = bahan.warna("kasur_garis", (240, 236, 226), 0.85, kain=True)
    nt = mk.node_tree
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.bands_direction = "Y"
    wv.inputs["Scale"].default_value = 5
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
    rr = nt.nodes.new("ShaderNodeMapRange")
    rr.inputs["From Min"].default_value = 0.6
    rr.inputs["From Max"].default_value = 0.62
    nt.links.new(wv.outputs["Fac"], rr.inputs["Value"])
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.inputs["A"].default_value = bahan._srgb((240, 236, 226))
    mx.inputs["B"].default_value = bahan._srgb((60, 90, 160))
    nt.links.new(rr.outputs["Result"], mx.inputs["Factor"])
    nt.links.new(mx.outputs["Result"], nt.nodes["Principled BSDF"].inputs["Base Color"])
    ks.data.materials.append(mk)
    bahan.beri_garis_tepi(ks, 0.008)
    bt = _anak(a, _bola("kamar_bantal", 0.3, 24, 16))
    bt.scale = (1.4, 0.9, 0.38)
    bt.location = (-0.2, 0.9, 0.66)
    bt.data.materials.append(bahan.warna("bantal_putih", (244, 240, 230), 0.9, noda=0.3, kain=True))
    bahan.beri_garis_tepi(bt, 0.006)
    gl = _anak(a, _tabung("kamar_guling", 0.13, 0.9, 24, bevel=0.1))
    gl.location = (0.4, 1.45, 0.7)
    gl.rotation_euler = (0, math.pi / 2, 0.1)
    gl.data.materials.append(bahan.warna("guling", (230, 200, 200), 0.9, kain=True))
    sr = _anak(a, _kotak("kamar_selimut", (1.3, 1.3, 0.06), (1.05, 0.9, 0.6)))
    sr.modifiers.new("b", "BEVEL").width = 0.03
    sl = bahan.warna("selimut_sarung", (120, 50, 50), 0.9, kain=True)
    ck = sl.node_tree.nodes.new("ShaderNodeTexChecker")
    ck.inputs["Scale"].default_value = 6
    ck.inputs["Color1"].default_value = bahan._srgb((140, 50, 50))
    ck.inputs["Color2"].default_value = bahan._srgb((70, 30, 34))
    tcs = sl.node_tree.nodes.new("ShaderNodeTexCoord")
    sl.node_tree.links.new(tcs.outputs["Object"], ck.inputs["Vector"])
    sl.node_tree.links.new(ck.outputs["Color"], sl.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
    sr.data.materials.append(sl)
    bahan.beri_garis_tepi(sr, 0.006)
    # meja kecil + jam beker + gelas teh
    mj = _anak(a, _kotak("kamar_meja", (0.5, 0.5, 0.55), (-0.85, 0.3, 0.275)))
    mj.data.materials.append(bahan.papan_kayu("meja_kecil", (100, 64, 40), 0.1))
    bahan.beri_garis_tepi(mj, 0.006)
    jm = jam_beker("jam_beker", (Vector(pos) + Vector((-0.85, 0.25, 0.55))), rot=20, jam=8)
    gls = _anak(a, _tabung("kamar_gelas", 0.04, 0.12, 20, bevel=0.005))
    gls.location = (-0.72, 0.45, 0.55)
    gls.data.materials.append(bahan.warna("teh", (150, 80, 30), 0.1))
    # kalender dan peci di dinding
    kl = _anak(a, _kotak("kamar_kalender", (0.4, 0.02, 0.55), (0.9, D / 2 - 0.06, 1.9)))
    kl.data.materials.append(bahan.warna("kalender", (236, 230, 214), 0.8, noda=0.4, skala_noda=30))
    pc = _anak(a, _tabung("kamar_peci", 0.13, 0.1, 24, bevel=0.02))
    pc.location = (-0.3, D / 2 - 0.12, 1.75)
    pc.rotation_euler = (math.pi / 2, 0, 0)
    pc.data.materials.append(bahan.warna("beludru_peci", (24, 22, 24), 0.95))
    return a


def _gambar_tv(path):
    """Layar TV: siaran bola, lapangan hijau bergaris, pemain kecil, skor di pojok, garis scan."""
    W, H = 640, 480
    im = Image.new("RGB", (W, H), (60, 140, 60))
    d = ImageDraw.Draw(im)
    for i in range(8):
        d.rectangle((0, i * H / 8, W, (i + 0.5) * H / 8), fill=(70, 156, 66))
    d.rectangle((40, 60, W - 40, H - 30), outline=(240, 240, 240), width=4)
    d.line((W / 2, 60, W / 2, H - 30), fill=(240, 240, 240), width=4)
    d.ellipse((W / 2 - 60, H / 2 - 50, W / 2 + 60, H / 2 + 70), outline=(240, 240, 240), width=4)
    rnd = random.Random(3)
    for k in range(14):
        x, y = rnd.uniform(60, W - 60), rnd.uniform(90, H - 50)
        c = (220, 40, 40) if k % 2 else (40, 80, 220)
        d.ellipse((x - 7, y - 22, x + 7, y - 8), fill=(240, 210, 180))
        d.rectangle((x - 8, y - 8, x + 8, y + 12), fill=c)
    d.ellipse((W / 2 + 40, H / 2 + 10, W / 2 + 52, H / 2 + 22), fill=(255, 255, 255))
    d.rectangle((14, 12, 210, 50), fill=(20, 20, 40))
    try:
        f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 26)
    except OSError:
        f = ImageFont.load_default()
    d.text((24, 16), "ULANGAN  2 - 1", fill=(255, 230, 90), font=f)
    for y in range(0, H, 4):
        d.line((0, y, W, y), fill=(0, 0, 0), width=1)
    im = im.filter(ImageFilter.GaussianBlur(0.8))
    im.save(path)


def warung(pos=WARUNG):
    """Warung kopi Mbok Darsih: teras papan beratap seng terbuka ke depan (-Y), dinding belakang dengan rak
    toples dan TV tabung, meja panjang, bangku panjang, bohlam menyala, papan nama."""
    os.makedirs(FOLDER, exist_ok=True)
    a = _akar("warung", pos)
    L, D, H = 5.0, 3.2, 2.7
    papan = bahan.papan_kayu("warung_papan", (150, 110, 74), 0.18)
    lt = _anak(a, _kotak("warung_lantai", (L, D, 0.12), (0, 0, 0.06)))
    lt.data.materials.append(bahan.dinding_plester("warung_lantai_semen", (170, 164, 150), kelupas=0.2, skala=0.5))
    for nama, uk, p in (("warung_belakang", (L, 0.1, H), (0, D / 2, H / 2)),
                        ("warung_kiri", (0.1, D, H), (-L / 2, 0, H / 2)), ("warung_kanan", (0.1, D, H), (L / 2, 0, H / 2))):
        w = _anak(a, _kotak(nama, uk, p))
        w.data.materials.append(papan)
        bahan.beri_garis_tepi(w, 0.008)
    at = _anak(a, _kotak("warung_atap", (L + 0.6, D + 1.2, 0.05), (0, -0.4, H + 0.1)))
    at.rotation_euler = (0.12, 0, 0)
    at.data.materials.append(bahan.logam_karat("seng_warung", (150, 160, 160), karat=0.7))
    bahan.beri_garis_tepi(at, 0.01)
    for x in (-L / 2 + 0.1, L / 2 - 0.1):
        tg = _anak(a, _tabung("warung_tiang", 0.06, H, 12, bevel=0.01))
        tg.location = (x, -D / 2 - 0.4, 0)
        tg.data.materials.append(bahan.papan_kayu("tiang_warung", (90, 60, 40), 0.1))
    # rak dan toples
    rak = bahan.papan_kayu("rak_warung", (110, 74, 46), 0.1, arah="X")
    for z in (1.0, 1.5):
        r = _anak(a, _kotak("warung_rak", (2.2, 0.35, 0.04), (-1.2, D / 2 - 0.22, z)))
        r.data.materials.append(rak)
        bahan.beri_garis_tepi(r, 0.005)
    rnd = random.Random(12)
    isi = [(200, 120, 50), (240, 200, 90), (120, 70, 40), (230, 230, 220), (200, 60, 50)]
    kaca = bahan.warna("toples_kaca", (220, 236, 240), 0.05)
    kaca.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = 0.9
    for k in range(8):
        x = -2.1 + (k % 4) * 0.55
        z = 1.02 if k < 4 else 1.52
        tp = _anak(a, _tabung(f"warung_toples{k}", 0.11, 0.28, 24, bevel=0.03))
        tp.location = (x, D / 2 - 0.22, z)
        tp.data.materials.append(kaca)
        ii = _anak(a, _tabung(f"warung_isi{k}", 0.095, 0.18, 20, bevel=0.02))
        ii.location = (x, D / 2 - 0.22, z + 0.01)
        ii.data.materials.append(bahan.warna(f"isi_toples{k % 5}", isi[k % 5], 0.7, noda=0.4, skala_noda=40))
        tt = _anak(a, _tabung(f"warung_tutup{k}", 0.115, 0.04, 24, bevel=0.01))
        tt.location = (x, D / 2 - 0.22, z + 0.28)
        tt.data.materials.append(bahan.warna("tutup_toples", (200, 50, 40), 0.4))
    # renceng kopi sachet menggantung
    for k in range(5):
        _anak(a, _garis(f"warung_tali_renceng{k}", [(-0.4 + k * 0.18, D / 2 - 0.1, 2.3), (-0.4 + k * 0.18, D / 2 - 0.1, 1.6)],
                        0.004, bahan.warna("tali_renceng", (60, 50, 40), 0.8)))
        for j in range(6):
            sc = _anak(a, _kotak(f"warung_sachet{k}{j}", (0.12, 0.01, 0.1), (-0.4 + k * 0.18, D / 2 - 0.12, 2.25 - j * 0.12)))
            sc.data.materials.append(bahan.warna(f"sachet{(k + j) % 3}", [(160, 40, 30), (40, 30, 26), (220, 170, 40)][(k + j) % 3], 0.3))
    # TV tabung di atas meja sudut kanan
    mt = _anak(a, _kotak("warung_mejatv", (1.0, 0.6, 0.9), (1.4, D / 2 - 0.4, 0.45)))
    mt.data.materials.append(rak)
    bahan.beri_garis_tepi(mt, 0.006)
    tv = _anak(a, _kotak("warung_tv", (0.75, 0.6, 0.6), (1.4, D / 2 - 0.42, 1.2)))
    tv.modifiers.new("b", "BEVEL").width = 0.06
    tv.data.materials.append(bahan.warna("tv_plastik", (60, 56, 54), 0.4))
    bahan.beri_garis_tepi(tv, 0.008)
    path = os.path.join(FOLDER, "layar_tv.png")
    _gambar_tv(path)
    ml, _ = _gambar_bahan("layar_tv", path, 0.15, emisi=1.6)
    ly = _anak(a, _bidang("warung_layar", 0.6, 0.45, (1.33, D / 2 - 0.73, 1.22)))
    ly.data.materials.append(ml)
    for s in (-1, 1):
        _anak(a, _garis(f"warung_antena{s}", [(1.4, D / 2 - 0.42, 1.5), (1.4 + s * 0.3, D / 2 - 0.42, 1.95)], 0.006,
                        bahan.warna("antena", (180, 180, 186), 0.3, logam=1.0)))
    cl = bpy.data.lights.new("cahaya_tv", "AREA")
    cl.energy = 20
    cl.color = (0.6, 1.0, 0.7)
    cl.size = 0.5
    co = _anak(a, _obj("cahaya_tv", cl))
    co.location = (1.33, D / 2 - 0.85, 1.22)
    co.rotation_euler = (math.radians(90), 0, 0)
    # meja panjang + bangku panjang
    mj = _anak(a, _kotak("warung_meja", (2.6, 0.6, 0.06), (-0.6, -0.3, 0.8)))
    mj.data.materials.append(bahan.papan_kayu("meja_warung", (130, 90, 56), 0.15, arah="X"))
    bahan.beri_garis_tepi(mj, 0.006)
    for sx in (-1, 1):
        for sy in (-1, 1):
            kk = _anak(a, _kotak("warung_kakimeja", (0.06, 0.06, 0.8), (-0.6 + sx * 1.2, -0.3 + sy * 0.24, 0.4)))
            kk.data.materials.append(rak)
    bk = _anak(a, _kotak("warung_bangku", (2.6, 0.38, 0.06), (-0.6, -0.95, 0.46)))
    bk.data.materials.append(bahan.papan_kayu("bangku_warung", (140, 98, 60), 0.12, arah="X"))
    bahan.beri_garis_tepi(bk, 0.006)
    for sx in (-1, 1):
        for sy in (-1, 1):
            kk = _anak(a, _kotak("warung_kakibangku", (0.05, 0.05, 0.46), (-0.6 + sx * 1.2, -0.95 + sy * 0.14, 0.23)))
            kk.data.materials.append(rak)
    # gelas kopi + piring pisang goreng + asbak
    for k, x in enumerate((-1.4, -0.9, 0.1)):
        g = _anak(a, _tabung(f"warung_gelaskopi{k}", 0.045, 0.11, 20, bevel=0.005))
        g.location = (x, -0.35, 0.83)
        g.data.materials.append(bahan.warna("kopi_sisa", (60, 36, 24), 0.1))
        bahan.beri_garis_tepi(g, 0.003)
    pr = _anak(a, _tabung("warung_piring", 0.16, 0.02, 32, bevel=0.005))
    pr.location = (-0.4, -0.25, 0.83)
    pr.data.materials.append(bahan.warna("piring_putih", (240, 238, 230), 0.2))
    for k in range(4):
        pg = _anak(a, _bola(f"warung_pisgor{k}", 0.06, 14, 10))
        pg.scale = (1.5, 0.8, 0.5)
        pg.location = (-0.45 + 0.05 * k, -0.25 + 0.03 * (k % 2), 0.87)
        pg.rotation_euler = (0, 0, k)
        pg.data.materials.append(bahan.warna("pisang_goreng", (200, 140, 50), 0.5, noda=0.5, skala_noda=30))
    # bohlam menyala: satu-satunya cahaya hangat di dalam warung
    _anak(a, _garis("warung_kabel_bohlam", [(-0.6, -0.3, H), (-0.58, -0.3, H - 0.35), (-0.6, -0.3, H - 0.55)], 0.006,
                    bahan.warna("kabel_hitam", (20, 20, 22), 0.5)))
    kap = _anak(a, _kerucut("warung_kap", 0.18, 0.04, 0.1, 32))
    kap.location = (-0.6, -0.3, H - 0.64)
    kap.modifiers.new("t", "SOLIDIFY").thickness = 0.008
    kap.data.materials.append(bahan.warna("kap_hijau", (60, 120, 90), 0.4))
    bahan.beri_garis_tepi(kap, 0.005)
    bh = _anak(a, _bola("warung_bohlam", 0.055, 16, 12))
    bh.scale = (1, 1, 1.25)
    bh.location = (-0.6, -0.3, H - 0.68)
    bh.data.materials.append(bahan.warna("bohlam_warung", (255, 200, 120), 0.2, emisi=55))
    lp = bpy.data.lights.new("lampu_warung", "POINT")
    lp.energy = 380
    lp.color = (1.0, 0.64, 0.34)
    lp.shadow_soft_size = 0.06
    lo = _anak(a, _obj("lampu_warung", lp))
    lo.location = (-0.6, -0.3, H - 0.74)
    # papan nama
    pn = _anak(a, _kotak("warung_papannama", (2.4, 0.05, 0.42), (0, -D / 2 - 0.45, H - 0.05)))
    pn.data.materials.append(bahan.warna("papan_kuning", (230, 190, 60), 0.6, noda=0.5, skala_noda=5))
    bahan.beri_garis_tepi(pn, 0.008)
    tx = bpy.data.curves.new("warung_teks", "FONT")
    tx.body = "WARUNG KOPI MBOK DARSIH"
    tx.size = 0.17
    tx.align_x = "CENTER"
    tx.align_y = "CENTER"
    tx.extrude = 0.005
    to = _anak(a, _obj("warung_teks", tx))
    to.location = (0, -D / 2 - 0.48, H - 0.05)
    to.rotation_euler = (math.pi / 2, 0, 0)
    to.data.materials.append(bahan.warna("teks_merah", (170, 40, 30), 0.5))
    # tanah dan latar di depan warung
    return a, Vector(pos) + Vector((-0.6, -0.95, 0.49))


def bulu(nama, pos, warna=(226, 132, 44)):
    b = _bola(nama, 0.03, 12, 8)
    b.scale = (0.5, 1.6, 0.15)
    b.location = pos
    b.data.materials.append(bahan.warna(f"bulu{warna}", warna, 0.6))
    return b


def bangun(seed=21):
    """Bangun seluruh desa. Kembalikan kamus titik penting."""
    rnd = random.Random(seed)
    tit = {}
    # tanah luas + jalan tanah
    t = _kotak("tanah_desa", (400, 400, 0.1), (0, 0, -0.05))
    t.data.materials.append(tanah_rumput())
    jl = _kotak("jalan_tanah", (80, 3.0, 0.04), (0, -3.6, 0.0))
    jl.data.materials.append(bahan.warna("jalan_tanah", (168, 132, 94), 0.95, noda=0.6, skala_noda=2))
    # rumah Pak Sobri + tetangga
    _, jend = rumah_kayu("rumah_sobri", (1.4, 6.2, 0), 0, 6.0, 4.0, 2.7, (156, 112, 72), rnd)
    tit["jendela_sobri"] = [Vector((1.4, 6.2, 0)) + j for j in jend]
    _, jend = rumah_kayu("rumah_iyem", (1.0, -10.0, 0), 180, 5.5, 4.0, 2.6, (186, 150, 100), rnd, jendela_buka=True)
    tit["jendela_iyem"] = [Vector((1.0, -10.0, 0)) + Vector((-j.x, -j.y, j.z)) for j in jend]
    rumah_kayu("rumah_udin", (-7.0, -10.5, 0), 180, 5.0, 4.0, 2.5, (140, 120, 90), rnd, jendela_buka=True)
    rumah_kayu("rumah_timur", (10.0, 6.5, 0), -8, 5.0, 4.0, 2.6, (170, 130, 84), rnd)
    rumah_kayu("rumah_barat", (-9.0, 7.0, 0), 10, 5.0, 4.0, 2.5, (120, 96, 70), rnd)
    rumah_kayu("rumah_seberang", (9.0, -10.4, 0), 180, 5.0, 4.0, 2.5, (160, 110, 80), rnd)
    pagar_bambu("pagar_sobri", -6.0, 6.0, -1.6, 1.0, celah=(-0.1, 1.1))
    _, tit["puncak_tiang"] = tiang_kokok("tiang_kokok", (-1.3, -1.72, 0))
    _, tit["pintu_kandang"] = kandang("kandang", (-3.6, 1.4, 0), 15)
    _, tit["timba"] = sumur("sumur", (3.9, 1.3, 0))
    tit["sumur"] = Vector((3.9, 1.3, 0))
    tangga("tangga", (3.8, 3.75, 0), 0, 3.4, 0.28)
    tit["tangga"] = Vector((3.8, 3.75, 0))
    for k, p in enumerate(((-5.2, 3.2, 0), (-5.8, 0.8, 0), (6.2, -0.6, 0), (-3.0, -12.5, 0))):
        pohon_pisang(f"pisang{k}", p, rnd, rnd.uniform(2.3, 2.9))
    for k, p in enumerate(((6.8, 4.2, 0), (-7.4, 4.0, 0), (4.5, -13.0, 0), (-12, -6, 0), (14, -2, 0))):
        pohon_kelapa(f"kelapa{k}", p, rnd, rnd.uniform(6.0, 8.0))
    # pot dan ember di halaman, jemuran bambu kecil
    for k in range(6):
        e = _kerucut(f"pot_halaman{k}", 0.14, 0.2, 0.3, 20)
        e.location = (rnd.uniform(-5, 5), rnd.uniform(3.6, 3.9), 0)
        e.data.materials.append(bahan.warna("pot_tanah_liat", (176, 96, 60), 0.85, noda=0.5))
        bahan.beri_garis_tepi(e, 0.005)
        for j in range(6):
            d = _bola(f"pot_halaman{k}_daun{j}", 0.1, 10, 8)
            d.scale = (0.35, 1.0, 0.12)
            a = j * 1.05
            d.location = (e.location.x + math.cos(a) * 0.12, e.location.y + math.sin(a) * 0.12, 0.42)
            d.rotation_euler = (0.4, 0, a + math.pi / 2)
            d.data.materials.append(bahan.warna("daun_pot", (70, 130, 60), 0.6))
    # sawah bertingkat + gunung di latar (semua arah, supaya tiap sudut kamera punya cakrawala)
    sawah = bahan.warna("sawah_hijau", (110, 170, 70), 0.6, noda=0.5, skala_noda=0.3)
    for k in range(12):
        ang = k * math.tau / 12
        r = 45
        sw = _kotak(f"sawah{k}", (30, 26, 0.12), (math.sin(ang) * r, math.cos(ang) * r, 0.02))
        sw.rotation_euler = (0, 0, -ang)
        sw.data.materials.append(sawah)
    gunung = bahan.warna("gunung_biru", (96, 120, 150), 0.9, noda=0.4, skala_noda=1.5)
    for k in range(9):
        ang = k * math.tau / 9 + rnd.uniform(-0.2, 0.2)
        r = rnd.uniform(270, 320)
        g = _kerucut(f"gunung{k}", rnd.uniform(60, 90), rnd.uniform(3, 8), rnd.uniform(42, 62), 48)
        g.location = (math.sin(ang) * r, math.cos(ang) * r, -1)
        g.data.materials.append(gunung)
    for k in range(40):
        ang = rnd.uniform(0, math.tau)
        r = rnd.uniform(28, 70)
        p = _bola(f"pohon_jauh{k}", rnd.uniform(1.2, 2.6), 16, 10)
        p.location = (math.sin(ang) * r, math.cos(ang) * r, rnd.uniform(1.5, 3))
        p.data.materials.append(bahan.warna("pohon_jauh_desa", (60, 100, 60), 0.9, noda=0.5, skala_noda=3))
    # kabut pagi tipis
    bahan.kabut((60, 60, 8), (0, 0, 4), kerapatan=0.006, warna_kabut=(255, 228, 200))
    tit["kamar"] = kamar()
    _, tit["bangku_warung"] = warung()
    return tit


def angin(f, kuat=0.25, fps=30):
    """Goyang daun pisang, pelepah kelapa, timba sumur dan daun pot sesuai kekuatan angin
    (0.25 = pagi tenang, daun bergerak pelan)."""
    s = f / fps
    for o in bpy.data.objects:
        n = o.name
        if o.type != "EMPTY" and not n.startswith("pot_halaman"):
            continue
        if ("_daun" in n and n.startswith("pisang")) or "_pelepah" in n or (n.startswith("pot_halaman") and "_daun" in n):
            dasar = o.get("rot_dasar")
            if dasar is None:
                o["rot_dasar"] = tuple(o.rotation_euler)
                dasar = o["rot_dasar"]
            fase = (sum(map(ord, n)) % 100) / 15.0
            o.rotation_euler = (dasar[0] + kuat * 0.22 * math.sin(s * (1.1 + kuat) + fase),
                                dasar[1] + kuat * 0.08 * math.sin(s * 1.7 + fase),
                                dasar[2] + kuat * 0.06 * math.sin(s * 0.9 + fase))
        elif n == "sumur_timba_poros":
            o.rotation_euler = (kuat * 0.12 * math.sin(s * 2.0), kuat * 0.08 * math.sin(s * 1.4), 0)
