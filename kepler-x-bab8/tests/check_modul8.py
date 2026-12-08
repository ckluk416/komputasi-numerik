"""Uji solver mahasiswa dengan python -m pytest -q tests/check_modul8.py."""

import pytest

from solvers import modul8_regresi


@pytest.mark.parametrize(("target", "expected"), [(-1, 4.0), (1, 2.0), (3, 8.0)])
def test_interpolasi_lagrange(target, expected):
    # Nodes sample y = x² - x + 2. The targets include one node and two other points.
    x = [-1, 0, 2]
    y = [4, 2, 4]
    assert modul8_regresi.interpolasi_lagrange(x, y, target) == pytest.approx(expected)


@pytest.mark.parametrize(("x", "y", "expected"), [
    ([0, 1, 2], [2, 5, 8], (2.0, 3.0)),
    ([-2, 0, 2], [5, 5, 5], (5.0, 0.0)),
    ([0, 1, 2], [1, 4, 3], (5 / 3, 1.0)),
])
def test_regresi_linier(x, y, expected):
    assert modul8_regresi.regresi_linier(x, y) == pytest.approx(expected)


@pytest.mark.parametrize(("x", "y", "expected"), [
    ([-1, 0, 1, 2], [5, 2, 1, 2], (2.0, -2.0, 1.0)),
    ([0, 1, 2, 3], [-1, 1, 3, 5], (-1.0, 2.0, 0.0)),
    ([-2, -1, 0, 1, 2], [4, -3, 7, -1, 8], (1.0, 1.0, 1.0)),
])
def test_kuadrat_terkecil_orde2(x, y, expected):
    assert modul8_regresi.kuadrat_terkecil_orde2(x, y) == pytest.approx(expected, abs=1e-9)
