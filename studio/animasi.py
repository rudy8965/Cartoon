"""Gerak per frame untuk video.

Setiap video menulis satu fungsi `atur_frame(f)` yang memasang posisi tokoh, kamera,
pose dan ekspresi untuk frame f, lalu `render_rentang()` merender frame demi frame.
Modul ini memberi gerak dasar yang selalu ada supaya gambar tidak pernah kaku:

- napas: badan mengembang-mengempis halus
- kepala: goyang kecil terus-menerus di semua tokoh (ditambah ke arah kepala adegan)
- kedip: kelopak menutup 3 frame setiap 2,5-4,5 detik, acak per tokoh
- angin: kain jemuran, daun pot, rambut/kerudung bergoyang sesuai kekuatan angin
  (0.2 = santai, 1.0 = angin kencang; pakai kencang hanya kalau narasi menyebutnya)
"""
from __future__ import annotations

import math
import os
import random

import bpy

from .wajah import EKSPRESI, Ekspresi


def halus(t: float) -> float:
    """Kurva ease-in-out 0..1."""
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def antara(a, b, t):
    t = halus(t)
    if isinstance(a, (tuple, list)):
        return tuple(x + (y - x) * t for x, y in zip(a, b))
    return a + (b - a) * t


def kunci(daftar, f):
    """Nilai dari daftar kunci [(frame, nilai), ...] pada frame f (interpolasi halus)."""
    if f <= daftar[0][0]:
        return daftar[0][1]
    for (f0, v0), (f1, v1) in zip(daftar, daftar[1:]):
        if f0 <= f <= f1:
            return antara(v0, v1, (f - f0) / max(1, f1 - f0))
    return daftar[-1][1]


class Hidup:
    """Gerak dasar satu tokoh. Panggil `terapkan(f, geleng, angguk, miring, ekspresi)` tiap frame."""

    def __init__(self, tokoh, fps=30, seed=None):
        self.t = tokoh
        self.fps = fps
        rnd = random.Random(seed if seed is not None else hash(tokoh.nama) & 0xffff)
        self.fase = rnd.uniform(0, 10)
        self.kedip = []
        f = rnd.randint(10, 60)
        while f < 30 * 60 * 10:
            self.kedip.append(f)
            f += rnd.randint(int(2.5 * fps), int(4.5 * fps))
        self._skala_badan = tuple(tokoh.badan.scale)

    def menutup(self, f):
        for k in self.kedip:
            if k <= f < k + 3:
                return [0.5, 0.0, 0.5][f - k]
            if k > f:
                break
        return None

    def terapkan(self, f, geleng=0.0, angguk=0.0, miring=0.0, ekspresi="netral", bicara=0.0):
        s = (f / self.fps) + self.fase
        g = geleng + 2.2 * math.sin(s * 0.9) + 0.8 * math.sin(s * 2.3)
        a = angguk + 1.4 * math.sin(s * 1.3 + 1.0)
        m = miring + 1.0 * math.sin(s * 0.7 + 2.0)
        self.t.kepala(g, a, m)
        napas = 1.0 + 0.012 * math.sin(s * 2 * math.pi / 3.6)
        sx, sy, sz = self._skala_badan
        self.t.badan.scale = (sx * (2 - napas) ** 0.3, sy, sz * napas)
        e = EKSPRESI[ekspresi] if isinstance(ekspresi, str) else ekspresi
        e = Ekspresi(**{k: getattr(e, k) for k in e.__dataclass_fields__})
        tutup = self.menutup(f)
        if tutup is not None:
            e.buka_mata = min(e.buka_mata, tutup)
        if bicara > 0:
            # mulut membuka-menutup mengikuti suku kata (dari sinkron VO bila ada)
            e.buka_mulut = max(e.buka_mulut, bicara)
        self.t.wajah(e)


def angin(f, kuat=0.2, fps=30):
    """Goyangkan semua kain, daun dan kerudung di adegan. kuat 0.2 = santai, 1.0 = kencang."""
    s = f / fps
    for o in bpy.data.objects:
        n = o.name
        if n.startswith("pakaian") and o.parent is None:
            dasar = o.get("rot_dasar")
            if dasar is None:
                o["rot_dasar"] = tuple(o.rotation_euler)
                dasar = o["rot_dasar"]
            fase = (hash(n) % 100) / 15.0
            o.rotation_euler = (dasar[0] + kuat * 0.35 * math.sin(s * (1.4 + kuat) + fase),
                                dasar[1] + kuat * 0.08 * math.sin(s * 2.1 + fase),
                                dasar[2] + kuat * 0.1 * math.sin(s * 1.1 + fase))
        elif "_daun" in n and n.startswith("pot"):
            dasar = o.get("rot_dasar")
            if dasar is None:
                o["rot_dasar"] = tuple(o.rotation_euler)
                dasar = o["rot_dasar"]
            fase = (hash(n) % 100) / 15.0
            o.rotation_euler = (dasar[0] + kuat * 0.18 * math.sin(s * 2.0 + fase), dasar[1], dasar[2])
        elif n.endswith("_juntai") or n.endswith("_kerudung"):
            dasar = o.get("rot_dasar")
            if dasar is None:
                o["rot_dasar"] = tuple(o.rotation_euler)
                dasar = o["rot_dasar"]
            o.rotation_euler = (dasar[0] + kuat * 0.03 * math.sin(s * 2.4), dasar[1], dasar[2])
        elif n.startswith("sangkar") and o.parent is None and o.type == "EMPTY":
            dasar = o.get("rot_dasar")
            if dasar is None:
                o["rot_dasar"] = tuple(o.rotation_euler)
                dasar = o["rot_dasar"]
            o.rotation_euler = (dasar[0], dasar[1] + kuat * 0.06 * math.sin(s * 1.2), dasar[2])


def render_rentang(atur_frame, awal: int, akhir: int, folder: str):
    """Render frame awal..akhir (inklusif) ke folder/f_00001.png. Frame yang sudah ada dilewati."""
    os.makedirs(folder, exist_ok=True)
    sc = bpy.context.scene
    for f in range(awal, akhir + 1):
        path = os.path.join(folder, f"f_{f:05d}.png")
        if os.path.exists(path):
            continue
        sc.frame_set(f)
        atur_frame(f)
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
