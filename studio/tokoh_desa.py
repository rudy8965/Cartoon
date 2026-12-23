"""Tokoh Desa Kedungsari (video "Ayam Jago Pak Sobri").

Tokoh baru, dibuat dengan pembuat tokoh di tokoh.py tanpa mengubah tokoh lama:
- TokohDesa: turunan Tokoh dengan gaya rambut/topi baru (botak_uban, sanggul, kupluk),
  kacamata, singlet, dan gerak kaki (langkah) untuk berjalan/berlari.
- Ayam: ayam jago 3D (jengger, pial, ekor melengkung, mata dengan kelopak).
"""
from __future__ import annotations

import math

import bpy
from mathutils import Vector

from . import bahan
from .tokoh import Resep, Tokoh, _bola, _garis, _kerucut, _kotak, _tabung
from .wajah import Rupa


RESEP_DESA: dict[str, Resep] = {
    # Pak Sobri: pemilik ayam jago, 60-an, botak beruban di samping, kumis tipis, singlet putih + sarung hijau
    "pak_sobri": Resep(
        rupa=Rupa(kulit=(232, 200, 170), usia=0.85, kumis=0.45, janggut_tipis=0.4, hidung="bulat",
                  iris=(70, 50, 36), alis_tebal=1.2),
        baju=(242, 240, 232), celana=(60, 110, 80), sarung=(56, 104, 76), kerah=None, kancing=0, saku=False,
        ikat_pinggang=None, rambut="botak_uban", warna_rambut=(150, 146, 140), tinggi_badan=0.88,
        lebar_badan=0.28, besar_kepala=0.35),
    # Bang Udin: tukang sayur keliling, 30-an, kupluk oranye, kaus biru, celana selutut
    "bang_udin": Resep(
        rupa=Rupa(kulit=(222, 186, 150), janggut_tipis=0.5, hidung="pesek", mata_besar=1.05,
                  tahi_lalat=(0.66, 0.6)),
        baju=(54, 120, 190), celana=(96, 84, 66), kerah=None, kancing=0, saku=False,
        topi="kupluk", warna_topi=(232, 130, 40), tinggi_badan=0.94, lebar_badan=0.26,
        handuk_leher=None),
    # Pak Guru Harun: guru SD, 40-an, kacamata, kemeja krem, celana hitam, rambut belah samping
    "pak_harun": Resep(
        rupa=Rupa(kulit=(240, 214, 188), usia=0.35, hidung="mancung", alis_tebal=0.9, iris=(60, 40, 30)),
        baju=(232, 214, 170), celana=(38, 38, 44), kerah=None, kancing=5, saku=True,
        rambut="belah", warna_rambut=(26, 22, 20), tinggi_badan=1.0, lebar_badan=0.25),
    # Bu Iyem: tetangga, 50-an, daster bunga ungu, rambut disanggul
    "bu_iyem": Resep(
        rupa=Rupa(kulit=(236, 206, 178), usia=0.55, bulu_mata=True, hidung="pesek", iris=(80, 50, 34)),
        baju=(150, 90, 160), celana=(150, 90, 160), kerah=None, kancing=0, saku=False, ikat_pinggang=None,
        rambut="sanggul", warna_rambut=(30, 24, 22), tinggi_badan=0.9, lebar_badan=0.3, batas_celana=0.0),
}

KACAMATA = {"pak_harun"}


