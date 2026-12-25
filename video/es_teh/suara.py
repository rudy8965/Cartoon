"""Suara latar "Es Teh Gelas Terakhir", disintesis dari kode (numpy) saat perakitan di GitHub.

Sinkron dengan waktu shot di waktu_shot.json:
- sepanjang video: siang terik di gang (tonggeret, kicau burung jauh, angin pelan)
- 1b kipas anyaman berkibas; 2a kring bel sepeda, rantai berdetik, rem mencicit
- 2b denting es batu; 3a langkah lari; 3b napas terengah
- 4a "tuing" lucu saat saling pandang; 4b sabetan tangan
- 5a wus gelas melayang berputar; 6a langkah sandal + koran bergemerisik
- 6b "plup" gelas masuk peci; 7a glek-glek minum
- 8a tawa lucu (nada naik-turun); 8b es berderak di ember + sorak kecil
Tidak ada bunyi api.

python -I video/es_teh/suara.py   -> video/es_teh/suara_latar.wav
"""
import json
import math
import os
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SR = 44100
W = json.load(open(os.path.join(HERE, "waktu_shot.json")))
DUR = max(v[1] for v in W.values()) + 0.3
N = int(DUR * SR)
rng = np.random.default_rng(11)
out = np.zeros(N)


def t_arr(d):
    return np.arange(int(d * SR)) / SR


def taruh(x, mulai, gain=1.0):
    a = int(mulai * SR)
    b = min(N, a + len(x))
    if 0 <= a < N and b > a:
        out[a:b] += x[: b - a] * gain


def lp(x, fc):
    k = max(1, int(SR / fc / 2))
    ker = np.ones(k) / k
    return np.convolve(np.convolve(x, ker, "same"), ker, "same")


def bp(x, lo, hi):
    return lp(x, hi) - lp(x, lo)


def amp(n, serang=0.01, lepas=0.05):
    e = np.ones(n)
    a = max(1, min(n, int(serang * SR)))
    r = max(1, min(n, int(lepas * SR)))
    e[:a] = np.linspace(0, 1, a)
    e[-r:] *= np.linspace(1, 0, r)
    return e


def mulai(k, frac=0.0):
    a, b = W[k]
    return a + (b - a) * frac


# ---------------------------------------------------------------- suasana siang
def suasana():
    t = t_arr(DUR)
    # tonggeret: dengung tinggi berdenyut, naik-turun pelan
    dengung = bp(rng.standard_normal(len(t)), 3800, 6500)
    denyut = 0.55 + 0.45 * np.sin(2 * np.pi * 38 * t) ** 2
    gel = 0.6 + 0.4 * np.sin(2 * np.pi * 0.11 * t + 1.0)
    out[: len(t)] += dengung * denyut * gel * 0.05
    # angin pelan
    out[: len(t)] += lp(rng.standard_normal(len(t)), 260) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.07 * t)) * 0.09
    # kicau burung jauh sesekali
    s = 0.6
    while s < DUR - 1:
        for j in range(rng.integers(2, 5)):
            d = 0.09
            tt = t_arr(d)
            f0 = rng.uniform(2600, 3600)
            ch = np.sin(2 * np.pi * (f0 * tt + 900 * tt * tt / d * rng.choice([-1, 1]))) * amp(len(tt), 0.01, 0.04)
            taruh(ch, s + j * 0.13, 0.035)
        s += rng.uniform(2.2, 4.0)


def kipas(mulai_s, dur):
    s = mulai_s
    while s < mulai_s + dur:
        d = 0.18
        n = lp(rng.standard_normal(int(d * SR)), 1200) * np.sin(np.linspace(0, np.pi, int(d * SR)))
        taruh(n, s, 0.5)
        s += 0.36


def bel_sepeda(s):
    for k in range(2):
        tt = t_arr(0.5)
        x = (np.sin(2 * np.pi * 2400 * tt) + 0.6 * np.sin(2 * np.pi * 3550 * tt) + 0.3 * np.sin(2 * np.pi * 5200 * tt))
        x *= np.exp(-tt * 9) * (1 + 0.3 * np.sin(2 * np.pi * 28 * tt))
        taruh(x, s + k * 0.16, 0.16)


def rantai(s, d):
    k = s
    while k < s + d:
        tt = t_arr(0.012)
        taruh(bp(rng.standard_normal(len(tt)), 2000, 6000) * amp(len(tt), 0.001, 0.008), k, 0.12)
        k += 0.07


def rem(s):
    tt = t_arr(0.45)
    f = 1900 + 250 * np.sin(2 * np.pi * 7 * tt)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * amp(len(tt), 0.03, 0.2)
    taruh(x, s, 0.07)


def denting_es(s, kali=4):
    for k in range(kali):
        tt = t_arr(0.25)
        f = rng.uniform(3000, 4800)
        x = (np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(2 * np.pi * f * 2.7 * tt)) * np.exp(-tt * 28)
        taruh(x, s + k * rng.uniform(0.07, 0.14), 0.1)


