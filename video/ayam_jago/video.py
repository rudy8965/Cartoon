"""Video "Ayam Jago Pak Sobri" (komedi, ~30 detik, 14 shot). Storyboard: video/ayam_jago/storyboard.md

Render rentang frame:   python -I video/ayam_jago/video.py --awal 1 --akhir 930 --keluar frame/
Gambar diam satu shot:  SHOT=1b PERSEN=50 python -I video/ayam_jago/video.py --diam keluar/1b.png
"""
import argparse
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
import bpy
from mathutils import Vector

from studio import render, animasi
from studio.animasi import Hidup, kunci, halus
from studio.wajah import Ekspresi
from studio.tokoh_desa import TokohDesa, RESEP_DESA, Ayam
from studio.dunia import desa_kedungsari as desa

FPS = 30

# ---------------------------------------------------------------- waktu shot (detik), dari waktu VO
WAKTU_PATH = os.path.join(HERE, "waktu_shot.json")
WAKTU = json.load(open(WAKTU_PATH)) if os.path.exists(WAKTU_PATH) else {
    "1a": [0.0, 2.4], "1b": [2.4, 4.6], "2a": [4.6, 6.6], "2b": [6.6, 8.8], "3a": [8.8, 10.9], "3b": [10.9, 13.0],
    "4a": [13.0, 14.6], "4b": [14.6, 16.2], "4c": [16.2, 17.8], "5a": [17.8, 19.8], "5b": [19.8, 22.0],
    "6a": [22.0, 26.0], "7a": [26.0, 28.6], "7b": [28.6, 31.0]}
URUT = list(WAKTU)


def shot_di(f):
    t = (f - 1) / FPS
    for k in URUT:
        if WAKTU[k][0] <= t < WAKTU[k][1]:
            return k, (t - WAKTU[k][0]) / (WAKTU[k][1] - WAKTU[k][0]), t - WAKTU[k][0]
    k = URUT[-1]
    return k, 1.0, t - WAKTU[k][0]


# ---------------------------------------------------------------- adegan
render.kosongkan()
render.atur(1080, 1920, sampel=int(os.environ.get("SAMPEL", "16")), persen=int(os.environ.get("PERSEN", "100")))
TIT = desa.bangun()
sobri = TokohDesa(RESEP_DESA["pak_sobri"], "pak_sobri")
udin = TokohDesa(RESEP_DESA["bang_udin"], "bang_udin")
harun = TokohDesa(RESEP_DESA["pak_harun"], "pak_harun")
iyem = TokohDesa(RESEP_DESA["bu_iyem"], "bu_iyem")
jago = Ayam("si_jago")
TOKOH = [sobri, udin, harun, iyem]
HIDUP = {t.nama: Hidup(t, seed=i * 7 + 3) for i, t in enumerate(TOKOH)}
gerobak, roda = desa.gerobak_sayur("gerobak_udin", (0, 0, -50))

# tas kerja Pak Guru, dikepit di lengan kiri
tas = bpy.data.objects.new("tas_guru", None)
bpy.context.scene.collection.objects.link(tas)
from studio.tokoh import _kotak
from studio import bahan
tb = _kotak("tas_guru_badan", (0.36, 0.09, 0.27), (0, 0, 0))
tb.parent = tas
tb.data.materials.append(bahan.warna("tas_kulit", (90, 54, 34), 0.45, noda=0.3))
bahan.beri_garis_tepi(tb, 0.006)
tas.parent = harun.akar
tas.location = (0.3, -0.03, 1.0)
tas.rotation_euler = (0, 0, math.radians(80))

# bulu yang jatuh di kandang
BULU = [desa.bulu(f"bulu_jatuh{k}", (0, 0, -50), w) for k, w in enumerate(((226, 132, 44), (170, 62, 30), (24, 70, 50)))]

KAM = render.kamera((0, -5, 1.5), (0, 0, 1.5), lensa=35)
JAUH = Vector((0, 0, -300))

