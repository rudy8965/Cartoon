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

## Episode 2 — "Kandang Bubrah" (horor, Short 9:16) — SELESAI & DIUJI
- Voice-over: file unggahan pengguna (`public/ep2/voice.wav`, 61,48 dtk). Naskah: `episodes/ep2/script.txt`.
- Penyelarasan naskah-audio: `python3 scripts/align.py ep2` (deteksi jeda + DP; tanpa TTS) -> `timing.json`, `shots.json`.
- Audio: `node scripts/sound.mjs ep2` (angin/ruang + SFX knock/shimmer/thump/whoosh, tanpa musik) -> `mix.wav`.
- Adegan: `src/ep2/` (sets: desa malam, Kandang Bubrah, sapi dari kotak; cast: Jaka, ayah, hantu). Engine: opsi `ghost` di `draw.ts` (wajah hitam, mata kosong, senyum lebar).
- Hasil render penuh: Release `Short2-run1` (MP4 51,5 MB): https://github.com/rudy8965/Cartoon/releases/tag/Short2-run1
- QA otomatis lulus: h264 1080x1920 30 fps, 62,200 dtk (= VO 61,48 + tail 0,7), 1866 frame, audio ada, frame hitam 0 dtk.
- Uji manual Claude: audio MP4 berkorelasi 0,996 dengan voice asli (offset 0), 6 frame kunci dan contact sheet diperiksa. Belum diperiksa: semua frame, dan kualitas SFX/ambience secara pendengaran.
- Batasan diketahui: karakter adalah kartu 2D (billboard); sapi masih blok sederhana; puncak audio -0,07 dBFS (nyaris clipping); tidak ada versi Long untuk ep2.

## Alur render (terbaru)
- Cek visual cepat: Actions > Stills (hasil di branch `ci-stills`, bisa dilihat Claude lewat API).
- Render penuh: Actions > "Render penuh (paralel)" (comp `Short2`/`Short`/`Long`, 16 potongan) -> gabung + audio + QA -> Release + komentar commit.
- Render lama satu-job (`Render`) tetap ada untuk preview 3 dtk.
- Waktu: Short2 penuh ±10 menit (16 job paralel).

## Cara memakai
- GitHub > Actions > Render > Run workflow: pilih `Short` atau `Long`, `preview` aktif (3 dtk) atau nonaktif (penuh + QA).
- Hasil MP4: halaman run > Artifacts. Ringkasan dan ekor log otomatis muncul sebagai komentar di commit.
- Lokal: `npm install`, lalu `npm run stills -- 1 2 3`, `npm run short`, `npm run long`, `npm run qa -- out/short.mp4 ...`.

## Catatan untuk sesi berikutnya (Claude)
- raw.githubusercontent.com di-cache: ambil still lewat `api.github.com/.../contents/<file>?ref=ci-stills` dengan header `Accept: application/vnd.github.raw`.
- Durasi `dur` di Stage dalam FRAME; helper `B` di `src/ep2/shots.tsx` sudah mengonversi ke detik.
- Claude tidak bisa membaca log/artifact Actions langsung (di server yang diblokir sandbox); baca komentar commit lewat API.
- Token GitHub tidak disimpan di repo. Minta token baru bila perlu push/dispatch, dan cabut setelah selesai.
- Render penuh di CPU lambat (SwiftShader). Perkirakan puluhan menit sampai jam untuk Short penuh; Long lebih lama.

## Langkah berikutnya (ep1/umum)
1. Periksa visual preview (usulan: workflow menyimpan still ke repo agar Claude bisa melihatnya).
2. Jika preview OK, jalankan `preview=false` untuk Short, QA otomatis harus hijau. Lalu Long.
3. Periksa stills visual (`npm run stills -- 1 2 3`) sebelum render penuh.
4. Buat episode baru (`episodes/ep2`, `src/ep2`) lewat alur di `.claude/skills/animated-shorts/SKILL.md`.

## Catatan
- `public/**/*.wav` (~43 MB) ikut di-commit agar render contoh tidak perlu TTS. Pertimbangkan Git LFS bila repo membesar.
- `styles/ricks-clips.md` adalah data ukur gaya channel pihak ketiga. Pakai sebagai referensi angka, buat karakter dan cerita sendiri.
- Definisi selesai: MP4 ada, bisa diunduh, durasi = VO + tail, resolusi sesuai, audio utuh, QA hijau.


