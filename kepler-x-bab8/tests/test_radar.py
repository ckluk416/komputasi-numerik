from types import SimpleNamespace

import pytest

from config import BOLT_MS, IMPACT_MS
from engine import demo
from engine.evaluator import STORMS, Fit, measure_signal, relay_truth, score
from engine.game_loop import Game, Phase


def unfinished(*_):
    raise NotImplementedError


def test_reference_signal_connects_and_has_100_points():
    result = demo.signal()
    assert result.valid
    assert len(result.points) == 100
    assert [point[0] for point in (result.points[0], result.points[-1])] == [24, 184]


def test_passing_through_nodes_alone_is_not_enough():
    def inaccurate(x, y, target):
        result = relay_truth(target)
        return result if target in x else result + 0.25

    assert not measure_signal(inaccurate).valid
    assert not measure_signal(lambda *_: 300).valid


@pytest.mark.parametrize(("storm", "order", "expected"), [(0, 1, True), (0, 2, True), (1, 1, False), (1, 2, True)])
def test_model_choice_changes_impact(storm, order, expected):
    fit = demo.fit(STORMS[storm], order)
    assert fit.blocked is expected
    if expected:
        assert fit.miss < 4


def test_boundaries_and_penalty():
    assert score(Fit((), 16, 0, 2), STORMS[0], 1, 100, 100) == (100, 100, 2)
    assert score(Fit((), 16.001, 0, 2), STORMS[0], 1, 25, 100) == (0, 100, 0)
    assert score(Fit((), 1, 0, 2), STORMS[0], 2, 100, 100) == (100, 90, 2)


def test_game_runs_both_phases_and_keeps_hp_between_rounds():
    game = Game(SimpleNamespace(interpolasi_lagrange=unfinished))
    game.command("enter")
    assert "Isi interpolasi" in game.message
    game.command("d")
    game.command("enter")
    assert game.phase is Phase.STORM
    game.command("c")
    game.command("enter")
    game.advance(BOLT_MS - 1)
    assert game.hp == 100
    game.advance(1)
    assert game.hp == 75
    game.advance(IMPACT_MS)
    assert game.phase is Phase.RESULT
    game.command("r")
    game.command("right")
    game.command("enter")
    game.advance(BOLT_MS + IMPACT_MS)
    assert (game.phase, game.hp, game.stars) == (Phase.RESULT, 75, 3)
    game.command("n")
    assert (game.phase, game.hp, game.demo) == (Phase.RELAY, 100, False)


def test_missing_regression_stays_in_storm_phase():
    def regresi_linier(*_):
        raise NotImplementedError

    solver = SimpleNamespace(interpolasi_lagrange=lambda _x, _y, target: relay_truth(target),
                             regresi_linier=regresi_linier)
    game = Game(solver)
    for _ in range(3):
        game.command("enter")
    assert game.phase is Phase.STORM
    assert "Isi regresi_linier" in game.message


def test_pygame_renders_relay_and_storm(monkeypatch):
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    monkeypatch.setenv("SDL_AUDIODRIVER", "dummy")
    import pygame
    from engine.renderer import Renderer

    pygame.init()
    try:
        screen = pygame.display.set_mode((1280, 720))
        renderer = Renderer(screen)
        game = Game(SimpleNamespace(interpolasi_lagrange=unfinished))
        renderer.draw(game, 50)
        game.command("d")
        game.command("enter")
        game.command("enter")
        renderer.draw(game, 500)
        game.advance(BOLT_MS)
        renderer.draw(game, 600)
        game.advance(IMPACT_MS)
        renderer.draw(game, 1300)
        assert game.stars == 3
    finally:
        pygame.quit()
