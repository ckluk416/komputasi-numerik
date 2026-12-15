import pygame as pg

from mission import BACKUP, BEACONS, DURATION, NOISE, PRIMARY, SAMPLE_COUNTS, SAMPLE_RATE, SAMPLE_RATES, Mission, calibration_passes
from scene import Scene

SIZE = 640, 360
BG, PANEL, EDGE = "#0c1523", "#142336", "#35526a"
INK, MUTED, MINT, GOLD = "#edf6eb", "#b0c5d4", "#82f6bd", "#ffc478"
SEEDS = (42, 7, 91)


def number(value):
    return f"{value:.1f}".replace(".", ",")


class Screen:
    def __init__(self, surface):
        self.surface = surface
        self.scene = Scene()
        self.font = {(size, bold): pg.font.SysFont("Arial", size, bold)
                     for size in (11, 12, 13, 14, 17, 23, 28) for bold in (False, True)}

    def text(self, label, x, y, size=12, color=INK, bold=False):
        self.surface.blit(self.font[size, bold].render(label, True, color), (x, y))

    def panel(self, rect):
        pg.draw.rect(self.surface, PANEL, rect, border_radius=5)
        pg.draw.rect(self.surface, EDGE, rect, 1, border_radius=5)

    def frame(self, mission, count, noise, seed, now, notice=None, primary=False, rate=96, rejected=False, instructions=False):
        self.surface.fill(BG)
        self.text("KEPLER-X / BAB 11", 16, 10, 11, MINT, True)
        self.text("Suar Darurat Arunika", 16, 24, 23, INK, True)
        if mission is None:
            if instructions:
                self.instructions(count, noise, seed, rate)
            else:
                self.menu(count, noise, seed, rate, now, notice)
                if rejected:
                    self.calibration_failed(rate)
            return
        if mission.finished:
            self.results(mission, primary)
            return
        self.active(mission)
        if mission.paused:
            self.panel((176, 135, 280, 74))
            self.text("Misi dijeda", 197, 143, 23, MINT, True)
            self.text("Tekan Spasi untuk melanjutkan.", 197, 179, 14)

    def menu(self, count, noise, seed, rate, now, notice):
        self.surface.blit(self.scene.draw(0, now, 46, preview=True), (16, 65))
        self.panel((405, 65, 219, 229))
        self.text("Konfigurasi FFT", 420, 78, 17, MINT, True)
        self.text(f"Jumlah sampel {count}", 420, 116, 17, INK, True)
        self.text(f"Derau        {NOISE[noise][0]}", 420, 147, 17)
        self.text(f"Laju sampel {rate} Hz", 420, 178, 17, GOLD)
        self.text(f"Seed {seed} / Suar tertinggi 52 Hz", 420, 208, 12)
        self.text("Panah: Sampel    D: Derau    S: Seed", 420, 229, 11, MUTED)
        self.text("F: Laju sampel", 420, 246, 11, MUTED)
        self.text("Enter: Buka petunjuk", 420, 267, 17, MINT, True)
        self.text(notice or "Misi otomatis berjalan selama lima menit dan melewati lima sektor.", 16, 317, 13,
                  GOLD if notice else MUTED, bool(notice))

    def instructions(self, count, noise, seed, rate):
        self.panel((48, 49, 544, 267))
        self.text("Petunjuk sebelum misi", 70, 63, 23, INK, True)
        self.text(f"Laju sampel {rate} Hz / {count} sampel / Derau {NOISE[noise][0].lower()}"
                  f" / Benih acak {seed}", 70, 105, 13, MINT, True)
        self.text("Kalibrasi laju sampel", 70, 137, 14, INK, True)
        self.text("Suar tertinggi 52 Hz. Pilih laju sampel di atas 104 Hz agar misi bisa dimulai.",
                  70, 158, 13)
        self.text("Deteksi frekuensi suar", 70, 187, 14, INK, True)
        self.text("FFT mengubah sampel antena menjadi spektrum. Puncak spektrum memberi",
                  70, 207, 13)
        self.text("perkiraan frekuensi suar. Gerbang terbuka jika selisih dari acuan paling besar",
                  70, 226, 13)
        self.text("0,5 Hz. Jika lebih besar, karakter menuju antena cadangan.", 70, 245, 13)
        self.text("Enter: Mulai    Esc/R: Ubah konfigurasi    Spasi: Jeda saat misi", 70, 283, 13, MINT, True)

    def calibration_failed(self, rate):
        self.panel((101, 93, 438, 163))
        self.text("Misi gagal", 125, 111, 23, GOLD, True)
        self.text("Berhenti pada 00:00. Laju sampel terlalu rendah.", 125, 147, 14, INK, True)
        self.text(f"Pada laju {rate} Hz, batas Nyquist adalah {rate // 2} Hz.", 125, 174, 13)
        self.text("Suar tertinggi 52 Hz. Pilih laju di atas 104 Hz.", 125, 194, 13)
        self.text("Enter/R: Ubah konfigurasi", 125, 222, 13, MINT, True)

    def active(self, mission):
        sector = mission.sector
        local = mission.local_time
        scan = mission.sector_scans.get(sector)
        backup_route = scan is not None and not scan.backup and not scan.success
        bypass = scan is not None and scan.backup and not scan.success
        gate_open = scan is not None and scan.success
        remaining = DURATION - int(mission.elapsed)
        self.text(f"{remaining // 60:02d}:{remaining % 60:02d}", 552, 23, 23, MINT, True)
        self.text(f"{sector + 1}/5  {BEACONS[sector][0]}", 16, 60, 14, INK, True)
        elevation = 24 if bypass else round(24 * min(1, (local - PRIMARY) / 6)) if backup_route else 0
        stage = self.scene.draw(sector, mission.elapsed, 44, elevation=elevation)
        approach = BACKUP if backup_route or (scan and scan.backup) else PRIMARY
        # The gate comes into view during the approach. Failed routes visibly divert upward.
        x = int(312 - min(110, max(0, local - (approach - 8)) * 13))
        color = MINT if gate_open else GOLD
        gate_y = 107 if backup_route or (scan and scan.backup) else 138
        pg.draw.line(stage, color, (x, gate_y), (x, 190), 2)
        pg.draw.rect(stage, EDGE, (x-12, gate_y-13, 25, 12))
        pg.draw.circle(stage, color, (x, gate_y-7), 3)
        if not gate_open:
            for y in range(gate_y+8, 187, 9):
                pg.draw.line(stage, "#b76a69", (x+1, y), (x+17, y), 1)
        if backup_route or bypass:
            pg.draw.line(stage, GOLD, (90, 176), (x-8, gate_y), 2)
        self.surface.blit(stage, (16, 82))
        self.panel((405, 59, 219, 252))
        self.text("Spektrum satu sisi", 416, 70, 14, MINT, True)
        if scan:
            self.plot(scan)
            self.text(f"Terdeteksi {number(scan.detected)} Hz", 416, 206, 14, MINT, True)
            self.text(f"Acuan {number(scan.reference)} Hz   Galat {number(scan.error)} Hz", 416, 230, 12)
            self.text(f"{scan.count} sampel / Resolusi {number(SAMPLE_RATE / scan.count)} Hz", 416, 250, 12, MUTED)
        else:
            self.text("Menunggu data antena utama.", 416, 139, 13, MUTED)
        if gate_open:
            status = "Gerbang terbuka"
        elif bypass:
            status = "Gerbang tertutup. Lewat jalur pintas."
        elif backup_route:
            status = "Menuju antena cadangan"
        else:
            status = f"Pemindaian dalam {max(0, PRIMARY-int(local))} detik"
        self.text(status, 416, 280, 12, MINT if gate_open else GOLD, True)
        self.text(f"Percobaan {len(mission.scans)}", 16, 333, 13, INK, True)
        self.text("Spasi: Jeda    R: Menu    Esc: Keluar", 415, 333, 11, MUTED)
        pg.draw.rect(self.surface, EDGE, (16, 318, 608, 4))
        pg.draw.rect(self.surface, MINT, (16, 318, round(608 * mission.elapsed / DURATION), 4))

    def plot(self, scan):
        x0, base, width, height = 421, 174, 185, 69
        magnitudes = [abs(c) for c in scan.coefficients[1:scan.count // 2 + 1]]
        peak = max(1, max(magnitudes, default=0))
        pg.draw.line(self.surface, EDGE, (x0, base), (x0 + width, base))
        for k, value in enumerate(magnitudes, 1):
            f = k * SAMPLE_RATE / scan.count
            x = x0 + round(width * f / (SAMPLE_RATE / 2))
            tone = MINT if f == scan.detected else "#729bb7"
            pg.draw.line(self.surface, tone, (x, base-1), (x, base-round(height * value / peak)), 2)
        for x, label in ((421, "0"), (509, "32"), (586, "64 Hz")):
            self.text(label, x, 181, 11, MUTED)

    def results(self, mission, primary):
        self.text("HASIL 05:00", 536, 27, 13, MINT, True)
        self.panel((16, 60, 608, 259))
        title = "Rincian pemindaian utama" if primary else "Hasil akhir per sektor"
        self.text(title, 29, 71, 17, MINT, True)
        for label, x in (("Sektor", 29), ("Acuan (Hz)", 178), ("Deteksi (Hz)", 270),
                         ("Galat (Hz)", 369), ("Percobaan", 465), ("Gerbang", 542)):
            self.text(label, x, 108, 12, MUTED, True)
        for sector, (name, _) in enumerate(BEACONS):
            scans = [s for s in mission.scans if s.sector == sector]
            scan = scans[0 if primary else -1]
            y = 135 + 32 * sector
            pg.draw.line(self.surface, EDGE, (29, y - 4), (610, y - 4))
            values = (name, number(scan.reference), number(scan.detected),
                      number(scan.error), str(1 if primary else len(scans)),
                      "Terbuka" if scan.success else "Tertutup")
            for x, label in zip((29, 178, 270, 369, 465, 542), values):
                self.text(label, x, y, 12, (MINT if scan.success else GOLD) if x == 542 else INK)
        self.text(f"Total pemindaian {len(mission.scans)}", 29, 296, 13, INK, True)
        self.text("U: Ganti rincian    Enter/R: Menu    Esc: Keluar", 326, 331, 11, MUTED)


def main():
    pg.init()
    try:
        window = pg.display.set_mode((1280, 720), pg.RESIZABLE)
        pg.display.set_caption("Kepler-X / Bab 11")
        surface = pg.Surface(SIZE)
        screen = Screen(surface)
        clock = pg.time.Clock()
        count_index, noise_index, seed_index, rate_index = 1, 0, 0, 1
        mission = notice = None
        primary = False
        rejected = False
        instructions = False
        while True:
            dt = clock.tick(60) / 1000
            if mission is not None:
                try:
                    mission.advance(dt)
                except NotImplementedError as error:
                    mission = None
                    notice = f"Lengkapi {error} di solvers/spectrum.py."
            for event in pg.event.get():
                if event.type == pg.QUIT:
                    return
                if event.type != pg.KEYDOWN:
                    continue
                key = event.key
                if instructions:
                    if key in (pg.K_ESCAPE, pg.K_r):
                        instructions = False
                        break
                    if key == pg.K_RETURN:
                        instructions = False
                        rejected = not calibration_passes(SAMPLE_RATES[rate_index])
                        if not rejected:
                            mission = Mission(SAMPLE_COUNTS[count_index], NOISE[noise_index][1],
                                              SEEDS[seed_index])
                            primary, notice = False, None
                        break
                    continue
                if key == pg.K_ESCAPE:
                    return
                if rejected:
                    if key in (pg.K_RETURN, pg.K_r):
                        rejected = False
                    continue
                if mission is not None:
                    if key == pg.K_r or (key == pg.K_RETURN and mission.finished):
                        mission = None
                    elif key == pg.K_SPACE and not mission.finished:
                        mission.paused = not mission.paused
                    elif key == pg.K_u and mission.finished:
                        primary = not primary
                elif key in (pg.K_LEFT, pg.K_RIGHT):
                    count_index = (count_index + (1 if key == pg.K_RIGHT else -1)) % len(SAMPLE_COUNTS)
                elif key == pg.K_d:
                    noise_index = (noise_index + 1) % len(NOISE)
                elif key == pg.K_s:
                    seed_index = (seed_index + 1) % len(SEEDS)
                elif key == pg.K_f:
                    rate_index = (rate_index + 1) % len(SAMPLE_RATES)
                elif key == pg.K_RETURN:
                    instructions = True
                    break
            screen.frame(mission, SAMPLE_COUNTS[count_index], noise_index, SEEDS[seed_index],
                         pg.time.get_ticks() / 1000, notice, primary, SAMPLE_RATES[rate_index], rejected, instructions)
            factor = min(window.get_width() / SIZE[0], window.get_height() / SIZE[1])
            frame = pg.transform.scale(surface, tuple(max(1, round(n * factor)) for n in SIZE))
            window.fill(BG)
            window.blit(frame, frame.get_rect(center=window.get_rect().center))
            pg.display.flip()
    finally:
        pg.quit()


if __name__ == "__main__":
    main()

