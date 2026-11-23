#!/usr/bin/env python3
"""QA MP4: python3 scripts/qa.py out/short.mp4 --width 1080 --height 1920 --fps 30 \
     --timing episodes/ep1/timing.json --tail 0.7 --voice public/ep1/voice.wav
Gagal (exit 1) jika resolusi/fps/durasi salah, audio hilang, VO terpotong, atau terlalu banyak frame hitam."""
import argparse, json, subprocess, sys, math, re
ap = argparse.ArgumentParser()
ap.add_argument("video"); ap.add_argument("--width", type=int); ap.add_argument("--height", type=int)
ap.add_argument("--fps", type=float, default=30); ap.add_argument("--timing"); ap.add_argument("--tail", type=float, default=0.7)
ap.add_argument("--voice"); ap.add_argument("--min-seconds", type=float, default=0)
a = ap.parse_args()
fails = []
def probe(path, entries, sel):
    o = subprocess.run(["ffprobe","-v","error","-select_streams",sel,"-show_entries",entries,"-of","json",path],capture_output=True,text=True).stdout
    return json.loads(o or "{}").get("streams", [])
def fdur(path):
    o = subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",path],capture_output=True,text=True).stdout.strip()
    return float(o)
v = probe(a.video, "stream=codec_name,width,height,r_frame_rate,pix_fmt", "v:0")
au = probe(a.video, "stream=codec_name,sample_rate", "a:0")
if not v: sys.exit("FAIL: tidak ada stream video")
v = v[0]; n, d = map(float, v["r_frame_rate"].split("/")); fps = n / d
dur = fdur(a.video)
print(f"video: {v['codec_name']} {v['width']}x{v['height']} {fps:.2f}fps {v['pix_fmt']} durasi={dur:.3f}s")
if v["codec_name"] != "h264": fails.append("codec bukan h264")
if v["pix_fmt"] != "yuv420p": fails.append("pix_fmt bukan yuv420p")
if a.width and (v["width"], v["height"]) != (a.width, a.height): fails.append(f"resolusi {v['width']}x{v['height']} != {a.width}x{a.height}")
if abs(fps - a.fps) > 0.01: fails.append(f"fps {fps} != {a.fps}")
if not au: fails.append("tidak ada stream audio")
if a.timing:
    total = json.load(open(a.timing))["total"]
    exp = math.ceil((total + a.tail) * a.fps) / a.fps
    print(f"durasi diharapkan (VO {total}s + tail {a.tail}s): {exp:.3f}s")
    if abs(dur - exp) > 0.15: fails.append(f"durasi {dur:.3f}s != {exp:.3f}s")
    if dur < total: fails.append("video lebih pendek dari voice-over (VO terpotong)")
if a.voice:
    vo = fdur(a.voice); print(f"voice-over: {vo:.3f}s")
    if dur < vo - 0.05: fails.append("VO terpotong: video lebih pendek dari voice.wav")
if a.min_seconds and dur < a.min_seconds: fails.append(f"durasi < {a.min_seconds}s")
# frame hitam
r = subprocess.run(["ffmpeg","-v","info","-i",a.video,"-vf","blackdetect=d=0.5:pix_th=0.05","-an","-f","null","-"],capture_output=True,text=True).stderr
black = sum(float(x) for x in re.findall(r"black_duration:([\d.]+)", r))
print(f"frame hitam: {black:.2f}s")
if dur and black / dur > 0.10: fails.append(f"frame hitam {black:.1f}s (>10%)")
# keheningan lama (>3s) dan clipping
r = subprocess.run(["ffmpeg","-v","info","-i",a.video,"-af","silencedetect=n=-45dB:d=3,astats=metadata=0","-vn","-f","null","-"],capture_output=True,text=True).stderr
sil = re.findall(r"silence_duration: ([\d.]+)", r)
if sil: fails.append(f"hening >3s terdeteksi: {sil}")
clip = re.findall(r"Number of samples clipped.*?: ?(\d+)|Peak level dB: (-?[\d.]+)", r)
print("OK" if not fails else "FAIL: " + "; ".join(fails))
sys.exit(1 if fails else 0)