def langkah(s, d, jarak, gain=0.35, terang=900):
    k = s
    while k < s + d:
        tt = t_arr(0.07)
        x = lp(rng.standard_normal(len(tt)), terang) * np.exp(-tt * 55)
        x += np.sin(2 * np.pi * 90 * tt) * np.exp(-tt * 40) * 0.6
        taruh(x, k, gain)
        k += jarak


def napas(s, d):
    k = s
    while k < s + d:
        for j, dd in enumerate((0.22, 0.28)):
            tt = t_arr(dd)
            x = bp(rng.standard_normal(len(tt)), 500, 2200) * np.sin(np.linspace(0, np.pi, len(tt)))
            taruh(x, k + j * 0.25, 0.12)
        k += 0.55


def tuing(s):
    tt = t_arr(0.5)
    f = 500 + 700 * np.exp(-tt * 6) + 60 * np.sin(2 * np.pi * 14 * tt)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 4)
    taruh(x, s, 0.12)


def wus(s, d=0.35, naik=True, gain=0.35):
    tt = t_arr(d)
    n = rng.standard_normal(len(tt))
    lo = lp(n, 2500) - lp(n, 300)
    e = np.sin(np.linspace(0, np.pi, len(tt))) ** 1.5
    taruh(lo * e, s, gain)


def putar(s, d):
    k = s
    i = 0
    while k < s + d:
        wus(k, 0.16, gain=0.18 * (1 - 0.5 * i / max(1, d / 0.16)))
        k += 0.16
        i += 1


def kertas(s, d):
    k = s
    while k < s + d:
        tt = t_arr(0.12)
        taruh(bp(rng.standard_normal(len(tt)), 1500, 7000) * amp(len(tt), 0.01, 0.08), k, 0.06)
        k += rng.uniform(0.25, 0.6)


def plup(s):
    tt = t_arr(0.18)
    f = 260 + 500 * (tt / 0.18)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 20)
    taruh(x, s, 0.4)
    tt = t_arr(0.12)
    taruh(lp(rng.standard_normal(len(tt)), 600) * np.exp(-tt * 40), s, 0.25)


def glek(s, kali=4):
    for k in range(kali):
        tt = t_arr(0.16)
        f = 180 + 120 * np.exp(-tt * 18)
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.linspace(0, np.pi, len(tt)))
        taruh(x, s + k * 0.34, 0.35)


def tawa(s, d):
    k = s
    i = 0
    while k < s + d:
        tt = t_arr(0.13)
        f0 = 330 + 40 * math.sin(i * 1.3)
        x = (np.sin(2 * np.pi * f0 * tt) + 0.5 * np.sin(2 * np.pi * 2 * f0 * tt) + 0.25 * np.sin(2 * np.pi * 3 * f0 * tt))
        x += bp(rng.standard_normal(len(tt)), 800, 3000) * 0.4
        taruh(x * np.sin(np.linspace(0, np.pi, len(tt))), k, 0.09)
        k += 0.19
        i += 1


def sorak(s, d):
    tt = t_arr(d)
    n = bp(rng.standard_normal(len(tt)), 500, 3500) * amp(len(tt), 0.15, 0.6)
    taruh(n, s, 0.12)


# ---------------------------------------------------------------- susun sesuai shot
suasana()
kipas(mulai("1a", 0.2), W["1b"][1] - mulai("1a", 0.2))
bel_sepeda(mulai("2a", 0.05))
rantai(mulai("2a", 0.0), (W["2a"][1] - W["2a"][0]) * 0.78)
rem(mulai("2a", 0.78))
denting_es(mulai("2b", 0.25))
langkah(mulai("3a", 0.0), W["3a"][1] - W["3a"][0], 0.16, 0.3)
napas(mulai("3b", 0.0), W["3b"][1] - W["3b"][0])
tuing(mulai("4a", 0.35))
wus(mulai("4b", 0.25), 0.25, gain=0.4)
putar(mulai("5a", 0.0), W["5a"][1] - W["5a"][0] - 0.2)
langkah(mulai("6a", 0.0), (W["6a"][1] - W["6a"][0]) * 0.85, 0.42, 0.2, terang=600)
kertas(mulai("6a", 0.1), W["6a"][1] - W["6a"][0])
plup(mulai("6b", 0.55))
glek(mulai("7a", 0.3))
tawa(mulai("8a", 0.05), W["8a"][1] - W["8a"][0] - 0.1)
denting_es(mulai("8b", 0.3), 7)
sorak(mulai("8b", 0.35), W["8b"][1] - mulai("8b", 0.35))

# akhir: pelan menghilang, normalisasi lembut
e = np.ones(N)
r = int(0.6 * SR)
e[-r:] = np.linspace(1, 0, r)
out *= e
puncak = np.max(np.abs(out)) or 1.0
out = out / puncak * 0.28
with wave.open(os.path.join(HERE, "suara_latar.wav"), "wb") as w:
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("suara_latar.wav", round(DUR, 2), "detik")
