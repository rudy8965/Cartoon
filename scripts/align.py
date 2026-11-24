#!/usr/bin/env python3
"""Selaraskan naskah dengan voice.wav yang sudah ada (tanpa TTS).
python3 scripts/align.py ep2   -> episodes/<ep>/shots.json + timing.json
Naskah: episodes/<ep>/script.txt (1 baris = 1 shot). Segmen suara dicari dari jeda (silencedetect),
lalu dikelompokkan ke baris memakai DP berdasarkan panjang huruf; kata dibagi sesuai durasi segmen."""
import json, re, subprocess, sys
ep = sys.argv[1] if len(sys.argv) > 1 else "ep2"
wav = f"public/{ep}/voice.wav"
lines = [l.strip() for l in open(f"episodes/{ep}/script.txt", encoding="utf8") if l.strip()]
total = float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",wav],capture_output=True,text=True).stdout)
def find_segments(d, noise):
    log = subprocess.run(["ffmpeg","-v","info","-i",wav,"-af",f"silencedetect=n={noise}dB:d={d}","-f","null","-"],capture_output=True,text=True).stderr
    ss = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)]
    se = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
    segs, cur = [], 0.0
    for i, a in enumerate(ss):
        if a - cur > 0.15: segs.append([cur, a])
        cur = se[i] if i < len(se) else total
    if total - cur > 0.15: segs.append([cur, total])
    return segs
segs = []
for d, noise in [(0.35,-38),(0.28,-38),(0.22,-38),(0.18,-36),(0.14,-34),(0.12,-32)]:
    segs = find_segments(d, noise)
    print(f"jeda>={d}s, ambang {noise}dB -> {len(segs)} segmen")
    if len(segs) >= len(lines): break
n, m = len(segs), len(lines)
print(f"{n} segmen suara, {m} baris naskah, total {total:.2f}s")
if n < m: sys.exit("segmen kurang dari baris: tidak bisa diselaraskan otomatis")
W = [max(1, len(re.sub(r"[^A-Za-z]", "", l))) for l in lines]; SW = sum(W)
D = [b - a for a, b in segs]; SD = sum(D)
INF = 1e18
cost = [[INF] * (n + 1) for _ in range(m + 1)]; back = [[0] * (n + 1) for _ in range(m + 1)]
cost[0][0] = 0
for i in range(1, m + 1):
    for j in range(i, n + 1):
        for k in range(i - 1, j):
            if cost[i-1][k] >= INF: continue
            c = cost[i-1][k] + (sum(D[k:j]) / SD - W[i-1] / SW) ** 2
            if c < cost[i][j]: cost[i][j] = c; back[i][j] = k
groups, j = [], n
for i in range(m, 0, -1): k = back[i][j]; groups.append((k, j)); j = k
groups.reverse()
shots = []
for i, (k, j) in enumerate(groups):
    seg = segs[k:j]; words = lines[i].split(); tot = sum(b - a for a, b in seg)
    cw = [len(re.sub(r"[^\w]", "", w)) + 1 for w in words]; cs = sum(cw)
    out, wi, acc = [], 0, 0.0
    for a, b in seg:
        share = (b - a) / tot * cs; t0 = a; used = 0.0
        while wi < len(words) and (used < share - 0.5 * cw[wi] or (a, b) == seg[-1]):
            dur = (b - a) * cw[wi] / share if share else 0
            dur = min(dur, b - t0) if (a, b) != seg[-1] or wi < len(words) - 1 else b - t0
            out.append({"w": words[wi], "start": round(t0, 3), "end": round(t0 + dur, 3)}); t0 += dur; used += cw[wi]; wi += 1
    for w in out[:-1]: pass
    if out: out[-1]["end"] = round(seg[-1][1], 3)
    shots.append({"id": i + 1, "start": 0 if i == 0 else round(seg[0][0], 3), "end": round(seg[-1][1], 3), "words": out})
    print(f"shot {i+1:2d} {shots[-1]['start']:6.2f}-{shots[-1]['end']:6.2f} seg {k}-{j-1}  {lines[i][:48]}")
json.dump({"voice": "uploaded", "speed": 1, "total": round(total, 2), "shots": shots}, open(f"episodes/{ep}/timing.json", "w"), ensure_ascii=False, indent=1)
json.dump([{"id": i + 1, "text": l} for i, l in enumerate(lines)], open(f"episodes/{ep}/shots.json", "w"), ensure_ascii=False, indent=1)
