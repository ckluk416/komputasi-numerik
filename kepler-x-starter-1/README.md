# Kepler-X · Komputasi Numerik Bab 7

Praktikum PDB gerak vertikal dengan Euler eksplisit dan Runge–Kutta orde 4. Simulasi pendaratan memakai aset Aseprite dalam kokpit Pygame.

## Mulai praktikum

Gunakan Python 3.10 atau 3.11. Dari folder proyek, pasang dependensi di lingkungan virtual dengan `python -m pip install -r requirements.txt`, lalu jalankan `python main.py`.

| Tombol | Fungsi |
| --- | --- |
| Kiri / kanan | Pilih Euler atau RK4 |
| Atas / bawah | Pilih ukuran langkah `h` |
| `Q` / `E` | Ganti skenario misi |
| `R` | Kembali ke RK4, `h = 2 s`, dan misi Standar |
| `D` | Putar demo lintasan analitik |
| `Enter` | Jalankan solver yang dipilih atau kembali dari layar hasil |
| `Esc` | Kembali ke menu atau keluar dari menu |

Untuk mengisi tabel jobsheet, pilih misi **Standar** dan uji `h` 2, 1, 0,5, serta 0,1 detik. `h = 0,5 s` berarti satu langkah solver memajukan waktu simulasi setengah detik. Baris **Tambahan** berisi enam pilihan eksplorasi. Delapan skenario lain mengubah satu parameter dari misi Standar. Nilai yang berlaku muncul di panel kanan.

Ikuti [jobsheet Bab 7](JOBSHEET.md) untuk mengisi solver dan menjalankan tes secara lokal atau melalui Google Colab. Perintah untuk cek solver adalah `python -m pytest -q tests/test_modul7.py`. Perintah untuk cek engine adalah `python -m pytest -q tests/test_engine.py`.
