"""Pengaturan render bersama: Cycles, 16 sampel, 1080x1920, 30 fps, AgX."""
from __future__ import annotations

import os

import bpy


def kosongkan():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    from . import bahan
    bahan._cache.clear()


def atur(lebar=1080, tinggi=1920, sampel=16, persen=100, fps=30):
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.device = "CPU"
    s.cycles.samples = sampel
    s.cycles.use_denoising = True
    s.cycles.denoiser = "OPENIMAGEDENOISE"
    s.cycles.max_bounces = 6
    s.cycles.transparent_max_bounces = 16
    s.cycles.blur_glossy = 1.0
    s.cycles.caustics_reflective = False
    s.cycles.caustics_refractive = False
    s.render.resolution_x = lebar
    s.render.resolution_y = tinggi
    s.render.resolution_percentage = persen
    s.render.fps = fps
    s.view_settings.view_transform = os.environ.get("TAMPILAN", "Standard")
    try:
        s.view_settings.look = os.environ.get("LOOK", "None")
    except TypeError:
        pass
    s.render.image_settings.file_format = "PNG"
    s.render.film_transparent = False
    return s


def kamera(lokasi, sasaran, lensa=35, fokus=None, f_stop=2.8, nama="kamera"):
    from mathutils import Vector
    cam = bpy.data.cameras.new(nama)
    cam.lens = lensa
    cam.sensor_width = 36
    cam.sensor_fit = "VERTICAL"
    o = bpy.data.objects.new(nama, cam)
    bpy.context.scene.collection.objects.link(o)
    o.location = lokasi
    arah = Vector(sasaran) - Vector(lokasi)
    o.rotation_euler = arah.to_track_quat("-Z", "Y").to_euler()
    if fokus is not None:
        cam.dof.use_dof = True
        cam.dof.focus_distance = fokus if isinstance(fokus, (int, float)) else (Vector(fokus) - Vector(lokasi)).length
        cam.dof.aperture_fstop = f_stop
    bpy.context.scene.camera = o
    return o


def simpan(path):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    s = bpy.context.scene
    s.render.filepath = os.path.abspath(path)
    bpy.ops.render.render(write_still=True)
    return path
