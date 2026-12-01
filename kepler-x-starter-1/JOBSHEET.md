# Jobsheet Bab 7 · Pendaratan Kepler-X

## Identitas mata kuliah

| Atribut | Keterangan |
| --- | --- |
| Mata kuliah | Komputasi Numerik (Praktikum) |
| Mata kuliah dalam bahasa Inggris | Numerical Computing (Practicum) |
| Kode mata kuliah | 25TI3101 |
| SKS | 3 (2 Teori, 1 Praktikum) |
| Sifat pengambilan | Wajib |
| Bentuk pembelajaran | Tutorial, Praktik |
| Metode pembelajaran | Problem Based Learning, Project Based Learning |
| Media | Offline / Daring (Google Colab) |
| Semester | V |
| Kelompok mata kuliah | Mata Kuliah KBK Multimedia |
| Program pendidikan | Sarjana Terapan (D-4) Prodi Teknik Informatika |
| Jurusan | Teknik Komputer & Informatika |
| Penyusun | Muhammad Rizqi Sholahuddin |

## Tujuan praktikum

Setelah praktikum, mahasiswa dapat menghitung satu langkah Euler eksplisit dan RK4 klasik untuk sistem dua PDB orde satu, memeriksa hasil dengan unit test, dan menjelaskan hubungan antara ukuran langkah, galat, dan biaya komputasi.

## Skenario dan model

Kapal Kepler-X mulai pada ketinggian 1.000 m dengan kecepatan vertikal nol. Kecepatan negatif berarti kapal sedang turun. Gaya hambat linear melawan arah gerak, dan mesin memberikan percepatan ke atas. Dalam satu langkah solver, nilai dorong konstan. Engine membagi langkah apabila melewati batas fase misi.

```text
dy/dt = v
dv/dt = -g - (c/m) * v + a_thrust
```

| Input | Arti | Satuan |
| --- | --- | --- |
| `y`, `v` | Ketinggian dan kecepatan saat ini | m, m/s |
| `h` | Panjang satu langkah | s |
| `params["g"]` | Besar gravitasi | m/s² |
| `params["m"]` | Massa kapal, selalu positif | kg |
| `params["c"]` | Koefisien hambatan linear | kg/s |
| `params["a_thrust"]` | Percepatan dorong ke atas | m/s² |

## Tugas coding

Buka `solvers/modul7_pdb.py` dan ganti isi kedua fungsi TODO. Pertahankan nama, parameter, dan tipe keluaran `(y_next, v_next)`. Perlakukan `params` sebagai masukan baca-saja. Gunakan nilai dari `params` pada tiap pemanggilan, termasuk ketika tes memberi kondisi yang berbeda dari misi game. Untuk `h = 0`, hasilnya adalah keadaan awal.

1. **`euler_step(y, v, h, params)`**. Evaluasi kedua turunan pada keadaan awal yang sama. Untuk setiap komponen, tambahkan `h` kali turunannya ke nilai awal. Hindari memakai `v_next` saat menghitung `y_next`.
2. **`rk4_step(y, v, h, params)`**. Perlakukan `(y, v)` sebagai satu vektor keadaan. Hitung empat vektor kemiringan pada keadaan awal, dua keadaan tengah, dan keadaan akhir tentatif. Saat membuat keadaan tentatif, perbarui kedua komponennya dari kemiringan tahap sebelumnya. Gunakan bobot `1, 2, 2, 1`, dibagi 6, untuk menggabungkan empat tahap.

Engine mengurus pengulangan langkah, kontak dengan permukaan, dan baterai. Fungsi solver tetap mengembalikan ketinggian hasil hitung meskipun nilainya negatif.

## Menjalankan dan memeriksa hasil

### Komputer lab atau laptop

Buka terminal dari folder yang memuat `main.py`. Gunakan Python 3.10 atau 3.11 di lingkungan virtual.

```text
python -m pip install -r requirements.txt
python -m pytest -q tests/test_modul7.py
python main.py
```

Di game, tekan `D` untuk melihat demo. Gunakan panah kiri dan kanan untuk memilih metode, panah atas dan bawah untuk memilih `h`, lalu tekan `Enter` untuk menjalankan solver.

Untuk tabel pengamatan, pilih **Misi Standar** dan empat nilai pada baris **Jobsheet**. Tekan `R` untuk mereset konfigurasi ke misi Standar, RK4, dan `h = 2 s`. Nilai `h = 0,5 s` berarti solver memajukan waktu simulasi setengah detik dalam satu langkah. Gunakan `Q` dan `E` untuk mencoba skenario lain setelah mengisi tabel praktikum.

### Google Colab

Unggah arsip `kepler-x-starter.zip` lewat panel **Files**. Jalankan sel berikut dari runtime baru untuk mengekstrak berkas dan memasang pytest.

```python
!python -m zipfile -e /content/kepler-x-starter.zip /content/kepler-x
%cd /content/kepler-x
!python -m pip install pytest==8.4.2
```

Edit `solvers/modul7_pdb.py` melalui panel berkas dan simpan, lalu jalankan sel tes ini. Untuk melihat perubahan berikutnya, jalankan kembali sel tes setelah menyimpan berkas.

```python
!python -m pytest -q tests/test_modul7.py
```

Jalur Colab menilai fungsi numerik melalui pytest. Jalankan Pygame di komputer lab atau laptop untuk melihat kokpit dan animasi.

## Membaca hasil tes dan membandingkan metode

- Saat fungsi masih TODO, `NotImplementedError` menunjukkan fungsi yang perlu diisi. Jika hasil sudah berupa tuple tetapi angkanya salah, pytest menampilkan pasangan yang dikembalikan dan nilai acuan.
- Target pengumpulan adalah `8 passed`. Kasus mencakup hambatan dengan dorong, jatuh bebas, kecepatan terminal, serta langkah nol untuk kedua metode.
- Jika game tersedia, bandingkan Euler dan RK4 pada `h = 2.0, 1.0, 0.5, 0.1` detik. Catat status misi, galat, kecepatan kontak jika tersedia, dan sisa baterai. Euler menghabiskan satu unit per langkah, sedangkan RK4 menghabiskan empat unit. Jelaskan kapan mengecilkan `h` membantu dan kapan baterai membatasi jumlah langkah.

## Pengumpulan

Kumpulkan dua berkas setelah seluruh unit test lulus.

1. `solvers/modul7_pdb.py` yang berisi implementasi Euler dan RK4. Pertahankan nama file dan tanda tangan fungsi.
2. `JOBSHEET_BAB7_KEPLER_X.docx` yang sudah diisi, termasuk identitas, hasil uji, pengamatan, dan analisis.
