# Kepler-X Bab 10 · Kalibrasi Daya Pulsa

Prototipe praktikum optimasi berbentuk game aksi gulir samping (side-scrolling).
Satu misi berlangsung **5 menit waktu aktif** dan melintasi lima sektor, masing-masing satu menit.
Pelari melompati rintangan dan menembakkan pulsa ke drone secara otomatis.
Misi tidak berakhir lebih awal ketika algoritme tiba di sekitar minimum.

## Menjalankan di Windows

Jalankan dari folder `bab-10`.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python main.py
```

Di workspace ini, gunakan juga `& ..\.venv\Scripts\python.exe main.py` dari folder `bab-10`.

- **1/2/3** memilih metode. **←/→** mengubah titik awal. **S** mengganti benih acak (seed).
- **A** mengubah ukuran langkah (learning rate) pada metode gradien dan cadangan langkah Newton.
- **B** memilih anggaran biaya awal 3,20, 2,40, atau 4,00.
- **Enter** membuka petunjuk. Tekan Enter lagi untuk mulai, atau Esc/R untuk mengubah konfigurasi. **Spasi** menjeda atau melanjutkan. **R** kembali ke menu. **Esc** keluar.
- Kecepatan misi tetap 1×. Saat jeda, jam, jalur, dan optimasi berhenti.

## Kalibrasi awal

Jika biaya J(x) pada titik awal melampaui anggaran, game berhenti pada detik kelima sebelum kandidat pertama diuji. Dengan x = −1,45, biaya awal sekitar 2,878. Anggaran 2,40 gagal, sedangkan 3,20 lolos. Tekan Enter atau R untuk mengubah konfigurasi. Anggaran hanya diperiksa pada tahap awal.

## Model numerik

Setelan x dibatasi pada [−2, 2]. Komponen energi adalah 0,20(x + 2).
Penalti adalah (x² − 1)² + 0,45(2 − x). Setelah dijumlahkan,
fungsi biaya J(x) = (x² − 1)² + 1,3 − 0,25x memiliki dua lembah.
Lembah kanan memiliki minimum lebih rendah. Titik awal bawaan −1,45
memudahkan pengamatan minimum lokal di sebelah kiri.

- Penurunan gradien (gradient descent) memakai turunan pertama dan ukuran langkah pilihan pengguna.
- Newton memakai turunan pertama dan kedua. Jika kelengkungan tidak positif atau terlalu kecil, metode memakai langkah gradien. Besar langkah Newton dibatasi dan kandidat dengan biaya lebih besar ditolak.
- Anil tersimulasi (simulated annealing) memakai suhu T = 0,7 × 0,94^(k − 1). Kandidat yang lebih mahal diterima dengan peluang e^(−ΔJ/T). Grafik menampilkan kandidat, posisi aktif, dan posisi terbaik.

Misi mencoba satu kandidat setiap lima detik, dengan total 60 iterasi dan 61 evaluasi biaya, termasuk titik awal. Grafik pratinjau menghitung kurva terpisah dari penghitung algoritme. Hasil mencatat biaya awal, akhir, terbaik, lembah terbaik, dan jumlah evaluasi. Keberhasilan pulsa merupakan ilustrasi berbasis peluang yang menurun terhadap penalti. Hasil aksi tidak dimasukkan kembali ke fungsi biaya.

## Aset dan pengujian

Karakter dan drone memakai sprite 64 × 64 piksel dengan sumber Aseprite. Game memakai kanvas 640 × 360 yang ditampilkan pada 1.280 × 720. Aset dapat dibuat ulang dengan:

```powershell
& 'C:\Aseprite\aseprite.exe' -b --script-param "output=$PWD\assets" --script tools/draw_assets.lua
python -m pytest -q
```


## Paket praktikum

Setelah mengekstrak paket, buka [jobsheet Bab 10](docs/JOBSHEET_BAB10_KEPLER_X.docx) untuk contoh hitung manual dan tabel pengamatan. PETUNJUK.md merangkum kontrak fungsi dan target uji. Dari salinan pengembangan, buat kedua ZIP dengan perintah `python tools/build_packages.py`.
