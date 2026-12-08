"""Uji solver mahasiswa dengan python -m pytest -q tests/check_modul9.py."""

import random

import pytest

from solvers import modul9_montecarlo as solver


@pytest.fixture
def sample_pair(monkeypatch):
    numbers = iter((1.0, 1.0, 3.0, 5.0, 0.0, 2.0, 4.0, 4.0))

    def uniform(low, high):
        value = next(numbers)
        assert low <= value <= high
        return value

    monkeypatch.setattr(random, "uniform", uniform)
    return [(1., 1.), (3., 5.), (0., 2.), (4., 4.)]


@pytest.mark.parametrize(("limit", "expected"), [(5, 24), (2, 12), (-1, 0)])
def test_estimate_area(sample_pair, limit, expected):
    estimate, points = solver.estimasi_luas_mc(4, (0, 4), (0, 6), lambda x, _y: x < limit)
    assert estimate == pytest.approx(expected)
    assert points == [(x, y, x < limit) for x, y in sample_pair]


@pytest.mark.parametrize(("depth", "expected"), [
    (lambda _x, _y: 2, 48),
    (lambda x, y: y if x < 2 else 0, 18),
    (lambda _x, _y: 0, 0),
])
def test_estimate_volume(sample_pair, depth, expected):
    seen = []

    def observed(x, y):
        seen.append((x, y))
        return depth(x, y)

    volume = solver.estimasi_volume_mc(4, (0, 4), (0, 6), observed)
    assert volume == pytest.approx(expected)
    assert seen == sample_pair
