"""Suara latar "Ayam Jago Pak Sobri", dibuat dari kode (numpy) saat perakitan di GitHub.

Semua bunyi disintesis, sinkron dengan waktu shot di waktu_shot.json:
- fajar (1a, 1b, 7a, 7b): kicau burung pagi, angin pelan; kokok Si Jago (1b) dan kokok Pak Sobri (7a)
- siang (2a, 3a, 3b, 4a-4c): tonggeret di kejauhan, angin pelan; 2a sengaja sepi (si jago tak bersuara)
- kamar (2b): dengkur Pak Sobri + detak jam beker
- 3a: roda gerobak berderit; 3b: wus lewat
- 4b: tetes air bergema di sumur; 4c: genteng bergeser
- warung (5a-6a): siaran bola di TV (riuh penonton + komentator samar), 5b dengkur kecil ayam,
  6a sorak gol di TV lalu tepukan dahi
- 7b: sengatan kaget lucu
Tidak ada bunyi api.

python -I video/ayam_jago/suara.py   -> video/ayam_jago/suara_latar.wav
"""
import json
import math
import os
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SR = 44100
DUR = 30.5
W = json.load(open(os.path.join(HERE, "waktu_shot.json")))
rng = np.random.default_rng(7)
N = int(DUR * SR)
out = np.zeros(N)


def t_arr(d):
    return np.arange(int(d * SR)) / SR


def taruh(sinyal, mulai, gain=1.0):
    a = int(mulai * SR)
    b = min(N, a + len(sinyal))
    if a < N and b > a:
        out[a:b] += sinyal[: b - a] * gain


def lowpass(x, fc):
    a = math.exp(-2 * math.pi * fc / SR)
    y = np.empty_like(x)
    acc = 0.0
    for i in range(len(x)):
        acc = (1 - a) * x[i] + a * acc
        y[i] = acc
    return y


def lp_cepat(x, fc):
    # dua kali low-pass orde satu lewat filter rekursif tervektor (lfilter manual per blok)
    k = max(1, int(SR / fc / 2))
    ker = np.ones(k) / k
    return np.convolve(np.convolve(x, ker, "same"), ker, "same")


def bandpass(x, lo, hi):
    return lp_cepat(x, hi) - lp_cepat(x, lo)


def amplop(n, serang=0.01, lepas=0.05):
    e = np.ones(n)
    a = max(1, int(serang * SR))
    r = max(1, int(lepas * SR))
    e[:a] = np.linspace(0, 1, a)
    e[-r:] *= np.linspace(1, 0, r)
    return e


def rentang(a, b):
    return W[a][0], W[b][1]


# ---------------------------------------------------------------- unsur
def angin(d, kuat=0.03):
    n = rng.standard_normal(int(d * SR))
    x = lp_cepat(n, 300)
    mod = 0.6 + 0.4 * np.sin(2 * np.pi * 0.15 * t_arr(d) + rng.uniform(0, 6))
    return x / (np.abs(x).max() + 1e-9) * kuat * mod * amplop(len(x), 0.5, 0.5)


def kicau(d, kerapatan=2.5, gain=0.06):
    x = np.zeros(int(d * SR))
    for _ in range(int(d * kerapatan)):
        mulai = rng.uniform(0, d - 0.4)
        f0 = rng.uniform(2600, 4200)
        for j in range(rng.integers(2, 5)):
            dd = rng.uniform(0.05, 0.11)
            tt = t_arr(dd)
            sweep = f0 * (1 + rng.uniform(-0.25, 0.3) * tt / dd)
            ph = 2 * np.pi * np.cumsum(sweep) / SR
            s = np.sin(ph) * np.sin(np.pi * tt / dd) ** 2
            a = int((mulai + j * (dd + 0.03)) * SR)
            b = min(len(x), a + len(s))
            x[a:b] += s[: b - a] * rng.uniform(0.4, 1.0)
    return x * gain


def tonggeret(d, gain=0.018):
    tt = t_arr(d)
    n = rng.standard_normal(len(tt))
    x = bandpass(n, 4000, 7000)
    mod = (0.5 + 0.5 * np.sin(2 * np.pi * 38 * tt)) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.3 * tt))
    return x / (np.abs(x).max() + 1e-9) * gain * mod * amplop(len(tt), 0.6, 0.6)


