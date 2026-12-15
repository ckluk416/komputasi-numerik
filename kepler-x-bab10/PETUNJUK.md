# Paket mahasiswa Bab 10

Lengkapi tiga fungsi di `solvers/optimizers.py`. Setiap fungsi mengembalikan
`Step(candidate, value, accepted, detail)`. Isi `value` dengan biaya **kandidat**,
termasuk saat kandidat ditolak. Gunakan `detail` untuk menampilkan informasi satu
iterasi pada panel game. Fungsi biaya dan turunannya tersedia di `objective.py`.

| Fungsi | Ketentuan |
| --- | --- |
| `gradient_descent_step` | Kurangi x dengan hasil kali ukuran langkah dan gradien. Batasi kandidat pada [−2, 2]. Kandidat selalu diterima. |
| `newton_step` | Jika kelengkungan di atas 10⁻⁶, kurangi x dengan gradien dibagi kelengkungan. Batasi koreksi pada [−0,35, 0,35]. Jika kelengkungan paling besar 10⁻⁶, pakai langkah gradien. Batasi kandidat pada [−2, 2] dan terima jika biayanya paling besar biaya aktif. |
| `annealing_step` | Hitung T = 0,7 × 0,94^(k − 1) dan radius 0,55 + T. Panggil `rng.uniform(-radius, radius)` sekali untuk menentukan perpindahan, lalu batasi kandidat pada [−2, 2]. Kandidat dengan kenaikan biaya ΔJ ≤ 0 langsung diterima. Jika ΔJ > 0, terima hanya jika satu panggilan `rng.random()` menghasilkan nilai di bawah exp(−ΔJ/T). |

Jalankan uji unit setelah menyimpan fungsi.

```powershell
python -m pytest -q tests/check_modul10.py
```

**Target: 10 passed.** Paket awal sengaja memuat `NotImplementedError` pada tiga fungsi.
Setelah uji unit lulus, jalankan `python -m pytest -q` untuk menguji alur misi juga.
Mulai game mengikuti README dan coba ketiga metode dengan titik awal dan benih acak (seed) yang sama.


Pada menu, tekan B untuk memilih anggaran awal. Coba titik awal −1,45 dengan anggaran 2,40. Misi berhenti pada detik kelima. Pilih 3,20 untuk melanjutkan percobaan.
