from cmath import exp
from math import pi


def fft(samples):
    """Kembalikan N koefisien DFT kompleks tanpa normalisasi."""
    n = len(samples)
    if n == 0 or n & (n - 1):
        raise ValueError("Panjang sampel harus pangkat dua dan lebih besar dari nol.")
    if n == 1:
        return [complex(samples[0])]
    even = fft(samples[0::2])
    odd = fft(samples[1::2])
    result = [0j] * n
    for k in range(n // 2):
        twiddle = exp(-2j * pi * k / n) * odd[k]
        result[k] = even[k] + twiddle
        result[k + n // 2] = even[k] - twiddle
    return result


def dominant_frequency(coefficients, sample_rate):
    """Kembalikan frekuensi bin nonnol terbesar dalam Hz."""
    n = len(coefficients)
    if n < 2 or sample_rate <= 0:
        raise ValueError("Butuh minimal dua koefisien dan laju sampel positif.")
    best = 1
    for k in range(2, n // 2 + 1):
        if abs(coefficients[k]) > abs(coefficients[best]):
            best = k
    return best * sample_rate / n
