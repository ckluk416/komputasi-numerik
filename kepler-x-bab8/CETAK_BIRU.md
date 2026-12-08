Cetak biru detail untuk **Modul 8 (Babak 2: Kalibrasi Radar & Perisai Badai)** ini dirancang agar langsung menyambung dengan Starter Kit Bab 7—menggunakan resolusi dasar yang sama (**320 × 180 px**), bingkai kokpit (`ui_cockpit_frame.png`), dan palet 16 warna Kepler-X.

---

## 1. Alur Gameplay (2 Fase dalam 1 Layar Radar)

Area simulasi di sisi kiri (`224 × 164 px`) berubah menjadi **Layar Radar Taktis**. Mahasiswa harus menyelesaikan dua fase berurutan untuk memulihkan sistem pertahanan kapal.

### Fase 1: *Signal Bridging* (Interpolasi)

* **Kondisi:** 4 hingga 6 menara pemancar (*relay nodes*) di sekitar kapal mengirimkan sinyal terputus-putus pada koordinat $(x_i, y_i)$.
* **Tugas Sistem:** *Engine* memanggil fungsi interpolasi mahasiswa untuk mengevaluasi 100 titik $x$ di antara menara pertama dan terakhir, lalu menggambar kurva energi yang menghubungkannya.
* **Visual & Feedback:**
* Jika rumus benar, garis energi **Neon Cyan (`#00e5ff`)** mengalir mulus tepat melewati pusat setiap menara, menyalakan lampu status menjadi **Signal Green (`#38e54d`)**.
* Jika rumus salah atau terjadi lonjakan ekstrem (misal *overshoot* di luar batas layar), kabel energi berubah merah (**Alert Red `#ff3b5c**`) dan putus dengan animasi percikan listrik.



### Fase 2: *Storm Shield Calibration* (Regresi Linier & Kuadrat Terkecil)

* **Kondisi:** Setelah radar aktif, sensor mendeteksi 15–20 titik sambaran badai energi (*noisy data*) yang bergerak dari kiri ke kanan layar menuju posisi kapal di sisi kanan ($x_{\text{kapal}} = 200$).
* **Tugas Sistem:** Pemain memilih model di panel kanan (**Regresi Linier** untuk badai lurus, atau **Kuadrat Terkecil Orde 2** untuk badai melengkung). *Engine* memanggil fungsi mahasiswa untuk menggambar garis tren dan memprediksi titik hantaman $y_{\text{pred}}$ di posisi kapal.
* **Visual & Feedback:**
* Perisai kapal (`shield_arc.png`) otomatis bergeser ke ketinggian $y_{\text{pred}}$.
* Animasi petir badai (`storm_bolt.png`) meluncur mengikuti jalur asli menuju kapal.
* **Kena Perisai:** Petir memantul dengan efek percikan cyan (*HP Kapal* aman).
* **Meleset:** Petir menghantam lambung kapal, layar bergetar (*screen shake*), dan **HP Kapal** berkurang proporsional terhadap jarak melesetnya.



---

## 2. Model Matematika & Kontrak Fungsi (`solvers/modul8_regresi.py`)

Mahasiswa hanya perlu mengisi tiga fungsi utama berikut di folder `solvers/`:

### A. Interpolasi Polinomial Lagrange

$$P_n(x) = \sum_{i=0}^{n} y_i \prod_{\substack{j=0 \\ j \neq i}}^{n} \frac{x - x_j}{x_i - x_j}$$

```python
def interpolasi_lagrange(x_data: list[float], y_data: list[float], x_target: float) -> float:
    """
    Menghitung nilai y pada x_target menggunakan Interpolasi Lagrange.
    Engine akan memanggil fungsi ini berulang kali untuk menggambar kurva sinyal.
    """
    # TODO: Diisi mahasiswa
    pass

```

### B. Regresi Linier Sederhana ($y = a + bx$)

