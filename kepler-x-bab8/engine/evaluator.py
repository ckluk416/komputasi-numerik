"""Data misi dan penilaian numerik tanpa dependensi Pygame."""

from dataclasses import dataclass
from math import fsum, isfinite, sqrt
from numbers import Real

from config import SHIELD_RADIUS, SHIP_X


def relay_truth(x):
    offset = x - 100
    return 57 + 0.005 * offset ** 2 - 0.000022 * offset ** 3


RELAY_X = (24, 57, 96, 145, 184)
RELAY_Y = tuple(relay_truth(x) for x in RELAY_X)
SENSOR_X = tuple(range(20, 128, 6))
NOISE = (-2, 1, 3, -1, 0, -3, 2, 0, -2, 2, -1, 1, 0, 2, -3, 1, -1, 0)


@dataclass(frozen=True)
class Storm:
    name: str
    order: int

    def truth(self, x):
        if self.order == 1:
            return 23 + 0.34 * x
        return 70 + 0.03 * x + 0.003 * (x - 117) ** 2

    @property
    def samples(self):
        return tuple((x, self.truth(x) + noise) for x, noise in zip(SENSOR_X, NOISE))


STORMS = (Storm("Lurus", 1), Storm("Lengkung", 2))


@dataclass(frozen=True)
class Signal:
    points: tuple
    valid: bool
    message: str


def finite(value):
    return isinstance(value, Real) and not isinstance(value, bool) and isfinite(value)


def measure_signal(interpolator):
    def evaluate(x):
        result = interpolator(list(RELAY_X), list(RELAY_Y), x)
        if not finite(result):
            raise ValueError("Interpolasi harus menghasilkan angka hingga.")
        return float(result)

    first, last = RELAY_X[0], RELAY_X[-1]
    x_values = (first + (last - first) * i / 99 for i in range(100))
    points = tuple((x, evaluate(x)) for x in x_values)
    if any(not 4 <= y <= 153 for _, y in points):
        return Signal(points, False, "Kurva keluar dari radar.")
    if any(abs(evaluate(x) - y) >= 1e-5 for x, y in zip(RELAY_X, RELAY_Y)):
        return Signal(points, False, "Kurva meleset dari relay.")
    for left, right in zip(RELAY_X, RELAY_X[1:]):
        middle = (left + right) / 2
        if abs(evaluate(middle) - relay_truth(middle)) >= 1e-5:
            return Signal(points, False, "Nilai di antara relay keliru.")
    return Signal(points, True, "Radar tersambung.")


@dataclass(frozen=True)
class Fit:
    points: tuple
    predicted: float
    actual: float
    rmse: float

    @property
    def miss(self):
        return abs(self.predicted - self.actual)

    @property
    def blocked(self):
        return self.miss <= SHIELD_RADIUS


def measure_fit(storm, order, solver):
    x_data, y_data = zip(*storm.samples)
    coefficients = solver(list(x_data), list(y_data))
    if not isinstance(coefficients, (tuple, list)) or len(coefficients) != order + 1:
        raise ValueError("Jumlah koefisien model keliru.")
    if not all(finite(value) for value in coefficients):
        raise ValueError("Koefisien harus angka hingga.")

    def predict(x):
        y = fsum(a * x ** i for i, a in enumerate(coefficients))
        if not finite(y) or abs(y) > 1e6:
            raise ValueError("Prediksi di luar rentang numerik radar.")
        return y

    squared = ((predict(x) - y) ** 2 for x, y in storm.samples)
    rmse = sqrt(fsum(squared) / len(storm.samples))
    points = tuple((x, predict(x)) for x in range(x_data[0], SHIP_X + 1, 2))
    return Fit(points, predict(SHIP_X), storm.truth(SHIP_X), rmse)


def score(fit, storm, order, hp, battery):
    """Apply the explicit thresholds in the Bab 8 rubric."""
    if not fit.blocked:
        hp = max(0, hp - 25)
    if order > storm.order:
        battery = max(0, battery - 10)
    stars = 0 if hp == 0 else 1
    if fit.blocked:
        stars = 3 if fit.miss < 4 and order == storm.order else 2
    return hp, battery, stars
