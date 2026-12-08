Cetak biru detail untuk **Modul 9 (Babak 3: Pemindaian Danau Kristal)** ini menggunakan resolusi dasar (**320 × 180 px**), bingkai kokpit (`ui_cockpit_frame.png`), dan palet 16 warna Kepler-X yang sama dengan Bab 7 dan 8.

---

## 1. Alur Gameplay (2 Fase di Peta Top-Down)

Area simulasi kiri (`224 × 164 px`) menampilkan **Peta Satelit Top-Down** permukaan Planet Kepler-X yang berisi danau kristal bahan bakar berbentuk tidak beraturan, dikelilingi zona radiasi.

### Fase 1: *Area Estimation* (Monte Carlo *Hit-or-Miss*)

* **Kondisi:** Pemain harus mengestimasi luas permukaan danau kristal yang bentuknya organik/acak di dalam kotak batas (*bounding box*) area pindai.
* **Mekanik:** Pemain memilih jumlah *drone* pemindai ($N$, misal $100, 500, 2000, 10000$) di panel kontrol kanan, lalu menekan tombol **SCAN**.
* **Visual & Feedback:**
* *Engine* memanggil fungsi mahasiswa untuk membangkitkan $N$ titik koordinat acak $(x_i, y_i)$.
* Ratusan titik *ping* (`drone_ping.png`) bermunculan cepat secara bertahap di peta (animasi *swarm*):
* **Signal Green (`#38e54d`)** jika jatuh di dalam danau kristal (*hit*).
* **Alert Red (`#ff3b5c`)** jika jatuh di tanah beradiasi (*miss*).


* Di panel kanan, angka estimasi luas bergerak naik-turun lalu perlahan stabil (konvergen) seiring bertambahnya titik.



### Fase 2: *Fuel Volume Estimation* (Integrasi Monte Carlo)

* **Kondisi:** Setelah luas diketahui, sensor perlu menghitung total volume bahan bakar berdasarkan fungsi kedalaman danau $f(x, y)$ di titik-titik yang terkena *hit*.
* **Mekanik:** Menggunakan sampel acak yang sama, mahasiswa menghitung rata-rata nilai fungsi kedalaman untuk mendapatkan estimasi volume total.
* **Visual & Feedback:** Jika estimasi volume meleset jauh dari nilai asli, indikator tangki bahan bakar berkedip merah (**Alert Red**) dan misi gagal karena kalkulasi pasokan energi tidak valid.

---

## 2. Model Matematika & Kontrak Fungsi (`solvers/modul9_montecarlo.py`)

### A. Estimasi Luas (*Hit-or-Miss*)

Untuk kotak area pindai $[x_{\min}, x_{\max}] \times [y_{\min}, y_{\max}]$ dengan luas $L_{\text{kotak}} = (x_{\max} - x_{\min})(y_{\max} - y_{\min})$:

$$\hat{L}_{\text{danau}} = \frac{N_{\text{hit}}}{N} \times L_{\text{kotak}}$$

### B. Estimasi Volume (Integrasi Monte Carlo 2D)

$$\hat{V} = L_{\text{kotak}} \times \frac{1}{N} \sum_{i=1}^{N} f(x_i, y_i)$$


*(dengan $f(x_i, y_i) = 0$ jika titik berada di luar danau).*

**Kontrak Fungsi untuk Mahasiswa:**

```python
import random

def estimasi_luas_mc(
    n_sampel: int,
    x_bounds: tuple[float, float],
    y_bounds: tuple[float, float],
    cek_dalam_danau: callable
) -> tuple[float, list[tuple[float, float, bool]]]:
    """
    Menghitung estimasi luas danau menggunakan Metode Monte Carlo Hit-or-Miss.
    Mengembalikan:
      - estimasi_luas (float)
      - daftar_titik: list berisi tuple (x, y, is_hit) untuk dirender Pygame
    """
    # TODO: Diisi mahasiswa
    pass

def estimasi_volume_mc(
    n_sampel: int,
    x_bounds: tuple[float, float],
    y_bounds: tuple[float, float],
    fungsi_kedalaman: callable
) -> float:
    """
    Menghitung estimasi volume bahan bakar menggunakan Integrasi Monte Carlo.
    """
    # TODO: Diisi mahasiswa
    pass

```

---

## 3. Daftar Lengkap Aset Aseprite (Modul 9)

Ekspor seluruh aset pada skala **1x** (`Horizontal Strip`, `Padding: 0`, `Border: 0`, centang **JSON Data + Frame Tags** untuk sprite beranimasi).

### A. Aset Baru Khusus Modul 9

