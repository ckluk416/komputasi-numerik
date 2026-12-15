"""Langkah optimasi untuk simulasi Bab 10."""
from math import exp

from objective import clamp, cost, curvature, gradient
from solvers.step import Step


def gradient_descent_step(x, rate):
    """Ambil satu langkah gradien, batasi kandidat, lalu kembalikan Step."""
    slope = gradient(x)
    candidate = clamp(x - rate * slope)
    return Step(candidate, cost(candidate), True, f"J' {slope:.3f}  langkah {-rate * slope:+.3f}")


def newton_step(x, value, fallback_rate):
    """Ambil satu langkah Newton dengan cadangan gradien."""
    slope = gradient(x)
    bend = curvature(x)
    if bend > 1e-6:
        correction = max(-0.35, min(0.35, slope / bend))
        label = f"J'' {bend:.3f}  koreksi {-correction:+.3f}"
    else:
        correction = fallback_rate * slope
        label = f"J'' {bend:.3f}  cadangan {-correction:+.3f}"
    candidate = clamp(x - correction)
    candidate_cost = cost(candidate)
    return Step(candidate, candidate_cost, candidate_cost <= value, label)


def annealing_step(x, value, iteration, rng):
    """Ambil satu langkah anil tersimulasi memakai rng yang diberikan."""
    temperature = 0.7 * 0.94 ** (iteration - 1)
    radius = 0.55 + temperature
    candidate = clamp(x + rng.uniform(-radius, radius))
    candidate_cost = cost(candidate)
    delta = candidate_cost - value
    if delta <= 0:
        return Step(candidate, candidate_cost, True, f"T {temperature:.3f}  dJ {delta:.3f}  turun")
    chance = exp(-delta / temperature)
    draw = rng.random()
    return Step(candidate, candidate_cost, draw < chance,
                f"T {temperature:.3f}  dJ {delta:.3f}  p {chance:.3f}  u {draw:.3f}")
