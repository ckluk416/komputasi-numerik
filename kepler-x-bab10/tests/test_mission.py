import pytest

from mission import DURATION, Mission
from optimization import METHODS, Optimizer, cost


@pytest.mark.parametrize("method", METHODS)
def test_complete_five_minute_mission(method):
    mission = Mission(method, -1.45, 42, 0.08)
    mission.advance(60)
    assert mission.sector == 1
    mission.paused = True
    mission.advance(30)
    assert mission.elapsed == 60
    mission.paused = False
    mission.advance(239.99)
    assert not mission.finished
    assert mission.optimizer.evaluations == 60
    mission.advance(0.02)
    assert mission.finished and mission.elapsed == DURATION
    assert mission.optimizer.evaluations == 61
    assert mission.neutralized + mission.escaped == 100
    assert mission.optimizer.best_cost <= cost(-1.45)
    mission.advance(30)
    assert mission.optimizer.evaluations == 61


def test_local_descent_and_seeded_annealing_reach_different_basins():
    gradient = Mission(METHODS[0], -1.45, 42, 0.08)
    gradient.advance(DURATION)
    assert gradient.optimizer.best_x < 0

    first = Mission(METHODS[2], -1.45, 42, 0.08)
    second = Mission(METHODS[2], -1.45, 42, 0.08)
    first.advance(DURATION)
    for _ in range(DURATION):
        second.advance(1)
    assert first.optimizer.history == second.optimizer.history
    assert first.optimizer.best_x > 0
    assert first.optimizer.best_cost < gradient.optimizer.best_cost
    assert first.encounter == second.encounter


def test_newton_uses_gradient_when_curvature_is_negative():
    opt = Optimizer(METHODS[1], 0, 42)
    step = opt.advance(1)
    assert step.accepted
    assert opt.x == pytest.approx(0.02)
    assert opt.evaluations == 2



def test_calibration_ends_low_budget_at_five_seconds():
    mission = Mission(METHODS[0], -1.45, 42, 0.08, budget=2.4)
    mission.advance(4.99)
    assert not mission.finished
    mission.advance(100)
    assert mission.elapsed == 5 and mission.failed and mission.finished
    assert mission.optimizer.evaluations == 1


def test_budget_equal_to_initial_cost_allows_optimization():
    start = -0.4
    mission = Mission(METHODS[0], start, 42, 0.08, budget=cost(start))
    mission.advance(5)
    assert not mission.finished and not mission.failed
    assert mission.optimizer.evaluations == 2