$$b = \frac{n \sum x_i y_i - (\sum x_i)(\sum y_i)}{n \sum x_i^2 - (\sum x_i)^2}, \quad a = \bar{y} - b\bar{x}$$

```python
def regresi_linier(x_data: list[float], y_data: list[float]) -> tuple[float, float]:
    """
    Menghitung koefisien (a, b) untuk persamaan y = a + b*x
    menggunakan metode Kuadrat Terkecil (Least Squares).
    """
    # TODO: Diisi mahasiswa
    pass

```

### C. Kuadrat Terkecil Polinomial Orde 2 ($y = a_0 + a_1 x + a_2 x^2$)

Diselesaikan dari sistem persamaan normal $3 \times 3$ (bisa menggunakan eliminasi Gauss yang sudah dipelajari di bab awal):

```python
def kuadrat_terkecil_orde2(x_data: list[float], y_data: list[float]) -> tuple[float, float, float]:
    """
    Menghitung koefisien (a0, a1, a2) untuk persamaan y = a0 + a1*x + a2*x^2.
    Digunakan pada level badai dengan lintasan melengkung.
    """
    # TODO: Diisi mahasiswa
    pass

```

---

## 3. Daftar Lengkap Aset Aseprite (Modul 8)

Semua aset menggunakan palet 16 warna Kepler-X dan diekspor dalam skala **1x** (`Horizontal Strip`, `Padding: 0`, `Border: 0`, centang **JSON Data + Frame Tags** untuk sprite beranimasi).

### A. Aset Baru Khusus Modul 8

| Nama File | Ukuran Kanvas | Jumlah Frame & Tag | Warna Palet Utama | Fungsi & Detail Visual |
| --- | --- | --- | --- | --- |
| `bg_radar_grid.png` | `224 × 164 px` | 1 frame (statis) | `#0d0b1a` (latar), `#1a1633` (grid), `#007799` (sumbu X/Y) | Latar belakang layar radar. Berisi kotak *grid* tiap 16 px dengan tanda skala koordinat tipis di tepi kiri dan bawah. |
| `radar_sweep.png` | `224 × 164 px` | 1 frame (statis, semi-transparan) | `#00e5ff` (opacity 20%–40%) | Garis vertikal/sapuan tipis yang digerakkan *engine* dari kiri ke kanan agar radar terasa hidup. |
| `relay_node.png` | `12 × 12 px` | 3 frame (`off`: 1, `active`: 2–3) | `#4f5475` (mati), `#38e54d` (aktif), `#e4f0ff` (inti) | Titik data Fase 1 (Interpolasi). Berupa menara/lingkaran kecil berkedip saat kurva berhasil melewatinya. |
| `storm_ping.png` | `8 × 8 px` | 2 frame (`ping`: 1–2) | `#ff3b5c`, `#ffb703` | Titik data *noisy* Fase 2 (Regresi). Berupa tanda silang (`×`) atau belah ketupat merah yang berkedip pelan. |
| `ship_radar_icon.png` | `24 × 24 px` | 2 frame (`idle`: 1, `hit`: 2) | `#8b9bb4` (bodi), `#00e5ff` (kokpit), `#ff3b5c` (saat kena) | Ikon kapal tampak atas/samping di sisi kanan radar (`x = 200`) yang menjadi target hantaman badai. |
| `shield_arc.png` | `16 × 32 px` | 3 frame (`ready`: 1, `block`: 2–3) | `#00e5ff`, `#e4f0ff` | Lengkung perisai energi di depan kapal yang bergeser naik-turun mengikuti hasil $y_{\text{pred}}$ mahasiswa. |
| `storm_bolt.png` | `32 × 12 px` | 4 frame (`fly`: 1–4) | `#ff3b5c`, `#fb5607`, `#e4f0ff` | Proyektil badai energi/petir yang melesat dari kiri ke kanan layar menuju kapal. |
| `spark_effect.png` | `24 × 24 px` | 4 frame (`spark`: 1–4) | `#ffb703`, `#00e5ff`, `#e4f0ff` | Percikan listrik saat perisai berhasil menahan badai atau saat kurva interpolasi putus. |

