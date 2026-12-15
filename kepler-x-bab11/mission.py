from dataclasses import dataclass
from math import isfinite, pi, sin
from random import Random

from solvers import spectrum

SAMPLE_RATE = 128
SAMPLE_RATES = (64, 96, SAMPLE_RATE)
SAMPLE_COUNTS = (32, 64, 128)
NOISE = (("Rendah", 0.15), ("Sedang", 0.85), ("Tinggi", 2.40))
BEACONS = (
    ("Kanopi Selvara", 20), ("Tebing Lumut", 27), ("Reruntuhan Sinyal", 36),
    ("Jembatan Akar", 43), ("Stasiun Arunika", 52),
)
SECTOR_SECONDS = 60
DURATION = len(BEACONS) * SECTOR_SECONDS
PRIMARY = 32
BACKUP = 52
TOLERANCE = 0.5


def calibration_passes(sample_rate):
    return sample_rate > 2 * max(frequency for _, frequency in BEACONS)


def samples(count, frequency, noise, seed):
    rng = Random(seed)
    return [
        sin(2 * pi * frequency * n / SAMPLE_RATE)
        + 0.45 * sin(2 * pi * 12 * n / SAMPLE_RATE)
        + rng.uniform(-noise, noise)
        for n in range(count)
    ]


@dataclass(frozen=True)
class Scan:
    sector: int
    backup: bool
    count: int
    wave: list
    coefficients: list
    reference: float
    detected: float

    @property
    def error(self):
        return abs(self.detected - self.reference)

    @property
    def success(self):
        return self.error <= TOLERANCE


class Mission:
    def __init__(self, count, noise, seed=42):
        self.count = count
        self.noise = noise
        self.seed = seed
        self.elapsed = 0.0
        self.paused = False
        self.scans = []
        self.sector_scans = {}
        self.scheduled = [(i * SECTOR_SECONDS + second, i, second == BACKUP)
                          for i in range(len(BEACONS)) for second in (PRIMARY, BACKUP)]
        self.cursor = 0

    @property
    def finished(self):
        return self.elapsed >= DURATION

    @property
    def sector(self):
        return min(len(BEACONS) - 1, int(self.elapsed // SECTOR_SECONDS))

    @property
    def local_time(self):
        return self.elapsed - self.sector * SECTOR_SECONDS

    def analyze(self, sector, backup):
        reference = BEACONS[sector][1]
        count = max(self.count, 128) if backup else self.count
        noise = self.noise / 2 if backup else self.noise
        wave = samples(count, reference, noise, self.seed + 101 * sector + int(backup))
        coefficients = spectrum.fft(wave)
        detected = spectrum.dominant_frequency(coefficients, SAMPLE_RATE)
        if len(coefficients) != count or not isfinite(detected) or not 0 < detected <= SAMPLE_RATE / 2:
            raise ValueError("Periksa panjang keluaran FFT dan frekuensi hasil deteksi.")
        return Scan(sector, backup, count, wave, coefficients, reference, detected)

    def advance(self, seconds):
        if self.paused or self.finished:
            return
        end = min(DURATION, self.elapsed + seconds)
        while self.cursor < len(self.scheduled):
            moment, sector, backup = self.scheduled[self.cursor]
            if moment > end:
                break
            if not backup or not self.sector_scans[sector].success:
                scan = self.analyze(sector, backup)
                self.sector_scans[sector] = scan
                self.scans.append(scan)
            self.cursor += 1
        self.elapsed = end

