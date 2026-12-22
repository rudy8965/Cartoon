"""Tokoh stickman 3D: kepala bola pucat dengan wajah digambar detail, badan tabung,
lengan dan kaki garis tipis bergaris tepi, aksesori profesi.

Pemakaian:
    from studio.tokoh import Tokoh, RESEP
    t = Tokoh(RESEP["pak_darmo"], nama="darmo")
    t.taruh((0, 0, 0), arah=15)
    t.pose(lengan_kiri="pinggang", lengan_kanan="tunjuk")
    t.kepala(geleng=10, angguk=-5)
    t.wajah("marah")
"""
from __future__ import annotations

import math
import os
import tempfile
from dataclasses import dataclass, field

import bmesh
import bpy
from mathutils import Vector

from . import bahan
from .wajah import Rupa, simpan_wajah

FOLDER_WAJAH = os.environ.get("FOLDER_WAJAH", os.path.join(tempfile.gettempdir(), "wajah_stickman"))


@dataclass
class Resep:
    """Ciri tetap satu tokoh."""
    rupa: Rupa
    baju: tuple = (110, 140, 170)
    celana: tuple = (60, 60, 70)
    sepatu: tuple = (50, 36, 30)
    tinggi_badan: float = 0.95      # tinggi tabung badan
    lebar_badan: float = 0.27       # jari-jari tabung
    besar_kepala: float = 0.34      # jari-jari kepala
    panjang_kaki: float = 0.42
    batas_celana: float = 0.42      # pecahan tinggi badan tempat celana mulai
    kerah: tuple | None = (235, 232, 220)
    kancing: int = 4
    saku: bool = True
    ikat_pinggang: tuple | None = (40, 30, 26)
    rambut: str | None = None       # "pendek", "poni", "uban_samping", "sanggul"
    warna_rambut: tuple = (34, 26, 22)
    topi: str | None = None         # "caping", "peci", "topi_satpam", "kerudung", "helm"
    warna_topi: tuple = (30, 30, 34)
    sarung: tuple | None = None     # warna sarung (ganti celana, motif kotak)
    lencana: bool = False
    handuk_leher: tuple | None = None
    bawaan: str | None = None       # "pentungan", "cangkul", "tas"


RESEP: dict[str, Resep] = {
    # Pak Darmo: penjual bakso keliling, 50-an, kumis tebal, kaus oblong + handuk di leher
    "pak_darmo": Resep(
        rupa=Rupa(kulit=(240, 214, 190), usia=0.6, kumis=0.9, janggut_tipis=0.6, hidung="bulat",
                  tahi_lalat=(0.62, 0.62)),
        baju=(214, 196, 150), celana=(70, 64, 58), kerah=None, kancing=0, saku=False,
        topi="peci", handuk_leher=(236, 232, 214), tinggi_badan=0.9, lebar_badan=0.29),
    # Mas Tejo: satpam kompleks, 30-an, seragam putih-biru, alis tebal, bekas luka di pelipis
    "mas_tejo": Resep(
        rupa=Rupa(kulit=(236, 208, 182), alis_tebal=1.35, hidung="mancung", bekas_luka=True,
                  janggut_tipis=0.3),
        baju=(228, 230, 236), celana=(40, 52, 92), kerah=(40, 52, 92), kancing=5,
        topi="topi_satpam", warna_topi=(36, 48, 88), lencana=True, bawaan="pentungan",
        tinggi_badan=1.02, lebar_badan=0.27),
    # Bu Narti: penjual jamu, 40-an, kerudung, kebaya lurik
    "bu_narti": Resep(
        rupa=Rupa(kulit=(244, 220, 200), usia=0.3, bulu_mata=True, hidung="pesek", iris=(70, 44, 30)),
        baju=(150, 96, 70), celana=(88, 60, 48), kerah=None, kancing=3, saku=False,
        topi="kerudung", warna_topi=(116, 140, 96), sarung=(120, 70, 52), ikat_pinggang=None,
        tinggi_badan=0.88, lebar_badan=0.28),
    # Dimas: anak SD, 9 tahun, seragam putih-merah, rambut poni, gigi ompong
    "dimas": Resep(
        rupa=Rupa(kulit=(246, 224, 204), mata_besar=1.15, gigi_ompong=True, hidung="pesek",
                  tahi_lalat=(0.4, 0.66)),
        baju=(244, 244, 240), celana=(178, 38, 40), kerah=(244, 244, 240), kancing=4,
        rambut="poni", warna_rambut=(28, 22, 20), tinggi_badan=0.62, lebar_badan=0.23,
        besar_kepala=0.31, panjang_kaki=0.3, batas_celana=0.38, bawaan="tas"),
    # Mbah Karto: petani tua, caping, baju lurik hitam, ompong, keriput dalam
    "mbah_karto": Resep(
        rupa=Rupa(kulit=(222, 190, 160), usia=1.0, gigi_ompong=True, janggut_tipis=0.9,
                  hidung="bulat", iris=(60, 46, 40)),
        baju=(52, 46, 44), celana=(52, 46, 44), kerah=None, kancing=5, saku=True,
        topi="caping", warna_topi=(196, 162, 104), tinggi_badan=0.86, lebar_badan=0.25,
        ikat_pinggang=(120, 30, 30), bawaan="cangkul"),
}


