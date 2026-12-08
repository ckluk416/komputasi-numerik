"""Mask geometry, sampling contract, and mission scoring."""

import random
from dataclasses import dataclass
from math import floor, fsum, isclose, isfinite
from numbers import Real

from config import X_BOUNDS, Y_BOUNDS

BOX_AREA = (X_BOUNDS[1] - X_BOUNDS[0]) * (Y_BOUNDS[1] - Y_BOUNDS[0])
LAKE_COLOR = (228, 240, 255)


def lake_depth(x, y):
    return 1.4 + x / 112 + y / 164


@dataclass(frozen=True)
class Lake:
    pixels: frozenset

    @classmethod
    def from_mask(cls, image):
        points = frozenset(
            (x, y) for y in range(image.get_height()) for x in range(image.get_width())
            if tuple(image.get_at((x, y)))[:3] == LAKE_COLOR
        )
        if not points or any(
            not (X_BOUNDS[0] <= x < X_BOUNDS[1] and Y_BOUNDS[0] <= y < Y_BOUNDS[1])
            for x, y in points
        ):
            raise ValueError("Mask danau harus berada di dalam kotak pindai.")
        return cls(points)

    def contains(self, x, y):
        return (floor(x), floor(y)) in self.pixels

    def depth(self, x, y):
        return lake_depth(x, y) if self.contains(x, y) else 0.0

    @property
    def area(self):
        return len(self.pixels)

    @property
    def volume(self):
        # A linear depth integrates exactly at the center of each unit pixel.
        return fsum(lake_depth(x + 0.5, y + 0.5) for x, y in self.pixels)


@dataclass(frozen=True)
class Scan:
    estimate: float
    points: tuple

    def hit_prefix(self):
        counts = [0]
        for _, _, hit in self.points:
            counts.append(counts[-1] + int(hit))
        return counts


def finite(value):
    return isinstance(value, Real) and not isinstance(value, bool) and isfinite(value)


def seeded(seed, method, *args):
    state = random.getstate()
    random.seed(seed)
    try:
        return method(*args)
    finally:
        random.setstate(state)


def area_scan(lake, n, seed, solver):
    estimate, points = seeded(seed, solver, n, X_BOUNDS, Y_BOUNDS, lake.contains)
    if not finite(estimate):
        raise ValueError("Estimasi luas harus angka hingga.")
    if not isinstance(points, list) or len(points) != n:
        raise ValueError("Kembalikan tepat N titik sebagai list.")
    for x, y, hit in points:
        if not (finite(x) and finite(y) and X_BOUNDS[0] <= x <= X_BOUNDS[1]
                and Y_BOUNDS[0] <= y <= Y_BOUNDS[1]):
            raise ValueError("Titik di luar kotak pindai.")
        if not isinstance(hit, bool) or hit != lake.contains(x, y):
            raise ValueError("Status hit harus mengikuti mask danau.")
    return Scan(float(estimate), tuple(points))


def volume_scan(lake, scan, seed, solver):
    position = 0

    def read_depth(x, y):
        nonlocal position
        if position >= len(scan.points):
            raise ValueError("Kedalaman dipanggil lebih dari N kali.")
        expected_x, expected_y, _ = scan.points[position]
        if not (isclose(x, expected_x, abs_tol=1e-10, rel_tol=0)
                and isclose(y, expected_y, abs_tol=1e-10, rel_tol=0)):
            raise ValueError("Urutan sampel berbeda. Ambil x lalu y dengan random.uniform.")
        position += 1
        return lake.depth(x, y)

    value = seeded(seed, solver, len(scan.points), X_BOUNDS, Y_BOUNDS, read_depth)
    if position != len(scan.points):
        raise ValueError("Hitung kedalaman untuk semua N sampel.")
    if not finite(value):
        raise ValueError("Estimasi volume harus angka hingga.")
    return float(value)


def battery_at(n):
    return max(0, 100 - n // 100)


def percent_error(value, reference):
    return abs(value - reference) / reference * 100


def rating(error, battery):
    if error >= 5 or battery <= 0:
        return 0
    if error < 1.5 and battery > 50:
        return 3
    if error < 2.5 and battery > 30:
        return 2
    return 1
