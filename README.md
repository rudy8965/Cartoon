# Cartoon — Studio Stickman 3D

Studio video stickman 3D buatan sendiri: kepala bola pucat dengan wajah digambar detail,
badan tabung, lengan dan kaki garis tipis bergaris tepi, di dunia 3D yang berlapis dan ramai.
Semua dibangun dari kode dengan Blender (modul `bpy`), dirender dengan Cycles, dan bisa
dirender serta dirakit di GitHub Actions.

Isi lama repo ini (Remotion + three.js, episode ep1 sampai ep4) disimpan di branch `cadangan-isi-lama`.

![Contoh](docs/contoh/adegan-sedang.jpg)

## Standar
- 1080x1920 (9:16), 30 fps, Cycles 16 sampel + denoise, tampilan warna Standard.
- Satu cahaya kunci hangat (matahari senja rendah atau lampu yang terlihat), langit biru-ungu sebagai cahaya isi.
- Garis tepi gelap di semua tokoh dan benda penting (kulit terbalik, hanya tampak oleh kamera).
- Wajah selalu digambar lengkap (alis, kelopak, iris, kilau mata, hidung, mulut dengan gigi, keriput). Tidak pernah oval kosong.
- Semua tokoh selalu bergerak halus: kepala, napas, kedip. Kain, daun dan sangkar ikut angin sesuai narasi.

## Isi
| Folder | Isi |
|---|---|
| `studio/wajah.py` | Wajah sebagai tekstur, 9 ekspresi: netral, senang, tertawa, marah, kaget, sedih, takut, curiga, bicara |
| `studio/tokoh.py` | Pembuat tokoh + 5 tokoh: Pak Darmo, Mas Tejo, Bu Narti, Dimas, Mbah Karto. Pose lengan, putar kepala, ekspresi |
| `studio/bahan.py` | Bahan: plester mengelupas + bata, papan kayu, logam berkarat, kain, langit senja, kabut, garis tepi |
| `studio/dunia/gang_senja.py` | Dunia 1: Gang Kampung Senja + gerobak bakso, perabot, genangan, sampah, latar musala |
| `studio/tokoh_desa.py` | Tokoh Desa Kedungsari: Pak Sobri, Bang Udin, Pak Guru Harun, Bu Iyem (rambut/topi baru, kacamata, langkah kaki) + Si Jago (ayam jago 3D) |
| `studio/dunia/desa_kedungsari.py` | Dunia 2: Desa Kedungsari (rumah kayu genteng, pagar bambu, kandang, sumur, pisang, kelapa, sawah, gunung) + kamar + warung kopi dengan TV |
| `studio/animasi.py` | Kunci gerak per frame, gerak hidup (napas, kepala, kedip), angin, render rentang frame |
| `studio/render.py` | Pengaturan render dan kamera |
| `studio/rakit.py` | Rakit frame + subtitle kalimat utuh 2 baris + suara latar + VO jadi MP4 |
| `contoh/` | `deretan_tokoh.py` (lima tokoh), `adegan_gang.py` (ADEGAN=lebar / sedang / dekat) |

## Menjalankan di komputer
```
pip install -r requirements.txt        # Python 3.13
ADEGAN=sedang PERSEN=50 python -I contoh/adegan_gang.py keluar/sedang.png
```

## Menjalankan di GitHub
- **Gambar diam (pratinjau):** Actions > Gambar diam (pratinjau) > Run workflow. Hasilnya artifact `gambar-diam`.
- **Video:** buat folder `video/<nama>/` berisi `video.py` (menerima `--awal --akhir --keluar`),
  `jumlah_frame.txt`, dan bila ada `vo.mp3`, `suara_latar.wav`, `subtitle.json`, `sampul.png`.
  Bila ada `suara.py` (membuat suara_latar.wav) dan `sampul.py` (render sampul + judul Special Elite), keduanya dijalankan otomatis.
  Lalu Actions > Render dan rakit video, isi nama folder. Hasil: artifact `<nama>-video-dan-sampul`.