# ---- pose lengan: titik siku dan tangan relatif bahu (x keluar, y depan(-), z atas)
POSE_LENGAN = {
    "lurus":     ((0.08, 0.0, -0.28), (0.1, 0.0, -0.56)),
    "pinggang":  ((0.24, 0.0, -0.2), (0.06, -0.04, -0.42)),
    "angkat":    ((0.18, -0.02, 0.22), (0.24, -0.04, 0.52)),
    "tunjuk":    ((0.16, -0.28, 0.0), (0.2, -0.56, 0.08)),
    "tunjuk_atas": ((0.12, -0.22, 0.2), (0.14, -0.38, 0.48)),
    "pegang_depan": ((0.12, -0.18, -0.22), (-0.02, -0.34, -0.12)),
    "lambai":    ((0.3, -0.02, 0.06), (0.34, -0.06, 0.38)),
    "dagu":      ((0.12, -0.22, -0.18), (-0.06, -0.3, 0.12)),
    "kepala":    ((0.3, 0.0, 0.18), (0.1, -0.04, 0.42)),
    "bawa_samping": ((0.1, 0.02, -0.26), (0.14, -0.06, -0.5)),
    "kaget":     ((0.3, -0.06, 0.02), (0.42, -0.14, 0.26)),
}


def _obj(nama, mesh_or_curve):
    o = bpy.data.objects.new(nama, mesh_or_curve)
    bpy.context.scene.collection.objects.link(o)
    return o


def _bola(nama, r, seg=48, cincin=32):
    me = bpy.data.meshes.new(nama)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=cincin, radius=r)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    return _obj(nama, me)


def _tabung(nama, r, h, seg=48, bevel=0.06):
    me = bpy.data.meshes.new(nama)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=h)
    bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, h / 2))
    bm.to_mesh(me)
    bm.free()
    o = _obj(nama, me)
    m = o.modifiers.new("bevel", "BEVEL")
    m.width = bevel
    m.segments = 6
    m.limit_method = "ANGLE"
    o.modifiers.new("halus", "WEIGHTED_NORMAL")
    for p in me.polygons:
        p.use_smooth = True
    return o


def _kerucut(nama, r1, r2, h, seg=48):
    me = bpy.data.meshes.new(nama)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r1, radius2=r2, depth=h)
    bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, h / 2))
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    return _obj(nama, me)


def _kotak(nama, ukuran, pos=(0, 0, 0)):
    me = bpy.data.meshes.new(nama)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=ukuran, verts=bm.verts)
    bmesh.ops.translate(bm, vec=pos, verts=bm.verts)
    bm.to_mesh(me)
    bm.free()
    return _obj(nama, me)


