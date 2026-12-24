"""Pembuat tokoh koleksi: stickman kartun 3D bergaris tepi tebal.

Bentuk: kepala putih lebar seperti kotak membulat (tanpa leher), badan telur dengan baju
bermotif dan celana dua warna, lengan dan kaki garis gelap tipis, tangan kecil, sepatu
berwarna bersol putih, rambut/topi tebal, barang bawaan sesuai pekerjaan.

Rangka sederhana (empty) supaya bisa digerakkan di video:
akar -> kepala (poros di atas badan), bahu_kiri/kanan -> siku -> tangan,
pinggul_kiri/kanan -> lutut -> kaki. Barang ikut tangan atau badan.

Tokoh menghadap -Y (ke kamera) saat arah = 0.
"""
from __future__ import annotations

import math
import os

import bmesh
import bpy
from mathutils import Matrix, Vector

from .. import bahan
from . import wajah as W

GELAP = (52, 48, 46)
GARIS_KAIN = (34, 26, 24)
GARIS = 0.013


# ------------------------------------------------------------------ dasar mesh
def _obj(nama, mesh, induk=None):
    o = bpy.data.objects.new(nama, mesh)
    bpy.context.scene.collection.objects.link(o)
    if induk is not None:
        o.parent = induk
    return o


def _kosong(nama, induk=None, lokasi=(0, 0, 0)):
    o = bpy.data.objects.new(nama, None)
    o.empty_display_size = 0.05
    bpy.context.scene.collection.objects.link(o)
    o.parent = induk
    o.location = lokasi
    return o


def _halus(o, sudut=60):
    for p in o.data.polygons:
        p.use_smooth = True
    try:
        o.modifiers.new("halus", "SMOOTH_BY_ANGLE")
    except Exception:
        pass


def _bahan(o, m):
    o.data.materials.append(m)
    return o


def _garis(o, tebal=GARIS):
    bahan.beri_garis_tepi(o, tebal)
    return o


def _putar(nama, profil, seg=48, kedalaman=1.0, induk=None):
    """Benda putar dari profil [(r, z)] (z naik). Ujung atas/bawah ditutup kutub."""
    bm = bmesh.new()
    cincin = []
    for r, z in profil:
        if r < 1e-5:
            cincin.append([bm.verts.new((0, 0, z))])
            continue
        c = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            c.append(bm.verts.new((r * math.cos(a), r * math.sin(a) * kedalaman, z)))
        cincin.append(c)
    for a, b in zip(cincin, cincin[1:]):
        if len(a) == 1 and len(b) == 1:
            continue
        if len(a) == 1:
            for i in range(seg):
                bm.faces.new((a[0], b[i], b[(i + 1) % seg]))
        elif len(b) == 1:
            for i in range(seg):
                bm.faces.new((a[i], b[0], a[(i + 1) % seg])[::-1])
        else:
            for i in range(seg):
                bm.faces.new((a[i], a[(i + 1) % seg], b[(i + 1) % seg], b[i]))
    bm.normal_update()
    me = bpy.data.meshes.new(nama)
    bm.to_mesh(me)
    bm.free()
    o = _obj(nama, me, induk)
    _halus(o)
    return o


