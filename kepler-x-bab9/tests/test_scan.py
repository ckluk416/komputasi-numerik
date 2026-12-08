import random
from types import SimpleNamespace

import pytest

from config import ASSET_DIR, SCAN_MS, VOLUME_MS
from engine.evaluator import BOX_AREA, Lake, area_scan, battery_at, rating, volume_scan
from engine.game_loop import Game, Phase


@pytest.fixture
def lake():
    import pygame
    return Lake.from_mask(pygame.image.load(ASSET_DIR / "map_lake_mask.png"))


def fixture_area(n, xb, yb, hit):
    points = []
    for _ in range(n):
        x, y = random.uniform(*xb), random.uniform(*yb)
        points.append((x, y, hit(x, y)))
    return 9360, points


def fixture_volume(n, xb, yb, depth):
    for _ in range(n):
        x, y = random.uniform(*xb), random.uniform(*yb)
        depth(x, y)
    return 27400


def test_reference_mask(lake):
    assert lake.area == 9381
    assert lake.volume == pytest.approx(27428.758558)
    assert 0 < lake.area < BOX_AREA


def test_replay_keeps_coordinates_and_rng_state(lake):
    original = random.getstate()
    scan = area_scan(lake, 100, 42, fixture_area)
    assert volume_scan(lake, scan, 42, fixture_volume) == 27400
    assert random.getstate() == original
    with pytest.raises(ValueError, match="Urutan sampel"):
        volume_scan(lake, scan, 91, fixture_volume)


def test_volume_can_reject_missing_depth_calls(lake):
    scan = area_scan(lake, 100, 42, fixture_area)
    with pytest.raises(ValueError, match="seluruh|semua"):
        volume_scan(lake, scan, 42, lambda *_: 0)


def test_star_and_battery_boundaries():
    assert [battery_at(n) for n in (100, 500, 2000, 4000, 10000)] == [99, 95, 80, 60, 0]
    assert rating(1.49, 51) == 3
    assert rating(1.5, 51) == rating(1.49, 50) == 2
    assert rating(2.5, 31) == rating(1, 30) == 1
    assert rating(5, 99) == rating(0, 0) == 0


def test_battery_stops_before_volume(lake):
    game = Game(lake, SimpleNamespace(estimasi_luas_mc=fixture_area), option=4)
    game.command("enter")
    game.advance(SCAN_MS // 2)
    assert game.battery == 50 and game.phase is Phase.SCANNING
    game.advance(SCAN_MS // 2)
    assert game.phase is Phase.RESULT and game.battery == 0 and game.volume is None


def test_demo_renders_both_phases(monkeypatch, lake):
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    monkeypatch.setenv("SDL_AUDIODRIVER", "dummy")
    import pygame
    from engine.renderer import Renderer
    from solvers import modul9_montecarlo

    pygame.init()
    try:
        renderer = Renderer(pygame.display.set_mode((1280, 720)))
        game = Game(lake, modul9_montecarlo)
        renderer.draw(game, 0)
        game.command("d")
        game.advance(SCAN_MS // 2)
        renderer.draw(game, 1000)
        game.advance(SCAN_MS // 2)
        assert game.phase is Phase.AREA and game.hits[game.visible] > 0
        game.command("enter")
        renderer.draw(game, 2300)
        game.advance(VOLUME_MS)
        renderer.draw(game, 3100)
        assert game.phase is Phase.RESULT and game.stars == 3
    finally:
        pygame.quit()
