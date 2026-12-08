import argparse

import pygame

from config import DISPLAY_SCALE, RESOLUTION
from engine.game_loop import Game
from engine.renderer import Renderer
from solvers import modul8_regresi


def main():
    parser = argparse.ArgumentParser(description="Kepler-X Bab 8: Kalibrasi Radar dan Perisai Badai")
    parser.add_argument("--dosen", action="store_true", help="Gunakan solver referensi saat menekan Enter")
    args = parser.parse_args()
    solver = modul8_regresi
    if args.dosen:
        try:
            from dosen import referensi
        except ModuleNotFoundError as error:
            if error.name != "dosen":
                raise
            parser.error("Solver dosen hanya tersedia di folder pengajar.")
        solver = referensi
    game = Game(solver)
    pygame.init()
    try:
        window = pygame.display.set_mode(tuple(size * DISPLAY_SCALE for size in RESOLUTION))
        pygame.display.set_caption("Kepler-X / Bab 8: Kalibrasi Radar dan Perisai Badai")
        renderer = Renderer(window)
        clock = pygame.time.Clock()
        keys = {pygame.K_RETURN: "enter", pygame.K_KP_ENTER: "enter",
                pygame.K_LEFT: "left", pygame.K_RIGHT: "right",
                pygame.K_c: "c", pygame.K_d: "d", pygame.K_n: "n", pygame.K_r: "r"}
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
