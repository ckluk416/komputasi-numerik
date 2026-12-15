# Kepler-X Bab 11 · Suar Darurat Arunika

Misi gulir samping (side-scrolling) otomatis selama lima menit aktif. Karakter
melewati lima sektor dan memindai suar di setiap antena. Spektrum, hasil deteksi,
dan status gerbang ditampilkan selama misi.

## Menjalankan di Windows

Dari folder yang memuat main.py, jalankan:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python main.py
```

Di repositori, dari folder `bab-11` boleh memakai `& ..\.venv\Scripts\python.exe main.py`.

- **←/→** mengubah jumlah sampel. **D** mengubah derau, **S** mengganti seed. **F** memilih laju sampel 64, 96, atau 128 Hz.
- **Enter** membuka petunjuk. Tekan Enter lagi untuk mulai, atau Esc/R untuk mengubah konfigurasi. **Spasi** menjeda atau melanjutkan. **R** kembali ke menu. **Esc** keluar.
- Kalibrasi dimulai pada 96 Hz. Laju sampel harus lebih besar dari dua kali frekuensi suar tertinggi (52 Hz). Laju 64 atau 96 Hz mengakhiri misi pada 00:00. Tekan Enter/R untuk mengubah konfigurasi. Pilih 128 Hz agar misi berjalan.
- Antena utama memindai pada detik ke-32 setiap sektor. Galat paling besar 0,5 Hz membuka gerbang.
- Jika gagal, karakter beralih ke antena cadangan pada detik ke-52. Cadangan memakai 128 sampel dan setengah amplitudo derau. Jika pemindaian cadangan juga gagal, karakter memakai jalur pintas dan gerbang tercatat tertutup.
- Layar hasil mencatat estimasi, galat, dan jumlah percobaan untuk setiap sektor. **U** membuka rincian scan utama untuk Tabel 4.1 dan menekan **U** lagi kembali ke hasil akhir.

## Praktikum

Ikuti jobsheet Word. Lengkapi `fft` dan `dominant_frequency` di `solvers/spectrum.py`.
Gunakan FFT radiks dua, tanpa normalisasi. Frekuensi awal 0 Hz (DC) diabaikan
saat memilih bin terbesar pada spektrum satu sisi.
Jalankan `python -m pytest -q tests/check_modul11.py`, lalu `python -m pytest -q`.

Sprite pelari dan drone 64 × 64 piksel digunakan kembali dari Bab 10.
Sumber Aseprite dan PNG tersedia di `assets`.