class TokohDesa(Tokoh):
    """Tokoh dengan rambut/topi baru dan kaki yang bisa melangkah."""

    def _rambut_dan_topi(self, R):
        r = self.r
        mr = bahan.warna(f"{self.nama}_rambut", r.warna_rambut, 0.6, noda=0.3, skala_noda=30)
        if r.rambut == "botak_uban":
            # lingkar rambut tipis di samping dan belakang, puncak botak mengilap
            o = self._cangkang(f"{self.nama}_rambut", R,
                               lambda x, y, z: (-0.55 < z < 0.05 + 0.1 * y and (y > 0.35 or (abs(x) > 0.86 and y > -0.2))),
                               skala=1.03)
            o.data.materials.append(mr)
            bahan.beri_garis_tepi(o, 0.006)
            self.kepala_obj.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.35
        elif r.rambut == "belah":
            o = self._cangkang(f"{self.nama}_rambut", R,
                               lambda x, y, z: z > 0.5 or (y > 0.05 and z > -0.3) or (abs(x) > 0.72 and z > 0.05))
            o.data.materials.append(mr)
            bahan.beri_garis_tepi(o, 0.008)
            jambul = _bola(f"{self.nama}_jambul", R * 0.5, 24, 16)
            jambul.parent = self.poros_kepala
            jambul.scale = (1.3, 0.8, 0.45)
            jambul.location = (R * 0.25, -R * 0.35, R * 0.92 + R * 0.78)
            jambul.rotation_euler = (0.3, 0, -0.3)
            jambul.data.materials.append(mr)
            bahan.beri_garis_tepi(jambul, 0.006)
        elif r.rambut == "sanggul":
            o = self._cangkang(f"{self.nama}_rambut", R,
                               lambda x, y, z: z > 0.4 or (y > 0.0 and z > -0.4) or (abs(x) > 0.7 and z > 0.0))
            o.data.materials.append(mr)
            bahan.beri_garis_tepi(o, 0.008)
            sg = _bola(f"{self.nama}_sanggul", R * 0.42, 24, 16)
            sg.parent = self.poros_kepala
            sg.location = (0, R * 0.95, R * 0.92 + R * 0.35)
            sg.scale = (1.0, 0.8, 0.85)
            sg.data.materials.append(mr)
            bahan.beri_garis_tepi(sg, 0.006)
            tusuk = _garis(f"{self.nama}_tusuk", [(-R * 0.5, R * 1.0, R * 1.35), (R * 0.5, R * 0.95, R * 1.2)],
                           0.008, bahan.warna("tusuk_konde", (200, 160, 60), 0.3, logam=0.8), self.poros_kepala)
        else:
            super()._rambut_dan_topi(R)
        if r.topi == "kupluk":
            def simpan(x, y, z):
                return z > 0.38
            o = self._cangkang(f"{self.nama}_kupluk", R, simpan, skala=1.08, seg=64)
            mt = bahan.warna(f"{self.nama}_kuplukw", r.warna_topi, 0.95, noda=0.3, skala_noda=60, kain=True)
            o.data.materials.append(mt)
            bahan.beri_garis_tepi(o, 0.008)
            lp = _tabung(f"{self.nama}_lipatan", R * 0.97, R * 0.22, 48, bevel=0.02)
            lp.parent = self.poros_kepala
            lp.location = (0, 0, R * 0.92 + R * 0.3)
            lp.scale = (1.0, 0.94, 1.0)
            lp.data.materials.append(mt)
            bahan.beri_garis_tepi(lp, 0.006)
        if self.nama in KACAMATA or self.nama.split("_")[0] + "_" + self.nama.split("_")[-1] in KACAMATA:
            self._kacamata(R)

    def _kacamata(self, R):
        bingkai = bahan.warna("bingkai_kacamata", (30, 26, 24), 0.3)
        kaca = bahan.warna("lensa_kacamata", (220, 230, 240), 0.05)
        kaca.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.18
        zc = R * 0.92 + R * 0.09
        self.kacamata = []
        for s in (-1, 1):
            x = s * R * 0.39
            titik = [(x + R * 0.2 * math.cos(a), -R * 0.99, zc + R * 0.16 * math.sin(a))
                     for a in [k * math.tau / 16 for k in range(17)]]
            g = _garis(f"{self.nama}_bingkai{s}", titik, 0.009, bingkai, self.poros_kepala)
            self.kacamata.append(g)
            _garis(f"{self.nama}_gagang{s}", [(s * R * 0.59, -R * 0.95, zc), (s * R * 0.98, -R * 0.2, zc + 0.01),
                                               (s * R * 0.97, R * 0.1, zc - 0.03)], 0.007, bingkai, self.poros_kepala)
        _garis(f"{self.nama}_jembatan", [(-R * 0.19, -R * 1.0, zc), (0, -R * 1.03, zc + 0.02), (R * 0.19, -R * 1.0, zc)],
               0.008, bingkai, self.poros_kepala)

    # ------------------------------------------------------------ gerak kaki
    def langkah(self, fase: float, ayun: float = 0.0):
        """fase dalam putaran (0..1 satu langkah penuh), ayun 0 = berdiri, 0.5 jalan, 1 lari."""
        r = self.r
        kaki = r.panjang_kaki
        for i, s in enumerate((-1, 1)):
            x = s * r.lebar_badan * 0.42
            a = math.sin((fase + (0.5 if s > 0 else 0.0)) * math.tau) * ayun
            angkat = max(0.0, math.cos((fase + (0.5 if s > 0 else 0.0)) * math.tau)) * ayun
            dy = -a * kaki * 0.55
            dz = angkat * kaki * 0.25
            k = self.kaki[i]
            pts = k.data.splines[0].bezier_points
            pts[1].co = (x, dy * 0.5 - angkat * 0.08, kaki * 0.5 + dz * 0.6)
            pts[2].co = (x, dy, 0.05 + dz)
            for p in pts:
                p.handle_left_type = p.handle_right_type = "AUTO"
            sp = bpy.data.objects.get(f"{self.nama}_sepatu{s}")
            if sp:
                sp.location = (x, dy - 0.04, 0.035 + dz)
                sp.rotation_euler = (-a * 0.4, 0, 0)
        return self

    def condong(self, derajat: float, arah: float | None = None):
        """Seluruh badan condong ke depan sekian derajat (berlari/membungkuk), poros di kaki."""
        rz = self.akar.rotation_euler[2] if arah is None else math.radians(arah)
        self.akar.rotation_euler = (math.radians(derajat), 0, rz)
        return self


