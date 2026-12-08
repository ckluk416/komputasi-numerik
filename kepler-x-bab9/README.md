# Kepler-X Bab 9

Babak 3 memakai metode Monte Carlo untuk mencari luas dan volume bahan bakar di danau kristal. Drone mengambil titik di dalam kotak pindai. Fase kedua memakai kembali urutan titik yang sama untuk menghitung kedalaman.

## Menjalankan

Gunakan Python 3.10 atau 3.11 dari folder yang memuat main.py.

~~~powershell
python -m venv .venv
& .\.venv\Scripts\python.exe -m pip install -r requirements.txt
& .\.venv\Scripts\python.exe main.py
~~~

Di workspace Kepler-X, venv proyek juga bisa dipakai lewat perintah & ..\.venv\Scripts\python.exe main.py. Pilihan main.py --dosen tersedia di salinan dengan solver referensi.

| Tombol | Aksi |
| --- | --- |
| Kiri / kanan | Pilih 100, 500, 2.000, 4.000, atau 10.000 drone |
| S | Ganti seed antara 42, 7, dan 91 |
| Enter | Mulai pindai luas atau lanjut ke volume |
| D | Putar demo dengan data yang sudah dihitung |
| N | Ulangi misi dengan N dan seed terpilih |
| Esc | Keluar |

Tekan **D**, tunggu pindai luas selesai, lalu tekan **Enter** untuk melihat hasil volume. Demo berisi replay 2.000 titik untuk seed 42. Untuk menguji implementasi sendiri, mulai dengan Enter.

## Jobsheet dan uji unit

Buka [Jobsheet Bab 9](docs/JOBSHEET_BAB9_KEPLER_X.docx). Lengkapi estimasi_luas_mc dan estimasi_volume_mc di solvers/modul9_montecarlo.py. Untuk setiap titik, gunakan random.uniform pada x terlebih dahulu, lalu pada y. Game mengulang seed yang sama sewaktu menghitung volume dan memeriksa bahwa callback kedalaman menerima titik yang sama dalam urutan semula. Hitung rata-rata atas N titik, dengan kedalaman nol di luar danau.

~~~powershell
python -m pytest -q tests/check_modul9.py
python -m pytest -q
~~~

Perintah pertama memeriksa enam kasus untuk solver mahasiswa. Perintah kedua memeriksa engine, demo, dan animasi.

## Aturan misi

- Satu piksel mask mewakili 1 m². Kedalaman berupa fungsi linier di dalam danau. Acuan volume dihitung dengan menjumlahkan kedalaman di pusat tiap piksel danau.
- Tiap 100 drone memakai 1% baterai. Jika 10.000 drone menghabiskan baterai, pemindaian selesai dan game berhenti sebelum fase volume.
- Misi sukses jika kedua galat di bawah 5% dan baterai masih tersisa. Dua bintang membutuhkan kedua galat di bawah 2,5% dan baterai di atas 30%. Tiga bintang membutuhkan kedua galat di bawah 1,5% dan baterai di atas 50%.
- Bab 9 berjalan sendiri dengan baterai awal penuh. Game belum mengimpor status Bab 8.

## Aset

Sumber dan ekspor Aseprite ada di assets/sprites/. Regenerasikan enam aset baru dengan tools/draw_assets.lua. Bingkai kokpit, ikon HUD, sapuan radar, dan Pixelify Sans berasal dari Bab 8. Lihat [cetak biru](CETAK_BIRU.md) untuk spesifikasi awal.
