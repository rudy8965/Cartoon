"""Rakit video: frame PNG + subtitle + suara latar + voice-over -> MP4 1080x1920 30 fps.

Isi folder video (video/<nama>/):
  vo.mp3 atau vo.wav         voice-over (opsional)
  suara_latar.wav            suara latar yang sudah disinkronkan (opsional, dibuat suara.py)
  subtitle.json              [{"mulai": detik, "akhir": detik, "teks": "kalimat utuh"}, ...] (opsional)
  sampul.png                 thumbnail ilustrasi khusus (opsional, ikut disalin ke hasil)

Subtitle digambar langsung ke frame: kalimat utuh, paling banyak 2 baris, di area aman.
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import shutil
import subprocess
import textwrap

from PIL import Image, ImageDraw, ImageFont

FPS = 30
FONT = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    os.path.join(os.path.dirname(__file__), "..", "aset", "font", "SpecialElite-Regular.ttf"),
]


def _font(ukuran):
    for p in FONT:
        if os.path.exists(p):
            return ImageFont.truetype(p, ukuran)
    return ImageFont.load_default()


def tulis_subtitle(img: Image.Image, teks: str):
    d = ImageDraw.Draw(img)
    f = _font(52)
    baris = textwrap.wrap(teks, width=30)[:2]
    y = int(img.height * 0.74)
    for b in baris:
        w = d.textlength(b, font=f)
        x = (img.width - w) / 2
        d.text((x, y), b, font=f, fill=(255, 255, 255), stroke_width=6, stroke_fill=(20, 14, 12))
        y += 66
    return img


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", required=True)
    ap.add_argument("--frame", required=True)
    ap.add_argument("--keluar", required=True)
    a = ap.parse_args()
    os.makedirs(a.keluar, exist_ok=True)
    nama = os.path.basename(os.path.normpath(a.video))
    frame = sorted(glob.glob(os.path.join(a.frame, "f_*.png")))
    if not frame:
        raise SystemExit("Tidak ada frame")
    sub_path = os.path.join(a.video, "subtitle.json")
    subs = json.load(open(sub_path)) if os.path.exists(sub_path) else []
    if subs:
        tmp = os.path.join(os.path.dirname(os.path.abspath(a.keluar)), "_sub_" + nama)   # di luar folder hasil
        os.makedirs(tmp, exist_ok=True)
        for p in frame:
            n = int(os.path.basename(p)[2:7])
            t = (n - 1) / FPS
            img = Image.open(p).convert("RGB")
            for s in subs:
                if s["mulai"] <= t < s["akhir"]:
                    tulis_subtitle(img, s["teks"])
                    break
            img.save(os.path.join(tmp, os.path.basename(p)))
        sumber = tmp
    else:
        sumber = a.frame
    awal = int(os.path.basename(frame[0])[2:7])
    cmd = ["ffmpeg", "-y", "-framerate", str(FPS), "-start_number", str(awal),
           "-i", os.path.join(sumber, "f_%05d.png")]
    audio = [p for p in (os.path.join(a.video, "vo.mp3"), os.path.join(a.video, "vo.wav"),
                         os.path.join(a.video, "suara_latar.wav")) if os.path.exists(p)]
    for p in audio:
        cmd += ["-i", p]
    if len(audio) == 2:
        cmd += ["-filter_complex", "[1:a][2:a]amix=inputs=2:duration=first:normalize=0[a]", "-map", "0:v", "-map", "[a]"]
    elif len(audio) == 1:
        cmd += ["-map", "0:v", "-map", "1:a"]
    cmd += ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", "-preset", "slow",
            "-c:a", "aac", "-b:a", "192k", "-shortest", os.path.join(a.keluar, f"{nama}.mp4")]
    subprocess.run(cmd, check=True)
    sampul = os.path.join(a.video, "sampul.png")
    if os.path.exists(sampul):
        shutil.copy(sampul, os.path.join(a.keluar, f"{nama}-sampul.png"))


if __name__ == "__main__":
    main()
