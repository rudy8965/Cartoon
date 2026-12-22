"""Bahan (material) dasar studio. Semua dibuat dari node, tanpa tekstur unduhan."""
from __future__ import annotations

import bpy

_cache: dict[str, bpy.types.Material] = {}


def _srgb(c):
    """Ubah warna 0..255 (sRGB) ke linear 0..1 untuk node Blender."""
    def f(v):
        v = v / 255.0
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return (f(c[0]), f(c[1]), f(c[2]), 1.0)


def warna(nama: str, rgb, kasar: float = 0.65, logam: float = 0.0, emisi: float = 0.0,
          noda: float = 0.0, skala_noda: float = 6.0, kain: bool = False) -> bpy.types.Material:
    """Bahan polos. noda > 0 menambah belang kotor/pudar agar tidak terlihat plastik."""
    kunci = f"{nama}"
    if kunci in _cache:
        return _cache[kunci]
    m = bpy.data.materials.new(nama)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = _srgb(rgb)
    bsdf.inputs["Roughness"].default_value = kasar
    bsdf.inputs["Metallic"].default_value = logam
    if emisi > 0:
        bsdf.inputs["Emission Color"].default_value = _srgb(rgb)
        bsdf.inputs["Emission Strength"].default_value = emisi
    if noda > 0:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = skala_noda
        nz.inputs["Detail"].default_value = 6
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position = 0.35
        ramp.color_ramp.elements[1].position = 0.75
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.blend_type = "MULTIPLY"
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], mix.inputs["Factor"])
        mix.inputs["A"].default_value = _srgb(rgb)
        g = tuple(int(v * (1 - 0.45 * noda)) for v in rgb)
        mix.inputs["B"].default_value = _srgb(g)
        mix.blend_type = "MIX"
        nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    if kain:
        # serat kain + lipatan vertikal halus
        tc2 = nt.nodes.new("ShaderNodeTexCoord")
        wv = nt.nodes.new("ShaderNodeTexNoise")   # kerutan kain lembut
        wv.inputs["Scale"].default_value = 3.0
        wv.inputs["Detail"].default_value = 4
        wv.inputs["Distortion"].default_value = 0.6
        mpk = nt.nodes.new("ShaderNodeMapping")
        mpk.inputs["Scale"].default_value = (2.0, 2.0, 0.8)
        nt.links.new(tc2.outputs["Object"], mpk.inputs["Vector"])
        nt.links.new(mpk.outputs["Vector"], wv.inputs["Vector"])
        sr = nt.nodes.new("ShaderNodeTexNoise")
        sr.inputs["Scale"].default_value = 320
        nt.links.new(tc2.outputs["Object"], sr.inputs["Vector"])
        gab = nt.nodes.new("ShaderNodeMath")
        gab.operation = "MULTIPLY_ADD"
        gab.inputs[1].default_value = 0.15
        nt.links.new(sr.outputs["Fac"], gab.inputs[0])
        nt.links.new(wv.outputs["Fac"], gab.inputs[2])
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = 0.14
        bp.inputs["Distance"].default_value = 0.02
        nt.links.new(gab.outputs[0], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
        bsdf.inputs["Sheen Weight"].default_value = 0.4
    _cache[kunci] = m
    return m


def garis_tepi(tebal_warna=(24, 16, 14)) -> bpy.types.Material:
    """Bahan untuk 'kulit terbalik' (inverted hull): hanya tampak di tepi siluet."""
    if "garis_tepi" in _cache:
        return _cache["garis_tepi"]
    m = bpy.data.materials.new("garis_tepi")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = _srgb(tebal_warna)
    em.inputs["Strength"].default_value = 1.0
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    # Transparan untuk sisi dekat (backfacing) DAN untuk semua sinar selain sinar kamera,
    # supaya kulit terbalik tidak menghalangi cahaya/bayangan objek di dalamnya.
    lp = nt.nodes.new("ShaderNodeLightPath")
    tidak_kam = nt.nodes.new("ShaderNodeMath")
    tidak_kam.operation = "SUBTRACT"
    tidak_kam.inputs[0].default_value = 1.0
    nt.links.new(lp.outputs["Is Camera Ray"], tidak_kam.inputs[1])
    maks = nt.nodes.new("ShaderNodeMath")
    maks.operation = "MAXIMUM"
    nt.links.new(geo.outputs["Backfacing"], maks.inputs[0])
    nt.links.new(tidak_kam.outputs[0], maks.inputs[1])
    nt.links.new(maks.outputs[0], mix.inputs["Fac"])
    nt.links.new(em.outputs["Emission"], mix.inputs[1])
    nt.links.new(tr.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    _cache["garis_tepi"] = m
    return m


def beri_garis_tepi(obj: bpy.types.Object, tebal: float = 0.012):
    """Tambahkan garis tepi gelap seperti gambar tangan di sekeliling objek."""
    import os
    if os.environ.get("TANPA_GARIS"):
        return None
    mat = garis_tepi()
    if mat.name not in [s.material.name for s in obj.material_slots if s.material]:
        obj.data.materials.append(mat)
    idx = len(obj.data.materials) - 1
    mod = obj.modifiers.new("garis_tepi", "SOLIDIFY")
    mod.thickness = -tebal
    mod.offset = -1.0
    mod.use_flip_normals = True
    mod.use_rim = False
    mod.material_offset = idx
    mod.material_offset_rim = idx
    return mod


def langit_senja(atas=(52, 44, 110), tengah=(150, 82, 132), bawah=(255, 150, 84), kuat=1.0):
    """Langit gradasi senja (ungu di atas, jingga di cakrawala) dengan awan dari noise."""
    w = bpy.context.scene.world or bpy.data.worlds.new("dunia")
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    cr = ramp.color_ramp
    cr.elements[0].position = 0.0
    cr.elements[0].color = _srgb(bawah)
    cr.elements[1].position = 0.55
    cr.elements[1].color = _srgb(atas)
    e = cr.elements.new(0.16)
    e.color = _srgb(tengah)
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    # Z arah pandang: 0 = cakrawala
    nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    # awan
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 3.0
    nz.inputs["Detail"].default_value = 8
    nz.inputs["Roughness"].default_value = 0.6
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.0, 1.0, 4.0)
    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    awan_r = nt.nodes.new("ShaderNodeValToRGB")
    awan_r.color_ramp.elements[0].position = 0.5
    awan_r.color_ramp.elements[1].position = 0.68
    nt.links.new(nz.outputs["Fac"], awan_r.inputs["Fac"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["B"].default_value = _srgb((255, 150, 96))
    nt.links.new(awan_r.outputs["Color"], mix.inputs["Factor"])
    nt.links.new(ramp.outputs["Color"], mix.inputs["A"])
    nt.links.new(mix.outputs["Result"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = kuat
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    return w


def dinding_plester(nama, rgb, kelupas=0.35, skala=1.0):
    """Dinding plester bercat pudar yang mengelupas memperlihatkan bata, kotor di bagian bawah."""
    if nama in _cache:
        return _cache[nama]
    m = bpy.data.materials.new(nama)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = 0.92
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    # bata
    bata = nt.nodes.new("ShaderNodeTexBrick")
    bata.inputs["Scale"].default_value = 3.2 * skala
    bata.inputs["Color1"].default_value = _srgb((168, 82, 58))
    bata.inputs["Color2"].default_value = _srgb((130, 62, 46))
    bata.inputs["Mortar"].default_value = _srgb((170, 160, 140))
    bata.inputs["Mortar Size"].default_value = 0.02
    nt.links.new(tc.outputs["Object"], bata.inputs["Vector"])
    # topeng kelupas
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 1.3 * skala
    nz.inputs["Detail"].default_value = 10
    nz.inputs["Roughness"].default_value = 0.65
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    tp = nt.nodes.new("ShaderNodeMapRange")
    tp.inputs["From Min"].default_value = 0.62 - 0.2 * kelupas
    tp.inputs["From Max"].default_value = 0.64 - 0.2 * kelupas
    nt.links.new(nz.outputs["Fac"], tp.inputs["Value"])
    # cat + noda
    nz2 = nt.nodes.new("ShaderNodeTexNoise")
    nz2.inputs["Scale"].default_value = 4.0
    nz2.inputs["Detail"].default_value = 8
    nt.links.new(tc.outputs["Object"], nz2.inputs["Vector"])
    cat = nt.nodes.new("ShaderNodeMix")
    cat.data_type = "RGBA"
    cat.inputs["A"].default_value = _srgb(rgb)
    cat.inputs["B"].default_value = _srgb(tuple(int(c * 0.7) for c in rgb))
    nt.links.new(nz2.outputs["Fac"], cat.inputs["Factor"])
    # kotor di bawah (cipratan hujan) : faktor dari ketinggian
    tinggi = nt.nodes.new("ShaderNodeMapRange")
    tinggi.inputs["From Min"].default_value = -1.6
    tinggi.inputs["From Max"].default_value = -0.6
    tinggi.inputs["To Min"].default_value = 0.65
    tinggi.inputs["To Max"].default_value = 0.0
    nt.links.new(sep.outputs["Z"], tinggi.inputs["Value"])
    kotor = nt.nodes.new("ShaderNodeMix")
    kotor.data_type = "RGBA"
    kotor.inputs["B"].default_value = _srgb((70, 62, 52))
    nt.links.new(tinggi.outputs["Result"], kotor.inputs["Factor"])
    nt.links.new(cat.outputs["Result"], kotor.inputs["A"])
    akhir = nt.nodes.new("ShaderNodeMix")
    akhir.data_type = "RGBA"
    nt.links.new(tp.outputs["Result"], akhir.inputs["Factor"])
    nt.links.new(kotor.outputs["Result"], akhir.inputs["A"])
    nt.links.new(bata.outputs["Color"], akhir.inputs["B"])
    nt.links.new(akhir.outputs["Result"], bsdf.inputs["Base Color"])
    # tonjolan: bata lebih dalam dari plester, nat lebih dalam lagi
    tinggi_b = nt.nodes.new("ShaderNodeMath")
    tinggi_b.operation = "MULTIPLY"
    nt.links.new(bata.outputs["Fac"], tinggi_b.inputs[0])
    nt.links.new(tp.outputs["Result"], tinggi_b.inputs[1])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.5
    bump.inputs["Distance"].default_value = 0.02
    gab = nt.nodes.new("ShaderNodeMath")
    gab.operation = "SUBTRACT"
    gab.inputs[0].default_value = 1.0
    nt.links.new(tp.outputs["Result"], gab.inputs[1])
    tot = nt.nodes.new("ShaderNodeMath")
    tot.operation = "ADD"
    nt.links.new(gab.outputs[0], tot.inputs[0])
    nt.links.new(tinggi_b.outputs[0], tot.inputs[1])
    nt.links.new(tot.outputs[0], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    _cache[nama] = m
    return m


def papan_kayu(nama, rgb, lebar_papan=0.14, arah="Z"):
    """Kayu papan berserat dengan sambungan antar papan."""
    if nama in _cache:
        return _cache[nama]
    m = bpy.data.materials.new(nama)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = 0.78
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    if arah == "Z":
        mp.inputs["Rotation"].default_value = (0, 1.5708, 0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    serat = nt.nodes.new("ShaderNodeTexWave")
    serat.wave_type = "BANDS"
    serat.inputs["Scale"].default_value = 3
    serat.inputs["Distortion"].default_value = 9
    serat.inputs["Detail"].default_value = 6
    serat.inputs["Detail Scale"].default_value = 2
    nt.links.new(mp.outputs["Vector"], serat.inputs["Vector"])
    sam = nt.nodes.new("ShaderNodeTexBrick")
    sam.offset = 0.0
    sam.inputs["Scale"].default_value = 1.0 / lebar_papan / 2
    sam.inputs["Mortar Size"].default_value = 0.008
    sam.inputs["Row Height"].default_value = 1.0
    sam.inputs["Brick Width"].default_value = 6.0
    nt.links.new(mp.outputs["Vector"], sam.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = _srgb(rgb)
    mix.inputs["B"].default_value = _srgb(tuple(int(c * 0.62) for c in rgb))
    nt.links.new(serat.outputs["Fac"], mix.inputs["Factor"])
    gelap = nt.nodes.new("ShaderNodeMix")
    gelap.data_type = "RGBA"
    gelap.blend_type = "MULTIPLY"
    gelap.inputs["Factor"].default_value = 1.0
    nt.links.new(mix.outputs["Result"], gelap.inputs["A"])
    nt.links.new(sam.outputs["Fac"], gelap.inputs["B"])
    inv = nt.nodes.new("ShaderNodeInvert")
    nt.links.new(sam.outputs["Fac"], inv.inputs["Color"])
    r2 = nt.nodes.new("ShaderNodeMix")
    r2.data_type = "RGBA"
    r2.inputs["B"].default_value = _srgb((30, 20, 14))
    nt.links.new(inv.outputs["Color"], r2.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], r2.inputs["A"])
    nt.links.new(r2.outputs["Result"], bsdf.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.35
    nt.links.new(serat.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    _cache[nama] = m
    return m


def logam_karat(nama, rgb=(70, 110, 140), karat=0.55):
    """Logam bercat (drum, seng) dengan karat jingga yang menyebar."""
    if nama in _cache:
        return _cache[nama]
    m = bpy.data.materials.new(nama)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 3.5
    nz.inputs["Detail"].default_value = 12
    nz.inputs["Roughness"].default_value = 0.7
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    tp = nt.nodes.new("ShaderNodeMapRange")
    tp.inputs["From Min"].default_value = 0.66 - 0.25 * karat
    tp.inputs["From Max"].default_value = 0.7 - 0.25 * karat
    nt.links.new(nz.outputs["Fac"], tp.inputs["Value"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = _srgb(rgb)
    mix.inputs["B"].default_value = _srgb((150, 70, 32))
    nt.links.new(tp.outputs["Result"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    kas = nt.nodes.new("ShaderNodeMapRange")
    kas.inputs["To Min"].default_value = 0.35
    kas.inputs["To Max"].default_value = 0.9
    nt.links.new(tp.outputs["Result"], kas.inputs["Value"])
    nt.links.new(kas.outputs["Result"], bsdf.inputs["Roughness"])
    bsdf.inputs["Metallic"].default_value = 0.4
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.3
    nt.links.new(tp.outputs["Result"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    _cache[nama] = m
    return m


def kabut(ukuran, pusat, kerapatan=0.012, warna_kabut=(255, 214, 180), anisotropi=0.45):
    """Kabut tipis senja dalam kotak (cahaya matahari tampak sebagai berkas di udara)."""
    import bmesh
    me = bpy.data.meshes.new("kabut")
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=ukuran, verts=bm.verts)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("kabut", me)
    bpy.context.scene.collection.objects.link(o)
    o.location = pusat
    m = bpy.data.materials.new("kabut")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    v = nt.nodes.new("ShaderNodeVolumePrincipled")
    v.inputs["Density"].default_value = kerapatan
    v.inputs["Color"].default_value = _srgb(warna_kabut)
    v.inputs["Anisotropy"].default_value = anisotropi
    nt.links.new(v.outputs["Volume"], out.inputs["Volume"])
    o.data.materials.append(m)
    o.visible_shadow = False
    return o