## Sesi 3 (2026-11-24): episode 3, 4, dan tokoh utama baru
- Ep3 "Eksperimen Milgram" (Short3, 122 dtk): selesai, QA lulus, Release `Short3-run2` (versi tokoh lama).
- Ep4 "Gravitasi hilang 5 detik" (Short4, 90,6 dtk): dibangun; render dengan tokoh lama sukses (Release Short4-run*), lalu dirender ulang dengan tokoh baru.
- Tokoh utama baru: `src/engine/mainChar.ts` (MAIN), referensi gambar `assets/karakter-utama.jpg`. Dipakai: Jaka (ep2), peserta (ep3), "kamu" (ep4). Tokoh lain memakai `adapt()` (kulit beragam, celana gelap, sepatu cokelat).
- Opsi engine baru di `ToonSpec`: `skin`, `plaid`, `hairTop`, `pants`, `shoe`.
- Render ulang ep2, ep3, ep4 dengan tokoh baru dipicu lewat workflow "Render penuh (paralel)" (Short2/Short3/Short4). Cek Release terbaru untuk hasil.
- `align.py` kini menurunkan ambang jeda otomatis; workflow apt punya retry.
- Catatan: puncak audio ep3 0,00 dBFS (risiko clipping).

### Hasil render ulang dengan tokoh utama baru (2026-11-24) — repo sekarang PRIVAT
Semua lulus QA otomatis dan frame kunci diperiksa Claude.
- Ep2 `Short2-run5`: 62,20 dtk, 1866 frame, audio berkorelasi 0,996 dengan voice asli (puncak -0,07 dBFS).
- Ep3 `Short3-run6`: 122,37 dtk, 3671 frame.
- Ep4 `Short4-run4`: 90,60 dtk, 2718 frame, audio berkorelasi 0,986 (puncak ~0 dBFS, risiko clipping).
- Unduh dari repo privat: perlu login GitHub (Releases), atau API dengan token (`Accept: application/octet-stream` pada URL aset).
- Release lama (tokoh lama) tetap ada: Short2-run1, Short3-run2.
- Belum dilakukan: pengecekan audio secara pendengaran; menurunkan level puncak audio; versi 16:9.

### Sesi 3 (lanjutan): tokoh utama realistis
- Model `karakter_utama.glb` (dibuat pengguna dari deskripsi teks; 85 MB, 1,5 jt segitiga, tanpa rangka) diperkecil ke 60 rb segitiga (4,7 MB) + rangka otomatis 22 tulang (skrip di sesi: gltf-transform + bobot jarak/warna kulit). Hasil: `public/models/karakter_utama.glb`; komponen `src/engine/CharGLB.tsx`.
- Aturan pakai (pilihan pengguna #3): `Toon3D` memakai model realistis hanya untuk pose tenang (berdiri, jalan, down/hips/hold/cross/point). Pose ekstrem (lengan naik, duduk, menggigil, hantu) memakai boneka 3D berkemeja sama (`Char3D.tsx`).
- Batasan: webbing kain di ketiak bila lengan terangkat tinggi; wajah tidak bisa berekspresi; model tidak boleh dikaitkan dengan nama orang nyata.
- Render: ep4 dengan tokoh realistis -> Release `Short4-run13` (QA lulus, 90,60 dtk, 2718 frame). Ep2 dan ep3 belum dirender ulang dengan tokoh ini.
- Pelajaran CI: repo privat = runner 2 core (gunakan `--concurrency=$(nproc)`); pipe `| tail` menyembunyikan galat (pakai `set -o pipefail`).
- Render ulang ep2 `Short2-run14` (62,20 dtk) dan ep3 `Short3-run15` (122,37 dtk) dengan tokoh realistis: QA otomatis lulus; frame kunci diperiksa. Ep4: `Short4-run13`.

### Cabang v5/realistic (belum diuji, belum digabung ke main)
- Mode foto-realistis: `src/engine/mode.ts` (REALISTIC=true) -> `look.ink=0` (tanpa garis tinta), `look.env` (pencahayaan lingkungan PMREM RoomEnvironment di `Stage.tsx`), DOF lebih kuat, saturasi netral. Dipakai di looks ep2/ep3/ep4.
- Belum diuji: jatah menit Actions habis (job gagal tanpa runner). Setelah jatah kembali, jalankan Stills pada ref `v5/realistic` untuk membandingkan dengan `main`.
- Lingkungan masih dari bentuk dasar; untuk realisme sungguhan butuh aset GLB (toilet, kamar mandi, mobil, gedung, meja lab, generator) yang dibuat di Tencent HY 3D lalu ditaruh di `public/assets3d/`.
