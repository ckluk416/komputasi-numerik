from math import ceil
import pygame as pg

from mission import DEFAULT_BUDGET, DURATION, SECTORS, Mission
from objective import HIGH, LOW, cost
from optimization import METHODS
from scene import Scene

SIZE = (640, 360)
BG, PANEL, LINE = "#0c1523", "#111f2e", "#284252"
INK, MUTED, MINT, GOLD = "#edf6eb", "#a6bfca", "#82f6bd", "#ffc478"
RATES = (0.04, 0.08, 0.16)
BUDGETS = (DEFAULT_BUDGET, 2.4, 4.0)
STARTS = (-1.45, -0.4, 0.4, 1.45)
SEEDS = (42, 7, 91)


def decimal(x, places=3):
    return f"{x:.{places}f}".replace(".", ",")


class Screen:
    def __init__(self, canvas):
        self.canvas = canvas
        self.scene = Scene()
        self.fonts = {(size, bold): pg.font.SysFont("Arial", size, bold=bold)
                      for size in (10, 11, 12, 13, 14, 17, 19, 24, 29) for bold in (False, True)}
        self.curve = [(LOW + i * (HIGH - LOW) / 180, cost(LOW + i * (HIGH - LOW) / 180))
                      for i in range(181)]

    def text(self, label, x, y, size=12, color=INK, bold=False):
        self.canvas.blit(self.fonts[size, bold].render(label, True, color), (x, y))

    def box(self, rect, color=PANEL, border=LINE):
        pg.draw.rect(self.canvas, color, rect, border_radius=5)
        pg.draw.rect(self.canvas, border, rect, width=1, border_radius=5)

    def graph(self, opt):
        x0, y0, w, h = 414, 97, 194, 91
        # Clip the upper ends to show the two minima clearly.
        ceiling = 3.75

        def pos(x, y):
            return (round(x0 + (x - LOW) / (HIGH - LOW) * w),
                    round(y0 + h - min(y, ceiling) / ceiling * h))

        for tick in (0, 1, 2, 3):
            _, y = pos(0, tick)
            pg.draw.line(self.canvas, LINE, (x0, y), (x0+w, y))
            self.text(str(tick), x0-10, y-6, 10, MUTED)
        for tick in (-2, -1, 0, 1, 2):
            x, _ = pos(tick, 0)
            self.text(str(tick), x-4, y0+h+3, 10, MUTED)
        points = [pos(x, y) for x, y in self.curve if y <= ceiling]
        pg.draw.lines(self.canvas, "#79a2b9", False, points, 2)
        if opt.step:
            x, y = pos(opt.step.candidate, opt.step.value)
            pg.draw.circle(self.canvas, GOLD, (x, y), 6, 1)
        pg.draw.circle(self.canvas, MINT, pos(opt.x, opt.value), 4)
        pg.draw.circle(self.canvas, INK, pos(opt.best_x, opt.best_cost), 2)
        self.text("Aktif", 405, 209, 11, MINT)
        self.text("Kandidat", 448, 209, 11, GOLD)
        self.text("Terbaik", 519, 209, 11, INK)

    def frame(self, method, start, seed, rate, mission, preview_time, notice=None, budget=DEFAULT_BUDGET, instructions=False):
        self.canvas.fill(BG)
        self.text("KEPLER-X  /  BAB 10", 16, 10, 11, MINT, True)
        self.text("Kalibrasi Daya Pulsa", 16, 24, 24, INK, True)
        if mission is None:
            if instructions:
                self.instructions(method, start, seed, rate, budget)
            else:
                self.menu(method, start, seed, rate, preview_time, notice, budget)
            return
        opt = mission.optimizer
        elapsed = mission.elapsed
        name = SECTORS[mission.sector]
        remaining = ceil(DURATION - elapsed)
        self.text("SISA WAKTU", 523, 9, 10, MUTED, True)
        self.text(f"{remaining // 60:02d}:{remaining % 60:02d}", 523, 20, 24, INK, True)
        self.text(f"{mission.sector+1}/5  {name}", 16, 64, 13, INK, True)
        self.text("AKSI OTOMATIS", 294, 66, 10, MINT, True)
        self.canvas.blit(self.scene.draw(mission.sector, elapsed, mission.altitude, mission.encounter), (16, 86))
        self.box((398, 60, 226, 255))
        self.text("Kurva biaya J(x)", 405, 68, 14, INK, True)
        self.graph(opt)
        self.text(method, 405, 230, 13, INK, True)
        self.text(f"Setelan aktif {decimal(opt.x)}", 405, 249, 12, MINT, True)
        self.text(f"Biaya {decimal(opt.value)}", 528, 249, 12, MINT, True)
        self.text(f"Iterasi {opt.evaluations-1}/60   Evaluasi {opt.evaluations}", 405, 265, 12, MUTED)
        if opt.step:
            status = "Diterima" if opt.step.accepted else "Ditolak"
            self.text(f"Kandidat {status.lower()}", 405, 283, 11, GOLD)
            self.text(opt.step.detail.replace(".", ","), 405, 298, 11, MUTED)
        else:
            self.text("Kandidat pertama diuji pada detik ke-5.", 405, 284, 11, MUTED)
        pg.draw.rect(self.canvas, LINE, (16, 322, 608, 4), border_radius=2)
        pg.draw.rect(self.canvas, MINT, (16, 322, round(608 * elapsed / DURATION), 4), border_radius=2)
        for minute in range(1, 5):
            x = 16 + round(608 * minute / 5)
            pg.draw.line(self.canvas, BG, (x,322), (x,325))
        self.text(f"Drone nonaktif {mission.neutralized}    Drone lolos {mission.escaped}", 16, 334, 12, INK)
        self.text("Spasi: Jeda    R: Menu    Esc: Keluar", 412, 334, 11, MUTED)
        if mission.failed:
            self.calibration_failed(mission)
        elif mission.finished:
            self.results(mission, start)
        elif mission.paused:
            self.box((188, 128, 260, 87), BG, MINT)
            self.text("Misi dijeda", 209, 141, 24, INK, True)
            self.text("Tekan Spasi untuk melanjutkan.", 209, 180, 14, MUTED)

    def menu(self, method, start, seed, rate, t, notice, budget):
        self.text("SIMULASI 5 MENIT", 497, 28, 13, MINT, True)
        self.canvas.blit(self.scene.draw(0, t, 46, preview=True), (16, 63))
        self.box((399, 63, 225, 257))
        self.text("Metode optimasi", 413, 76, 17, INK, True)
        for i, label in enumerate(METHODS):
            y = 106 + i * 31
            active = label == method
            self.box((411, y, 201, 26), "#1c3b3a" if active else PANEL, MINT if active else LINE)
            self.text(f"{i+1}    {label}", 420, y+5, 12, MINT if active else INK, active)
        self.text(f"Titik awal  {decimal(start, 2)}", 413, 203, 14)
        self.text(f"Seed  {seed}     Langkah  {decimal(rate, 2)}", 413, 223, 13)
        self.text(f"B  Anggaran awal  {decimal(budget, 2)}", 413, 243, 13, GOLD, True)
        self.text("Panah: Titik awal   S: Seed   A: Langkah", 413, 265, 11, MUTED)
        self.text("Enter: Buka petunjuk", 413, 287, 17, MINT, True)
        self.text("Pelari bergerak, melompat, dan menembak otomatis.", 16, 302, 13, INK)
        self.text(notice or "Lima sektor. Satu kandidat setiap lima detik.", 16, 324, 12, GOLD if notice else MUTED)

    def instructions(self, method, start, seed, rate, budget):
        self.box((48, 49, 544, 267), BG, MINT)
        self.text("Petunjuk sebelum misi", 70, 63, 24, INK, True)
        self.text(method, 70, 102, 14, MINT, True)
        settings = f"Titik awal {decimal(start, 2)} / Anggaran {decimal(budget, 2)} / Benih acak {seed}"
        if method != METHODS[2]:
            settings += f" / Ukuran langkah {decimal(rate, 2)}"
        self.text(settings, 70, 122, 13)
        self.text("Kalibrasi pada detik kelima", 70, 151, 14, INK, True)
        self.text("Misi gagal jika biaya pada titik awal lebih besar dari anggaran.", 70, 171, 13)
        self.text("Optimasi setelan pulsa", 70, 199, 14, INK, True)
        self.text("Setiap lima detik, metode menguji satu setelan baru. Lihat posisi kandidat",
                  70, 219, 13)
        self.text("pada grafik biaya. Setelan aktif memengaruhi peluang menonaktifkan drone.",
                  70, 238, 13)
        self.text("Enter: Mulai    Esc/R: Ubah konfigurasi    Spasi: Jeda saat misi", 70, 283, 13, MINT, True)

    def calibration_failed(self, mission):
        self.box((101, 87, 438, 171), BG, GOLD)
        self.text("Misi gagal", 121, 103, 24, GOLD, True)
        self.text("Berhenti pada 00:05. Biaya awal melebihi anggaran.", 121, 144, 14, INK, True)
        self.text(f"Biaya awal {decimal(mission.initial_cost)} / Anggaran {decimal(mission.budget)}",
                  121, 174, 14, INK)
        self.text("Enter/R: Kembali ke konfigurasi", 121, 222, 13, MINT)

    def results(self, mission, start):
        opt = mission.optimizer
        self.box((101, 65, 438, 254), BG, MINT)
        self.text("Misi selesai", 121, 81, 29, INK, True)
        self.text(f"{opt.method}   /   05:00", 121, 120, 14, MINT, True)
        self.text("Biaya awal", 121, 150, 13, MUTED)
        self.text("Biaya akhir", 260, 150, 13, MUTED)
        self.text("Biaya terbaik", 398, 150, 13, MUTED)
        for x, val in zip((121, 260, 398), (cost(start), opt.value, opt.best_cost)):
            self.text(decimal(val), x, 169, 24, INK, True)
        basin = "kanan" if opt.best_x > 0 else "kiri" if opt.best_x < 0 else "pusat"
        self.text(f"Setelan terbaik {decimal(opt.best_x)}   /   Sisi {basin}", 121, 210, 14, MINT)
        self.text(f"{opt.evaluations} evaluasi   /   {mission.neutralized} drone dinonaktifkan", 121, 237, 13)
        self.text("Enter atau R  Kembali ke menu", 121, 280, 13, GOLD, True)


