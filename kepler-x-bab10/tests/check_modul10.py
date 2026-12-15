import pytest

from objective import cost
from solvers.optimizers import annealing_step, gradient_descent_step, newton_step
from solvers.step import Step


@pytest.mark.parametrize("x, rate, expected", [(-1.45, 0.08, -0.91844), (1.0, 8.0, 2.0)])
def test_gradient_descent(x, rate, expected):
    step = gradient_descent_step(x, rate)
    assert isinstance(step, Step) and step.accepted
    assert step.candidate == pytest.approx(expected)
    assert step.value == pytest.approx(cost(expected))


@pytest.mark.parametrize("x, value, expected, accepted", [
    (1.0, 1.05, 1.03125, True),
    (-2.0, cost(-2.0), -1.65, True),
    (0.0, cost(0.0), 0.02, True),
    (0.0, 0.0, 0.02, False),
])
def test_newton(x, value, expected, accepted):
    step = newton_step(x, value, 0.08)
    assert isinstance(step, Step)
    assert step.candidate == pytest.approx(expected)
    assert step.value == pytest.approx(cost(expected))
    assert step.accepted is accepted


class SampleRandom:
    def __init__(self, offset, draw):
        self.offset = offset
        self.draw = draw
        self.draws = 0
        self.limits = None

    def uniform(self, low, high):
        self.limits = low, high
        return self.offset

    def random(self):
        self.draws += 1
        return self.draw


@pytest.mark.parametrize("start, offset, draw, iteration, expected, accepted, draws", [
    (-1.45, 0.5, 0.99, 1, -0.95, True, 0),
    (1.0, -0.5, 0.01, 1, 0.5, True, 1),
    (1.0, -0.5, 0.5, 30, 0.5, False, 1),
    (1.8, 0.7, 0.99, 1, 2.0, False, 1),
])
def test_annealing(start, offset, draw, iteration, expected, accepted, draws):
    rng = SampleRandom(offset, draw)
    step = annealing_step(start, cost(start), iteration, rng)
    assert isinstance(step, Step)
    radius = 0.55 + 0.7 * 0.94 ** (iteration - 1)
    assert rng.limits == pytest.approx((-radius, radius))
    assert step.candidate == pytest.approx(expected)
    assert step.value == pytest.approx(cost(expected))
    assert step.accepted is accepted
    assert rng.draws == draws

