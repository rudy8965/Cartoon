# RH CARTOON STUDIO — Cara pakai

Repo: https://github.com/rudy8965/Cartoon (branch `main`).

## Membuat video dari voice-over + naskah (alur ep2)
1. Taruh suara di `public/epN/voice.wav` (mono WAV) dan naskah di `episodes/epN/script.txt` (1 baris = 1 shot).
2. `python3 scripts/align.py epN` -> membuat `timing.json` dan `shots.json` (pencocokan naskah dengan jeda suara).
3. Buat `episodes/epN/sound.json` (ambience + efek) lalu `node scripts/sound.mjs epN` -> `mix.wav`.
4. Tulis adegan di `src/epN/` (contoh lengkap: `src/ep2/`), daftarkan komposisi di `src/Root.tsx`.
5. GitHub > Actions > **Stills** untuk cek visual cepat (hasil di branch `ci-stills`).
6. GitHub > Actions > **Render penuh (paralel)**: pilih komposisi. Hasil: Release berisi MP4 + QA otomatis.

## Minta Claude melanjutkan di sesi baru
Kirim: "Baca docs/PROGRESS.md di rudy8965/Cartoon lalu lanjutkan", plus token GitHub fine-grained baru
(izin: Contents, Actions, Pull requests = read/write; hanya repo ini; masa berlaku pendek). Cabut token setelah sesi.

## Perintah lokal
- `npm install` (ada `.npmrc` untuk melewati unduhan CUDA)
- `npx tsc --noEmit` cek tipe
- `npm run stills -- 1 2 3 --comp=Shot2` still per shot
- `python3 scripts/qa.py out/final.mp4 --width 1080 --height 1920 --fps 30 --timing episodes/ep2/timing.json --tail 0.7 --voice public/ep2/voice.wav`

## Peta repo
- `src/engine/` mesin gambar/kamera/teks; `src/ep1/`, `src/ep2/` episode; `src/legacy/` scene Three.js lama
- `episodes/` naskah, timing, sound; `public/` audio; `scripts/` align, sound, voice, qa, stills
- `.github/workflows/` render, render-chunks, stills; `docs/` progres dan panduan; `CLAUDE.md` + `.claude/skills/animated-shorts/` aturan kerja
- Branch: `main` (V4, terkini), `v4/dev` (sama), `backup/main-pre-v4` (kondisi sebelum V4), `ci-stills` (otomatis, jangan diedit)

## Hasil yang sudah ada
- Release `Short2-run1`: "Kandang Bubrah" (1080x1920, 62,2 dtk, QA lulus).