def kokok(gain=0.32, nada=1.0):
    """Kokok ayam: 'ku - ku - ruu - yuuuk', harmonik kaya dengan vibrato dan suara serak."""
    bagian = [(0.16, 520, 600), (0.04, 0, 0), (0.15, 560, 640), (0.04, 0, 0), (0.3, 640, 760), (0.85, 820, 560)]
    sig = []
    for dd, f0, f1 in bagian:
        tt = t_arr(dd)
        if f0 == 0:
            sig.append(np.zeros(len(tt)))
            continue
        f = (f0 + (f1 - f0) * (tt / dd) ** 0.8) * nada * (1 + 0.02 * np.sin(2 * np.pi * 7 * tt))
        ph = 2 * np.pi * np.cumsum(f) / SR
        s = sum(np.sin(k * ph) / k ** 0.9 for k in range(1, 9))
        serak = lp_cepat(rng.standard_normal(len(tt)), 3000) * 0.5
        s = (s + serak * np.abs(s)) * amplop(len(tt), 0.015, min(0.12, dd * 0.4))
        sig.append(s)
    x = np.concatenate(sig)
    return x / (np.abs(x).max() + 1e-9) * gain


def kokok_manusia(gain=0.28):
    """Kokok tiruan Pak Sobri: lebih rendah, bergetar, sedikit pecah di akhir (lucu)."""
    x = kokok(gain, nada=0.55)
    tt = np.arange(len(x)) / SR
    x = x * (1 + 0.25 * np.sin(2 * np.pi * 11 * tt))
    return x / (np.abs(x).max() + 1e-9) * gain


def dengkur(d, gain=0.16, f=85):
    tt = t_arr(d)
    siklus = 2.4
    fase = (tt % siklus) / siklus
    tarik = np.clip(np.sin(np.pi * np.clip(fase / 0.55, 0, 1)), 0, 1) ** 1.5
    n = rng.standard_normal(len(tt))
    getar = 0.6 + 0.4 * np.sign(np.sin(2 * np.pi * f * tt))
    x = lp_cepat(n, 700) * getar
    x = x / (np.abs(x).max() + 1e-9)
    hembus = lp_cepat(rng.standard_normal(len(tt)), 1500) * np.clip(np.sin(np.pi * np.clip((fase - 0.6) / 0.35, 0, 1)), 0, 1) * 0.4
    return (x * tarik + hembus / (np.abs(hembus).max() + 1e-9) * 0.25) * gain


def detak(d, gain=0.05):
    x = np.zeros(int(d * SR))
    for k in range(int(d * 2)):
        tt = t_arr(0.012)
        s = np.sin(2 * np.pi * 3200 * tt) * np.exp(-tt * 400)
        a = int(k * 0.5 * SR)
        x[a:a + len(s)] += s * (1.0 if k % 2 else 0.7)
    return x * gain


def derit_roda(d, gain=0.05):
    tt = t_arr(d)
    f = 900 + 180 * np.sin(2 * np.pi * 2.2 * tt)
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = np.sin(ph) * (0.5 + 0.5 * np.sin(2 * np.pi * 4.4 * tt)) ** 4
    gerinjal = lp_cepat(rng.standard_normal(len(tt)), 600) * 0.6
    x = s + gerinjal / (np.abs(gerinjal).max() + 1e-9) * 0.5
    return x * gain * amplop(len(tt), 0.1, 0.2)


def wus(d=0.7, gain=0.12):
    tt = t_arr(d)
    n = rng.standard_normal(len(tt))
    x = bandpass(n, 300, 2500)
    env = np.sin(np.pi * tt / d) ** 2
    return x / (np.abs(x).max() + 1e-9) * env * gain


def tetes(gain=0.14):
    tt = t_arr(1.2)
    f = 1400 * np.exp(-tt * 6) + 700
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 9)
    gema = np.zeros_like(s)
    for k, (tunda, g) in enumerate(((0.11, 0.5), (0.23, 0.3), (0.37, 0.18))):
        a = int(tunda * SR)
        gema[a:] += s[: len(s) - a] * g
    return (s + gema) * gain


def genteng(gain=0.12):
    x = np.zeros(int(0.5 * SR))
    for k in range(4):
        tt = t_arr(0.06)
        s = lp_cepat(rng.standard_normal(len(tt)), 2500) * np.exp(-tt * 60)
        a = int(k * 0.09 * SR)
        x[a:a + len(s)] += s
    return x / (np.abs(x).max() + 1e-9) * gain


