"""Run the Kepler-X Pygame practicum."""

import pygame

import config
from engine.game_loop import Game
from engine.renderer import Renderer


def main():
    pygame.init()
    try:
        size = tuple(length * config.DISPLAY_SCALE for length in config.SCREEN_SIZE)
        display = pygame.display.set_mode(size)
        pygame.display.set_caption("Kepler-X | Komputasi Numerik")
        renderer = Renderer(display)
        game = Game()
        clock = pygame.time.Clock()

        while game.running:
            for event in pygame.event.get():
                game.handle(event)
            game.update(clock.tick(60))
            renderer.draw(game)
    finally:
        pygame.quit()


if __name__ == "__main__":
    main()
