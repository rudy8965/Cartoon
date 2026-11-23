# RH CARTOON STUDIO — Progress

Branch: `main` = V4 (sudah digabung dari `v4/dev`). Cadangan sebelum V4: `backup/main-pre-v4`. Diperbarui: 2026-11-23 (Sesi 2)

## Status
- Sesi 1: audit repo (lihat bug di bawah).
- Sesi 2: paket `animated-shorts` (Remotion + three.js + Kokoro) digabung ke branch `v4/dev`.
- Preview Short 3 dtk berhasil dirender di Actions (540x960, 30 fps, h264+aac). Cek visual/audio oleh Claude belum dilakukan.
- **Render penuh (Short dan Long) belum dijalankan, QA penuh belum teruji di Actions.**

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
- Actions run 1 gagal: `@remotion/google-fonts` versi ^ tidak sama dengan `remotion` -> sudah di-pin 4.0.534.
- Actions run 2 (preview Short): sukses.
- Chrome tidak bisa diunduh di sandbox Claude, jadi render hanya lewat Actions.

## Cara memakai
- GitHub > Actions > Render > Run workflow: pilih `Short` atau `Long`, `preview` aktif (3 dtk) atau nonaktif (penuh + QA).
- Hasil MP4: halaman run > Artifacts. Ringkasan dan ekor log otomatis muncul sebagai komentar di commit.
- Lokal: `npm install`, lalu `npm run stills -- 1 2 3`, `npm run short`, `npm run long`, `npm run qa -- out/short.mp4 ...`.

## Catatan untuk sesi berikutnya (Claude)
- Claude tidak bisa membaca log/artifact Actions langsung (di server yang diblokir sandbox); baca komentar commit lewat API.
- Token GitHub tidak disimpan di repo. Minta token baru bila perlu push/dispatch, dan cabut setelah selesai.
- Render penuh di CPU lambat (SwiftShader). Perkirakan puluhan menit sampai jam untuk Short penuh; Long lebih lama.

## Langkah berikutnya
1. Periksa visual preview (usulan: workflow menyimpan still ke repo agar Claude bisa melihatnya).
2. Jika preview OK, jalankan `preview=false` untuk Short, QA otomatis harus hijau. Lalu Long.
3. Periksa stills visual (`npm run stills -- 1 2 3`) sebelum render penuh.
4. Buat episode baru (`episodes/ep2`, `src/ep2`) lewat alur di `.claude/skills/animated-shorts/SKILL.md`.

## Catatan
- `public/**/*.wav` (~43 MB) ikut di-commit agar render contoh tidak perlu TTS. Pertimbangkan Git LFS bila repo membesar.
- `styles/ricks-clips.md` adalah data ukur gaya channel pihak ketiga. Pakai sebagai referensi angka, buat karakter dan cerita sendiri.
- Definisi selesai: MP4 ada, bisa diunduh, durasi = VO + tail, resolusi sesuai, audio utuh, QA hijau.
