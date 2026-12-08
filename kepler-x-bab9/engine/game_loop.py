import json
from dataclasses import dataclass, field
from enum import Enum, auto

from config import ROOT, SAMPLE_OPTIONS, SCAN_MS, SEEDS, VOLUME_MS
from engine.evaluator import BOX_AREA, Lake, Scan, area_scan, battery_at, percent_error, rating, volume_scan


class Phase(Enum):
    READY = auto()
    SCANNING = auto()
    AREA = auto()
    VOLUME = auto()
    RESULT = auto()


@dataclass
class Game:
    lake: Lake
    solver: object
    phase: Phase = Phase.READY
    option: int = 2
    seed_index: int = 0
    elapsed: int = 0
    visible: int = 0
    scan: Scan | None = None
    hits: list[int] = field(default_factory=list)
    volume: float | None = None
    demo_volume: float | None = None
    demo: bool = False
    stars: int = 0
    message: str = "Pilih jumlah drone, lalu tekan Enter."

    @property
    def n(self):
        return SAMPLE_OPTIONS[self.option]

    @property
    def seed(self):
        return SEEDS[self.seed_index]

    @property
    def battery(self):
        return battery_at(self.visible)

    @property
    def displayed_area(self):
        if self.visible == 0:
            return None
        if self.visible == self.n:
            return self.scan.estimate
        return BOX_AREA * self.hits[self.visible] / self.visible

    @property
    def area_error(self):
        return percent_error(self.scan.estimate, self.lake.area)

    @property
    def volume_error(self):
        return percent_error(self.volume, self.lake.volume)

    def reset(self):
        option, seed_index = self.option, self.seed_index
        self.__init__(self.lake, self.solver, option=option, seed_index=seed_index)

    def command(self, key):
        if key == "n":
            self.reset()
        elif self.phase == Phase.READY:
            if key in {"left", "right"}:
                self.option = (self.option + (-1 if key == "left" else 1)) % len(SAMPLE_OPTIONS)
            elif key == "s":
                self.seed_index = (self.seed_index + 1) % len(SEEDS)
            elif key == "d":
                self.start_demo()
            elif key == "enter":
                self.start_scan()
        elif self.phase == Phase.AREA and key == "enter":
            self.start_volume()
        elif self.phase == Phase.RESULT and key in {"enter", "r"}:
            self.reset()

    def start_demo(self):
        with (ROOT / "assets" / "demo_scan.json").open(encoding="utf-8") as source:
            data = json.load(source)
        points = tuple(tuple(point) for point in data["points"])
        self.option = SAMPLE_OPTIONS.index(len(points))
        self.seed_index = SEEDS.index(data["seed"])
        self.demo = True
        self.demo_volume = data["volume"]
        self.animate_scan(Scan(data["area"], points))

    def start_scan(self):
        try:
            scan = area_scan(self.lake, self.n, self.seed, self.solver.estimasi_luas_mc)
        except NotImplementedError:
            self.message = "Isi estimasi_luas_mc terlebih dahulu."
        except Exception as error:
            self.message = f"Pemindaian gagal. {error}"
        else:
            self.animate_scan(scan)

    def animate_scan(self, scan):
        self.scan = scan
        self.hits = self.scan.hit_prefix()
        self.elapsed = 0
        self.phase = Phase.SCANNING
        self.message = "Drone memindai kotak danau."

    def start_volume(self):
        try:
            self.volume = self.demo_volume if self.demo else volume_scan(
                self.lake, self.scan, self.seed, self.solver.estimasi_volume_mc
            )
        except NotImplementedError:
            self.message = "Isi estimasi_volume_mc terlebih dahulu."
        except Exception as error:
            self.message = f"Integrasi gagal. {error}"
        else:
            self.elapsed = 0
            self.phase = Phase.VOLUME
            self.message = "Mengintegrasikan kedalaman sampel."

    def advance(self, dt):
        if self.phase == Phase.SCANNING:
            self.elapsed = min(self.elapsed + dt, SCAN_MS)
            self.visible = self.n * self.elapsed // SCAN_MS
            if self.elapsed == SCAN_MS:
                if self.battery == 0:
                    self.phase = Phase.RESULT
                    self.message = "Baterai habis. Volume belum dihitung."
                else:
                    self.phase = Phase.AREA
                    self.message = "Pindai selesai. Tekan Enter untuk volume."
        elif self.phase == Phase.VOLUME:
            self.elapsed += dt
            if self.elapsed >= VOLUME_MS:
                self.stars = rating(max(self.area_error, self.volume_error), self.battery)
                self.phase = Phase.RESULT
                if self.stars:
                    self.message = "Estimasi diterima. Pasokan terverifikasi."
                elif self.volume_error >= 5:
                    self.message = "Galat volume terlalu besar."
                else:
                    self.message = "Galat luas terlalu besar."