def _superbola(nama, rx, ry, rz, p=2.6, induk=None, seg=48, ring=32, potong=None, runcing=0.0):
    """Bola 'kotak membulat' (superelipsoid). potong(x,y,z) -> True untuk membuang verteks.
    runcing > 0: bagian bawah (dagu) menyempit; runcing < 0: bawah melebar (pipi tembam)."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=ring, radius=1.0)
    for v in bm.verts:
        d = v.co.normalized()
        k = (abs(d.x) ** p + abs(d.y) ** p + abs(d.z) ** p) ** (-1.0 / p)
        f = 1.0 - runcing * max(0.0, -d.z * k) ** 1.5
        v.co = Vector((d.x * k * rx * f, d.y * k * ry * f, d.z * k * rz))
    if potong is not None:
        buang = [v for v in bm.verts if potong(v.co.x / rx, v.co.y / ry, v.co.z / rz)]
        bmesh.ops.delete(bm, geom=buang, context="VERTS")
    me = bpy.data.meshes.new(nama)
    bm.to_mesh(me)
    bm.free()
    o = _obj(nama, me, induk)
    _halus(o)
    return o


def _tabung(nama, r, panjang, induk=None, seg=16, r2=None):
    """Tabung dari z=0 turun ke z=-panjang (untuk lengan/kaki), ujung membulat."""
    r2 = r if r2 is None else r2
    prof = [(0, r * 0.9), (r * 0.7, r * 0.6), (r, 0)]
    prof += [(r + (r2 - r) * t, -panjang * t) for t in (0.25, 0.5, 0.75, 1.0)]
    prof += [(r2 * 0.7, -panjang - r2 * 0.6), (0, -panjang - r2 * 0.9)]
    return _putar(nama, prof, seg=seg, induk=induk)


def _kotak(nama, ukuran, lokasi=(0, 0, 0), induk=None, bevel=0.2):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * ukuran[0], v.co.y * ukuran[1], v.co.z * ukuran[2]))
    me = bpy.data.meshes.new(nama)
    bm.to_mesh(me)
    bm.free()
    o = _obj(nama, me, induk)
    o.location = lokasi
    if bevel:
        b = o.modifiers.new("bevel", "BEVEL")
        b.width = min(ukuran) * bevel
        b.segments = 3
    return o


def _bola(nama, r, lokasi=(0, 0, 0), induk=None, skala=(1, 1, 1)):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=16, radius=r)
    me = bpy.data.meshes.new(nama)
    bm.to_mesh(me)
    bm.free()
    o = _obj(nama, me, induk)
    o.location = lokasi
    o.scale = skala
    _halus(o)
    return o


def _silinder(nama, r, tinggi, lokasi=(0, 0, 0), induk=None, seg=32, rot=(0, 0, 0), r_atas=None):
    ra = r if r_atas is None else r_atas
    prof = [(0, -tinggi / 2), (r * 0.96, -tinggi / 2), (r, -tinggi / 2 + min(0.01, tinggi * 0.1)),
            (ra, tinggi / 2 - min(0.01, tinggi * 0.1)), (ra * 0.96, tinggi / 2), (0, tinggi / 2)]
    o = _putar(nama, prof, seg=seg, induk=induk)
    o.location = lokasi
    o.rotation_euler = rot
    return o


# ------------------------------------------------------------------ bahan kartun
def _rata(m, kuat):
    """Campur emisi warna dasar supaya bayangan lembut dan warna rata seperti gambar."""
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    out = [n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"][0]
    inp = bsdf.inputs["Base Color"]
    em = nt.nodes.new("ShaderNodeEmission")
    if inp.links:
        nt.links.new(inp.links[0].from_socket, em.inputs["Color"])
    else:
        em.inputs["Color"].default_value = inp.default_value
    mx = nt.nodes.new("ShaderNodeMixShader")
    mx.inputs["Fac"].default_value = kuat
    nt.links.new(bsdf.outputs["BSDF"], mx.inputs[1])
    nt.links.new(em.outputs["Emission"], mx.inputs[2])
    nt.links.new(mx.outputs["Shader"], out.inputs["Surface"])
    return m


def polos(nama, rgb, kasar=0.75, kuat=0.22):
    kunci = f"kol_{nama}"
    if kunci in bahan._cache:
        return bahan._cache[kunci]
    m = bahan.warna(kunci, rgb, kasar=kasar)
    m.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.2
    _rata(m, kuat)
    return m


class _Simpul:
    """Pembantu menyusun node masker dari koordinat objek yang sudah dinormalkan."""

    def __init__(self, nt, ukuran, alas=0.0):
        self.nt = nt
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        # x, y dinormalkan ke -1..1 (setengah lebar), z ke 0..1 (tinggi badan)
        mp.inputs["Location"].default_value = (0, 0, -alas / ukuran[2])
        mp.inputs["Scale"].default_value = (2 / ukuran[0], 2 / ukuran[1], 1 / ukuran[2])
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
        sp = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(mp.outputs["Vector"], sp.inputs["Vector"])
        self.vec = mp.outputs["Vector"]
        self.x, self.y, self.z = sp.outputs["X"], sp.outputs["Y"], sp.outputs["Z"]
        ab = self.math("ABSOLUTE", self.x)
        self.ax = ab

    def math(self, op, a, b=None, c=None):
        n = self.nt.nodes.new("ShaderNodeMath")
        n.operation = op
        for i, v in enumerate((a, b, c)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                self.nt.links.new(v, n.inputs[i])
        return n.outputs[0]

    def tangga(self, v, a, b):
        """0 bila v<=a, 1 bila v>=b (halus); a>b membalik."""
        n = self.nt.nodes.new("ShaderNodeMapRange")
        n.inputs["From Min"].default_value = a
        n.inputs["From Max"].default_value = b
        if isinstance(v, (int, float)):
            n.inputs["Value"].default_value = v
        else:
            self.nt.links.new(v, n.inputs["Value"])
        return n.outputs["Result"]

    def kali(self, *s):
        h = s[0]
        for x in s[1:]:
            h = self.math("MULTIPLY", h, x)
        return h

    def pita(self, z0, z1, e=0.006):
        return self.kali(self.tangga(self.z, z0 - e, z0), self.tangga(self.z, z1 + e, z1))

    def depan(self):
        return self.tangga(self.y, 0.12, -0.12)

    def dalam_x(self, a, e=0.02):
        return self.tangga(self.ax, a + e, a)

    def warna_campur(self, a, b_rgb, fak):
        n = self.nt.nodes.new("ShaderNodeMix")
        n.data_type = "RGBA"
        self.nt.links.new(fak, n.inputs["Factor"])
        if isinstance(a, tuple):
            n.inputs["A"].default_value = bahan._srgb(a)
        else:
            self.nt.links.new(a, n.inputs["A"])
        if isinstance(b_rgb, tuple):
            n.inputs["B"].default_value = bahan._srgb(b_rgb)
        else:
            self.nt.links.new(b_rgb, n.inputs["B"])
        return n.outputs["Result"]


def _motif(S: _Simpul, dasar, motif):
    """Kembalikan soket warna kain bermotif. motif = (jenis, warna2, skala)."""
    if not motif:
        return dasar
    jenis, w2, sk = motif
    nt = S.nt
    if jenis in ("garis_h", "garis_v", "lurik"):
        wv = nt.nodes.new("ShaderNodeTexWave")
        wv.wave_type = "BANDS"
        wv.wave_profile = "SAW"
        wv.bands_direction = "Z" if jenis == "garis_h" else "X"
        wv.inputs["Scale"].default_value = sk
        nt.links.new(S.vec, wv.inputs["Vector"])
        lebar = 0.5 if jenis == "garis_h" else (0.25 if jenis == "lurik" else 0.4)
        f = S.tangga(wv.outputs["Fac"], 1 - lebar - 0.02, 1 - lebar)
        return S.warna_campur(dasar, w2, f)
    if jenis == "kotak":
        h = None
        for arah in ("X", "Z"):
            wv = nt.nodes.new("ShaderNodeTexWave")
            wv.wave_type = "BANDS"
            wv.wave_profile = "SAW"
            wv.bands_direction = arah
            wv.inputs["Scale"].default_value = sk
            nt.links.new(S.vec, wv.inputs["Vector"])
            f = S.math("MULTIPLY", S.tangga(wv.outputs["Fac"], 0.55, 0.58), 0.55)
            h = f if h is None else S.math("ADD", h, f)
        tipis = nt.nodes.new("ShaderNodeTexWave")
        tipis.wave_type = "BANDS"
        tipis.wave_profile = "SAW"
        tipis.bands_direction = "X"
        tipis.inputs["Scale"].default_value = sk
        nt.links.new(S.vec, tipis.inputs["Vector"])
        c = S.warna_campur(dasar, w2, S.math("MINIMUM", h, 1.0))
        g = tuple(int(v * 0.55) for v in w2)
        return S.warna_campur(c, g, S.math("MULTIPLY", S.tangga(tipis.outputs["Fac"], 0.92, 0.94), 0.8))
    if jenis in ("batik", "titik", "bunga"):
        vr = nt.nodes.new("ShaderNodeTexVoronoi")
        vr.inputs["Scale"].default_value = sk
        if jenis == "titik":
            vr.inputs["Randomness"].default_value = 0.0
        nt.links.new(S.vec, vr.inputs["Vector"])
        d = vr.outputs["Distance"]
        inti = S.tangga(d, 0.22 if jenis != "titik" else 0.3, 0.18 if jenis != "titik" else 0.26)
        c = S.warna_campur(dasar, w2, inti)
        if jenis in ("batik", "bunga"):
            cincin = S.kali(S.tangga(d, 0.25, 0.28), S.tangga(d, 0.34, 0.31))
            gelap = tuple(int(v * 0.45) for v in (w2 if jenis == "batik" else (90, 40, 60)))
            c = S.warna_campur(c, gelap, cincin)
            if jenis == "batik":
                # isen-isen: titik kecil di sela bunga
                vr2 = nt.nodes.new("ShaderNodeTexVoronoi")
                vr2.inputs["Scale"].default_value = sk * 2.6
                vr2.inputs["Randomness"].default_value = 0.2
                nt.links.new(S.vec, vr2.inputs["Vector"])
                tt = S.kali(S.tangga(vr2.outputs["Distance"], 0.13, 0.1), S.tangga(d, 0.36, 0.4))
                c = S.warna_campur(c, gelap, tt)
        return c
    if jenis == "loreng":
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = sk
        nz.inputs["Detail"].default_value = 2
        nt.links.new(S.vec, nz.inputs["Vector"])
        c = S.warna_campur(dasar, w2, S.tangga(nz.outputs["Fac"], 0.5, 0.52))
        nz2 = nt.nodes.new("ShaderNodeTexNoise")
        nz2.inputs["Scale"].default_value = sk * 1.3
        nz2.inputs["W"].default_value = 3.0
        nz2.noise_dimensions = "4D"
        nt.links.new(S.vec, nz2.inputs["Vector"])
        g = tuple(int(v * 0.5) for v in w2)
        return S.warna_campur(c, g, S.tangga(nz2.outputs["Fac"], 0.58, 0.6))
    return dasar


def _wilayah(S: _Simpul, warna, w):
    """Lapisan wilayah di baju (rompi, celemek, dasi, kerah, saku, pita, lencana)."""
    jenis = w[0]
    if jenis == "pita":                       # ('pita', z0, z1, rgb) keliling
        f = S.pita(w[1], w[2])
        return S.warna_campur(warna, w[3], f)
    if jenis == "depan":                      # ('depan', lebar, z0, z1, rgb) panel depan (celemek)
        tepi = S.kali(S.depan(), S.dalam_x(w[1] + 0.035), S.pita(w[2] - 0.018, w[3] + 0.018))
        warna = S.warna_campur(warna, GARIS_KAIN, tepi)
        f = S.kali(S.depan(), S.dalam_x(w[1]), S.pita(w[2], w[3]))
        return S.warna_campur(warna, w[4], f)
    if jenis == "rompi":                      # ('rompi', buka, z0, z1, rgb) rompi terbuka di tengah depan
        luar = S.math("MAXIMUM", S.math("SUBTRACT", 1.0, S.depan()), S.tangga(S.ax, w[1], w[1] + 0.02))
        f = S.kali(luar, S.pita(w[2], w[3]))
        return S.warna_campur(warna, w[4], f)
    if jenis == "tengah":                     # ('tengah', lebar, z0, z1, rgb) garis tengah depan
        f = S.kali(S.depan(), S.dalam_x(w[1], 0.008), S.pita(w[2], w[3]))
        return S.warna_campur(warna, w[4], f)
    if jenis == "dasi":                       # ('dasi', z0, z1, lebar, rgb)
        z0, z1, lb = w[1], w[2], w[3]
        t = S.math("DIVIDE", S.math("SUBTRACT", z1, S.z), z1 - z0)        # 0 atas .. 1 bawah
        batas = S.math("MULTIPLY_ADD", t, lb * 0.9, lb * 0.35)
        tepi = S.kali(S.depan(), S.tangga(S.math("SUBTRACT", S.ax, batas), 0.035, 0.025), S.pita(z0 - 0.01, z1))
        warna = S.warna_campur(warna, GARIS_KAIN, tepi)
        f = S.kali(S.depan(), S.tangga(S.math("SUBTRACT", S.ax, batas), 0.01, -0.01), S.pita(z0, z1))
        return S.warna_campur(warna, w[4], f)
    if jenis == "kerah":                      # ('kerah', lebar, dalam, rgb) kerah V di atas depan
        a, dl = w[1], w[2]
        batas = S.math("MULTIPLY_ADD", S.ax, dl / a, 1.0 - dl)            # garis V
        f = S.kali(S.depan(), S.dalam_x(a), S.tangga(S.math("SUBTRACT", S.z, batas), -0.01, 0.01))
        return S.warna_campur(warna, w[3], f)
    if jenis == "selempang":                  # ('selempang', arah, lebar, rgb) diagonal
        arah, lb = w[1], w[2]
        d = S.math("ABSOLUTE", S.math("SUBTRACT", S.math("MULTIPLY_ADD", S.x, 0.42 * arah, 0.52), S.z))
        f = S.tangga(d, lb + 0.01, lb)
        return S.warna_campur(warna, w[3], f)
    if jenis == "kotak":                      # ('kotak', x0, x1, z0, z1, rgb) di depan
        e = 0.03
        tepi = S.kali(S.depan(), S.tangga(S.x, w[1] - e - 0.01, w[1] - e), S.tangga(S.x, w[2] + e + 0.01, w[2] + e),
                      S.pita(w[3] - e * 0.5, w[4] + e * 0.5))
        warna = S.warna_campur(warna, GARIS_KAIN, tepi)
        f = S.kali(S.depan(), S.tangga(S.x, w[1] - 0.01, w[1]), S.tangga(S.x, w[2] + 0.01, w[2]), S.pita(w[3], w[4]))
        return S.warna_campur(warna, w[5], f)
    if jenis == "bulat":                      # ('bulat', x, z, r, rgb) lencana/logo di depan
        dx = S.math("SUBTRACT", S.x, w[1])
        dz = S.math("MULTIPLY", S.math("SUBTRACT", S.z, w[2]), 2.2)
        dd = S.math("SQRT", S.math("ADD", S.math("MULTIPLY", dx, dx), S.math("MULTIPLY", dz, dz)))
        tepi = S.kali(S.depan(), S.tangga(dd, w[3] + 0.04, w[3] + 0.03))
        warna = S.warna_campur(warna, GARIS_KAIN, tepi)
        f = S.kali(S.depan(), S.tangga(dd, w[3] + 0.01, w[3]))
        return S.warna_campur(warna, w[4], f)
    if jenis == "saku":                       # ('saku', x0, x1, z0, z1, rgb, [warna_pena])
        x0, x1, z0, z1, rgb = w[1:6]
        warna = _wilayah(S, warna, ("kotak", x0, x1, z0, z1, rgb))
        tutup = S.kali(S.depan(), S.tangga(S.x, x0 - 0.01, x0), S.tangga(S.x, x1 + 0.01, x1),
                       S.pita(z1 - 0.045, z1 - 0.03, 0.003))
        warna = S.warna_campur(warna, GARIS_KAIN, tutup)
        if len(w) > 6 and w[6]:
            xp = x0 + (x1 - x0) * 0.3
            pena = S.kali(S.depan(), S.tangga(S.x, xp - 0.035, xp - 0.025), S.tangga(S.x, xp + 0.035, xp + 0.025),
                          S.pita(z1 - 0.04, z1 + 0.05))
            warna = S.warna_campur(warna, w[6], pena)
        return warna
    if jenis == "ritsleting":                 # ('ritsleting', z0, z1)
        z0, z1 = w[1], w[2]
        f = S.kali(S.depan(), S.dalam_x(0.012, 0.006), S.pita(z0, z1))
        warna = S.warna_campur(warna, GARIS_KAIN, f)
        tab = S.kali(S.depan(), S.dalam_x(0.03, 0.008), S.pita(z1 - 0.07, z1 - 0.02))
        return S.warna_campur(warna, (200, 200, 205), tab)
    if jenis == "papan_nama":                 # ('papan_nama', x, z) kotak putih kecil bergaris tepi
        x, z = w[1], w[2]
        return _wilayah(S, warna, ("kotak", x - 0.16, x + 0.16, z - 0.035, z + 0.035, (246, 244, 238)))
    if jenis == "kancing":                    # ('kancing', z0, z1, n, rgb)
        z0, z1, n = w[1], w[2], w[3]
        wv = S.nt.nodes.new("ShaderNodeTexWave")
        wv.wave_type = "BANDS"
        wv.wave_profile = "SAW"
        wv.bands_direction = "Z"
        wv.inputs["Scale"].default_value = 1.0
        mp = S.nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (0, 0, n / (z1 - z0) / 1.0)
        mp.inputs["Location"].default_value = (0, 0, -z0 * n / (z1 - z0))
        S.nt.links.new(S.vec, mp.inputs["Vector"])
        sp = S.nt.nodes.new("ShaderNodeSeparateXYZ")
        S.nt.links.new(mp.outputs["Vector"], sp.inputs["Vector"])
        fr = S.math("FRACT", sp.outputs["Z"])
        dz = S.math("MULTIPLY", S.math("SUBTRACT", fr, 0.5), (z1 - z0) / n * 2.2)
        dd = S.math("SQRT", S.math("ADD", S.math("MULTIPLY", S.x, S.x), S.math("MULTIPLY", dz, dz)))
        f = S.kali(S.depan(), S.tangga(dd, 0.06, 0.045), S.pita(z0, z1))
        return S.warna_campur(warna, w[4], f)
    return warna


def bahan_badan(nama, resep, ukuran):
    """Bahan badan: baju bermotif, wilayah tambahan, celana di bawah garis batas."""
    m = bpy.data.materials.new(f"kol_badan_{nama}")
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = 0.85
    bsdf.inputs["Specular IOR Level"].default_value = 0.15
    bsdf.inputs["Sheen Weight"].default_value = 0.3
    S = _Simpul(nt, ukuran)
    baju = _motif(S, resep.get("baju", (120, 140, 170)), resep.get("motif"))
    celana = _motif(S, resep.get("celana", (60, 60, 70)), resep.get("motif_celana"))
    batas = resep.get("batas", 0.3)
    c = S.warna_campur(baju, celana, S.tangga(S.z, batas + 0.004, batas - 0.004))
    for w in resep.get("wilayah", []):
        c = _wilayah(S, c, w)
    if resep.get("sabuk"):
        c = S.warna_campur(c, resep["sabuk"], S.pita(batas, batas + 0.035))
    # jahitan pinggang (garis gelap tipis di batas baju-celana)
    c = S.warna_campur(c, GARIS_KAIN, S.math("MULTIPLY", S.pita(batas - 0.006, batas + 0.006, 0.003), 0.85))
    # tekstur kain: belang halus + serat, supaya tidak seperti plastik
    nz1 = nt.nodes.new("ShaderNodeTexNoise")
    nz1.inputs["Scale"].default_value = 7.0
    nz1.inputs["Detail"].default_value = 6
    nt.links.new(S.vec, nz1.inputs["Vector"])
    nz2 = nt.nodes.new("ShaderNodeTexNoise")
    nz2.inputs["Scale"].default_value = 120.0
    nz2.inputs["Detail"].default_value = 2
    nt.links.new(S.vec, nz2.inputs["Vector"])
    gab = S.math("MULTIPLY_ADD", nz2.outputs["Fac"], 0.5, nz1.outputs["Fac"])
    gelap = nt.nodes.new("ShaderNodeMix")
    gelap.data_type = "RGBA"
    gelap.blend_type = "MULTIPLY"
    gelap.inputs["Factor"].default_value = 1.0
    nt.links.new(c, gelap.inputs["A"])
    gelap.inputs["B"].default_value = (0.88, 0.86, 0.84, 1)
    c = S.warna_campur(c, gelap.outputs["Result"], S.tangga(gab, 0.62, 0.95))
    # lipatan kain tegak samar di bagian bawah baju dan celana
    lw = nt.nodes.new("ShaderNodeTexWave")
    lw.wave_type = "BANDS"
    lw.bands_direction = "X"
    lw.inputs["Scale"].default_value = 3.0
    lw.inputs["Distortion"].default_value = 3.0
    lw.inputs["Detail Scale"].default_value = 1.5
    nt.links.new(S.vec, lw.inputs["Vector"])
    lip = S.kali(S.tangga(lw.outputs["Fac"], 0.9, 0.97), S.tangga(S.z, batas + 0.25, batas + 0.05), 0.16)
    c = S.warna_campur(c, GARIS_KAIN, lip)
    # kerut kain halus
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 4.0
    nz.inputs["Detail"].default_value = 3
    nt.links.new(S.vec, nz.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.12
    nt.links.new(nz.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(c, bsdf.inputs["Base Color"])
    _rata(m, 0.4)
    return m


def bahan_kepala(nama, path_wajah, ukuran, warna=(252, 250, 244), skala_wajah=0.58, geser=0.0):
    """Kepala putih rata + wajah di bagian depan (proyeksi dari depan)."""
    m = bpy.data.materials.new(f"kol_kepala_{nama}")
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = 0.8
    bsdf.inputs["Specular IOR Level"].default_value = 0.1
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sp = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sp.inputs["Vector"])
    # u = 0.5 + x/(lebar*skala), v = 0.5 + z/(lebar*skala)
    k = 1.0 / (ukuran[0] * 2 * skala_wajah)
    def lin(sock, kali, tambah):
        n = nt.nodes.new("ShaderNodeMath")
        n.operation = "MULTIPLY_ADD"
        nt.links.new(sock, n.inputs[0])
        n.inputs[1].default_value = kali
        n.inputs[2].default_value = tambah
        return n.outputs[0]
    u = lin(sp.outputs["X"], k, 0.5)
    v = lin(sp.outputs["Z"], k, 0.5 + geser)
    cb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(u, cb.inputs["X"])
    nt.links.new(v, cb.inputs["Y"])
    img = nt.nodes.new("ShaderNodeTexImage")
    img.image = bpy.data.images.load(path_wajah, check_existing=False)
    img.extension = "CLIP"
    img.interpolation = "Cubic"
    nt.links.new(cb.outputs["Vector"], img.inputs["Vector"])
    depan = nt.nodes.new("ShaderNodeMapRange")
    depan.inputs["From Min"].default_value = -ukuran[1] * 0.1
    depan.inputs["From Max"].default_value = -ukuran[1] * 0.35
    nt.links.new(sp.outputs["Y"], depan.inputs["Value"])
    fak = nt.nodes.new("ShaderNodeMath")
    fak.operation = "MULTIPLY"
    nt.links.new(img.outputs["Alpha"], fak.inputs[0])
    nt.links.new(depan.outputs["Result"], fak.inputs[1])
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.inputs["A"].default_value = bahan._srgb(warna)
    nt.links.new(img.outputs["Color"], mx.inputs["B"])
    nt.links.new(fak.outputs[0], mx.inputs["Factor"])
    nt.links.new(mx.outputs["Result"], bsdf.inputs["Base Color"])
    _rata(m, 0.88)
    return m


# ------------------------------------------------------------------ tokoh
class TokohKoleksi:
    def __init__(self, nama, resep):
        self.nama = nama
        self.r = resep
        self.bagian = {}
        self.barang = []
        u = resep.get("ukuran", 1.0)
        anak = resep.get("anak", False)
        self.lk = resep.get("lebar_kepala", 0.42 if not anak else 0.4) * 0.97 * u
        self.tk = self.lk * resep.get("tinggi_kepala", 0.96)
        self.lb = resep.get("lebar_badan", 0.46) * u
        self.tb = resep.get("tinggi_badan", 0.62 if not anak else 0.44) * 1.15 * u
        self.pk = resep.get("panjang_kaki", 0.52 if not anak else 0.34) * 0.8 * u
        self.u = u
        self.akar = _kosong(f"{nama}_akar")
        self._bangun()

    # ---------------- bangun
    def _bangun(self):
        n, r = self.nama, self.r
        alas = self.pk + 0.083 * self.u
        self.alas = alas
        badan_poros = _kosong(f"{n}_badan", self.akar, (0, 0, alas))
        self.bagian["badan"] = badan_poros
        self._badan(badan_poros)
        # kepala duduk di atas bahu, sedikit maju: dagu dan rahang terlihat utuh di depan badan
        maju = self.lk * 0.42 * 0.45
        kp = _kosong(f"{n}_kepala", badan_poros, (0, -maju, self.tb + self.tk * 0.5 * 0.18 - 0.012 * self.u))
        self.bagian["kepala"] = kp
        self._kepala(kp)
        for sisi in ("kiri", "kanan"):
            self._lengan(sisi, badan_poros)
            self._kaki(sisi)
        self._aksesori_badan(badan_poros)
        bpy.context.view_layer.update()
        for sisi in ("kiri", "kanan"):
            pose = r.get("pose", {}).get(sisi, (0, 9, 6))
            self.lengan(sisi, *pose)
        if r.get("kepala"):
            self.kepala(*r["kepala"])
        bpy.context.view_layer.update()
        self._barang()

    # bentuk badan: (pengali bawah, pengali atas, eksponen sisi, perut buncit)
    TIPE = {
        "telur": (1.04, 0.94, 2.8, 0.0),
        "kapsul": (1.0, 0.97, 3.3, 0.0),
        "tong": (1.03, 0.98, 3.0, 0.04),
        "buncit": (1.06, 0.86, 3.0, 0.16),
        "kurus": (1.0, 0.97, 3.6, 0.0),
        "kekar": (0.9, 1.1, 3.4, 0.0),
        "bulat": (1.0, 0.95, 2.4, 0.06),
        "kotak": (1.0, 1.0, 4.4, 0.0),
        "pir": (1.16, 0.8, 3.0, 0.0),
        "bungkuk": (1.04, 0.88, 3.0, 0.05),
    }

    def _badan(self, induk):
        r = self.r
        L, T = self.lb / 2, self.tb
        bawah, atas, p, buncit = self.TIPE.get(r.get("tipe", "telur"))
        if r.get("bentuk"):
            bawah, atas = r["bentuk"]
        prof = []
        N = 32
        for i in range(N + 1):
            t = i / N                          # 0 bawah .. 1 atas
            sx = 2 * t - 1
            pp = p if sx < 0 else 2.0            # bagian atas membulat menyempit: kepala duduk seperti bola di atasnya
            rr = (max(0.0, 1 - abs(sx) ** pp)) ** (1 / pp)
            f = bawah + (atas - bawah) * t
            f *= 1 + buncit * math.exp(-((t - 0.36) / 0.22) ** 2)
            prof.append((L * rr * f, T * t))
        prof[0] = (0, 0)
        prof[-1] = (0, T)
        o = _putar(f"{self.nama}_badan_mesh", prof, seg=56, kedalaman=0.78 + buncit * 0.4, induk=induk)
        if buncit:
            # perut menonjol ke depan
            for v in o.data.vertices:
                t = v.co.z / T
                if v.co.y < 0:
                    v.co.y *= 1 + buncit * 1.1 * math.exp(-((t - 0.38) / 0.2) ** 2)
        mk = max(bawah, atas) * (1 + buncit)
        ukuran = (2 * L * mk, 2 * L * 0.78 * mk, T)
        _bahan(o, bahan_badan(self.nama, r, ukuran))
        _garis(o, 0.026 * self.u)
        self.bagian["badan_mesh"] = o
        if r.get("tipe") == "bungkuk":
            induk.rotation_euler = (math.radians(9), 0, 0)

    def _kepala(self, induk):
        r = self.r
        lk, tk = self.lk, self.tk
        rx, ry, rz = lk / 2, lk * 0.44, tk / 2
        o = _superbola(f"{self.nama}_kepala_mesh", rx, ry, rz, p=r.get("bentuk_kepala", 2.0), induk=induk,
                       runcing=r.get("runcing", 0.0), seg=64, ring=48)
        o.location = (0, 0, rz * 0.82)
        path = W.simpan(self.nama, W.Muka(**r.get("muka", {})))
        _bahan(o, bahan_kepala(self.nama, path, (2 * rx, 2 * ry, 2 * rz), skala_wajah=0.88))
        _garis(o, 0.028 * self.u)
        self.bagian["kepala_mesh"] = o
        self._cincin_kepala(induk, rx, ry, rz, r.get("bentuk_kepala", 2.0), r.get("runcing", 0.0))
        self.pusat_kepala = Vector((0, 0, rz * 0.82))
        if r.get("telinga", True) and r.get("topi") not in ("kerudung", "helm_pemadam"):
            tel = polos("telinga", (128, 128, 130), kuat=0.45)
            for s in (-1, 1):
                t = _bola(f"{self.nama}_telinga", rz * 0.24, (s * (rx + rz * 0.16), ry * 0.05, rz * 0.8), induk,
                          skala=(0.55, 0.85, 1.0))
                _bahan(t, tel)
                _garis(t, 0.012 * self.u)
        self._rambut(induk, rx, ry, rz)
        self._topi(induk, rx, ry, rz)

    def _cincin_kepala(self, induk, rx, ry, rz, p, runcing):
        """Garis tepi hitam melingkar penuh di sekeliling kepala (sampai bawah dagu), seperti gambar
        kartun: cincin pipih di bidang tengah kepala, menghadap depan, ikut gerak kepala."""
        tebal = 0.026 * self.u
        n = 128
        luar, dalam = [], []
        for i in range(n):
            a = 2 * math.pi * i / n
            cx, cz = math.cos(a), math.sin(a)
            k = (abs(cx) ** p + abs(cz) ** p) ** (-1.0 / p)
            x, z = cx * k, cz * k
            f = 1.0 - runcing * max(0.0, -z) ** 1.5
            px, pz = x * rx * f, z * rz
            # normal kasar keluar
            nl = math.hypot(px / (rx * rx), pz / (rz * rz)) or 1.0
            nx, nz = px / (rx * rx) / nl, pz / (rz * rz) / nl
            dalam.append((px - nx * 0.004, pz - nz * 0.004))
            luar.append((px + nx * tebal, pz + nz * tebal))
        bm = bmesh.new()
        vd = [bm.verts.new((x, 0, z)) for x, z in dalam]
        vl = [bm.verts.new((x, 0, z)) for x, z in luar]
        for i in range(n):
            j = (i + 1) % n
            # hanya bagian bawah (pipi sampai dagu); bagian atas sudah bergaris lewat rambut/topi
            zi = math.sin(2 * math.pi * i / n)
            zj = math.sin(2 * math.pi * j / n)
            if zi > 0.3 or zj > 0.3:
                continue
            bm.faces.new((vd[i], vd[j], vl[j], vl[i]))
        me = bpy.data.meshes.new(f"{self.nama}_cincin_kepala")
        bm.to_mesh(me)
        bm.free()
        o = _obj(f"{self.nama}_cincin_kepala", me, induk)
        o.location = (0, -ry * 0.55, rz * 0.82)   # di depan bidang tengah: tidak tertutup badan
        m = bahan._cache.get("kol_cincin")
        if m is None:
            m = bpy.data.materials.new("kol_cincin")
            m.use_nodes = True
            nt = m.node_tree
            nt.nodes.clear()
            out = nt.nodes.new("ShaderNodeOutputMaterial")
            em = nt.nodes.new("ShaderNodeEmission")
            em.inputs["Color"].default_value = bahan._srgb((24, 16, 14))
            nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
            bahan._cache["kol_cincin"] = m
        o.data.materials.append(m)
        o.visible_shadow = False
        self.bagian["cincin_kepala"] = o

    def _rambut(self, induk, rx, ry, rz):
        r = self.r
        jenis = r.get("rambut")
        if not jenis or jenis == "botak":
            return
        if jenis == "samping":
            # tua: rambut (uban) hanya di samping dan belakang, atas botak
            warna = r.get("warna_rambut", (160, 158, 156))
            h = _superbola(f"{self.nama}_rambut_samping", rx * 1.04, ry * 1.08, rz * 1.04, p=r.get("bentuk_kepala", 2.0), induk=induk,
                           potong=lambda x, y, z: z > 0.35 or z < -0.35 or (y < 0.1 and abs(x) < 0.82),
                           seg=128, ring=96)
            h.location = (0, 0, rz * 0.82)
            sol = h.modifiers.new("tebal", "SOLIDIFY")
            sol.thickness = 0.012 * self.u
            _bahan(h, polos(f"rambut_{warna}", warna, kasar=0.6, kuat=0.2))
            _garis(h, 0.009 * self.u)
            return
        warna = r.get("warna_rambut", (34, 28, 26))
        mat = polos(f"rambut_{warna}", warna, kasar=0.55, kuat=0.15)
        cz = rz * 0.82
        # garis rambut per arah: depan (dahi), pelipis (samping), belakang; + rumbai bergerigi
        gaya = {
            "pendek": (0.5, 0.12, -0.25, 0.0, 0), "cepak": (0.74, 0.46, 0.05, 0.0, 0),
            "jambul": (0.55, 0.2, -0.2, 0.0, 0), "keriting": (0.32, -0.05, -0.35, 0.0, 0),
            "poni": (0.2, 0.02, -0.3, 0.0, 0), "belah": (0.46, 0.1, -0.25, 0.0, 0),
            "sanggul": (0.48, -0.25, -0.35, 0.0, 0), "kuncir": (0.46, -0.2, -0.3, 0.0, 0),
            "panjang": (0.34, -0.85, -0.9, 0.0, 0), "uban": (0.6, 0.15, -0.2, 0.03, 10),
        }.get(jenis, (0.48, 0.1, -0.25, 0.04, 9))
        dahi, pelipis, belakang, gerigi, nger = gaya

        def potong(x, y, z):
            th = math.atan2(abs(x), -y)                  # 0 depan .. pi belakang
            if th < math.pi / 2:
                t = th / (math.pi / 2)
                batas = dahi + (pelipis - dahi) * (1 - math.cos(t * math.pi / 2)) ** 0.8
            else:
                t = (th - math.pi / 2) / (math.pi / 2)
                batas = pelipis + (belakang - pelipis) * t
            if jenis == "belah" and x > 0.05 and y < 0:
                batas -= 0.12 * (1 - abs(th) / (math.pi / 2))
            if gerigi:
                batas += gerigi * math.cos(nger * math.atan2(x, -y))
            return z < batas

        tebal = 1.035 if jenis != "cepak" else 1.02
        h = _superbola(f"{self.nama}_rambut", rx * tebal, ry * (tebal + 0.04), rz * tebal, p=r.get("bentuk_kepala", 2.0), induk=induk,
                       potong=potong, seg=160, ring=110)
        h.location = (0, ry * 0.01, cz + rz * 0.015)
        sol = h.modifiers.new("tebal", "SOLIDIFY")
        sol.thickness = 0.014 * self.u
        sol.offset = 1.0
        _bahan(h, polos(f"rambut_{warna}", warna, kasar=0.55, kuat=0.15))
        _garis(h, 0.01 * self.u)
        if jenis == "keriting":
            import random
            rnd = random.Random(7)
            for i in range(140):
                a = rnd.uniform(0, 2 * math.pi)
                el = rnd.uniform(0.0, 1.45)
                d = Vector((math.cos(a) * math.sin(el), math.sin(a) * math.sin(el), math.cos(el)))
                if d.y < -0.3 and d.z < 0.45:
                    continue
                pk_ = r.get("bentuk_kepala", 2.0)
                k = (abs(d.x) ** pk_ + abs(d.y) ** pk_ + abs(d.z) ** pk_) ** (-1 / pk_)
                p = Vector((d.x * k * rx * 1.08, d.y * k * ry * 1.1, d.z * k * rz * 1.08 + cz))
                b = _bola(f"{self.nama}_ikal", rz * rnd.uniform(0.2, 0.26), p, induk)
                _bahan(b, mat)
                _garis(b, 0.008 * self.u)
        if jenis == "jambul":
            b = _bola(f"{self.nama}_jambul", rz * 0.42, (0, -ry * 0.35, cz + rz * 1.0), induk, skala=(1.3, 0.9, 0.6))
            _bahan(b, mat)
            _garis(b, 0.009 * self.u)
        if jenis == "poni":
            b = _bola(f"{self.nama}_poni", rz * 0.6, (0, -ry * 0.62, cz + rz * 0.58), induk, skala=(1.45, 0.55, 0.5))
            _bahan(b, mat)
            _garis(b, 0.009 * self.u)
        if jenis == "sanggul":
            b = _bola(f"{self.nama}_sanggul", rz * 0.36, (0, ry * 0.62, cz + rz * 1.02), induk)
            _bahan(b, mat)
            _garis(b, 0.009 * self.u)
        if jenis == "kuncir":
            for s in (-1, 1):
                b = _bola(f"{self.nama}_kuncir", rz * 0.26, (s * rx * 0.98, ry * 0.45, cz - rz * 0.75), induk,
                          skala=(0.75, 0.75, 1.7))
                _bahan(b, mat)
                _garis(b, 0.008 * self.u)
                pita = _bola(f"{self.nama}_pita", rz * 0.11, (s * rx * 0.96, ry * 0.4, cz - rz * 0.28), induk)
                _bahan(pita, polos("pita_rambut", r.get("warna_pita", (220, 60, 80))))
        if jenis == "panjang":
            b = _superbola(f"{self.nama}_rambut_bawah", rx * 1.05, ry * 0.7, rz * 0.75, p=r.get("bentuk_kepala", 2.0), induk=induk,
                           potong=lambda x, y, z: y < -0.1)
            b.location = (0, ry * 0.45, cz - rz * 0.7)
            _bahan(b, mat)
            _garis(b, 0.01 * self.u)

    def _topi(self, induk, rx, ry, rz):
        r = self.r
        jenis = r.get("topi")
        if not jenis:
            return
        wt = r.get("warna_topi", (40, 40, 44))
        mat = polos(f"topi_{self.nama}", wt, kasar=0.6, kuat=0.18)
        cz = rz * 0.82
        pkp = r.get("bentuk_kepala", 2.0)
        top = cz + rz
        n = self.nama
        u = self.u

        def g(o, t=0.009):
            _garis(o, t * u)
            return o

        if jenis == "peci":
            o = _silinder(f"{n}_peci", rx * 0.86, rz * 0.48, (0, ry * 0.05, top - rz * 0.1), induk, r_atas=rx * 0.8)
            o.scale = (1, 0.82, 1)
            g(_bahan(o, mat))
        elif jenis in ("topi_lidah", "topi_sd"):
            o = _superbola(f"{n}_topi", rx * 1.07, ry * 1.12, rz * 1.06, p=pkp, induk=induk,
                           potong=lambda x, y, z: z < 0.35)
            o.location = (0, 0, cz + rz * 0.04)
            sol = o.modifiers.new("tebal", "SOLIDIFY")
            sol.thickness = 0.01 * u
            g(_bahan(o, mat))
            lid = _silinder(f"{n}_lidah", rx * 0.75, 0.014 * u, (0, -ry * 1.05, cz + rz * 0.42), induk,
                            rot=(math.radians(-8), 0, 0))
            lid.scale = (1, 0.6, 1)
            g(_bahan(lid, mat))
            if r.get("logo_topi"):
                lg = _bola(f"{n}_logo", rz * 0.12, (0, -ry * 1.03, cz + rz * 0.72), induk, skala=(1, 0.3, 1))
                _bahan(lg, polos("logo_topi", r["logo_topi"], kuat=0.4))
        elif jenis in ("helm", "helm_proyek", "helm_pemadam"):
            o = _superbola(f"{n}_helm", rx * 1.1, ry * 1.2, rz * 1.1, p=pkp, induk=induk,
                           potong=lambda x, y, z: z < 0.2)
            o.location = (0, 0, cz + rz * 0.08)
            sol = o.modifiers.new("tebal", "SOLIDIFY")
            sol.thickness = 0.014 * u
            m2 = polos(f"helm_{n}", wt, kasar=0.3, kuat=0.15)
            g(_bahan(o, m2), 0.011)
            pinggir = _silinder(f"{n}_pinggir", rx * (1.25 if jenis != "helm" else 1.12),
                                0.016 * u, (0, ry * (0.25 if jenis == "helm_pemadam" else 0.0), cz + rz * 0.3), induk)
            pinggir.scale = (1, (1.25 if jenis == "helm_pemadam" else 0.95), 1)
            g(_bahan(pinggir, m2))
            rusuk = _kotak(f"{n}_rusuk", (0.03 * u, ry * 2.2, 0.03 * u), (0, 0, top + 0.02 * u), induk, bevel=0.4)
            g(_bahan(rusuk, m2), 0.006)
            if jenis == "helm_pemadam":
                lb = _kotak(f"{n}_lencana_helm", (0.07 * u, 0.02 * u, 0.06 * u), (0, -ry * 1.18, cz + rz * 0.62), induk)
                _bahan(lb, polos("emas", (230, 186, 70), kasar=0.35, kuat=0.3))
        elif jenis in ("topi_pilot", "topi_polisi", "topi_satpam"):
            o = _silinder(f"{n}_topi", rx * 1.0, rz * 0.4, (0, 0, top - rz * 0.02), induk, r_atas=rx * 1.12)
            o.scale = (1, 0.92, 1)
            g(_bahan(o, mat))
            pita = _silinder(f"{n}_pita_topi", rx * 1.005, rz * 0.12, (0, 0, top - rz * 0.12), induk)
            pita.scale = (1, 0.93, 1)
            _bahan(pita, polos(f"pita_topi_{n}", r.get("pita_topi", (20, 20, 24))))
            lid = _silinder(f"{n}_lidah", rx * 0.72, 0.012 * u, (0, -ry * 0.95, top - rz * 0.2), induk,
                            rot=(math.radians(14), 0, 0))
            lid.scale = (1, 0.55, 1)
            g(_bahan(lid, polos("lidah_hitam", (22, 22, 26), kasar=0.25)))
            lg = _bola(f"{n}_lencana_topi", rz * 0.13, (0, -ry * 0.98, top + rz * 0.05), induk, skala=(1.2, 0.3, 1))
            _bahan(lg, polos("emas", (230, 186, 70), kasar=0.35, kuat=0.3))
        elif jenis == "topi_koki":
            o = _silinder(f"{n}_koki", rx * 0.82, rz * 0.36, (0, 0, top + rz * 0.0), induk)
            o.scale = (1, 0.85, 1)
            g(_bahan(o, mat))
            for k, (x, z) in enumerate([(-0.45, 0.62), (0.45, 0.62), (0, 0.78), (-0.2, 0.9), (0.25, 0.92)]):
                b = _bola(f"{n}_kembung", rx * 0.44, (x * rx, 0, top + rz * (0.05 + z * 0.55)), induk)
                g(_bahan(b, mat))
        elif jenis == "caping":
            o = _putar(f"{n}_caping", [(0, top + rz * 0.75), (rx * 0.3, top + rz * 0.55), (rx * 1.9, top - rz * 0.1),
                                        (rx * 1.92, top - rz * 0.14), (0, top + rz * 0.6)], seg=48, induk=induk)
            g(_bahan(o, bahan_anyaman(wt)))
        elif jenis == "blangkon":
            o = _superbola(f"{n}_blangkon", rx * 1.06, ry * 1.12, rz * 1.04, p=pkp, induk=induk,
                           potong=lambda x, y, z: z < 0.3 - 0.25 * max(0, y))
            o.location = (0, 0, cz + rz * 0.05)
            sol = o.modifiers.new("tebal", "SOLIDIFY")
            sol.thickness = 0.012 * u
            g(_bahan(o, bahan_batik_topi(n, wt)))
            mondol = _bola(f"{n}_mondol", rz * 0.36, (0, ry * 1.05, cz + rz * 0.35), induk, skala=(1.1, 0.8, 0.9))
            g(_bahan(mondol, polos("blangkon_gelap", (40, 30, 26))))
        elif jenis == "baret":
            o = _bola(f"{n}_baret", rx * 1.1, (rx * 0.12, 0, top - rz * 0.05), induk, skala=(1, 0.95, 0.35))
            o.rotation_euler = (0, math.radians(-10), 0)
            g(_bahan(o, mat))
            pt = _bola(f"{n}_pentol", rz * 0.08, (rx * 0.12, 0, top + rz * 0.32), induk)
            _bahan(pt, mat)
        elif jenis == "ikat_kepala":
            bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.075, major_segments=64, minor_segments=12)
            o = bpy.context.active_object
            o.name = f"{n}_ikat"
            o.parent = induk
            o.location = (0, 0, cz + rz * 0.55)
            k_ = 0.86 + 0.12 * min(1.0, (pkp - 2.0) / 1.4)
            o.scale = (rx * k_, ry * (k_ + 0.04), rx * k_)
            for pg in o.data.polygons:
                pg.use_smooth = True
            g(_bahan(o, mat))
            for s_ in (-1, 1):
                ek = _kotak(f"{n}_ujung_ikat", (0.035 * u, 0.02 * u, 0.13 * u),
                            (s_ * 0.035 * u, ry * 0.95, cz + rz * 0.3), induk, bevel=0.3)
                ek.rotation_euler = (math.radians(15), math.radians(25 * s_), 0)
                g(_bahan(ek, mat), 0.005)
        elif jenis == "kerudung":
            o = _superbola(f"{n}_kerudung", rx * 1.12, ry * 1.2, rz * 1.12, p=pkp, induk=induk,
                           potong=lambda x, y, z: (y < -0.55 and -0.62 < z < 0.6 and abs(x) < 0.82))
            o.location = (0, ry * 0.02, cz + rz * 0.02)
            g(_bahan(o, mat), 0.011)
            kain = _putar(f"{n}_kerudung_bawah", [(rx * 0.95, cz - rz * 0.6), (rx * 1.25, cz - rz * 1.05),
                                                  (rx * 1.15, cz - rz * 1.25), (0, cz - rz * 1.25)],
                          seg=48, kedalaman=0.85, induk=induk)
            g(_bahan(kain, mat), 0.011)
        elif jenis == "headset":
            band = _superbola(f"{n}_band", rx * 1.12, ry * 0.25, rz * 1.12, p=pkp, induk=induk,
                              potong=lambda x, y, z: z < 0.15)
            band.location = (0, 0, cz)
            sol = band.modifiers.new("tebal", "SOLIDIFY")
            sol.thickness = 0.02 * u
            g(_bahan(band, mat))
            for s in (-1, 1):
                ear = _silinder(f"{n}_earcup", rz * 0.3, 0.06 * u, (s * rx * 1.1, 0, cz + rz * 0.05), induk,
                                rot=(0, math.radians(90), 0))
                g(_bahan(ear, mat))
            mk = _tabung(f"{n}_mik", 0.008 * u, 0.2 * u, induk)
            mk.location = (rx * 1.1, -0.02, cz)
            mk.rotation_euler = (math.radians(-70), math.radians(30), 0)
            _bahan(mk, mat)

    def _lengan(self, sisi, induk):
        s = 1 if sisi == "kiri" else -1
        u = self.u
        x = s * (self.lb / 2 * 0.86)
        z = self.tb * 0.72
        bahu = _kosong(f"{self.nama}_bahu_{sisi}", induk, (x, 0, z))
        pa = 0.26 * u * (0.78 if self.r.get("anak") else 1)
        pb = 0.24 * u * (0.78 if self.r.get("anak") else 1)
        mg = polos("anggota_gelap", self.r.get("warna_lengan", GELAP), kuat=0.15)
        atas = _tabung(f"{self.nama}_lengan_atas_{sisi}", 0.0125 * u, pa, bahu)
        _garis(_bahan(atas, mg), 0.011 * u)
        siku = _kosong(f"{self.nama}_siku_{sisi}", bahu, (0, 0, -pa))
        bawah = _tabung(f"{self.nama}_lengan_bawah_{sisi}", 0.012 * u, pb, siku)
        _garis(_bahan(bawah, mg), 0.011 * u)
        tangan = _kosong(f"{self.nama}_tangan_{sisi}", siku, (0, 0, -pb))
        mt = polos("tangan", self.r.get("warna_tangan", (60, 56, 54)), kuat=0.2)
        t = _bola(f"{self.nama}_telapak_{sisi}", 0.036 * u, (0, -0.006 * u, -0.026 * u), tangan, skala=(0.9, 0.85, 1.05))
        _garis(_bahan(t, mt), 0.011 * u)
        jp = _bola(f"{self.nama}_jempol_{sisi}", 0.015 * u, (s * 0.022 * u, -0.026 * u, -0.012 * u), tangan,
                   skala=(1.0, 1.0, 1.3))
        _garis(_bahan(jp, mt), 0.006 * u)
        self.bagian[f"telapak_{sisi}"] = t
        if self.r.get("lengan_baju"):
            lb_ = _tabung(f"{self.nama}_lengan_baju_{sisi}", 0.05 * u, 0.09 * u, bahu, r2=0.045 * u)
            lb_.location = (0, 0, 0.03 * u)
            _garis(_bahan(lb_, polos(f"lengan_baju_{self.nama}", self.r["lengan_baju"])), 0.011 * u)
        self.bagian[f"bahu_{sisi}"] = bahu
        self.bagian[f"siku_{sisi}"] = siku
        self.bagian[f"tangan_{sisi}"] = tangan

    def _kaki(self, sisi):
        s = 1 if sisi == "kiri" else -1
        u = self.u
        x = s * self.lb * 0.2
        pinggul = _kosong(f"{self.nama}_pinggul_{sisi}", self.bagian["badan"], (x, 0, self.tb * 0.08))
        panjang = self.pk + self.tb * 0.08
        mg = polos("kaki_gelap", self.r.get("warna_kaki", GELAP), kuat=0.15)
        paha = _tabung(f"{self.nama}_paha_{sisi}", 0.0135 * u, panjang * 0.5, pinggul)
        _garis(_bahan(paha, mg), 0.011 * u)
        lutut = _kosong(f"{self.nama}_lutut_{sisi}", pinggul, (0, 0, -panjang * 0.5))
        betis = _tabung(f"{self.nama}_betis_{sisi}", 0.013 * u, panjang * 0.5, lutut)
        _garis(_bahan(betis, mg), 0.011 * u)
        kaki = _kosong(f"{self.nama}_kaki_{sisi}", lutut, (0, 0, -panjang * 0.5))
        wsep = self.r.get("sepatu", (50, 40, 36))
        jenis = self.r.get("alas_kaki", "sepatu")
        if jenis == "sandal":
            sol = _kotak(f"{self.nama}_sandal_{sisi}", (0.07 * u, 0.15 * u, 0.018 * u), (s * 0.012, -0.035 * u, -0.06 * u),
                         kaki, bevel=0.45)
            _garis(_bahan(sol, polos(f"sandal_{wsep}", wsep)), 0.006 * u)
            tali = _kotak(f"{self.nama}_tali_{sisi}", (0.072 * u, 0.025 * u, 0.02 * u), (s * 0.012, -0.06 * u, -0.045 * u),
                          kaki, bevel=0.4)
            _bahan(tali, polos("tali_sandal", tuple(int(v * 0.7) for v in wsep)))
            jari = _bola(f"{self.nama}_jari_{sisi}", 0.028 * u, (s * 0.012, -0.075 * u, -0.042 * u), kaki,
                         skala=(1.1, 1.2, 0.55))
            _garis(_bahan(jari, polos("kaki_gelap", GELAP)), 0.005 * u)
        else:
            sp = _bola(f"{self.nama}_sepatu_{sisi}", 0.062 * u, (s * 0.01, -0.05 * u, -0.05 * u), kaki,
                       skala=(0.82, 1.65, 0.5))
            _garis(_bahan(sp, polos(f"sepatu_{wsep}", wsep, kasar=0.45)), 0.011 * u)
            sol = _kotak(f"{self.nama}_sol_{sisi}", (0.1 * u, 0.2 * u, 0.02 * u), (s * 0.01, -0.05 * u, -0.073 * u),
                         kaki, bevel=0.45)
            _garis(_bahan(sol, polos("sol", self.r.get("sol", (245, 242, 236)))), 0.006 * u)
        lebar_kaki = self.r.get("kaki_buka", 4)
        pinggul.rotation_euler = (0, math.radians(-s * lebar_kaki), 0)
        kaki.rotation_euler = (0, math.radians(s * lebar_kaki), math.radians(s * 14))
        self.bagian[f"pinggul_{sisi}"] = pinggul
        self.bagian[f"lutut_{sisi}"] = lutut

    # ---------------- aksesori badan (tas, handuk, dsb.)
    def _aksesori_badan(self, induk):
        u = self.u
        L, T = self.lb / 2, self.tb
        n = self.nama
        for a in self.r.get("aksesori", []):
            j = a[0]
            if j == "tas_punggung":
                o = _kotak(f"{n}_tas", (L * 1.5, L * 0.7, T * 0.55), (0, L * 0.95, T * 0.52), induk, bevel=0.25)
                _garis(_bahan(o, polos(f"tas_{a[1]}", a[1])), 0.01 * u)
                for s in (-1, 1):
                    tali = _kotak(f"{n}_tali_tas", (0.04 * u, L * 1.6, 0.03 * u), (s * L * 0.45, 0, T * 0.82), induk,
                                  bevel=0.3)
                    _bahan(tali, polos(f"tali_{a[1]}", tuple(int(v * 0.7) for v in a[1])))
            elif j == "handuk":
                o = _putar(f"{n}_handuk", [(L * 0.62, T * 0.98), (L * 0.78, T * 0.92), (L * 0.82, T * 0.82),
                                           (L * 0.6, T * 0.86), (L * 0.55, T * 0.95)], seg=40, kedalaman=0.85, induk=induk)
                _garis(_bahan(o, polos(f"handuk_{a[1]}", a[1])), 0.011 * u)
                ujung = _kotak(f"{n}_ujung_handuk", (0.1 * u, 0.03 * u, T * 0.35), (L * 0.4, -L * 0.72, T * 0.68), induk,
                               bevel=0.3)
                ujung.rotation_euler = (math.radians(-8), 0, math.radians(4))
                _garis(_bahan(ujung, polos(f"handuk_{a[1]}", a[1])), 0.007 * u)
            elif j == "tas_selempang":
                o = _kotak(f"{n}_tas_selempang", (L * 0.9, 0.09 * u, T * 0.32), (L * 0.75, -L * 0.6, T * 0.3), induk,
                           bevel=0.25)
                o.rotation_euler = (0, 0, math.radians(-20))
                _garis(_bahan(o, polos(f"tas_{a[1]}", a[1])), 0.009 * u)
                tutup = _kotak(f"{n}_tutup_tas", (L * 0.92, 0.095 * u, T * 0.13), (L * 0.75, -L * 0.62, T * 0.4),
                               induk, bevel=0.3)
                tutup.rotation_euler = (0, 0, math.radians(-20))
                _bahan(tutup, polos(f"tutup_{a[1]}", tuple(int(v * 0.8) for v in a[1])))
            elif j == "bakul":
                o = _putar(f"{n}_bakul", [(0, 0), (L * 0.7, 0), (L * 0.95, T * 0.45), (L * 0.98, T * 0.5), (0, T * 0.5)],
                           seg=40, induk=induk)
                o.location = (L * 0.55, L * 0.95, T * 0.2)
                _garis(_bahan(o, bahan_anyaman((200, 156, 96))), 0.01 * u)
                for k in range(5):
                    b = _silinder(f"{n}_botol_jamu", 0.035 * u, 0.22 * u,
                                  (L * 0.55 + (k - 2) * 0.07 * u, L * 0.95 + (k % 2) * 0.05, T * 0.77), induk)
                    _garis(_bahan(b, bahan_kaca(((230, 170, 40), (120, 160, 60), (190, 90, 40))[k % 3])), 0.005 * u)
            elif j == "selendang_bahu":
                o = _kotak(f"{n}_selendang", (0.1 * u, 0.04 * u, T * 0.75), (L * 0.55, -L * 0.75, T * 0.45), induk,
                           bevel=0.4)
                o.rotation_euler = (0, math.radians(-10), 0)
                _garis(_bahan(o, polos(f"selendang_{a[1]}", a[1])), 0.007 * u)
            elif j == "rok":
                o = _putar(f"{n}_rok", [(L * 0.95, T * 0.36), (L * 1.18, T * 0.0), (L * 1.24, -T * 0.08),
                                        (L * 0.4, -T * 0.08)], seg=48, kedalaman=0.8, induk=induk)
                _garis(_bahan(o, polos(f"rok_{a[1]}", a[1])), 0.01 * u)
            elif j == "jubah":
                o = _putar(f"{n}_jubah", [(L * 0.7, T * 0.86), (L * 1.12, T * 0.4), (L * 1.18, -T * 0.25),
                                          (L * 0.5, -T * 0.25)], seg=48, kedalaman=0.82, induk=induk)
                o.modifiers.new("potong", "SOLIDIFY").thickness = 0.01
                _garis(_bahan(o, polos(f"jubah_{a[1]}", a[1])), 0.01 * u)
            elif j == "jas":
                # jas terbuka: dua panel samping di atas badan
                for s in (-1, 1):
                    o = _kotak(f"{n}_jas", (L * 0.65, L * 1.62, T * 0.7), (s * L * 0.62, 0.0, T * 0.5), induk, bevel=0.45)
                    _garis(_bahan(o, polos(f"jas_{a[1]}", a[1])), 0.01 * u)
            elif j == "kalung_id":
                o = _kotak(f"{n}_id", (0.08 * u, 0.012 * u, 0.1 * u), (L * 0.25, -L * 0.82, T * 0.5), induk, bevel=0.2)
                _garis(_bahan(o, polos("kartu_id", (240, 240, 236), kuat=0.4)), 0.005 * u)
                tl = _kotak(f"{n}_tali_id", (0.012 * u, 0.012 * u, T * 0.32), (L * 0.22, -L * 0.8, T * 0.72), induk,
                            bevel=0)
                _bahan(tl, polos(f"tali_id_{a[1]}", a[1]))
            elif j == "sarung_pinggang":
                o = _putar(f"{n}_sarung_ikat", [(L * 1.0, T * 0.4), (L * 1.06, T * 0.3), (L * 1.02, T * 0.22),
                                                (L * 0.9, T * 0.3)], seg=48, kedalaman=0.8, induk=induk)
                _garis(_bahan(o, polos(f"sarung_{a[1]}", a[1])), 0.011 * u)

    # ---------------- barang di tangan
    def _pegang(self, sisi, objek, offset=(0, 0, 0)):
        """Taruh objek di posisi tangan (dunia) lalu jadikan anak tangan (ikut gerak)."""
        bpy.context.view_layer.update()
        t = self.bagian[f"tangan_{sisi}"]
        # barang dipasang tepat di genggaman (pusat telapak), sehingga gagang menembus kepalan tangan
        pos = self.bagian[f"telapak_{sisi}"].matrix_world.translation + Vector((offset[0], 0, offset[2])) * self.u
        objek.location = pos
        bpy.context.view_layer.update()
        mw = objek.matrix_world.copy()
        objek.parent = t
        objek.matrix_world = mw
        self.barang.append(objek)
        return objek

    def _barang(self):
        from . import barang as B
        for sisi, jenis, *opsi in self.r.get("barang", []):
            objs = B.buat(jenis, self.nama, self.u, *opsi)
            for o, off in objs:
                self._pegang(sisi, o, off)

    # ---------------- kendali untuk video
    def lengan(self, sisi, maju=0.0, keluar=9.0, siku=6.0):
        s = 1 if sisi == "kiri" else -1
        b = self.bagian[f"bahu_{sisi}"]
        b.rotation_euler = (math.radians(-maju), math.radians(-s * keluar), 0)
        self.bagian[f"siku_{sisi}"].rotation_euler = (math.radians(-siku), 0, 0)

    def kepala(self, geleng=0.0, angguk=0.0, miring=0.0):
        self.bagian["kepala"].rotation_euler = (math.radians(angguk), math.radians(miring), math.radians(geleng))

    def tampil_barang(self, tampil=True):
        for o in self.barang:
            o.hide_render = not tampil
            o.hide_viewport = not tampil
            for c in o.children_recursive:
                c.hide_render = not tampil
                c.hide_viewport = not tampil

    def taruh(self, lokasi=(0, 0, 0), arah=0.0):
        self.akar.location = lokasi
        self.akar.rotation_euler = (0, 0, math.radians(arah))
        bpy.context.view_layer.update()

    @property
    def tinggi(self):
        return self.alas + self.tb * 0.9 + self.tk * 1.65


def bahan_anyaman(rgb):
    kunci = f"kol_anyaman_{rgb}"
    if kunci in bahan._cache:
        return bahan._cache[kunci]
    m = bpy.data.materials.new(kunci)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ck = nt.nodes.new("ShaderNodeTexChecker")
    ck.inputs["Scale"].default_value = 40
    ck.inputs["Color1"].default_value = bahan._srgb(rgb)
    ck.inputs["Color2"].default_value = bahan._srgb(tuple(int(v * 0.78) for v in rgb))
    nt.links.new(tc.outputs["Object"], ck.inputs["Vector"])
    nt.links.new(ck.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.8
    _rata(m, 0.2)
    bahan._cache[kunci] = m
    return m


def bahan_batik_topi(nama, rgb):
    m = bpy.data.materials.new(f"kol_batik_topi_{nama}")
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    S = _Simpul(nt, (0.5, 0.5, 0.5))
    c = _motif(S, rgb, ("batik", (214, 170, 90), 9.0))
    nt.links.new(c, bsdf.inputs["Base Color"])
    _rata(m, 0.4)
    return m


def bahan_kaca(rgb):
    kunci = f"kol_kaca_{rgb}"
    if kunci in bahan._cache:
        return bahan._cache[kunci]
    m = bahan.warna(kunci, rgb, kasar=0.15)
    _rata(m, 0.35)
    bahan._cache[kunci] = m
    return m


def buat_tokoh(nama, lokasi=(0, 0, 0), arah=0.0, resep=None, label=None):
    """Bangun tokoh koleksi berdasarkan nama di DAFTAR (atau resep sendiri)."""
    from .daftar import DAFTAR
    r = resep if resep is not None else DAFTAR[nama]
    t = TokohKoleksi(label or nama, r)
    t.taruh(lokasi, arah)
    return t