TIDUR = Ekspresi(buka_mata=0.0, buka_mulut=0.55, mulut_o=0.6, lebar_mulut=0.8, alis_sedih=0.2)
PANIK = Ekspresi(alis_sedih=0.9, alis_naik=0.6, mata_lebar=0.9, buka_mulut=0.6, lebar_mulut=1.25, keringat=1.0,
                 senyum=-0.5)
KOKOK = Ekspresi(alis_naik=1.0, buka_mata=0.0, buka_mulut=1.0, mulut_o=1.0, lebar_mulut=1.1, pipi_merah=1.0)
TERBELALAK = Ekspresi(alis_naik=1.0, mata_lebar=1.0, buka_mulut=0.75, mulut_o=0.7, lirik=(0.0, -0.2))
LELAH = Ekspresi(alis_sedih=1.0, buka_mata=0.55, senyum=-0.3, buka_mulut=0.25, lirik=(0.3, 0.4))

TANGAN_MULUT = ((0.2, -0.22, -0.02), (-0.16, -0.44, 0.14))
TEPUK_DAHI = ((0.3, -0.1, 0.22), (-0.02, -0.28, 0.58))


def sembunyikan_semua():
    for t in TOKOH:
        t.akar.location = JAUH
        t.akar.rotation_euler = (0, 0, 0)
        t.langkah(0, 0)
    jago.akar.location = JAUH
    gerobak.location = JAUH
    for b in BULU:
        b.location = JAUH


def kamera(lok, sasaran, lensa=35, fokus=None, f_stop=2.8):
    KAM.location = lok
    arah = Vector(sasaran) - Vector(lok)
    KAM.rotation_euler = arah.to_track_quat("-Z", "Y").to_euler()
    KAM.data.lens = lensa
    if fokus is not None:
        KAM.data.dof.use_dof = True
        KAM.data.dof.focus_distance = (Vector(fokus) - Vector(lok)).length
        KAM.data.dof.aperture_fstop = f_stop
    else:
        KAM.data.dof.use_dof = False


def lari_lengan(fase, kuat=1.0):
    a = math.sin(fase * math.tau) * kuat
    kiri = ((0.1, -0.12 * a, -0.2), (0.12, -0.3 * a - 0.1, -0.32 + 0.12 * abs(a)))
    kanan = ((0.1, 0.12 * a, -0.2), (0.12, 0.3 * a - 0.1, -0.32 + 0.12 * abs(a)))
    return kiri, kanan


