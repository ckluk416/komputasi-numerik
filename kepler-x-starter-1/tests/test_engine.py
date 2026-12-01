import math

import pytest

import config
from engine.evaluator import exact_step
from engine.simulation import Outcome, run_flight


def analytic_solver(y, v, h, params):
    return exact_step(y, v, h, params["a_thrust"])


def test_demo_reaches_contact_with_full_battery():
    result = run_flight("RK4", 2.0, demo=True)
    assert result.outcome == Outcome.LANDED
    assert result.demo and result.stars == 3
    assert result.error_percent == pytest.approx(0.0)
    assert result.contact_speed == pytest.approx(4.5)
    assert result.samples[-1].altitude == 0
    assert result.samples[-1].battery == config.BATTERY_CAPACITY


def test_solver_mission_charges_for_each_step():
    result = run_flight("RK4", 2.0, analytic_solver)
    assert result.outcome == Outcome.LANDED
    assert result.samples[-1].battery == config.BATTERY_CAPACITY - 4 * (len(result.samples) - 1)


def test_custom_mission_is_used_by_solver_and_analytic_reference():
    mission = config.Mission("Uji", altitude=500, gravity=8, mass=15, drag=18, battery=300)
    inputs = []

    def solver(y, v, h, params):
        inputs.append(params)
        return exact_step(y, v, h, params["a_thrust"], mission=mission)

    demo = run_flight("Euler", 0.5, demo=True, mission=mission)
    flight = run_flight("Euler", 0.5, solver, mission=mission)
    assert inputs[0] == {"g": 8, "m": 15, "c": 18, "a_thrust": 0.0}
    assert flight.samples[0].altitude == 500
    assert flight.samples[0].battery == 300
    assert flight.samples[1].battery == 299
    assert flight.samples[1].velocity == demo.samples[1].velocity
    assert flight.error_percent == pytest.approx(0.0)


def test_battery_depletion_stops_before_next_solver_call():
    calls = []

    def solver(y, v, h, params):
        calls.append(h)
        return analytic_solver(y, v, h, params)

    result = run_flight("RK4", 0.1, solver)
    assert result.outcome == Outcome.BATTERY
    assert result.hp == 0
    assert len(calls) == config.BATTERY_CAPACITY // 4
    assert result.samples[-1].altitude > 0


def test_impact_uses_interpolated_time_velocity_and_energy():
    result = run_flight("Euler", 2.0, lambda *_: (-1000.0, -20.0))
    assert result.outcome == Outcome.IMPACT
    assert result.contact_speed == 10.0
    assert result.samples[-1].time == 1.0
    assert result.samples[-1].battery == config.BATTERY_CAPACITY - 1


def test_premature_contact_with_low_speed_still_fails_accuracy():
    result = run_flight("Euler", 1.0, lambda *_: (0.0, 0.0))
    assert result.outcome == Outcome.INACCURATE
    assert result.contact_speed == 0.0
    assert result.error_percent > 95


def test_thrust_step_never_spans_two_phases():
    trace = []

    def solver(y, v, h, params):
        trace.append((h, params["a_thrust"]))
        return analytic_solver(y, v, h, params)

    result = run_flight("Euler", 7.0, solver)
    assert result.outcome == Outcome.LANDED
    assert (4.0, 0.0) in trace and (6.0, 1.2) in trace
    assert (7.0, 4.4) in trace


@pytest.mark.parametrize("value,outcome", [(None, Outcome.MISSING_SOLVER), ((math.nan, 0), Outcome.INVALID_SOLVER)])
def test_missing_and_invalid_solver(value, outcome):
    result = run_flight("Euler", 1.0, lambda *_: value)
    assert result.outcome == outcome
    assert len(result.samples) == 1


def test_pygame_entry_point_and_game_flow(monkeypatch):
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    monkeypatch.setenv("SDL_AUDIODRIVER", "dummy")
    import pygame

    from engine import game_loop
    from engine.game_loop import Game, Screen
    from engine.renderer import Renderer
    from main import main

    def stub(*_):
        raise NotImplementedError

    monkeypatch.setitem(game_loop.SOLVERS, "RK4", stub)
    pygame.init()
    try:
        display = pygame.display.set_mode((1280, 720))
        game = Game()
        renderer = Renderer(display)
        for step in config.STEP_SIZES:
            assert game.step == step
            game.handle(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_DOWN))
        assert game.step == config.JOBSHEET_STEPS[0]
        game.handle(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_q))
        assert game.mission == config.MISSIONS[-1]
        assert game.sample()[0].battery == game.mission.battery
        renderer.draw(game)
        game.handle(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_r))
        assert game.mission == config.STANDARD_MISSION
        renderer.draw(game)
        game.handle(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
        assert game.screen == Screen.RESULT and game.flight.outcome == Outcome.MISSING_SOLVER
        renderer.draw(game)
        game.handle(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE))
        game.handle(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_d))
        assert game.screen == Screen.FLIGHT and game.flight.demo
        game.update(game_loop.REPLAY_TIME_MS // 2)
        renderer.draw(game)
        game.update(game_loop.REPLAY_TIME_MS // 2)
        assert game.effect == ("dust_landing", "dust")
        renderer.draw(game)
        game.update(game_loop.EFFECT_TIME_MS)
        assert game.screen == Screen.RESULT
        renderer.draw(game)
        monkeypatch.setitem(game_loop.SOLVERS, "RK4", lambda *_: (-1000.0, -20.0))
        game.handle(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
        game.handle(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
        game.update(game_loop.REPLAY_TIME_MS)
        assert game.effect == ("explosion", "explode")
        renderer.draw(game)
    finally:
        pygame.quit()

    monkeypatch.setattr(pygame.event, "get", lambda: [pygame.event.Event(pygame.QUIT)])
    main()
