"""Lengkapi dua estimator Monte Carlo pada jobsheet Bab 9."""

import random
from collections.abc import Callable

Bounds = tuple[float, float]
Point = tuple[float, float, bool]


def _luas_kotak(x_bounds: Bounds, y_bounds: Bounds) -> float:
    return (x_bounds[1] - x_bounds[0]) * (y_bounds[1] - y_bounds[0])


def estimasi_luas_mc(
    n_sampel: int, x_bounds: Bounds, y_bounds: Bounds, cek_dalam_danau: Callable[[float, float], bool]
) -> tuple[float, list[Point]]:
    """Kembalikan estimasi luas dan daftar (x, y, is_hit) dalam urutan sampling."""
    titik = []
    n_hit = 0
    for _ in range(n_sampel):
        x = random.uniform(*x_bounds)
        y = random.uniform(*y_bounds)
        hit = bool(cek_dalam_danau(x, y))
        n_hit += hit
        titik.append((x, y, hit))
    return _luas_kotak(x_bounds, y_bounds) * n_hit / n_sampel, titik


def estimasi_volume_mc(
    n_sampel: int, x_bounds: Bounds, y_bounds: Bounds, fungsi_kedalaman: Callable[[float, float], float]
) -> float:
    """Kembalikan estimasi volume dari rata-rata kedalaman seluruh titik."""
    total = 0.0
    for _ in range(n_sampel):
        x = random.uniform(*x_bounds)
        y = random.uniform(*y_bounds)
        total += fungsi_kedalaman(x, y)
    return _luas_kotak(x_bounds, y_bounds) * total / n_sampel