# ---------------------------------------------------------------------------- ayam jago
class Ayam:
    """Ayam jago: badan bulat cokelat-merah, dada hitam kehijauan, ekor melengkung mengilap,
    jengger dan pial merah, paruh kuning, mata berkelopak (bisa terpejam), kaki kuning bersisik."""

    def __init__(self, nama="si_jago", skala=1.0):
        self.nama = nama
        self.akar = bpy.data.objects.new(f"{nama}_akar", None)
        bpy.context.scene.collection.objects.link(self.akar)
        self.akar.scale = (skala, skala, skala)
        merah = bahan.warna("ayam_merah", (170, 62, 30), 0.55, noda=0.5, skala_noda=18)
        jingga = bahan.warna("ayam_jingga", (226, 132, 44), 0.5, noda=0.4, skala_noda=25)
        hitam = bahan.warna("ayam_hitam", (26, 40, 34), 0.25, noda=0.3, skala_noda=8)
        hijau = bahan.warna("ayam_ekor", (24, 70, 50), 0.15, logam=0.35)
        jengger = bahan.warna("ayam_jengger", (214, 30, 34), 0.45)
        kuning = bahan.warna("ayam_kuning", (236, 186, 60), 0.5)
        self.badan_poros = bpy.data.objects.new(f"{nama}_badanporos", None)
        bpy.context.scene.collection.objects.link(self.badan_poros)
        self.badan_poros.parent = self.akar
        self.badan_poros.location = (0, 0, 0.36)
        b = _bola(f"{nama}_badan", 0.2, 40, 28)
        b.parent = self.badan_poros
        b.scale = (0.85, 1.25, 0.95)
        b.rotation_euler = (-0.35, 0, 0)
        b.data.materials.append(merah)
        bahan.beri_garis_tepi(b, 0.012)
        dada = _bola(f"{nama}_dada", 0.13, 32, 24)
        dada.parent = self.badan_poros
        dada.location = (0, -0.15, -0.04)
        dada.scale = (0.95, 0.75, 1.0)
        dada.data.materials.append(hitam)
        bahan.beri_garis_tepi(dada, 0.01)
        # sayap
        for s in (-1, 1):
            sy = _bola(f"{nama}_sayap{s}", 0.13, 24, 16)
            sy.parent = self.badan_poros
            sy.location = (s * 0.155, 0.05, 0.03)
            sy.scale = (0.22, 1.15, 0.62)
            sy.rotation_euler = (-0.35, 0, s * 0.08)
            sy.data.materials.append(bahan.warna("ayam_sayap", (120, 40, 26), 0.5, noda=0.4, skala_noda=20))
            bahan.beri_garis_tepi(sy, 0.007)
            for j in range(4):
                bl = _kerucut(f"{nama}_bulusayap{s}{j}", 0.03, 0.0, 0.16, 10)
                bl.parent = self.badan_poros
                bl.location = (s * 0.17, 0.08 + j * 0.035, -0.04 - j * 0.02)
                bl.rotation_euler = (math.radians(105 + j * 6), 0, 0)
                bl.scale = (0.35, 1.0, 1.0)
                bl.data.materials.append(hitam if j % 2 else hijau)
        # ekor: beberapa bulu melengkung
        self.ekor = []
        for k in range(7):
            a = (k - 3) * 0.16
            panjang = 0.42 + 0.06 * (3 - abs(k - 3))
            titik = [(a * 0.3, 0.2, 0.08), (a * 0.5, 0.36, 0.34 + 0.02 * k % 3),
                     (a * 0.7, 0.5 + panjang * 0.4, 0.32), (a * 0.8, 0.56 + panjang * 0.5, 0.06)]
            e = _garis(f"{nama}_ekor{k}", titik, 0.017 - 0.0015 * abs(k - 3), hijau if k % 2 else hitam, self.badan_poros)
            e.data.bevel_resolution = 6
            e.scale = (1, 1, 1)
            bahan.beri_garis_tepi(e, 0.006)
            self.ekor.append(e)
        # leher + kepala
        self.poros_kepala = bpy.data.objects.new(f"{nama}_poros_kepala", None)
        bpy.context.scene.collection.objects.link(self.poros_kepala)
        self.poros_kepala.parent = self.badan_poros
        self.poros_kepala.location = (0, -0.17, 0.12)
        leher = _bola(f"{nama}_leher", 0.1, 32, 24)
        leher.parent = self.poros_kepala
        leher.location = (0, -0.03, 0.11)
        leher.scale = (0.85, 0.9, 1.55)
        leher.rotation_euler = (-0.3, 0, 0)
        leher.data.materials.append(jingga)
        bahan.beri_garis_tepi(leher, 0.008)
        # bulu leher (hackle) menjuntai ke punggung
        for j in range(7):
            a = (j - 3) * 0.32
            hk = _kerucut(f"{nama}_hackle{j}", 0.035, 0.0, 0.2, 10)
            hk.parent = self.poros_kepala
            hk.location = (math.sin(a) * 0.08, 0.02 + math.cos(a) * 0.04, 0.12)
            hk.rotation_euler = (math.radians(150), 0, a * 0.5)
            hk.scale = (0.5, 1.0, 1.0)
            hk.data.materials.append(jingga)
        kp = _bola(f"{nama}_kepala", 0.085, 32, 24)
        kp.parent = self.poros_kepala
        kp.location = (0, -0.08, 0.24)
        kp.scale = (0.9, 1.1, 1.0)
        kp.data.materials.append(jingga)
        bahan.beri_garis_tepi(kp, 0.008)
        # jengger bergerigi (5 bola memanjang)
        for k in range(5):
            j = _bola(f"{nama}_jengger{k}", 0.04 + 0.006 * (2 - abs(k - 2)), 16, 12)
            j.parent = self.poros_kepala
            j.location = (0, -0.14 + k * 0.035, 0.32 + 0.015 * (2 - abs(k - 2)))
            j.scale = (0.45, 0.7, 1.3)
            j.data.materials.append(jengger)
            bahan.beri_garis_tepi(j, 0.005)
        # paruh (atas + bawah, bawah bisa membuka)
        self.paruh_atas = _kerucut(f"{nama}_paruh", 0.028, 0.0, 0.08, 16)
        self.paruh_atas.parent = self.poros_kepala
        self.paruh_atas.location = (0, -0.15, 0.245)
        self.paruh_atas.rotation_euler = (math.radians(100), 0, 0)
        self.paruh_atas.data.materials.append(kuning)
        bahan.beri_garis_tepi(self.paruh_atas, 0.004)
        self.paruh_bawah = _kerucut(f"{nama}_paruhbawah", 0.02, 0.0, 0.06, 16)
        self.paruh_bawah.parent = self.poros_kepala
        self.paruh_bawah.location = (0, -0.15, 0.225)
        self.paruh_bawah.rotation_euler = (math.radians(95), 0, 0)
        self.paruh_bawah.data.materials.append(kuning)
        # pial
        for s in (-1, 1):
            p = _bola(f"{nama}_pial{s}", 0.03, 12, 10)
            p.parent = self.poros_kepala
            p.location = (s * 0.015, -0.14, 0.18)
            p.scale = (0.5, 0.6, 1.2)
            p.data.materials.append(jengger)
        # mata: putih + pupil + kelopak (skala z kelopak = tertutup)
        putih = bahan.warna("ayam_mata_putih", (250, 236, 170), 0.2)
        pupil = bahan.warna("ayam_pupil", (16, 12, 10), 0.1)
        kilau = bahan.warna("ayam_kilau", (255, 255, 255), 0.1, emisi=2.0)
        self.kelopak = []
        for s in (-1, 1):
            m = _bola(f"{nama}_mata{s}", 0.022, 16, 12)
            m.parent = self.poros_kepala
            m.location = (s * 0.068, -0.1, 0.262)
            m.data.materials.append(putih)
            pp = _bola(f"{nama}_pupil{s}", 0.012, 12, 10)
            pp.parent = self.poros_kepala
            pp.location = (s * 0.084, -0.108, 0.264)
            pp.data.materials.append(pupil)
            kl = _bola(f"{nama}_kilau{s}", 0.0045, 8, 6)
            kl.parent = self.poros_kepala
            kl.location = (s * 0.092, -0.114, 0.27)
            kl.data.materials.append(kilau)
            klp = _bola(f"{nama}_kelopak{s}", 0.025, 16, 12)
            klp.parent = self.poros_kepala
            klp.location = (s * 0.07, -0.1, 0.262)
            klp.data.materials.append(jingga)
            self.kelopak.append(klp)
            self._mata_kecil = getattr(self, "_mata_kecil", []) + [pp, kl]
        self.mata_buka(1.0)
        # kaki
        self.kaki = []
        for s in (-1, 1):
            k = _garis(f"{nama}_kaki{s}", [(s * 0.07, 0, 0.26), (s * 0.075, 0.02, 0.14), (s * 0.07, 0, 0.02)],
                       0.016, kuning, self.akar)
            bahan.beri_garis_tepi(k, 0.004)
            for j, a in enumerate((-0.5, 0.0, 0.5)):
                _garis(f"{nama}_jari{s}{j}", [(s * 0.07, 0, 0.012), (s * 0.07 + math.sin(a) * 0.08, -math.cos(a) * 0.08, 0.008)],
                       0.008, kuning, self.akar)
            _garis(f"{nama}_taji{s}", [(s * 0.07, 0.0, 0.06), (s * 0.07, 0.05, 0.05)], 0.006, kuning, self.akar)
            self.kaki.append(k)

    def taruh(self, lokasi, arah=0.0):
        self.akar.location = lokasi
        self.akar.rotation_euler = (0, 0, math.radians(arah))
        return self

    def mata_buka(self, buka: float):
        """1 = terbuka, 0 = terpejam (kelopak menutup)."""
        for klp in self.kelopak:
            # kelopak berbentuk bola pipih yang naik turun menutupi bola mata dari atas
            klp.scale = (1.05, 1.05, 1.05)
            klp.location.z = 0.262 + 0.024 * buka
            klp.hide_render = buka > 0.95
        for o in getattr(self, "_mata_kecil", []):
            o.hide_render = buka < 0.35
        return self

    def gaya(self, f, fps=30, kokok: float = 0.0, tidur: bool = False, geleng=0.0, dongak=0.0, angin_kuat=0.2):
        """Gerak hidup per frame. kokok 0..1 = paruh terbuka dan kepala mendongak; tidur = mata terpejam,
        dada naik turun pelan, kepala terkulai."""
        s = f / fps
        if tidur:
            self.mata_buka(0.0)
            napas = math.sin(s * math.tau / 2.6)
            self.badan_poros.scale = (1.0 + 0.03 * napas, 1.0, 1.0 + 0.04 * napas)
            self.poros_kepala.rotation_euler = (math.radians(28 + 3 * napas), math.radians(14), math.radians(geleng))
            self.paruh_bawah.rotation_euler = (math.radians(95), 0, 0)
        else:
            # ayam: kepala patah-patah (berpindah cepat lalu diam)
            langkah = math.floor(s * 2.2)
            acak = math.sin(langkah * 12.9898) * 43758.5453
            acak = acak - math.floor(acak)
            g = geleng + (acak - 0.5) * 50 * (1 - kokok)
            d = -dongak - 35 * kokok + 4 * math.sin(s * 3)
            self.poros_kepala.rotation_euler = (math.radians(d), 0, math.radians(g))
            buka = 1.0
            # kedip
            if (f % 75) < 3:
                buka = 0.3
            self.mata_buka(buka)
            self.paruh_bawah.rotation_euler = (math.radians(95 + 38 * kokok), 0, 0)
            napas = math.sin(s * math.tau / 1.4)
            self.badan_poros.scale = (1.0, 1.0, 1.0 + 0.02 * napas + 0.08 * kokok)
            self.badan_poros.rotation_euler = (math.radians(-12 * kokok), 0, 0)
        for k, e in enumerate(self.ekor):
            e.rotation_euler = (angin_kuat * 0.12 * math.sin(s * 1.7 + k * 0.6), 0, angin_kuat * 0.06 * math.sin(s * 1.3 + k))
        return self