def _garis(nama, titik, tebal, bahan_, induk=None):
    """Kurva bezier halus melalui titik (untuk lengan, kaki, tali, kabel)."""
    cu = bpy.data.curves.new(nama, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = tebal
    cu.bevel_resolution = 4
    cu.use_fill_caps = True
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(len(titik) - 1)
    for bp, p in zip(sp.bezier_points, titik):
        bp.co = p
        bp.handle_left_type = bp.handle_right_type = "AUTO"
    o = _obj(nama, cu)
    o.data.materials.append(bahan_)
    if induk:
        o.parent = induk
    return o


def _bahan_kepala(nama, kulit_rgb, path_wajah, R):
    """Kulit kepala + tekstur wajah diproyeksikan lurus dari depan (sumbu -Y)."""
    m = bpy.data.materials.new(nama)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = 0.55
    bsdf.inputs["Subsurface Weight"].default_value = 0.08
    bsdf.inputs["Subsurface Radius"].default_value = (0.3, 0.12, 0.08)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])

    def lin(a, b, op="MULTIPLY_ADD"):
        n = nt.nodes.new("ShaderNodeMath")
        n.operation = op
        return n

    # u = x/(2R)+0.5 ; v = z/(2R)+0.5
    u = lin(0, 0)
    u.inputs[1].default_value = 1 / (2 * R)
    u.inputs[2].default_value = 0.5
    nt.links.new(sep.outputs["X"], u.inputs[0])
    v = lin(0, 0)
    v.inputs[1].default_value = 1 / (2 * R)
    v.inputs[2].default_value = 0.5
    nt.links.new(sep.outputs["Z"], v.inputs[0])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(u.outputs[0], comb.inputs["X"])
    nt.links.new(v.outputs[0], comb.inputs["Y"])
    img = nt.nodes.new("ShaderNodeTexImage")
    img.name = "wajah"
    img.extension = "CLIP"
    img.interpolation = "Cubic"
    img.image = bpy.data.images.load(path_wajah, check_existing=False)
    nt.links.new(comb.outputs["Vector"], img.inputs["Vector"])
    # topeng depan: hanya belahan depan (y negatif)
    dep = lin(0, 0)
    dep.inputs[1].default_value = -4.0 / R
    dep.inputs[2].default_value = -0.4
    dep.use_clamp = True
    nt.links.new(sep.outputs["Y"], dep.inputs[0])
    alpha = nt.nodes.new("ShaderNodeMath")
    alpha.operation = "MULTIPLY"
    nt.links.new(img.outputs["Alpha"], alpha.inputs[0])
    nt.links.new(dep.outputs[0], alpha.inputs[1])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = bahan._srgb(kulit_rgb)
    nt.links.new(alpha.outputs[0], mix.inputs["Factor"])
    nt.links.new(img.outputs["Color"], mix.inputs["B"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    return m


class Tokoh:
    def __init__(self, resep: Resep, nama: str):
        self.r = resep
        self.nama = nama
        self._ekspresi = None
        self.akar = bpy.data.objects.new(f"{nama}_akar", None)
        bpy.context.scene.collection.objects.link(self.akar)
        self._bangun()

    # ------------------------------------------------------------ bangun
    def _bangun(self):
        r = self.r
        kaki = r.panjang_kaki
        hb = r.tinggi_badan
        rb = r.lebar_badan
        R = r.besar_kepala
        self.tinggi_bahu = kaki + hb * 0.86
        kulit = bahan.warna(f"{self.nama}_kulit", r.rupa.kulit, 0.55)
        gelap = bahan.warna("garis_gelap", (30, 22, 20), 0.7)

        # badan tabung: baju di atas, celana/sarung di bawah
        badan = _tabung(f"{self.nama}_badan", rb, hb, bevel=rb * 0.35)
        badan.location = (0, 0, kaki)
        badan.parent = self.akar
        mb = bahan.warna(f"{self.nama}_baju", r.baju, 0.75, noda=0.25, skala_noda=4, kain=True)
        bawah_rgb = r.sarung or r.celana
        mc = bahan.warna(f"{self.nama}_celana", bawah_rgb, 0.8, noda=0.3, kain=True)
        badan.data.materials.append(mb)
        badan.data.materials.append(mc)
        batas = hb * r.batas_celana
        for p in badan.data.polygons:
            p.material_index = 1 if p.center.z < batas else 0
        if r.sarung:
            self._motif_sarung(mc, r.sarung)
        bahan.beri_garis_tepi(badan, 0.02)
        self.badan = badan

        dz = kaki
        # ikat pinggang
        if r.ikat_pinggang:
            ip = _tabung(f"{self.nama}_ikat", rb * 1.02, 0.045, bevel=0.01)
            ip.location = (0, 0, dz + batas - 0.02)
            ip.parent = self.akar
            ip.data.materials.append(bahan.warna(f"{self.nama}_ikatw", r.ikat_pinggang, 0.5))
            gesper = _kotak(f"{self.nama}_gesper", (0.07, 0.02, 0.05), (0, -rb * 1.03, dz + batas + 0.003))
            gesper.parent = self.akar
            gesper.data.materials.append(bahan.warna("logam_kuning", (210, 176, 90), 0.3, logam=1.0))
        # kerah
        if r.kerah:
            for s in (-1, 1):
                k = _kotak(f"{self.nama}_kerah{s}", (0.1, 0.02, 0.08), (s * 0.06, -rb * 0.93, dz + hb - 0.05))
                k.rotation_euler = (0.25, 0, s * 0.5)
                k.parent = self.akar
                k.data.materials.append(bahan.warna(f"{self.nama}_kerahw", r.kerah, 0.7))
                bahan.beri_garis_tepi(k, 0.006)
        # kancing dan garis belahan baju
        for i in range(r.kancing):
            z = dz + hb * 0.9 - i * (hb * (0.9 - r.batas_celana) / max(1, r.kancing))
            kb = _bola(f"{self.nama}_kancing{i}", 0.018, 12, 8)
            kb.scale = (1, 0.45, 1)
            kb.location = (0.0, -rb * 1.0, z)
            kb.parent = self.akar
            kb.data.materials.append(bahan.warna("kancing", (236, 230, 210), 0.3))
        if r.kancing:
            _garis(f"{self.nama}_belahan", [(0.0, -rb * 1.005, dz + batas), (0.0, -rb * 1.005, dz + hb * 0.95)],
                   0.004, gelap, self.akar)
        if r.saku:
            sk = _kotak(f"{self.nama}_saku", (0.1, 0.012, 0.1), (0.12, -rb * 0.96, dz + hb * 0.72))
            sk.rotation_euler = (0, 0, -0.45)
            sk.parent = self.akar
            sk.data.materials.append(bahan.warna(f"{self.nama}_sakuw", tuple(int(c * 0.88) for c in r.baju), 0.8))
            bahan.beri_garis_tepi(sk, 0.005)
        if r.lencana:
            lc = _kotak(f"{self.nama}_lencana", (0.07, 0.012, 0.08), (-0.13, -rb * 0.96, dz + hb * 0.74))
            lc.rotation_euler = (0, 0, 0.45)
            lc.parent = self.akar
            lc.data.materials.append(bahan.warna("logam_kuning", (210, 176, 90), 0.3, logam=1.0))
        if r.handuk_leher:
            hd = bpy.data.meshes.new("h")
            bm = bmesh.new()
            bmesh.ops.create_cone(bm, cap_ends=False, segments=32, radius1=rb * 0.75, radius2=rb * 0.55, depth=0.08)
            bm.to_mesh(hd)
            bm.free()
            h = _obj(f"{self.nama}_handuk", hd)
            h.location = (0, 0, dz + hb + 0.01)
            h.parent = self.akar
            sol = h.modifiers.new("tebal", "SOLIDIFY")
            sol.thickness = 0.04
            h.modifiers.new("halus", "SUBSURF").levels = 2
            mh = bahan.warna(f"{self.nama}_handukw", r.handuk_leher, 0.95, noda=0.4, skala_noda=20)
            # garis-garis merah di handuk
            nt = mh.node_tree
            wv = nt.nodes.new("ShaderNodeTexWave")
            wv.inputs["Scale"].default_value = 6
            wv.wave_profile = "SAW"
            tcw = nt.nodes.new("ShaderNodeTexCoord")
            nt.links.new(tcw.outputs["Object"], wv.inputs["Vector"])
            rp = nt.nodes.new("ShaderNodeMapRange")
            rp.inputs["From Min"].default_value = 0.8
            rp.inputs["From Max"].default_value = 0.82
            nt.links.new(wv.outputs["Fac"], rp.inputs["Value"])
            mx = nt.nodes.new("ShaderNodeMix")
            mx.data_type = "RGBA"
            mx.inputs["B"].default_value = bahan._srgb((190, 50, 44))
            nt.links.new(rp.outputs["Result"], mx.inputs["Factor"])
            bs = nt.nodes["Principled BSDF"]
            src = bs.inputs["Base Color"].links[0].from_socket if bs.inputs["Base Color"].links else None
            if src is not None:
                nt.links.new(src, mx.inputs["A"])
            else:
                mx.inputs["A"].default_value = bs.inputs["Base Color"].default_value
            nt.links.new(mx.outputs["Result"], bs.inputs["Base Color"])
            h.data.materials.append(mh)
            for s in (-1, 1):
                ujung = _bola(f"{self.nama}_handukujung{s}", 0.1, 20, 14)
                ujung.scale = (0.42, 0.14, 1.9)
                ujung.location = (s * 0.11, -rb * 0.97, dz + hb - 0.16)
                ujung.rotation_euler = (0.12, 0, s * 0.12)
                ujung.parent = self.akar
                ujung.data.materials.append(bpy.data.materials[f"{self.nama}_handukw"])
                bahan.beri_garis_tepi(ujung, 0.006)
                for k in range(4):
                    rb_ = _garis(f"{self.nama}_rumbai{s}{k}",
                                 [(s * 0.11 - 0.03 + k * 0.02, -rb * 0.99, dz + hb - 0.3),
                                  (s * 0.11 - 0.03 + k * 0.02, -rb * 1.0, dz + hb - 0.34)], 0.005,
                                 bpy.data.materials[f"{self.nama}_handukw"], self.akar)

        # leher (garis pendek)
        _garis(f"{self.nama}_leher", [(0, 0, dz + hb - 0.02), (0, 0, dz + hb + 0.06)], 0.03, kulit, self.akar)

        # poros kepala
        self.poros_kepala = bpy.data.objects.new(f"{self.nama}_poros_kepala", None)
        bpy.context.scene.collection.objects.link(self.poros_kepala)
        self.poros_kepala.parent = self.akar
        self.poros_kepala.location = (0, 0, dz + hb + 0.05)
        kepala = _bola(f"{self.nama}_kepala", R, 64, 48)
        kepala.parent = self.poros_kepala
        kepala.location = (0, 0, R * 0.92)
        kepala.scale = (1.0, 0.94, 0.97)
        self.path_wajah = os.path.join(FOLDER_WAJAH, f"{self.nama}.png")
        simpan_wajah(r.rupa, "netral", self.path_wajah)
        self.bahan_kepala = _bahan_kepala(f"{self.nama}_kulitkepala", r.rupa.kulit, self.path_wajah, R)
        kepala.data.materials.append(self.bahan_kepala)
        bahan.beri_garis_tepi(kepala, 0.02)
        self.kepala_obj = kepala
        # telinga
        for s in (-1, 1):
            t = _bola(f"{self.nama}_telinga{s}", R * 0.17, 20, 14)
            t.scale = (0.5, 0.8, 1.0)
            t.location = (s * R * 0.97, 0.02, R * 0.9)
            t.parent = self.poros_kepala
            t.data.materials.append(kulit)
            bahan.beri_garis_tepi(t, 0.008)
        self._rambut_dan_topi(R)

        # kaki: garis tipis + sepatu
        mk = bahan.warna(f"{self.nama}_kakiw", bawah_rgb if not r.sarung else r.rupa.kulit, 0.7)
        sepatu = bahan.warna(f"{self.nama}_sepatu", r.sepatu, 0.45)
        self.kaki = []
        for s in (-1, 1):
            x = s * rb * 0.42
            k = _garis(f"{self.nama}_kaki{s}", [(x, 0, kaki + 0.06), (x, -0.01, kaki * 0.5), (x, 0, 0.05)],
                       0.026, gelap, self.akar)
            bahan.beri_garis_tepi(k, 0.011)
            sp = _bola(f"{self.nama}_sepatu{s}", 0.075, 24, 16)
            sp.scale = (0.85, 1.45, 0.55)
            sp.location = (x, -0.04, 0.035)
            sp.parent = self.akar
            sp.data.materials.append(sepatu)
            bahan.beri_garis_tepi(sp, 0.007)
            self.kaki.append(k)

        # lengan: dibuat ulang tiap ganti pose
        self.lengan = {}
        self.tangan = {}
        self._kulit = kulit
        self._lengan_bahan = bahan.warna(f"{self.nama}_lengan", r.rupa.kulit, 0.6)
        self.pose("lurus", "lurus")
        self._bawaan()

    def _motif_sarung(self, m, rgb):
        """Motif kotak-kotak sarung di bagian bawah badan."""
        nt = m.node_tree
        bsdf = nt.nodes["Principled BSDF"]
        tc = nt.nodes.new("ShaderNodeTexCoord")
        ck = nt.nodes.new("ShaderNodeTexChecker")
        ck.inputs["Scale"].default_value = 9
        ck.inputs["Color1"].default_value = bahan._srgb(rgb)
        ck.inputs["Color2"].default_value = bahan._srgb(tuple(int(c * 0.55) for c in rgb))
        nt.links.new(tc.outputs["Object"], ck.inputs["Vector"])
        nt.links.new(ck.outputs["Color"], bsdf.inputs["Base Color"])

    def _cangkang(self, nama, R, simpan, skala=1.05, seg=48):
        """Bola diperbesar lalu dibuang vertex yang tidak lolos fungsi simpan(x,y,z) (dalam satuan R)."""
        me = bpy.data.meshes.new(nama)
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2 + 8, radius=R * skala)
        hapus = [v for v in bm.verts if not simpan(v.co.x / R, v.co.y / R, v.co.z / R)]
        bmesh.ops.delete(bm, geom=hapus, context="VERTS")
        bm.to_mesh(me)
        bm.free()
        for p in me.polygons:
            p.use_smooth = True
        o = _obj(nama, me)
        o.parent = self.poros_kepala
        o.location = (0, 0, R * 0.92)
        o.scale = (1.0, 0.94, 0.97)
        sol = o.modifiers.new("tebal", "SOLIDIFY")
        sol.thickness = R * 0.05
        return o

    def _rambut_dan_topi(self, R):
        r = self.r
        mr = bahan.warna(f"{self.nama}_rambut", r.warna_rambut, 0.6, noda=0.3, skala_noda=30)
        if r.rambut == "poni":
            o = self._cangkang(f"{self.nama}_rambut", R,
                               lambda x, y, z: z > 0.42 or (y > -0.1 and z > -0.35)
                               or (y > -0.55 and z > 0.25 and abs(x) > 0.55))
            o.data.materials.append(mr)
            bahan.beri_garis_tepi(o, 0.008)
            # jumputan poni
            for i in range(7):
                x = -0.3 + i * 0.1
                c = _kerucut(f"{self.nama}_poni{i}", R * 0.09, 0.0, R * 0.28, 12)
                c.parent = self.poros_kepala
                c.location = (x * R, -R * 0.84, R * 0.92 + R * 0.46)
                c.rotation_euler = (math.pi + 0.5, 0, x * 0.6)
                c.data.materials.append(mr)
        elif r.rambut == "pendek":
            o = self._cangkang(f"{self.nama}_rambut", R, lambda x, y, z: z > 0.55 or (y > 0.1 and z > -0.2))
            o.data.materials.append(mr)
            bahan.beri_garis_tepi(o, 0.008)

        mt = bahan.warna(f"{self.nama}_topi", r.warna_topi, 0.7, noda=0.2)
        ztop = R * 0.92
        if r.topi == "peci":
            p = _tabung(f"{self.nama}_peci", R * 0.78, R * 0.5, bevel=0.03)
            p.parent = self.poros_kepala
            p.location = (0, 0.02, ztop + R * 0.52)
            p.rotation_euler = (-0.12, 0, 0)
            p.scale = (1.0, 0.84, 1.0)
            p.data.materials.append(bahan.warna("beludru_hitam", (22, 20, 22), 0.95))
            bahan.beri_garis_tepi(p, 0.008)
        elif r.topi == "caping":
            c = _kerucut(f"{self.nama}_caping", R * 1.9, R * 0.05, R * 0.75, 64)
            c.parent = self.poros_kepala
            c.location = (0, 0, ztop + R * 0.62)
            mc = bahan.warna(f"{self.nama}_capingw", r.warna_topi, 0.9)
            nt = mc.node_tree
            w = nt.nodes.new("ShaderNodeTexWave")
            w.wave_type = "RINGS"
            w.inputs["Scale"].default_value = 18
            w.inputs["Distortion"].default_value = 2
            tc = nt.nodes.new("ShaderNodeTexCoord")
            nt.links.new(tc.outputs["Object"], w.inputs["Vector"])
            bump = nt.nodes.new("ShaderNodeBump")
            bump.inputs["Strength"].default_value = 0.35
            nt.links.new(w.outputs["Fac"], bump.inputs["Height"])
            nt.links.new(bump.outputs["Normal"], nt.nodes["Principled BSDF"].inputs["Normal"])
            c.data.materials.append(mc)
            sol = c.modifiers.new("tebal", "SOLIDIFY")
            sol.thickness = 0.015
            bahan.beri_garis_tepi(c, 0.01)
        elif r.topi == "topi_satpam":
            p = _tabung(f"{self.nama}_topi", R * 0.9, R * 0.42, bevel=0.04)
            p.parent = self.poros_kepala
            p.location = (0, 0.02, ztop + R * 0.45)
            p.scale = (1.0, 0.95, 1.0)
            p.rotation_euler = (0.08, 0, 0)
            p.data.materials.append(mt)
            bahan.beri_garis_tepi(p, 0.008)
            lid = _tabung(f"{self.nama}_lidah", R * 0.6, 0.025, bevel=0.01)
            lid.parent = self.poros_kepala
            lid.location = (0, -R * 0.6, ztop + R * 0.47)
            lid.scale = (1.0, 0.7, 1.0)
            lid.rotation_euler = (-0.25, 0, 0)
            lid.data.materials.append(bahan.warna("hitam_kilap", (18, 18, 22), 0.25))
            bahan.beri_garis_tepi(lid, 0.006)
            em = _kotak(f"{self.nama}_emblem", (0.09, 0.02, 0.07), (0, -R * 0.82, ztop + R * 0.66))
            em.parent = self.poros_kepala
            em.data.materials.append(bpy.data.materials.get("logam_kuning") or
                                     bahan.warna("logam_kuning", (210, 176, 90), 0.3, logam=1.0))
        elif r.topi == "kerudung":
            def simpan(x, y, z):
                # buang oval wajah di depan
                if y < -0.2 and (x / 0.78) ** 2 + ((z + 0.08) / 0.82) ** 2 < 1.0:
                    return False
                return z > -0.75
            o = self._cangkang(f"{self.nama}_kerudung", R, simpan, skala=1.07, seg=160)
            o.data.materials.append(mt)
            bahan.beri_garis_tepi(o, 0.01)
            # bagian yang menjuntai di bahu
            j = _kerucut(f"{self.nama}_juntai", self.r.lebar_badan * 1.25, R * 0.82, R * 0.75, 48)
            j.parent = self.poros_kepala
            j.location = (0, 0.03, -R * 0.42)
            j.scale = (1.0, 0.85, 1.0)
            j.data.materials.append(mt)
            j.modifiers.new("halus", "SUBSURF").levels = 1
            bahan.beri_garis_tepi(j, 0.01)

    def _bawaan(self):
        r = self.r
        if r.bawaan == "pentungan":
            b = _tabung(f"{self.nama}_pentungan", 0.025, 0.45, 16, bevel=0.01)
            b.parent = self.akar
            b.location = (-r.lebar_badan * 1.05, -0.02, r.panjang_kaki + r.tinggi_badan * 0.2)
            b.data.materials.append(bahan.warna("hitam_kilap", (18, 18, 22), 0.25))
        elif r.bawaan == "tas":
            t = _kotak(f"{self.nama}_tas", (r.lebar_badan * 1.5, 0.16, r.tinggi_badan * 0.55),
                       (0, r.lebar_badan * 1.0, r.panjang_kaki + r.tinggi_badan * 0.5))
            t.modifiers.new("b", "BEVEL").width = 0.04
            t.parent = self.akar
            t.data.materials.append(bahan.warna(f"{self.nama}_tasw", (40, 100, 160), 0.6, noda=0.2))
            bahan.beri_garis_tepi(t, 0.008)
            for s in (-1, 1):
                _garis(f"{self.nama}_tali{s}", [(s * 0.1, r.lebar_badan * 0.6, r.panjang_kaki + r.tinggi_badan * 0.92),
                                                (s * 0.12, -r.lebar_badan * 0.95, r.panjang_kaki + r.tinggi_badan * 0.85),
                                                (s * 0.13, -r.lebar_badan * 0.9, r.panjang_kaki + r.tinggi_badan * 0.5)],
                       0.012, bahan.warna("tali_tas", (30, 60, 100), 0.6), self.akar)
        elif r.bawaan == "cangkul":
            g = _tabung(f"{self.nama}_gagang", 0.022, 1.25, 16, bevel=0.008)
            g.parent = self.akar
            g.location = (r.lebar_badan + 0.18, -0.1, 0.0)
            g.rotation_euler = (0.08, -0.12, 0)
            g.data.materials.append(bahan.warna("kayu_tua", (120, 84, 52), 0.8, noda=0.4, skala_noda=12))
            m = _kotak(f"{self.nama}_mata_cangkul", (0.24, 0.03, 0.2), (r.lebar_badan + 0.1, -0.2, 1.22))
            m.parent = self.akar
            m.rotation_euler = (1.2, 0, 0)
            m.data.materials.append(bahan.warna("besi_karat", (96, 80, 72), 0.55, logam=0.6, noda=0.6, skala_noda=9))
            bahan.beri_garis_tepi(m, 0.006)

    # ------------------------------------------------------------ kendali
    def taruh(self, lokasi, arah: float = 0.0):
        """arah dalam derajat; 0 = menghadap kamera (-Y)."""
        self.akar.location = lokasi
        self.akar.rotation_euler = (0, 0, math.radians(arah))
        return self

    def kepala(self, geleng: float = 0.0, angguk: float = 0.0, miring: float = 0.0):
        """Putar kepala dalam derajat. geleng + = menoleh ke kiri tokoh, angguk + = menunduk."""
        self.poros_kepala.rotation_euler = (math.radians(angguk), math.radians(miring), math.radians(geleng))
        return self

    def wajah(self, ekspresi="netral"):
        simpan_wajah(self.r.rupa, ekspresi, self.path_wajah)
        img = self.bahan_kepala.node_tree.nodes["wajah"].image
        img.reload()
        self._ekspresi = ekspresi
        return self

    def pose(self, lengan_kiri="lurus", lengan_kanan="lurus"):
        """lengan_kiri/kanan = nama di POSE_LENGAN atau ((siku), (tangan)) relatif bahu."""
        r = self.r
        for sisi, p in (("kiri", lengan_kiri), ("kanan", lengan_kanan)):
            s = 1 if sisi == "kiri" else -1     # kiri tokoh = +X dunia saat menghadap kamera
            siku, tangan = POSE_LENGAN[p] if isinstance(p, str) else p
            bahu = Vector((s * r.lebar_badan * 0.92, 0.0, self.tinggi_bahu))
            sk = bahu + Vector((s * siku[0], siku[1], siku[2]))
            tg = bahu + Vector((s * tangan[0], tangan[1], tangan[2]))
            for kamus in (self.lengan, self.tangan):
                lama = kamus.pop(sisi, None)
                if lama is not None:
                    bpy.data.objects.remove(lama, do_unlink=True)
            lg = _garis(f"{self.nama}_lengan_{sisi}", [bahu, sk, tg], 0.022, self._lengan_bahan, self.akar)
            bahan.beri_garis_tepi(lg, 0.012)
            tn = _bola(f"{self.nama}_tangan_{sisi}", 0.048, 20, 14)
            tn.parent = self.akar
            tn.location = tg
            tn.data.materials.append(self._kulit)
            bahan.beri_garis_tepi(tn, 0.011)
            self.lengan[sisi] = lg
            self.tangan[sisi] = tn
        return self

    @property
    def tinggi(self):
        r = self.r
        return r.panjang_kaki + r.tinggi_badan + 0.05 + r.besar_kepala * 1.9
