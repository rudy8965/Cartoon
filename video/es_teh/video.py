"""Video "Es Teh Gelas Terakhir" (komedi, 30 detik, 14 shot). Storyboard: video/es_teh/storyboard.md

Render rentang frame:   python -I video/es_teh/video.py --awal 1 --akhir 912 --keluar frame/
Gambar diam satu shot:  SHOT=2b PERSEN=50 python -I video/es_teh/video.py --diam keluar/2b.png
Semua tokoh, tempat dan aset dibuat baru untuk video ini (tokoh_es_teh.py, dunia_gang_melati.py).
"""
import argparse
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import bpy
from mathutils import Vector

from studio import render
from studio.koleksi import buat_tokoh
from studio.koleksi import wajah as W
from studio.koleksi.pembuat import _bola, _bahan, _garis, _kosong, _kotak, _silinder, polos
import dunia_gang_melati as D
from tokoh_es_teh import RESEP, rapikan
import keramaian as K
import detail_es_teh as DT

FPS = 30
WAKTU_PATH = os.path.join(HERE, "waktu_shot.json")
WAKTU = json.load(open(WAKTU_PATH)) if os.path.exists(WAKTU_PATH) else {
    "1a": [0.0, 2.0], "1b": [2.0, 3.6], "2a": [3.6, 5.8], "2b": [5.8, 8.0], "3a": [8.0, 10.2], "3b": [10.2, 12.0],
    "4a": [12.0, 14.0], "4b": [14.0, 16.0], "5a": [16.0, 19.4], "6a": [19.4, 21.4], "6b": [21.4, 23.0],
    "7a": [23.0, 26.4], "8a": [26.4, 28.4], "8b": [28.4, 30.4]}
URUT = list(WAKTU)
JUMLAH_FRAME = int(round(WAKTU[URUT[-1]][1] * FPS))


def shot_di(f):
    t = (f - 1) / FPS
    for k in URUT:
        if WAKTU[k][0] <= t < WAKTU[k][1]:
            return k, (t - WAKTU[k][0]) / (WAKTU[k][1] - WAKTU[k][0]), t - WAKTU[k][0]
    k = URUT[-1]
    return k, 1.0, t - WAKTU[k][0]


