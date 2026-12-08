import argparse

import pygame

from config import DISPLAY_SCALE, RESOLUTION
from engine.evaluator import Lake
from engine.game_loop import Game
from engine.renderer import Renderer
from solvers import modul9_montecarlo


def main():
    parser = argparse.ArgumentParser(description="Kepler-X Bab 9: Pemindaian Danau Kristal")
    parser.add_argument("--dosen", action="store_true", help="Gunakan solver referensi saat menekan Enter")
    args = parser.parse_args()
    if args.dosen:
        try:
            from dosen import referensi as solver
        except ModuleNotFoundError as error:
            if error.name != "dosen":
                raise
            parser.error("Solver dosen hanya tersedia di salinan pengajar.")
    else:
        solver = modul9_montecarlo
    pygame.init()
    try:
        window = pygame.display.set_mode(tuple(size * DISPLAY_SCALE for size in RESOLUTION))
        pygame.display.set_caption("Kepler-X / Bab 9: Pemindaian Danau Kristal")
        renderer = Renderer(window)
        game = Game(Lake.from_mask(renderer.assets.stills["map_lake_mask"]), solver)
        clock = pygame.time.Clock()
        keys = {pygame.K_RETURN: "enter", pygame.K_KP_ENTER: "enter",
                pygame.K_LEFT: "left", pygame.K_RIGHT: "right", pygame.K_s: "s",
                pygame.K_d: "d", pygame.K_n: "n", pygame.K_r: "r"}
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT or event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    running = False
                elif event.type == pygame.KEYDOWN and event.key in keys:
                    game.command(keys[event.key])
            game.advance(clock.tick(60))
            renderer.draw(game, pygame.time.get_ticks())
    finally:
        pygame.quit()


if __name__ == "__main__":
    main()