def main():
    pg.init()
    try:
        window = pg.display.set_mode((1280, 720), pg.RESIZABLE)
        pg.display.set_caption("Kepler-X / Bab 10")
        canvas = pg.Surface(SIZE)
        screen = Screen(canvas)
        clock = pg.time.Clock()
        method = METHODS[0]
        index_start, index_seed, index_rate, index_budget = 0, 0, 1, 0
        mission = None
        notice = None
        instructions = False
        while True:
            tick = clock.tick(60) / 1000
            # Account for the time spent in the previous state before acting on new keys.
            if mission is not None:
                try:
                    mission.advance(tick)
                except NotImplementedError as error:
                    notice = f'Lengkapi {error} terlebih dahulu.'
                    mission = None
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
                        notice = None
                        mission = Mission(method, STARTS[index_start], SEEDS[index_seed],
                                          RATES[index_rate], BUDGETS[index_budget])
                        break
                    continue
                if key == pg.K_ESCAPE:
                    return
                if mission is not None:
                    if key == pg.K_r or mission.finished and key == pg.K_RETURN:
                        mission = None
                    elif key == pg.K_SPACE and not mission.finished:
                        mission.paused = not mission.paused
                    continue
                if key in (pg.K_1, pg.K_2, pg.K_3):
                    method = METHODS[key - pg.K_1]
                elif key in (pg.K_LEFT, pg.K_RIGHT):
                    index_start = (index_start + (1 if key == pg.K_RIGHT else -1)) % len(STARTS)
                elif key == pg.K_s:
                    index_seed = (index_seed + 1) % len(SEEDS)
                elif key == pg.K_a:
                    index_rate = (index_rate + 1) % len(RATES)
                elif key == pg.K_b:
                    index_budget = (index_budget + 1) % len(BUDGETS)
                elif key == pg.K_RETURN:
                    instructions = True
                    break
            screen.frame(method, STARTS[index_start], SEEDS[index_seed], RATES[index_rate],
                         mission, pg.time.get_ticks()/1000, notice, BUDGETS[index_budget], instructions)
            scale = min(window.get_width() / SIZE[0], window.get_height() / SIZE[1])
            viewport = (max(1, round(SIZE[0]*scale)), max(1, round(SIZE[1]*scale)))
            window.fill(BG)
            frame = pg.transform.scale(canvas, viewport)
            window.blit(frame, frame.get_rect(center=window.get_rect().center))
            pg.display.flip()
    finally:
        pg.quit()


if __name__ == "__main__":
    main()