def halus(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    t = halus(t)
    if isinstance(a, (tuple, list, Vector)):
        return Vector(tuple(x + (y - x) * t for x, y in zip(a, b)))
    return a + (b - a) * t


def lurus(a, b, t):
    t = max(0.0, min(1.0, t))
    return Vector(tuple(x + (y - x) * t for x, y in zip(a, b)))


# ---------------------------------------------------------------- adegan
render.kosongkan()
render.atur(1080, 1920, sampel=int(os.environ.get("SAMPEL", "16")), persen=int(os.environ.get("PERSEN", "100")))
DUNIA = D.bangun()
JAUH = Vector((0, -60, -40))

darto = buat_tokoh("pak_darto", resep=RESEP["pak_darto"])
dinda = buat_tokoh("dinda", resep=RESEP["dinda"])
harun = buat_tokoh("pak_harun", resep=RESEP["pak_harun"])
sri = buat_tokoh("mbak_sri", resep=RESEP["mbak_sri"])
rapikan(sri)
for _t in (darto, dinda, harun):
    rapikan(_t)
TOKOH = {"darto": darto, "dinda": dinda, "harun": harun, "sri": sri}
WARGA = K.bangun_ramai()
K.bangun_cahaya()
DT.bangun_detail()


def detail_dan_cahaya():
    """v5: cahaya lebih dramatis dan detail lebih terlihat.
    Campuran emisi 'rata' di semua bahan dikurangi supaya bayangan tegas dan tekstur terbaca;
    kepala tetap rata (gaya tinta 2D yang disetujui); kerut dan serat kain dipertegas."""
    rata = float(os.environ.get("RATA", "0.55"))
    for m in bpy.data.materials:
        if not m.use_nodes or m.node_tree is None:
            continue
        if m.name.startswith(("kol_kepala", "r_emisi", "r_hias", "r_debu", "cakram")):
            continue
        for n in m.node_tree.nodes:
            if n.type == "MIX_SHADER" and n.inputs[2].links and n.inputs[2].links[0].from_node.type == "EMISSION":
                if not n.inputs["Fac"].links:
                    n.inputs["Fac"].default_value *= rata
            if n.type == "BUMP" and m.name.startswith("kol_badan"):
                n.inputs["Strength"].default_value = min(1.0, n.inputs["Strength"].default_value * 3.5)


detail_dan_cahaya()

# garis kepala: satu garis hitam bersih bertebal rata di sekeliling kepala (Freestyle, setelah render),
# menggantikan kulit terbalik dan cincin dagu yang bisa menumpuk/putus saat kepala menoleh.
def garis_kepala_bersih(tokoh_list):
    sc = bpy.context.scene
    sc.render.use_freestyle = True
    sc.render.line_thickness_mode = "ABSOLUTE"
    sc.render.line_thickness = 1.0
    fs = bpy.context.view_layer.freestyle_settings
    fs.mode = "EDITOR"
    for ls in list(fs.linesets):
        fs.linesets.remove(ls)
    GARIS = {}
    for t in tokoh_list:
        km = t.bagian["kepala_mesh"]
        c = t.bagian.get("cincin_kepala")
        if c is not None:
            c.hide_render = True
            c.hide_viewport = True
        kol = bpy.data.collections.new(f"garis_kepala_{t.nama}")
        sc.collection.children.link(kol)
        for m in list(km.modifiers):
            if m.name.startswith("garis_tepi"):
                km.modifiers.remove(m)
        kol.objects.link(km)
        # rambut, topi, kerudung, telinga: garis tepinya ditebalkan supaya setara garis kepala
        lain = [o for o in t.bagian["kepala"].children_recursive if o.type == "MESH" and o is not km]
        sel = bpy.data.objects.get(f"{t.nama}_selendang")
        if sel is not None:
            lain.append(sel)
        for o in lain:
            for m in o.modifiers:
                if m.name.startswith("garis_tepi"):
                    m.thickness *= 2.2
        ls = fs.linesets.new(f"kepala_{t.nama}")
        ls.select_by_visibility = True
        ls.visibility = "VISIBLE"
        ls.select_by_edge_types = True
        ls.select_by_collection = True
        ls.collection = kol
        ls.select_silhouette = True
        ls.select_border = True
        ls.select_crease = False
        ls.select_contour = True
        ls.select_external_contour = True
        gs = bpy.data.linestyles.new(f"garis_{t.nama}")
        ls.linestyle = gs
        gs.color = (0.0, 0.0, 0.0)
        gs.thickness_position = "CENTER"
        gs.caps = "ROUND"
        gs.use_chaining = True
        gs.chaining = "PLAIN"
        GARIS[t.nama] = (t, gs)
    return GARIS


def tebal_garis_kepala():
    """Tebal garis kepala mengikuti jarak ke kamera, sama seperti garis tepi badan (tebal tetap di dunia)."""
    persen = bpy.context.scene.render.resolution_percentage / 100.0
    kam = KAM.matrix_world.translation
    lensa = KAM.data.lens
    for t, gs in GARIS_KEPALA.values():
        d = (t.bagian["kepala_mesh"].matrix_world.translation - kam).length
        gs.thickness = max(3.0, min(60.0, float(os.environ.get("K_GARIS", "3.4")) * lensa / max(d, 0.3))) * persen


GARIS_KEPALA = garis_kepala_bersih([darto, dinda, harun, sri] + list(WARGA.values()))

# wajah per ekspresi (gambar wajah baru, kepala tokoh tetap sama)
EKSP = {
    "darto": dict(netral={}, haus=dict(mata="sayu", alis="sedih", mulut="o"), tatap=dict(mata="tajam", alis="marah",
                  mulut="cemberut"), kaget=dict(mata="bulat", alis="naik", mulut="o"), senang=dict(mata="senyum", mulut="lebar"),
                  melongo=dict(mata="bulat", alis="naik", mulut="lebar"), kedip=dict(mata="sipit")),
    "dinda": dict(netral=dict(mulut="senyum"), haus=dict(alis="sedih", mulut="o"), tatap=dict(mata="tajam", alis="marah",
                  mulut="cemberut"), kaget=dict(alis="naik", mulut="o"), senang=dict(mata="senyum", mulut="lebar"),
                  melongo=dict(alis="naik", mulut="lebar"), kedip=dict(mata="sipit")),
    "harun": dict(netral={}, baca=dict(mata="sayu"), kaget=dict(mata="bulat", alis="naik", mulut="o"), minum=dict(mata="sipit", mulut="o"),
                  segar=dict(mata="senyum", alis="naik", mulut="lebar"), kedip=dict(mata="sipit")),
    "sri": dict(lelah=dict(mata="sayu", alis="sedih", mulut="o"), netral=dict(mata="kelopak", mulut="senyum"),
                tunjuk=dict(mata="bulat", alis="naik", mulut="senyum"), tawa=dict(mata="senyum", mulut="lebar"),
                kedip=dict(mata="sipit", mulut="senyum")),
}
GAMBAR_WAJAH = {}
for k, t in TOKOH.items():
    mat = t.bagian["kepala_mesh"].data.materials[0]
    node = [n for n in mat.node_tree.nodes if n.type == "TEX_IMAGE"][0]
    dasar = dict(RESEP[t.nama].get("muka", {}))
    GAMBAR_WAJAH[k] = {"_node": node}
    for e, ubah in EKSP[k].items():
        m = dict(dasar)
        m.update(ubah)
        p = W.simpan(f"es_{t.nama}_{e}", W.Muka(**m))
        GAMBAR_WAJAH[k][e] = bpy.data.images.load(p, check_existing=False)


def wajah(k, e, f=None):
    """Pasang ekspresi; kedip otomatis 3 frame tiap ~3 detik."""
    if f is not None and e != "kedip":
        fase = {"darto": 11, "dinda": 37, "harun": 59, "sri": 83}[k]
        if (f + fase) % 92 < 3 and e not in ("tawa", "senang", "minum", "melongo"):
            e = "kedip"
    if e not in GAMBAR_WAJAH[k]:
        e = "netral" if "netral" in GAMBAR_WAJAH[k] else "lelah"
    GAMBAR_WAJAH[k]["_node"].image = GAMBAR_WAJAH[k][e]


# ---------------------------------------------------------------- aset baru di adegan
gelas = D.gelas_es_teh("gelas_terakhir", (0, 0, 0))
TEH_GELAS = bpy.data.objects["gelas_terakhir_teh"]
sepeda = D.sepeda("sepeda_pos", (0, 0, 0), arah=-90)
ember = D.ember_es_teh("ember_es_teh", (0, 0, 0))
koran = D.koran("koran_harun")
# kipas anyaman Mbak Sri
kipas = _kosong("kipas_sri")
kd = _kotak("kipas_daun", (0.2, 0.012, 0.22), (0, 0, 0.16), kipas, bevel=0.3)
kd.data.materials.append(D.bahan.papan_kayu("gm_anyaman", (214, 176, 110), lebar_papan=0.02))
_garis(kd, 0.004)
kg = _silinder("kipas_gagang", 0.01, 0.14, (0, 0, 0.0), kipas)
kg.data.materials.append(polos("kayu_terang", (180, 130, 70)))
# peci yang diangkat Pak Harun (peci di kepala disembunyikan saat dipegang)
PECI_KEPALA = bpy.data.objects.get("pak_harun_peci")
peci_tangan = _kosong("peci_tangan")
pc = _silinder("peci_tangan_mesh", 0.17, 0.13, (0, 0, 0.0), peci_tangan, r_atas=0.155)
pc.scale = (1, 0.82, 1)
pc.data.materials.append(polos("peci_hitam", (26, 24, 26), kuat=0.2))
_garis(pc, 0.008)
ld = _silinder("peci_lapisan", 0.15, 0.004, (0, 0, -0.068), peci_tangan)
ld.scale = (1, 0.82, 1)
ld.data.materials.append(polos("peci_satin", (150, 30, 44), kasar=0.3, kuat=0.3))
# butir keringat (biru muda bergaris)
KERINGAT = []
for i in range(3):
    b = _bola(f"keringat{i}", 0.018, (0, 0, 0), skala=(0.8, 0.8, 1.3))
    b.data.materials.append(polos("keringat", (150, 210, 250), kasar=0.1, kuat=0.45))
    _garis(b, 0.003)
    KERINGAT.append(b)
# garis gerak (debu lari)
DEBU = []
for i in range(5):
    b = _bola(f"debu{i}", 0.06, (0, 0, 0), skala=(1.3, 1, 0.8))
    b.data.materials.append(polos("debu", (226, 210, 186), kuat=0.5))
    DEBU.append(b)

KAM = render.kamera((0, -5, 1.5), (0, 0, 1.5), lensa=35)

SINEMA = os.environ.get("SINEMA", "1") == "1"


def _srgb(r, g, b):
    return D.bahan._srgb((r, g, b))


def sinematik():
    """Tampilan sinematik seperti Render AI: langit lembut berkabut hangat, kabut jarak, pendar cahaya,
    gradasi warna hangat dan vinyet. Semua lewat compositor, tanpa mengubah aset."""
    sc = bpy.context.scene
    vl = sc.view_layers[0]
    vl.use_pass_mist = True
    vl.use_pass_environment = True
    sc.render.film_transparent = True
    sc.render.image_settings.color_mode = "RGB"
    w = sc.world
    w.mist_settings.start = 2.5
    w.mist_settings.depth = 22.0
    w.mist_settings.falloff = "QUADRATIC"
    for n in w.node_tree.nodes:
        if n.type == "VALTORGB":
            el = n.color_ramp.elements
            el[0].color = _srgb(255, 212, 168)
            el[1].position = 0.5
            el[1].color = _srgb(120, 176, 230)
            e = el.new(0.17)
            e.color = _srgb(214, 226, 234)
    sun = bpy.data.lights.get("matahari")
    if sun:
        sun.color = (1.0, 0.66, 0.36)
        sun.energy = float(os.environ.get("SURYA5", "12.0"))
    for n in w.node_tree.nodes:
        if n.type == "BACKGROUND":
            n.inputs["Strength"].default_value = float(os.environ.get("LANGIT5", "0.42"))
    ng = bpy.data.node_groups.new("sinema", "CompositorNodeTree")
    ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    N, L = ng.nodes, ng.links
    rl = N.new("CompositorNodeRLayers")
    mr = N.new("ShaderNodeMapRange")
    mr.inputs["To Max"].default_value = float(os.environ.get("KABUT", "0.3"))
    L.new(rl.outputs["Mist"], mr.inputs["Value"])
    kab = N.new("ShaderNodeMix")
    kab.data_type = "RGBA"
    kali = N.new("ShaderNodeMath")
    kali.operation = "MULTIPLY"
    L.new(mr.outputs["Result"], kali.inputs[0])
    L.new(rl.outputs["Alpha"], kali.inputs[1])
    L.new(kali.outputs[0], kab.inputs["Factor"])
    L.new(rl.outputs["Image"], kab.inputs["A_Color"] if "A_Color" in kab.inputs else kab.inputs[6])
    kab.inputs[7].default_value = (1.0, 0.86, 0.7, 1.0)
    gl = N.new("CompositorNodeGlare")
    try:
        gl.inputs["Type"].default_value = "Fog Glow"
    except Exception:
        pass
    gl.inputs["Threshold"].default_value = 0.75
    gl.inputs["Strength"].default_value = float(os.environ.get("PENDAR", "0.55"))
    ao = N.new("CompositorNodeAlphaOver")
    L.new(rl.outputs["Environment"], ao.inputs["Background"])
    L.new(kab.outputs[2], ao.inputs["Foreground"])
    L.new(ao.outputs[0], gl.inputs["Image"])
    # sinar matahari: berkas cahaya dari bagian terang (langit/matahari) memanjang ke bawah
    sb = N.new("CompositorNodeGlare")
    try:
        sb.inputs["Type"].default_value = "Sun Beams"
    except Exception as e:
        print("sunbeams", e)
    sb.inputs["Threshold"].default_value = 0.6
    sb.inputs["Strength"].default_value = 1.0
    sb.inputs["Sun Position"].default_value = (0.15, 1.05)
    sb.inputs["Size"].default_value = float(os.environ.get("SINAR", "0.45"))
    L.new(rl.outputs["Environment"], sb.inputs["Image"])
    tambah = N.new("ShaderNodeMix")
    tambah.data_type = "RGBA"
    tambah.blend_type = "SCREEN"
    tambah.inputs["Factor"].default_value = float(os.environ.get("SINAR_KUAT", "0.35"))
    L.new(gl.outputs["Image"], tambah.inputs[6])
    L.new(sb.outputs["Glare"], tambah.inputs[7])
    cb = N.new("CompositorNodeColorBalance")
    L.new(tambah.outputs[2], cb.inputs["Image"])
    try:
        cb.inputs[7].default_value = (1.12, 1.0, 0.82, 1.0)   # gain hangat
        cb.inputs[3].default_value = (1.0, 0.98, 1.02, 1.0)  # lift sedikit dingin di bayangan
    except Exception:
        pass
    em = N.new("CompositorNodeEllipseMask")
    em.inputs["Size"].default_value = (0.95, 0.8)
    bl = N.new("CompositorNodeBlur")
    L.new(em.outputs["Mask"], bl.inputs["Image"])
    try:
        bl.inputs["Size"].default_value = (120, 120)
    except Exception:
        pass
    vin = N.new("ShaderNodeMix")
    vin.data_type = "RGBA"
    vin.blend_type = "MULTIPLY"
    vin.inputs["Factor"].default_value = 1.0
    L.new(cb.outputs["Image"], vin.inputs[6])
    mr2 = N.new("ShaderNodeMapRange")
    mr2.inputs["To Min"].default_value = float(os.environ.get("VINYET", "0.62"))
    L.new(bl.outputs["Image"], mr2.inputs["Value"])
    L.new(mr2.outputs["Result"], vin.inputs[7])
    bc = N.new("CompositorNodeBrightContrast")
    L.new(vin.outputs[2], bc.inputs["Image"])
    bc.inputs["Contrast"].default_value = float(os.environ.get("KONTRAS", "8"))
    bc.inputs["Brightness"].default_value = 3.0
    out = N.new("NodeGroupOutput")
    L.new(bc.outputs["Image"], out.inputs[0])
    sc.compositing_node_group = ng
    sc.render.use_compositing = True


if SINEMA:
    sinematik()


def kamera(lok, sasaran, lensa, fokus=None, f_stop=2.8):
    KAM.location = lok
    KAM.rotation_euler = (Vector(sasaran) - Vector(lok)).to_track_quat("-Z", "Y").to_euler()
    KAM.data.lens = lensa
    if fokus is None and SINEMA:
        fokus, f_stop = sasaran, 2.2
    if fokus is not None:
        KAM.data.dof.use_dof = True
        KAM.data.dof.focus_distance = (Vector(fokus) - Vector(lok)).length
        KAM.data.dof.aperture_fstop = f_stop
    else:
        KAM.data.dof.use_dof = False


# ---------------------------------------------------------------- gerak tokoh
def idle(t, f, k, geleng=0.0, angguk=0.0, miring=0.0):
    """Kepala selalu bergerak (goyang kecil) + napas."""
    s = f / FPS + {"darto": 1.0, "dinda": 2.3, "harun": 3.1, "sri": 4.7}[k]
    t.kepala(geleng + 3.0 * math.sin(s * 0.9) + 1.0 * math.sin(s * 2.3), angguk + 1.8 * math.sin(s * 1.3 + 1),
             miring + 1.5 * math.sin(s * 0.7 + 2))
    b = t.bagian["badan"]
    b.scale = (1.0, 1.0, 1.0 + 0.012 * math.sin(s * 1.75))


def kaki(t, ayun=0.0, tekuk=0.0, langkah=0.0):
    """ayun: derajat paha maju/mundur bergantian; tekuk: lutut; langkah: fase (rad)."""
    for sisi, s in (("kiri", 1), ("kanan", -1)):
        p = t.bagian[f"pinggul_{sisi}"]
        a = ayun * math.sin(langkah + (0 if s > 0 else math.pi))
        p.rotation_euler = (math.radians(-a), p.rotation_euler[1], 0)
        l = t.bagian[f"lutut_{sisi}"]
        l.rotation_euler = (math.radians(tekuk * max(0.0, math.sin(langkah + (0 if s > 0 else math.pi) + 1.2))), 0, 0)


def kaki_lurus(t):
    for sisi in ("kiri", "kanan"):
        p = t.bagian[f"pinggul_{sisi}"]
        p.rotation_euler = (0, p.rotation_euler[1], 0)
        t.bagian[f"lutut_{sisi}"].rotation_euler = (0, 0, 0)


def jalan(t, a, b, p, ayun=22, tekuk=30, siklus=3.0, arah=None, lengan_ayun=25):
    pos = lurus(a, b, p)
    d = Vector(b) - Vector(a)
    if arah is None:
        arah = math.degrees(math.atan2(d.x, -d.y))
    fase = p * siklus * 2 * math.pi
    t.taruh(tuple(pos + Vector((0, 0, 0.02 * abs(math.sin(fase))))), arah)
    kaki(t, ayun, tekuk, fase)
    t.lengan("kiri", lengan_ayun * math.sin(fase + math.pi), 10, 20)
    t.lengan("kanan", lengan_ayun * math.sin(fase), 10, 20)


def sembunyi(*ks):
    for k in ks:
        TOKOH[k].taruh(tuple(JAUH + Vector((list(TOKOH).index(k) * 3, 0, 0))), 0)


def taruh_obj(o, lok, rot=(0, 0, 0)):
    o.location = lok
    o.rotation_euler = rot


def di_tangan(t, sisi, o, geser=(0, 0, 0), rot=(0, 0, 0)):
    bpy.context.view_layer.update()
    p = t.bagian[f"telapak_{sisi}"].matrix_world.translation + Vector(geser)
    taruh_obj(o, p, rot)


def keringat(t, f, aktif=True):
    for i, b in enumerate(KERINGAT):
        if not aktif:
            b.location = JAUH
            continue
        bpy.context.view_layer.update()
        kp = t.bagian["kepala"].matrix_world
        jatuh = ((f * 0.012 + i * 0.33) % 1.0)
        sis = (-1, 1, -1)[i]
        b.location = kp @ Vector((sis * t.lk * (0.47 + 0.02 * i), -t.lk * 0.2, t.tk * (1.0 - 0.55 * jatuh)))
        b.scale = (0.7, 0.7, 1.1)


def sembunyi_obj(*os_):
    for o in os_:
        o.location = JAUH + Vector((0, 0, -10))


def debu(pos, f, aktif=True):
    for i, b in enumerate(DEBU):
        if not aktif:
            b.location = JAUH
            continue
        u = ((f * 0.05 + i * 0.2) % 1.0)
        b.location = Vector(pos) + Vector((0.05 * i - 0.1, 0.25 + u * 0.4, 0.04 + u * 0.12))
        s = 0.6 + u * 1.2
        b.scale = (1.3 * s, s, 0.8 * s)


# posisi pokok (gerobak: depan x 0,47, meja z 1,01; etalase y 1,42; termos y 2,55)
POS_DARTO = Vector((0.18, 1.72, 0))
POS_DINDA = Vector((0.28, 2.3, 0))
POS_SRI = Vector((1.3, 1.98, 0))
POS_HARUN = Vector((-0.85, 3.9, 0))
SEPEDA_PARKIR = Vector((-0.95, 0.9, 0))
GELAS_MEJA = Vector((0.6, 2.0, 1.01))


def gelas_terbang(p):
    """Gelas: dari meja naik tinggi berputar, lalu turun ke atas kepala Pak Harun."""
    a = GELAS_MEJA + Vector((-0.1, 0.0, 0.15))
    puncak = Vector((-0.25, 3.0, 3.5))
    b = POS_HARUN + Vector((0.0, -0.1, 2.25))
    if p < 0.5:
        q = p / 0.5
        pos = a.lerp(puncak, 1 - (1 - q) ** 2)
    else:
        q = (p - 0.5) / 0.5
        pos = puncak.lerp(b, q * q)
    return pos, (p * 9.0, p * 5.0, p * 3.0)


def pokok(f):
    D.angin(f, kuat=0.25)
    sri.taruh(tuple(POS_SRI), -90)
    kaki_lurus(sri)
    sri.lengan("kiri", 25, 12, 40)
    sri.lengan("kanan", 25, 12, 40)
    idle(sri, f, "sri")
    wajah("sri", "netral", f)
    darto.taruh(tuple(POS_DARTO), 90)
    kaki_lurus(darto)
    darto.lengan("kiri", 0, 10, 10)
    darto.lengan("kanan", 0, 10, 10)
    idle(darto, f, "darto")
    wajah("darto", "netral", f)
    dinda.taruh(tuple(POS_DINDA), 90)
    kaki_lurus(dinda)
    dinda.lengan("kiri", 0, 12, 10)
    dinda.lengan("kanan", 0, 12, 10)
    idle(dinda, f, "dinda")
    wajah("dinda", "netral", f)
    harun.taruh(tuple(POS_HARUN), 0)
    kaki_lurus(harun)
    harun.lengan("kiri", 45, 12, 75)
    harun.lengan("kanan", 45, 12, 75)
    idle(harun, f, "harun", angguk=12)
    wajah("harun", "baca", f)
    if PECI_KEPALA:
        PECI_KEPALA.hide_render = False
    sembunyi_obj(peci_tangan, ember, kipas)
    keringat(darto, f, False)
    debu((0, 0, 0), f, False)
    taruh_obj(sepeda, tuple(SEPEDA_PARKIR), (0, 0, math.radians(-70)))
    taruh_obj(gelas, tuple(GELAS_MEJA))
    TEH_GELAS.scale = (1.0, 1.0, 1.0)
    di_tangan(harun, "kanan", koran, (-0.1, -0.06, 0.12), (math.radians(-15), 0, 0))
    ek = bpy.data.objects.get("kucing_ekor")
    if ek:
        ek.rotation_euler = (0, 0, 0.4 * math.sin(f / FPS * 1.5))
    DUNIA["kucing"].scale = (1, 1, 1 + 0.03 * math.sin(f / FPS * 2.0))


def sepeda_jalan(y, putar, miring=0.0):
    taruh_obj(sepeda, (-0.15, y, 0), (math.radians(miring), 0, math.radians(-90)))
    bpy.data.objects["sepeda_pos_engkol"].rotation_euler = (0, putar, 0)
    for n in sepeda["roda"]:
        bpy.data.objects[n].rotation_euler = (0, putar * 1.6, 0)
    darto.taruh((-0.15, y + 0.2, 0.335), 0)
    for sisi, s_ in (("kiri", 1), ("kanan", -1)):
        ph = putar + (0 if s_ > 0 else math.pi)
        pp = darto.bagian[f"pinggul_{sisi}"]
        pp.rotation_euler = (math.radians(-62 - 22 * math.sin(ph)), pp.rotation_euler[1], 0)
        darto.bagian[f"lutut_{sisi}"].rotation_euler = (math.radians(62 + 22 * math.sin(ph)), 0, 0)
    darto.lengan("kiri", 58, 16, 20)
    darto.lengan("kanan", 58, 16, 20)


def atur_frame(f):
    k, p, dt = shot_di(f)
    bpy.context.scene.frame_set(f)
    pokok(f)
    K.ramai(f)
    DT.gerak_detail(f)
    if k == "1a":
        # gang dari atas, matahari terik; Mbak Sri mengipas di balik gerobak
        sembunyi("darto", "dinda", "harun")
        sembunyi_obj(sepeda)
        wajah("sri", "lelah", f)
        sri.lengan("kanan", 75 + 20 * math.sin(f * 0.9), 25, 95)
        di_tangan(sri, "kanan", kipas, (0, 0, 0.02), (0, 0, math.radians(90)))
        kamera(lerp((-0.2, -3.8, 3.3), (-0.1, -3.0, 2.9), p), lerp((0.3, 8.0, 3.4), (0.3, 6.0, 2.6), p), 22)
    elif k == "1b":
        sembunyi("darto", "dinda", "harun")
        sembunyi_obj(sepeda)
        wajah("sri", "lelah", f)
        idle(sri, f, "sri", miring=-8, angguk=-6)
        sri.lengan("kanan", 88 + 16 * math.sin(f * 1.1), 25, 105)
        di_tangan(sri, "kanan", kipas, (0, 0, 0.02), (0, math.radians(20), math.radians(90 + 25 * math.sin(f * 1.1))))
        keringat(sri, f, True)
        kamera(lerp((-0.35, 1.45, 1.7), (-0.25, 1.5, 1.68), p), (1.2, 2.05, 1.35), 28)
    elif k == "2a":
        # Pak Darto bersepeda dari ujung gang lalu mengerem di depan gerobak
        sembunyi("dinda", "harun")
        q = min(1.0, p / 0.8)
        y = 7.0 + (1.95 - 7.0) * (1 - (1 - q) ** 2)
        miring = 4 * math.sin(f * 0.25) * (1 - q)
        sepeda_jalan(y, (7.0 - y) * 4.0, miring)
        idle(darto, f, "darto", geleng=-55 * halus((p - 0.7) / 0.25))
        wajah("darto", "haus" if p > 0.7 else "netral", f)
        keringat(darto, f, True)
        kamera(lerp((-1.15, -0.9, 1.35), (-1.1, -0.6, 1.3), p), lerp((0.0, 5.0, 1.2), (0.1, 2.4, 1.15), p), 26)
    elif k == "2b":
        # close-up gelas terakhir di meja; Mbak Sri menunjuk, Pak Darto di latar
        sembunyi("dinda", "harun")
        sepeda_jalan(1.95, 0.0)
        wajah("sri", "tunjuk", f)
        sri.lengan("kanan", 80, -5, 15 + 5 * math.sin(f * 0.6))
        idle(sri, f, "sri", geleng=10, angguk=10)
        wajah("darto", "haus", f)
        kamera(lerp((0.02, 1.45, 1.2), (0.06, 1.5, 1.19), p), (0.8, 2.12, 1.2), 28,
               fokus=GELAS_MEJA + Vector((0, 0, 0.07)), f_stop=2.8)
    elif k == "3a":
        # Dinda berlari dari ujung gang; Pak Darto (sudah turun) di depan
        sembunyi("harun")
        jalan(dinda, (0.0, 11.0, 0), (0.1, 3.2, 0), p, ayun=40, tekuk=60, siklus=7, lengan_ayun=55)
        wajah("dinda", "haus", f)
        debu(dinda.akar.location, f, True)
        wajah("darto", "haus", f)
        idle(darto, f, "darto", geleng=60 * halus(p * 2))
        kamera(lerp((-1.15, 0.4, 1.55), (-1.1, 0.6, 1.5), p), (0.05, 7.0, 0.95), 28)
    elif k == "3b":
        # close-up Dinda terengah menatap gelas
        sembunyi("harun")
        wajah("dinda", "haus", f)
        idle(dinda, f, "dinda", angguk=8 + 6 * math.sin(f * 0.8), geleng=12)
        dinda.bagian["badan"].scale = (1, 1, 1 + 0.035 * math.sin(f * 0.8))
        dinda.lengan("kiri", 10, 30, 70)
        dinda.lengan("kanan", 10, 30, 70)
        keringat(dinda, f, True)
        sembunyi("sri")
        kamera(lerp((1.5, 2.0, 1.27), (1.48, 2.02, 1.26), p), (0.25, 2.15, 1.12), 18,
               fokus=(0.35, 2.3, 1.08), f_stop=2.0)
    elif k == "4a":
        # saling pandang: badan berbalik setengah, kepala menoleh; dilihat dari balik gerobak
        sembunyi("harun", "sri")
        q = halus(p * 2.2)
        darto.taruh(tuple(POS_DARTO), 90 + 25 * q)
        dinda.taruh(tuple(POS_DINDA), 90 - 25 * q)
        idle(darto, f, "darto", geleng=15 * q, angguk=14 * q)
        idle(dinda, f, "dinda", geleng=-15 * q, angguk=-14 * q)
        wajah("darto", "tatap" if q > 0.5 else "haus", f)
        wajah("dinda", "tatap" if q > 0.5 else "haus", f)
        kamera(lerp((1.5, 2.0, 1.75), (1.45, 2.0, 1.73), p), (0.15, 2.0, 1.45), 16,
               fokus=(0.25, 2.0, 1.3), f_stop=5.6)
    elif k == "4b":
        # setinggi meja: dua tangan menyambar gelas dari kiri dan kanan bersamaan
        sembunyi("harun")
        q = halus(p / 0.6)
        darto.lengan("kiri", 10 + 20 * q, 10 + 10 * q, 10 + 65 * q)
        dinda.lengan("kanan", 10 + 120 * q, 10 - 30 * q, 10 + 5 * q)
        idle(darto, f, "darto", angguk=25)
        idle(dinda, f, "dinda", angguk=-15)
        if p > 0.55:
            bpy.context.view_layer.update()
            tg = (darto.bagian["telapak_kiri"].matrix_world.translation + dinda.bagian["telapak_kanan"].matrix_world.translation) / 2
            taruh_obj(gelas, tuple(GELAS_MEJA.lerp(tg + Vector((0, 0, -0.07)), halus((p - 0.55) / 0.3))))
        wajah("darto", "tatap", f)
        wajah("dinda", "tatap", f)
        kamera((1.02, 2.02, 1.22), (0.45, 2.0, 1.12), 26, fokus=GELAS_MEJA + Vector((0, 0, 0.07)), f_stop=4.0)
    elif k == "5a":
        # gelas terlepas: wajah kaget Pak Darto dan Dinda, lalu kamera ikut naik mengejar gelas yang berputar
        sembunyi("harun")
        pos, rot = gelas_terbang(0.5 * (1 - (1 - p) ** 1.15))
        taruh_obj(gelas, tuple(pos), rot)
        loncat = 0.05 * max(0.0, math.sin(math.pi * min(1.0, p / 0.18)))
        darto.taruh(tuple(POS_DARTO + Vector((0, 0, loncat))), 188)
        dinda.taruh(tuple(POS_DINDA + Vector((0, 0, loncat * 1.4))), 200)
        r = halus(p / 0.22)
        darto.lengan("kiri", 20 + 110 * r, 20 + 45 * r, 15 + 20 * (1 - r))
        darto.lengan("kanan", 15 + 45 * r + 8 * math.sin(f * 0.5), 20, 30)
        dinda.lengan("kanan", 20 + 115 * r + 10 * math.sin(f * 0.6), 15 + 40 * r, 10)
        dinda.lengan("kiri", 15 + 55 * r, 25, 40)
        idle(darto, f, "darto", angguk=-30 * halus(p * 3.0), geleng=6 * math.sin(p * 6))
        idle(dinda, f, "dinda", angguk=-32 * halus(p * 3.0), geleng=-8 * math.sin(p * 5))
        wajah("darto", "kaget", f)
        wajah("dinda", "kaget", f)
        wajah("sri", "tunjuk", f)
        ikut = halus((p - 0.25) / 0.45)
        k0, t0 = Vector((-0.45, 4.05, 0.95)), Vector((0.22, 2.05, 1.35))
        k1 = pos + Vector((-0.55 + 0.6 * p, 0.85 - 0.25 * p, -0.35 - 0.3 * p))
        kamera(tuple(k0.lerp(k1, ikut)), tuple(t0.lerp(pos, halus((p - 0.12) / 0.4))), 24)
    elif k == "6a":
        # Pak Harun lewat sambil membaca koran, tak melihat ke atas; gelas turun
        jalan(harun, (-0.85, 6.4, 0), tuple(POS_HARUN), min(1.0, p / 0.85), ayun=16, tekuk=20, siklus=3,
              lengan_ayun=0)
        harun.lengan("kiri", 45, 12, 75)
        harun.lengan("kanan", 45, 12, 75)
        di_tangan(harun, "kanan", koran, (-0.1, -0.06, 0.12), (math.radians(-15), 0, 0))
        idle(harun, f, "harun", angguk=12)
        wajah("harun", "baca", f)
        pos, rot = gelas_terbang(0.5 + 0.3 * p)
        taruh_obj(gelas, tuple(pos), rot)
        sembunyi("darto", "dinda")
        kamera(lerp((-0.5, 1.0, 1.35), (-0.55, 1.25, 1.4), p), (-0.8, 4.6, 1.7), 28)
    elif k == "6b":
        # tangan kiri naik lewat samping, peci dibalik dan diangkat di atas kepala, gelas jatuh tepat ke dalamnya
        if PECI_KEPALA:
            PECI_KEPALA.hide_render = True
        q = halus(p / 0.35)
        harun.lengan("kiri", 45 + 110 * q, -20 * q - 70 * math.sin(math.pi * q), 10 * q + 75 * (1 - q))
        harun.lengan("kanan", 45, 12, 75)
        di_tangan(harun, "kanan", koran, (-0.1, -0.06, 0.12), (math.radians(-15), 0, 0))
        idle(harun, f, "harun", angguk=12 - 30 * halus((p - 0.3) / 0.3))
        wajah("harun", "baca" if p < 0.5 else "kaget", f)
        bpy.context.view_layer.update()
        di_tangan(harun, "kiri", peci_tangan, (0.04 * (1 - q), 0.05, 0.17 * q + 0.02), (math.radians(180 * q), 0, 0))
        mulut_peci = peci_tangan.location + Vector((0, 0, 0.01))
        if p < 0.55:
            pos, rot = gelas_terbang(0.8 + 0.2 * p / 0.55)
            pos = pos.lerp(mulut_peci + Vector((0, 0, 0.3)), halus(p / 0.55))
        else:
            goyang = 0.03 * math.exp(-(p - 0.55) * 10) * math.sin((p - 0.55) * 45)
            pos, rot = mulut_peci + Vector((0, 0, goyang)), (0, 0, 0)
        taruh_obj(gelas, tuple(pos), rot)
        kamera((-0.2, 2.3, 1.45), (-0.78, 3.9, 1.65), 22, fokus=(-0.85, 3.9, 1.7), f_stop=5.6)
    elif k == "7a":
        # Pak Harun menyedot es teh sampai habis; Pak Darto dan Dinda melongo di belakang
        harun.taruh((-0.7, 3.5, 0), 180)
        if PECI_KEPALA:
            PECI_KEPALA.hide_render = True
        harun.lengan("kanan", 95, 25, 55)
        harun.lengan("kiri", 30, 20, 60)
        di_tangan(harun, "kiri", peci_tangan, (0, 0, 0.06), (math.radians(180), 0, 0))
        sembunyi_obj(koran)
        habis = halus((p - 0.05) / 0.7)
        idle(harun, f, "harun", angguk=-14 * (1 - halus((p - 0.78) / 0.15)), geleng=0)
        bpy.context.view_layer.update()
        kp = harun.bagian["kepala"].matrix_world
        mulut = kp @ Vector((0.0, -harun.lk * 0.6, harun.tk * 0.2))
        miring = math.radians(-18 - 22 * habis)
        # ujung sedotan (0,033 ; 0,255 di atas dasar gelas) tepat di mulut selama minum
        ujung = Vector((0.033, 0.0, 0.255))
        from mathutils import Euler
        rot = Euler((miring, 0, math.radians(180)))
        dasar = mulut - rot.to_matrix() @ ujung
        lepas = halus((p - 0.8) / 0.12)
        dasar = dasar.lerp(dasar + Vector((0.05, 0.08, -0.25)), lepas)
        taruh_obj(gelas, tuple(dasar), tuple(rot))
        TEH_GELAS.scale = (1.0, 1.0, max(0.04, 1.0 - habis))
        wajah("harun", "segar" if p > 0.8 else "minum", f)
        darto.taruh((-0.3, 2.3, 0), 170)
        dinda.taruh((0.2, 2.5, 0), 195)
        darto.lengan("kiri", 20 + 140 * halus((p - 0.3) / 0.3), 25, 20)
        darto.lengan("kanan", 20, 15, 20)
        dinda.lengan("kanan", 20 + 60 * halus(p / 0.3), 20, 20 + 30 * math.sin(f * 0.3))
        dinda.lengan("kiri", 10, 15, 15)
        idle(darto, f, "darto", angguk=5, geleng=10 * math.sin(f * 0.12))
        idle(dinda, f, "dinda", angguk=8, miring=8 * math.sin(f * 0.1))
        wajah("darto", "melongo", f)
        wajah("dinda", "melongo", f)
        kamera(lerp((-0.5, 5.7, 1.45), (-0.6, 5.3, 1.5), p), (-0.45, 2.8, 1.25), 24,
               fokus=(-0.7, 3.5, 1.4), f_stop=4.0)
    elif k == "8a":
        # Mbak Sri tertawa terbahak
        sembunyi("harun", "darto", "dinda")
        wajah("sri", "tawa", f)
        sri.taruh(tuple(POS_SRI + Vector((0, 0, 0.015 * abs(math.sin(f * 0.9))))), -90)
        idle(sri, f, "sri", angguk=-12 + 6 * math.sin(f * 0.9), miring=6 * math.sin(f * 0.45))
        sri.lengan("kiri", 40, 30, 110)
        sri.lengan("kanan", 40 + 10 * math.sin(f * 0.9), 30, 100)
        kamera(lerp((-0.1, 1.75, 1.6), (-0.02, 1.8, 1.58), p), (1.2, 2.05, 1.3), 24)
    elif k == "8b":
        # Mbak Sri mengangkat ember es teh; Pak Darto dan Dinda bersorak; kamera mundur
        q = halus(p / 0.45)
        wajah("sri", "tawa", f)
        sri.lengan("kiri", 20 + 150 * q, 5, 20)
        sri.lengan("kanan", 20 + 150 * q, 5, 20)
        bpy.context.view_layer.update()
        tk = (sri.bagian["telapak_kiri"].matrix_world.translation + sri.bagian["telapak_kanan"].matrix_world.translation) / 2
        taruh_obj(ember, tuple(tk + Vector((0, 0, -0.28))))
        s2 = halus((p - 0.35) / 0.2)
        for t, pos, arah, fase in ((darto, Vector((-0.1, 1.3, 0)), -45, 0.0), (dinda, Vector((0.0, 2.8, 0)), -70, 1.2)):
            lon = max(0.0, math.sin(f * 0.35 + fase)) * 0.12 * s2
            t.taruh(tuple(pos + Vector((0, 0, lon))), arah)
            t.lengan("kiri", 160 * s2, 20, 20)
            t.lengan("kanan", 160 * s2, 20, 20)
        wajah("darto", "senang" if s2 > 0.3 else "kaget", f)
        wajah("dinda", "senang" if s2 > 0.3 else "kaget", f)
        harun.taruh((-0.9, 3.4, 0), 120)
        wajah("harun", "segar", f)
        sembunyi_obj(koran)
        kamera(lerp((-1.25, 0.8, 1.7), (-1.3, -1.8, 2.6), p), lerp((0.9, 2.0, 1.55), (0.5, 2.3, 1.4), p), 26)
    bpy.context.view_layer.update()
    K.debu_sinar(f, KAM)
    tebal_garis_kepala()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--awal", type=int, default=1)
    ap.add_argument("--akhir", type=int, default=JUMLAH_FRAME)
    ap.add_argument("--keluar", default="frame")
    ap.add_argument("--diam", default=None)
    a = ap.parse_args(sys.argv[1:])
    if a.diam:
        shot = os.environ.get("SHOT", "1a")
        posisi = float(os.environ.get("POSISI", "0.6"))
        t0, t1 = WAKTU[shot]
        f = int(round((t0 + (t1 - t0) * posisi) * FPS)) + 1
        atur_frame(f)
        render.simpan(a.diam)
        return
    os.makedirs(a.keluar, exist_ok=True)
    sc = bpy.context.scene
    for f in range(a.awal, a.akhir + 1):
        path = os.path.join(a.keluar, f"f_{f:05d}.png")
        if os.path.exists(path):
            continue
        atur_frame(f)
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