### B. Aset Reusable dari Modul 7 (Tidak Perlu Gambar Ulang)

* `ui_cockpit_frame.png` (`320 × 180 px`) — Bingkai kokpit & panel kontrol kanan.
* `ui_icons.png` (`16 × 16 px`) — Ikon Baterai dan HP Kapal.
* `explosion.png` (`48 × 48 px`) — Diputar jika badai mengenai kapal dan HP habis.

*(Catatan: Garis kurva interpolasi dan garis regresi **tidak perlu** digambar di Aseprite; Pygame akan merendernya langsung menggunakan `pygame.draw.lines()` berwarna `#00e5ff` atau `#38e54d` agar dinamis mengikuti rumus mahasiswa).*

---

## 4. Tips Menggambar Aset Kunci di Aseprite

1. **`bg_radar_grid.png` (`224 × 164 px`):**
* Isi seluruh kanvas dengan **Void Black (`#0d0b1a`)**.
* Aktifkan *Grid* `16 × 16 px`, lalu gambar garis horizontal dan vertikal tipis (1 px) menggunakan **Deep Space (`#1a1633`)**.
* Di baris bawah (`y = 156`) dan kolom kiri (`x = 8`), beri garis sumbu X dan Y dengan **Deep Teal (`#007799`)** beserta garis kecil (*tick marks*) tiap 16 px agar terasa seperti grafik Kartesius sci-fi.


2. **`shield_arc.png` (`16 × 32 px`):**
* Gambar lengkungan huruf `(` (menghadap ke kiri, arah datangnya badai) setebal 3 piksel.
* Lapisan tengah: **Crisp White (`#e4f0ff`)**, lapisan tepi: **Neon Cyan (`#00e5ff`)**.
* Untuk Frame 2–3 (`block`), tambahkan beberapa piksel acak di sekitar lengkungan agar terlihat bergetar menahan energi.


3. **`storm_bolt.png` (`32 × 12 px`):**
* Gambar garis zig-zag horizontal dengan inti **Crisp White (`#e4f0ff`)** dan pinggiran **Alert Red (`#ff3b5c`)**.
* Geser titik patahan zig-zag naik-turun 1–2 piksel di setiap frame (Frame 1–4) agar terlihat seperti petir hidup saat meluncur.



---

## 5. Sistem Penilaian & Gamifikasi (Modul 8)

* **Metrik Evaluasi (`evaluator.py`):**
* **Fase 1 (Interpolasi):** Mengecek apakah kurva tepat melewati semua titik $(x_i, y_i)$ dengan toleransi error $< 10^{-5}$ dan nilai pada titik uji tengah sesuai dengan polinomial sejati.
* **Fase 2 (Regresi):** Menghitung *Root Mean Square Error* (**RMSE**) terhadap data sensor dan jarak selisih $\vert{}y_{\text{pred}} - y_{\text{aktual}}\vert{}$ di posisi kapal.


* **Dampak ke Resource Global:**
* **Gagal Memblokir Badai** ($\vert{}y_{\text{pred}} - y_{\text{aktual}}\vert{} > 16\text{ px}$, di luar lebar perisai): **HP Kapal berkurang 25%**.
* **Menggunakan Orde Polinomial Berlebih** (misal memaksakan orde 2 pada badai linier): Memotong ekstra **Baterai** karena beban komputasi tidak perlu.


* **Peringkat Bintang:**
* **1 Bintang:** Fase 1 tersambung dan kapal selamat dari badai (HP $> 0$).
* **2 Bintang:** Perisai berhasil memblokir badai tanpa mengurangi HP Kapal.
* **3 Bintang:** Perisai memblokir tepat di tengah ($\vert{}y_{\text{pred}} - y_{\text{aktual}}\vert{} < 4\text{ px}$) dengan pilihan model yang efisien (Linier untuk badai lurus, Orde 2 untuk badai melengkung).