| Nama File | Ukuran Kanvas | Jumlah Frame & Tag | Warna Palet Utama | Fungsi & Detail Visual |
| --- | --- | --- | --- | --- |
| `map_crystal_lake.png` | `224 × 164 px` | 1 frame (statis) | `#6e2c35` (tanah), `#3b1c26` (kawah), `#007799` & `#00e5ff` (danau kristal) | Peta *top-down* planet dengan bentuk danau kristal tak beraturan di tengahnya. |
| `map_lake_mask.png` | `224 × 164 px` | 1 frame (statis, 2 warna) | `#e4f0ff` (putih = danau), `#0d0b1a` (hitam = luar) | **Aset Teknis (tidak ditampilkan ke pemain):** Dipakai *engine* sebagai fungsi `cek_dalam_danau(x, y)` agar bentuk organik danau 100% akurat dengan gambar visualnya. |
| `drone_ping.png` | `6 × 6 px` | 4 frame (`hit`: 1–2, `miss`: 3–4) | `#38e54d`, `#e4f0ff` (hit); `#ff3b5c`, `#ffb703` (miss) | Titik pendaratan *drone*. Frame 1 & 3 berupa lingkaran kecil, Frame 2 & 4 berupa titik padat agar terlihat efek "jatuh & memindai". |
| `drone_swarm_icon.png` | `16 × 16 px` | 2 frame (`fly`: 1–2) | `#8b9bb4` (bodi), `#00e5ff` (lensa pemindai) | Sprite *drone* mini yang terbang melintasi layar saat tombol SCAN ditekan. |
| `scan_grid_overlay.png` | `224 × 164 px` | 1 frame (transparan) | `#4f5475` (opacity 30%), `#00e5ff` (sudut) | Bingkai kotak *bounding box* tipis dengan tanda siku (`┌ ┐ └ ┘`) di keempat sudut area pindai. |
| `radiation_hazard.png` | `16 × 16 px` | 2 frame (`pulse`: 1–2) | `#ffb703`, `#ff3b5c` | Ikon bahaya radiasi kecil yang diletakkan di 2–3 sudut tanah luar danau sebagai pemanis visual. |

### B. Aset Reusable dari Modul 7–8

* `ui_cockpit_frame.png` (`320 × 180 px`) — Bingkai kokpit & panel kontrol kanan.
* `ui_icons.png` (`16 × 16 px`) — Ikon Baterai & HP Kapal.
* `radar_sweep.png` (`224 × 164 px`) — Efek garis sapuan pemindai di atas peta danau.

---

## 4. Tips Menggambar Aset Kunci di Aseprite

1. **Membuat `map_crystal_lake.png` dan `map_lake_mask.png` Sekaligus (Anti-Meleset):**
* Buka kanvas `224 × 164 px` dan buat 2 *layer*: **Layer 1 (Tanah)** dan **Layer 2 (Danau)**.
* Di Layer 1, isi dengan **Mars Terracotta (`#6e2c35`)**, lalu tambahkan bercak batu/kawah dengan **Crater Shadow (`#3b1c26`)** dan **Rust Dust (`#a84a45`)**.
* Di Layer 2, gambar bentuk danau yang organik (misal menyerupai huruf C tebal atau pulau bercabang) dengan **Deep Teal (`#007799`)** dan tepian berkilau **Neon Cyan (`#00e5ff`)**.
* **Trik Masking:** Duplikat file ini. Di file duplikat, ubah seluruh isi Layer 1 menjadi hitam pekat (`#0d0b1a`), lalu tekan `Ctrl + U` (Hue/Saturation) pada Layer 2 dan tarik *Lightness* ke maksimal hingga menjadi putih polos (`#e4f0ff`). Ekspor sebagai `map_lake_mask.png`. Dengan cara ini, deteksi *hit-or-miss* di Python dijamin 100% presisi mengikuti piksel gambar.


2. **`drone_ping.png` (`6 × 6 px`):**
* Cukup gambar bentuk tanda plus (`+`) ukuran 3×3 px di tengah kanvas pada Frame 1, lalu titik 2×2 px pada Frame 2. Jangan terlalu besar agar saat $N = 2000$ titik, peta danau di belakangnya tetap terlihat jelas.



---

## 5. Sistem Penilaian & Gamifikasi (Modul 9)

Inti pembelajaran Metode Monte Carlo adalah memahami **laju konvergensi** ($\text{Error} \propto \frac{1}{\sqrt{N}}$) dan *trade-off* biaya komputasi.

* **Biaya Baterai:** Setiap 100 *drone* ($N$) memakan **1% Baterai** (misal $N = 1000 \rightarrow 10\%$ baterai, $N = 5000 \rightarrow 50\%$ baterai). Jika mahasiswa memasukkan $N = 50000$, baterai langsung habis di tengah pemindaian (misi gagal).
* **Kondisi Menang/Kalah:**
* *Engine* mengetahui luas asli danau dengan menghitung langsung jumlah piksel putih pada `map_lake_mask.png`.
* **Sukses:** Error estimasi luas dan volume kurang dari **5%** dan baterai masih tersisa ($> 0\%$).
* **Gagal:** Error $\ge 5\%$ (sampel terlalu sedikit) atau baterai habis (sampel terlalu rakus).


* **Peringkat Bintang:**
* **1 Bintang:** Error $< 5\%$ dan baterai $> 0\%$.
* **2 Bintang:** Error $< 2.5\%$ dan sisa baterai $> 30\%$.
* **3 Bintang:** Error $< 1.5\%$ dan sisa baterai $> 50\%$ (mendorong mahasiswa mencari titik manis $N$ yang optimal, biasanya di kisaran $2000\text{–}4000$).