def tv_bola(d, gain=0.05):
    tt = t_arr(d)
    riuh = bandpass(rng.standard_normal(len(tt)), 300, 3000)
    riuh = riuh / (np.abs(riuh).max() + 1e-9) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.4 * tt))
    # komentator samar: dengung bersuku kata
    f = 160 + 40 * np.sin(2 * np.pi * 0.9 * tt) + 25 * np.sin(2 * np.pi * 3.1 * tt)
    ph = 2 * np.pi * np.cumsum(f) / SR
    suku = (0.5 + 0.5 * np.sin(2 * np.pi * 4.3 * tt)) ** 2 * (np.sin(2 * np.pi * 0.35 * tt) > -0.3)
    kom = lp_cepat(sum(np.sin(k * ph) / k for k in range(1, 6)), 1800) * suku
    kom = kom / (np.abs(kom).max() + 1e-9)
    return (riuh * 0.6 + kom * 0.5) * gain * amplop(len(tt), 0.2, 0.2)


def sorak(d=1.8, gain=0.12):
    tt = t_arr(d)
    x = bandpass(rng.standard_normal(len(tt)), 400, 4000)
    env = np.clip(tt / 0.15, 0, 1) * np.exp(-np.clip(tt - 0.6, 0, None) * 1.8)
    return x / (np.abs(x).max() + 1e-9) * env * gain


def tepuk(gain=0.3):
    tt = t_arr(0.15)
    x = lp_cepat(rng.standard_normal(len(tt)), 4000) * np.exp(-tt * 45)
    return x / (np.abs(x).max() + 1e-9) * gain


def sengat(gain=0.12):
    """Sengatan kaget lucu: dua nada naik cepat (seperti alat musik tiup mainan)."""
    hasil = []
    for f0, dd in ((520, 0.12), (780, 0.3)):
        tt = t_arr(dd)
        ph = 2 * np.pi * np.cumsum(f0 * (1 + 0.04 * np.sin(2 * np.pi * 9 * tt))) / SR
        s = (np.sin(ph) + 0.4 * np.sin(2 * ph) + 0.2 * np.sin(3 * ph)) * amplop(len(tt), 0.01, 0.06)
        hasil.append(s)
    x = np.concatenate(hasil)
    return x / (np.abs(x).max() + 1e-9) * gain


# ---------------------------------------------------------------- susun sesuai shot
a, b = rentang("1a", "1b")
taruh(kicau(b - a, 3.0, 0.05) + angin(b - a, 0.03), a)
taruh(kokok(0.3), W["1b"][0] + 0.3)                     # Si Jago mendongak berkokok di 1b
a, b = W["2a"]
taruh(angin(b - a, 0.025), a)                              # sepi: si jago tak bersuara
a, b = W["2b"]
taruh(dengkur(b - a, 0.15), a)
taruh(detak(b - a, 0.04), a)
a, b = rentang("3a", "4c")
taruh(tonggeret(b - a, 0.014) + angin(b - a, 0.02) + kicau(b - a, 0.8, 0.03), a)
a, b = W["3a"]
taruh(derit_roda(b - a, 0.05), a)
taruh(wus(0.7, 0.1), W["3b"][0] + 0.6)
taruh(tetes(0.12), W["4b"][0] + 0.35)
taruh(genteng(0.1), W["4c"][0] + 0.25)
a, b = rentang("5a", "6a")
taruh(tv_bola(b - a, 0.045), a)
a, b = W["5b"]
taruh(dengkur(b - a, 0.06, f=140), a)
taruh(sorak(1.8, 0.1), W["6a"][0] + 0.4)
taruh(tepuk(0.28), W["6a"][0] + 1.45)                     # tangan Pak Sobri menepuk dahi (d = 1.4 dtk)
a, b = rentang("7a", "7b")
taruh(kicau(b - a, 2.5, 0.045) + angin(b - a, 0.03), a)
taruh(kokok_manusia(0.26), W["7a"][0] + 0.3)
taruh(sengat(0.1), W["7b"][0] + 0.15)

# perhalus sambungan, batasi puncak
out = np.tanh(out * 1.4) / 1.4
pk = np.abs(out).max()
if pk > 0.5:
    out *= 0.5 / pk
pcm = (out * 32767).astype(np.int16)
with wave.open(os.path.join(HERE, "suara_latar.wav"), "wb") as w:
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(pcm.tobytes())
print("suara_latar.wav", DUR, "detik")