def mid(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


# ---------------------------------------------------------------- shot per shot
def s1a(f, p, d):
    """Desa fajar, kamera rendah menyusuri pagar, Si Jago kecil di tiang berkokok, matahari terbit."""
    desa.cahaya("fajar", azimut=279, elevasi=3.5)
    puncak = TIT["puncak_tiang"]
    jago.taruh(puncak, arah=0).gaya(f, kokok=halus((p - 0.55) / 0.3))
    kamera(mid((3.6, -2.25, 0.45), (3.3, -2.35, 0.5), p), (-3.0, -1.2, 1.35), lensa=26, fokus=puncak, f_stop=4.0)


def s1b(f, p, d):
    """Low-angle Si Jago di tiang, dada membusung, kepala mendongak berkokok, matahari di belakang."""
    desa.cahaya("fajar", azimut=322, elevasi=7)
    puncak = TIT["puncak_tiang"]
    k = kunci([(0, 0.0), (8, 0.0), (22, 1.0), (50, 1.0), (62, 0.5)], d * FPS)
    jago.taruh(puncak, arah=110).gaya(f, kokok=k)
    kamera(mid((0.15, -3.7, 0.9), (0.0, -3.45, 0.95), p), (-1.3, -1.65, 2.0), lensa=40,
           fokus=puncak + Vector((0, 0, 0.4)), f_stop=2.2)


def s2a(f, p, d):
    """Sudut sama dengan 1b tapi siang: tiang kosong, matahari tinggi, kamera dorong pelan."""
    desa.cahaya("siang", azimut=322, elevasi=44)
    puncak = TIT["puncak_tiang"]
    kamera(mid((-0.2, -3.2, 0.95), (-0.55, -2.6, 1.15), p), (-1.35, -1.6, 2.1), lensa=36,
           fokus=puncak, f_stop=2.8)


def s2b(f, p, d):
    """Kamar: Pak Sobri tidur mangap, jam beker menunjuk jam 8, sinar pagi dari jendela."""
    desa.cahaya("siang", azimut=262, elevasi=30, cakram=False)
    K = desa.KAMAR
    sobri.akar.location = K + Vector((1.47, 0.9, 0.86))
    sobri.akar.rotation_euler = (math.radians(-90), 0, math.radians(90))
    sobri.pose(((0.2, -0.1, -0.15), (0.32, -0.12, -0.4)), ((0.16, -0.2, -0.05), (0.02, -0.3, 0.1)))
    HIDUP["pak_sobri"].terapkan(f, geleng=8 + 4 * math.sin(d * 1.2), angguk=0, miring=0, ekspresi=TIDUR,
                                bicara=0.45 + 0.15 * math.sin(d * math.tau / 2.4))
    sl = bpy.data.objects["kamar_selimut"]
    sl.location = (0.95, 0.9, 1.1)
    kamera(mid((K.x + 1.0, K.y + 0.88, K.z + 2.25), (K.x + 0.85, K.y + 0.88, K.z + 2.15), p),
           (K.x - 0.45, K.y + 0.88, K.z + 0.8), lensa=24, fokus=(K.x - 0.25, K.y + 0.9, K.z + 0.95), f_stop=2.8)


def s3a(f, p, d):
    """Jalan desa, kamera samping: Bang Udin berlari mendorong gerobak sayur."""
    desa.cahaya("siang", azimut=212, elevasi=38, cakram=False)
    x = -3.2 + 5.0 * p
    gerobak.location = (x + 1.75, -3.55, 0)
    gerobak.rotation_euler = (0, 0, 0)
    for r in roda:
        r.rotation_euler = (math.pi / 2, (x * 3.6), 0)
    fase = d * 2.4
    udin.taruh((x, -3.55, 0.06 * abs(math.sin(fase * math.tau))), arah=90).condong(14, 90).langkah(fase, 1.0)
    udin.pose(((0.12, -0.25, -0.05), (0.05, -0.55, -0.02)), ((0.12, -0.25, -0.05), (0.05, -0.55, -0.02)))
    HIDUP["bang_udin"].terapkan(f, geleng=-25, angguk=-6, ekspresi=PANIK)
    kamera((x + 0.6, -7.6, 1.25), (x + 0.4, -3.4, 1.15), lensa=30, fokus=(x, -3.55, 1.4), f_stop=3.2)


def s3b(f, p, d):
    """Kamera rendah depan: Pak Guru Harun berlari ke arah kamera, kemeja keluar, tas dikepit."""
    desa.cahaya("siang", azimut=150, elevasi=34, cakram=False)
    x = 5.5 - 3.2 * p
    fase = d * 2.2
    harun.taruh((x, -3.4, 0.05 * abs(math.sin(fase * math.tau))), arah=-90).condong(10, -90).langkah(fase, 0.9)
    kiri = ((0.06, 0.0, -0.2), (0.04, -0.12, -0.42))
    _, kanan = lari_lengan(fase)
    harun.pose(kiri, kanan)
    HIDUP["pak_harun"].terapkan(f, geleng=6, angguk=-4, miring=8, ekspresi="kaget")
    kamera((x - 2.6, -3.1, 0.55), (x, -3.45, 1.55), lensa=26, fokus=(x, -3.4, 1.6), f_stop=2.8)


def s4a(f, p, d):
    """Kandang: Pak Sobri mengangkat atap kandang dan melongok ke dalam yang kosong, bulu jatuh pelan."""
    desa.cahaya("siang", azimut=160, elevasi=48, cakram=False)
    kd = TIT["pintu_kandang"]
    at = bpy.data.objects["kandang_atap"]
    at.hide_render = True   # atap kandang sudah diangkat Pak Sobri (di luar bingkai)
    sobri.taruh((kd.x + 0.05, kd.y - 0.62, 0), arah=192).condong(12, 192)
    sobri.pose(((0.2, -0.25, 0.15), (0.12, -0.45, 0.42)), ((0.2, -0.25, 0.15), (0.12, -0.45, 0.42)))
    HIDUP["pak_sobri"].terapkan(f, geleng=kunci([(0, -15.0), (0.7, 15.0), (1.3, 0.0)], d), angguk=14,
                                ekspresi=PANIK)
    for k, b in enumerate(BULU):
        b.location = (kd.x - 0.3 + 0.25 * k + 0.05 * math.sin(d * 3 + k), kd.y + 0.2 - 0.1 * k,
                      1.7 - 0.35 * d + 0.03 * math.sin(d * 5 + k))
        b.rotation_euler = (0.3 * math.sin(d * 4 + k), 0.4 * math.cos(d * 3 + k), d * 2 + k)
    # kamera di sisi kandang, di depan wajah Pak Sobri (dihitung dari arah badannya), sedikit di atas jeruji
    bpy.context.view_layer.update()
    mw = sobri.akar.matrix_world
    kepala = sobri.kepala_obj.matrix_world.translation.copy()
    depan = (mw.to_3x3() @ Vector((0, -1, 0)))
    depan.z = 0
    depan.normalize()
    samping = Vector((-depan.y, depan.x, 0))
    lok = kepala + depan * 1.9 - samping * mid((0.55,), (0.45,), p)[0] + Vector((0, 0, 0.35))
    kamera(lok, kepala + depan * 0.15 + Vector((0, 0, -0.42)), lensa=24, fokus=kepala, f_stop=3.2)


def s4b(f, p, d):
    """Dari dalam sumur menatap ke atas: wajah Pak Sobri melongok, timba bergoyang, matahari di langit."""
    desa.cahaya("siang", azimut=30, elevasi=72)
    sm = TIT["sumur"]
    sobri.taruh((sm.x, sm.y - 0.82, 0), arah=180).condong(28, 180)
    sobri.pose(((0.2, -0.3, -0.05), (0.15, -0.55, -0.2)), ((0.2, -0.3, -0.05), (0.15, -0.55, -0.2)))
    HIDUP["pak_sobri"].terapkan(f, geleng=kunci([(0, 15.0), (0.8, -15.0), (1.6, 0.0)], d), angguk=45,
                                ekspresi=PANIK)
    kamera((sm.x - 0.18, sm.y + 0.15, 0.12), (sm.x - 0.12, sm.y - 0.45, 3.0), lensa=18,
           fokus=(sm.x, sm.y - 0.35, 1.6), f_stop=4.0)


def s4c(f, p, d):
    """Di atap: kepala Pak Sobri muncul di atas genteng dari tangga, menoleh kiri-kanan."""
    desa.cahaya("siang", azimut=340, elevasi=40, cakram=False)
    tg = TIT["tangga"]
    naik = kunci([(0, -0.5), (0.6, 0.0)], d)
    sobri.taruh((tg.x, tg.y + 0.3, 1.88 + naik), arah=180).condong(8, 180)
    sobri.pose(((0.2, -0.25, 0.05), (0.18, -0.4, 0.3)), ((0.2, -0.25, 0.05), (0.18, -0.4, 0.3)))
    HIDUP["pak_sobri"].terapkan(f, geleng=kunci([(0, 0.0), (0.5, 40.0), (1.0, -40.0), (1.5, 10.0)], d),
                                angguk=-5, ekspresi=PANIK)
    kamera(mid((2.75, 5.75, 4.75), (2.85, 5.55, 4.65), p), (tg.x + 0.15, tg.y + 0.3, 3.4), lensa=26,
           fokus=(tg.x, tg.y + 0.3, 3.55), f_stop=3.2)


def s5a(f, p, d):
    """Teras warung kopi, bohlam menyala: Pak Sobri berhenti, kaget, menunjuk ke bangku."""
    desa.cahaya("siang", azimut=200, elevasi=42, cakram=False)
    W = desa.WARUNG
    bk = TIT["bangku_warung"]
    jago.taruh(bk + Vector((0.3, 0, 0)), arah=-80).gaya(f, tidur=True)
    tiba = kunci([(0, 0.0), (0.7, 1.0)], d)
    fase = d * 2.0
    sobri.taruh(W + Vector((1.9 - 0.8 * tiba, -3.0 + 0.5 * tiba, 0)), arah=-129).langkah(fase, 0.9 * (1 - tiba))
    sobri.pose("pinggang" if tiba < 0.9 else "kaget", "tunjuk" if tiba >= 0.9 else "lurus")
    HIDUP["pak_sobri"].terapkan(f, geleng=22, angguk=-3, ekspresi="kaget" if tiba >= 0.9 else PANIK)
    kamera((W.x - 1.6, W.y - 5.3, 1.5), (W.x + 0.6, W.y - 1.4, 1.0), lensa=22,
           fokus=(W.x + 1.3, W.y - 2.5, 1.5), f_stop=4.5)


def s5b(f, p, d):
    """Close-up Si Jago tidur pulas di bangku warung, dada naik turun."""
    desa.cahaya("siang", azimut=200, elevasi=42, cakram=False)
    W = desa.WARUNG
    bk = TIT["bangku_warung"]
    jago.taruh(bk + Vector((0.3, 0, 0)), arah=-80).gaya(f, tidur=True)
    A = bk + Vector((0.3, 0, 0))
    kamera(mid(A + Vector((-0.95, -0.7, 0.75)), A + Vector((-0.85, -0.62, 0.72)), p), A + Vector((-0.2, 0.0, 0.62)),
           lensa=35, fokus=A + Vector((-0.2, -0.02, 0.62)), f_stop=2.2)


def s6a(f, p, d):
    """Dari belakang bangku: TV menyiarkan ulang bola semalam, Si Jago kabur di depan, Pak Sobri tepuk dahi."""
    desa.cahaya("siang", azimut=200, elevasi=42, cakram=False)
    W = desa.WARUNG
    bk = TIT["bangku_warung"]
    jago.taruh(bk + Vector((0.3, 0, 0)), arah=-80).gaya(f, tidur=True)
    sobri.taruh(W + Vector((1.95, -0.35, 0)), arah=-58)
    tepuk = d > 1.4
    sobri.pose("pinggang", TEPUK_DAHI if tepuk else "tunjuk")
    HIDUP["pak_sobri"].terapkan(f, geleng=kunci([(0, -55.0), (1.0, -55.0), (1.4, 0.0)], d), angguk=-4 if not tepuk else 8,
                                ekspresi=LELAH if tepuk else "kaget")
    kamera(mid((W.x - 0.95, W.y - 2.05, 1.45), (W.x - 0.8, W.y - 1.9, 1.45), p), (W.x + 1.55, W.y + 0.45, 1.2),
           lensa=26, fokus=(W.x + 1.33, W.y + 0.87, 1.22), f_stop=4.0)


def s7a(f, p, d):
    """Fajar lagi: Pak Sobri berdiri di atas tiang pagar, tangan di mulut berkokok; Si Jago tidur di pagar."""
    desa.cahaya("fajar", azimut=322, elevasi=7)
    puncak = TIT["puncak_tiang"]
    sobri.taruh(puncak, arah=22)
    sobri.pose(TANGAN_MULUT, TANGAN_MULUT)
    k = kunci([(0, 0.0), (0.35, 1.0)], d)
    HIDUP["pak_sobri"].terapkan(f, geleng=0, angguk=-25 * k, ekspresi=KOKOK if k > 0.5 else "senang")
    jago.taruh((puncak.x + 1.2, puncak.y + 0.02, 0.98), arah=-80).gaya(f, tidur=True)
    kamera(mid((-0.3, -5.1, 1.1), (-0.4, -4.8, 1.15), p), (-1.2, -1.7, 3.0), lensa=32,
           fokus=puncak + Vector((0, 0, 1.2)), f_stop=3.0)


def s7b(f, p, d):
    """Lebar dari belakang Pak Sobri: tetangga keluar rumah kaget, matahari terbit di belakang rumah mereka."""
    desa.cahaya("fajar", azimut=345, elevasi=16, cakram=False)
    puncak = TIT["puncak_tiang"]
    sobri.taruh(puncak, arah=-15)
    sobri.pose(TANGAN_MULUT, TANGAN_MULUT)
    HIDUP["pak_sobri"].terapkan(f, angguk=-25, ekspresi=KOKOK)
    iyem.taruh((-0.5, -6.3, 0.0), arah=170).pose("kepala", "kepala")
    HIDUP["bu_iyem"].terapkan(f, geleng=-8, ekspresi=TERBELALAK)
    keluar = kunci([(0, 0.0), (0.9, 1.0)], d)
    udin.taruh((-1.75 + 0.25 * keluar, -6.0 + 0.3 * keluar, 0.0), arah=165).langkah(d * 1.8, 0.6 * (1 - keluar))
    udin.pose("kaget", "kaget")
    HIDUP["bang_udin"].terapkan(f, geleng=15, ekspresi=TERBELALAK)
    harun.taruh((0.95, -5.8, 0.0), arah=195).pose("lurus", "kepala")
    HIDUP["pak_harun"].terapkan(f, geleng=-15, ekspresi="kaget")
    kamera(mid((-0.4, -2.2, 1.6), (-0.45, -2.45, 1.6), p), (-0.4, -6.8, 1.5), lensa=18,
           fokus=(-0.5, -6.2, 1.6), f_stop=5.6)


SHOT = {"1a": s1a, "1b": s1b, "2a": s2a, "2b": s2b, "3a": s3a, "3b": s3b, "4a": s4a, "4b": s4b, "4c": s4c,
        "5a": s5a, "5b": s5b, "6a": s6a, "7a": s7a, "7b": s7b}


def atur_frame(f):
    k, p, d = shot_di(f)
    sembunyikan_semua()
    bpy.data.objects["kamar_selimut"].location = (0.95, 0.9, 0.6)
    at = bpy.data.objects["kandang_atap"]
    at.hide_render = False
    SHOT[k](f, p, d)
    for t in TOKOH:
        if t.akar.location.z < -100:
            continue
    desa.angin(f, kuat=0.25)


def frame_shot(k, posisi=0.6):
    a, b = WAKTU[k]
    return int((a + (b - a) * posisi) * FPS) + 1


if __name__ == "__main__":
    if "--diam" in sys.argv:
        keluar = sys.argv[sys.argv.index("--diam") + 1]
        k = os.environ.get("SHOT", "1b")
        f = frame_shot(k, float(os.environ.get("POSISI", "0.6")))
        bpy.context.scene.frame_set(f)
        atur_frame(f)
        render.simpan(keluar)
    else:
        ap = argparse.ArgumentParser()
        ap.add_argument("--awal", type=int, default=1)
        ap.add_argument("--akhir", type=int, default=930)
        ap.add_argument("--keluar", default="frame")
        a = ap.parse_args(sys.argv[sys.argv.index("--awal"):] if "--awal" in sys.argv else [])
        animasi.render_rentang(atur_frame, a.awal, a.akhir, os.path.abspath(a.keluar))
