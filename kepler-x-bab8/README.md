# Kepler-X Bab 8

Pada Babak 2, sambungkan lima relay dengan interpolasi Lagrange. Setelah radar aktif, pilih regresi linier atau kuadrat terkecil orde 2 untuk mengarahkan perisai ke titik hantaman badai. Resolusi asli 320 × 180. Koordinat radar lokal bertambah ke kanan dan ke bawah.

Gunakan [Jobsheet Bab 8](docs/JOBSHEET_BAB8_KEPLER_X.docx) untuk tugas solver, uji unit, dan tabel pengamatan. Jalankan `python -m pytest -q tests/check_modul8.py` dari root proyek untuk memeriksa ketiga fungsi mahasiswa. Suite bawaan `python -m pytest -q` memeriksa engine dan simulasi.

## Menjalankan di PowerShell

Buka terminal di folder ini. Gunakan venv Kepler-X yang sudah tersedia satu tingkat di atas folder ini.

~~~powershell
& ..\.venv\Scripts\python.exe main.py
& ..\.venv\Scripts\python.exe -m pytest -q
~~~

Untuk instalasi mandiri, gunakan Python 3.10 atau 3.11.

~~~powershell
python -m venv .venv
& .\.venv\Scripts\python.exe -m pip install -r requirements.txt
& .\.venv\Scripts\python.exe main.py
~~~

| Tombol | Fungsi |
| --- | --- |
| Enter | Uji relay, lanjut ke badai, atau jalankan model terpilih |
| D | Aktifkan mode demo di fase relay dengan data acuan yang sudah dihitung |
| Kiri / kanan | Pilih regresi linier atau orde 2 |
| C | Ganti badai lurus dan melengkung |
| R | Ulangi uji badai setelah layar hasil dengan HP dan baterai yang tersisa |
| N | Ulangi dari fase relay dengan HP dan baterai penuh |
| Esc | Keluar |

Tekan **D**, lalu **Enter** dua kali untuk melihat uji badai pertama. Gunakan **Enter** dari awal untuk menguji solver mahasiswa di solvers/modul8_regresi.py. Ketiga fungsi masih memuat TODO. Opsi main.py --dosen tersedia pada salinan pengajar yang memuat solver referensi.

## Aturan misi

- Radar mengevaluasi 100 titik. Relay aktif jika galat di pusat relay dan titik tengah di antaranya di bawah $10^{-5}$ serta kurva berada dalam area radar.
- Fase badai memakai 18 pengamatan sensor dan memprediksi $y$ pada $x=200$. Perisai menahan hantaman jika selisih paling tinggi 16 px. Jika meleset, HP berkurang 25 poin. Orde 2 pada badai lurus memakai tambahan 10 unit baterai.
- Satu bintang berarti kapal selamat, dua berarti perisai menahan badai, dan tiga berarti selisih di bawah 4 px dengan orde yang sesuai. RMSE mengukur kecocokan terhadap titik sensor. Selisih hantaman mengukur prediksi pada posisi kapal.
- HP dan baterai Bab 8 dimulai dari 100. Game Bab 8 berjalan sendiri dan belum mengimpor hasil Bab 7.

## Aset dan sumber

Sumber .aseprite yang dapat diedit, PNG, dan atlas berada di assets/sprites/. Untuk meregenerasi delapan aset Bab 8 dari gambar sumber Lua, gunakan Aseprite batch.

~~~powershell
& 'C:\Aseprite\aseprite.exe' -b --script-param "output=$PWD/assets/sprites" -script tools/draw_assets.lua
~~~

Bingkai kokpit, ikon, ledakan, dan font Pixelify Sans berasal dari Bab 7. Metadata sumber font dan lisensinya ada di assets/fonts/. Rancangan awal tersedia di [cetak biru](CETAK_BIRU.md).
