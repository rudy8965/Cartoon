# RH CARTOON STUDIO — Progress

Branch kerja: `v4/dev` (main tidak disentuh). Diperbarui: 2026-11-23 (Sesi 2)

## Status
- Sesi 1: audit repo (lihat bug di bawah).
- Sesi 2: paket `animated-shorts` (Remotion + three.js + Kokoro) digabung ke branch `v4/dev`.
- **Belum ada MP4 yang dirender dan diuji.** Chromium tidak bisa diunduh di sandbox Claude, jadi render nyata harus lewat GitHub Actions.

## Bug audit yang sudah diperbaiki
1. `SRC/` vs `./src/main.js` (case-sensitive di Linux) -> scene lama dipindah ke `src/legacy/main.js`, `index.html` diperbarui.
2. `import "three"` tanpa import map -> import map ditambahkan di `index.html` (pipeline lama `render.mjs`).
3. `render.yml` kosong -> workflow baru (Short/Long, mode preview, QA, upload artifact).
4. Cek path server statis di `render.mjs` rentan prefix -> diperbaiki.
5. `onnxruntime-node` (dari kokoro-js) mengunduh binary CUDA saat `npm install` dan gagal -> `.npmrc` berisi `onnxruntime-node-install-cuda=skip`.

## Arsitektur sekarang
- Jalur baru (utama): Remotion (`src/Root.tsx`, `src/engine/`, `src/ep1/`), komposisi `Short` 1080x1920, `Long` 1920x1080, 30 fps. Suara Kokoro (`scripts/voice.mjs`), musik/SFX dari kode (`scripts/sound.mjs`).
- Jalur lama (dipertahankan): `render.mjs` + Playwright + `src/legacy/main.js`.
- Durasi video = durasi voice-over + tail (Short 0,7 dtk, Long 1,2 dtk), dihitung dari `timing.json`.
- QA: `scripts/qa.py` (resolusi, fps, codec, durasi, VO tidak terpotong, frame hitam, hening). Sudah diuji dengan video sintetis (lulus dan gagal).

## Hasil uji sesi 2
- `npm install`: OK. `npx tsc --noEmit`: OK (0 error).
- `qa.py`: lulus pada video sintetis benar, gagal pada video yang dipotong.
- Render Remotion: BELUM diuji (Chrome tidak bisa diunduh di sandbox).

## Langkah berikutnya
1. Push branch `v4/dev`, jalankan Actions "Render" dengan `preview=true`, unduh artifact, periksa.
2. Jika preview OK, jalankan `preview=false` untuk Short, QA otomatis harus hijau. Lalu Long.
3. Periksa stills visual (`npm run stills -- 1 2 3`) sebelum render penuh.
4. Buat episode baru (`episodes/ep2`, `src/ep2`) lewat alur di `.claude/skills/animated-shorts/SKILL.md`.

## Catatan
- `public/**/*.wav` (~43 MB) ikut di-commit agar render contoh tidak perlu TTS. Pertimbangkan Git LFS bila repo membesar.
- `styles/ricks-clips.md` adalah data ukur gaya channel pihak ketiga. Pakai sebagai referensi angka, buat karakter dan cerita sendiri.
- Definisi selesai: MP4 ada, bisa diunduh, durasi = VO + tail, resolusi sesuai, audio utuh, QA hijau.
