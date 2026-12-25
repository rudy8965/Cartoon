"""Empat tokoh baru untuk video "Es Teh Gelas Terakhir".

Tokoh baru (bukan tokoh koleksi): resep sendiri, dibangun dengan pembuat koleksi
(gaya kepala yang disetujui: lebih lebar dari tinggi, garis tebal sampai dagu, telinga abu).
"""
PUTIH = (248, 247, 242)

RESEP = {
    # Pak Pos: jangkung kurus, kemeja putih + rompi oranye, topi biru tua, kumis tebal, handuk leher
    "pak_darto": dict(
        label="Pak Darto (pak pos)",
        tipe="kurus", lebar_badan=0.38, tinggi_badan=0.8, panjang_kaki=0.64,
        lebar_kepala=0.43, tinggi_kepala=0.84, bentuk_kepala=2.1,
        baju=PUTIH, celana=(40, 52, 86), batas=0.3, sabuk=(70, 46, 30),
        wilayah=[("rompi", 0.24, 0.32, 0.96, (236, 112, 28)), ("pita", 0.5, 0.54, (248, 214, 70)),
                 ("saku", -0.72, -0.34, 0.6, 0.72, (220, 98, 22), (40, 60, 150)), ("papan_nama", 0.46, 0.74)],
        topi="topi_lidah", warna_topi=(36, 48, 90), logo_topi=(240, 140, 40),
        aksesori=[("handuk", (244, 240, 226)), ("tas_selempang", (186, 74, 30))],
        muka=dict(kumis="tebal", usia=0.45, alis="tebal", mata="kelopak", mulut="datar"),
        pose={"kanan": (10, 12, 20), "kiri": (10, 12, 20)},
        sepatu=(28, 26, 26)),
    # Dinda: siswi SD kecil, kuncir dua pita merah, rok merah, tas punggung merah muda
    "dinda": dict(
        label="Dinda (siswi SD)", anak=True,
        tipe="kurus", lebar_badan=0.34, tinggi_badan=0.46, panjang_kaki=0.4,
        lebar_kepala=0.42, tinggi_kepala=0.82, bentuk_kepala=2.0,
        baju=PUTIH, celana=(196, 40, 46), batas=0.34,
        wilayah=[("kerah", 0.4, 0.14, (236, 236, 232)), ("papan_nama", -0.42, 0.72),
                 ("bulat", 0.42, 0.74, 0.06, (196, 40, 46))],
        aksesori=[("rok", (196, 40, 46)), ("tas_punggung", (236, 120, 160))],
        rambut="kuncir", warna_rambut=(28, 22, 20), warna_pita=(220, 40, 50),
        muka=dict(bulu_mata=True, mata="bulat", mulut="o", pipi=True),
        pose={"kanan": (0, 14, 12), "kiri": (0, 14, 12)},
        sepatu=(28, 26, 26)),
    # Pak Harun (Pak RT): badan kotak, baju koko putih, sarung kotak hijau, peci, janggut dan kumis uban
    "pak_harun": dict(
        label="Pak Harun (pak RT)",
        tipe="kotak", lebar_badan=0.5, tinggi_badan=0.7, panjang_kaki=0.46,
        lebar_kepala=0.46, tinggi_kepala=0.82, bentuk_kepala=2.25,
        baju=(240, 236, 222), celana=(46, 110, 86), motif_celana=("kotak", (24, 70, 52), 6.0), batas=0.44,
        wilayah=[("kancing", 0.5, 0.94, 4, (200, 170, 90)), ("kerah", 0.36, 0.1, (226, 220, 204)),
                 ("saku", 0.3, 0.7, 0.66, 0.78, (228, 222, 206), (40, 40, 44))],
        topi="peci", warna_topi=(26, 24, 26),
        muka=dict(usia=0.65, janggut="dagu", kumis="uban", uban=True, kacamata="bulat", alis="tebal",
                  mata="kelopak", mulut="datar"),
        pose={"kanan": (30, 10, 60), "kiri": (30, 10, 60)},
        alas_kaki="sandal", sepatu=(90, 62, 40)),
    # Mbak Sri: penjual es teh, badan pir, kerudung merah muda, baju kuning bertitik, celemek putih, rok biru
    "mbak_sri": dict(
        label="Mbak Sri (penjual es teh)",
        tipe="pir", lebar_badan=0.46, tinggi_badan=0.62, panjang_kaki=0.46,
        lebar_kepala=0.42, tinggi_kepala=0.84, bentuk_kepala=2.1,
        baju=(250, 196, 66), motif=("titik", (240, 120, 40), 9.0), celana=(56, 90, 150), batas=0.36,
        wilayah=[("depan", 0.62, 0.08, 0.66, (246, 244, 236)), ("pita", 0.64, 0.68, (246, 244, 236)),
                 ("saku", -0.36, 0.36, 0.24, 0.38, (232, 230, 220), (220, 60, 70))],
        aksesori=[("rok", (56, 90, 150))],
        topi="kerudung", warna_topi=(236, 130, 160),
        muka=dict(bulu_mata=True, mata="senyum", mulut="lebar", pipi=True),
        pose={"kanan": (20, 12, 40), "kiri": (20, 12, 40)},
        alas_kaki="sandal", sepatu=(220, 90, 110)),
}
URUTAN = list(RESEP)


def rapikan(t):
    """Penyesuaian setelah dibangun (khusus tokoh baru ini, tanpa mengubah pembuat):
    kerudung Mbak Sri: kain bawah yang tebal di dagu diganti selendang tipis di belakang dagu,
    supaya garis dagu tetap terlihat utuh."""
    # kepala lebih tebal ke belakang supaya tetap bulat seperti bola saat menoleh (bukan cakram pipih)
    t.bagian["kepala"].scale = (1.0, 1.2, 1.0)
    if t.nama != "mbak_sri":
        return
    import bpy
    from studio.koleksi.pembuat import _putar, _bahan, _garis, polos
    o = bpy.data.objects.get("mbak_sri_kerudung_bawah")
    if o is None:
        return
    o.hide_render = True
    o.hide_viewport = True
    L, T = t.lb / 2, t.tb
    rx = t.lk / 2
    kain = _putar("mbak_sri_selendang", [(rx * 0.78, T * 1.02), (L * 1.02, T * 0.9), (L * 1.08, T * 0.8),
                                         (L * 0.96, T * 0.78), (0, T * 0.78)], seg=48, kedalaman=0.8,
                  induk=t.bagian["badan"])
    kain.location = (0, 0.035, 0)
    _bahan(kain, o.data.materials[0])
    _garis(kain, 0.011)
