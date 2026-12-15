from cmath import exp
from math import pi, sin

import pytest

from solvers.spectrum import dominant_frequency, fft


@pytest.mark.parametrize("samples", [[3], [1, 0, -1, 0], [1j, 3, -2, 1, 0, 2, 4j, 8]])
def test_fft_matches_definition(samples):
    size = len(samples)
    direct = [sum(v * exp(-2j * pi * k * n / size) for n, v in enumerate(samples))
              for k in range(size)]
    assert fft(samples) == pytest.approx(direct)


@pytest.mark.parametrize("samples", [[], [1, 2, 3]])
def test_fft_rejects_invalid_lengths(samples):
    with pytest.raises(ValueError):
        fft(samples)


def test_frequency_ignores_dc_and_mirrored_bins():
    assert dominant_frequency([200, 7, 2, 6, 0, 100, 200, 100], 128) == 16


def test_frequency_includes_nyquist():
    assert dominant_frequency([500, 1, 2, 3, 9, 1, 2, 3], 128) == 64


def test_fft_detects_tone_with_dc_offset():
    wave = [5 + sin(2 * pi * 27 * n / 128) for n in range(128)]
    assert dominant_frequency(fft(wave), 128) == 27


@pytest.mark.parametrize(("coefficients", "rate"), [([1], 128), ([1, 2], 0)])
def test_frequency_requires_valid_input(coefficients, rate):
    with pytest.raises(ValueError):
        dominant_frequency(coefficients, rate)

