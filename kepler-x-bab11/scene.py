from math import pi, sin
from pathlib import Path
from random import Random

import pygame as pg

VIEW = (376, 229)
GROUND = 192
ASSETS = Path(__file__).parent / "assets"
HORIZONS = (
    ("#1b3043", "#df996a", "#3b645e", "#214742", "#153c36"),
    ("#202b4c", "#b18378", "#545b69", "#354957", "#253b49"),
    ("#171d3b", "#916981", "#4b4664", "#302f53", "#292644"),
    ("#193651", "#96b5aa", "#4b7170", "#305752", "#224947"),
    ("#261d43", "#c27561", "#685168", "#483958", "#312f48"),
)
MINT = "#82f6bd"
AMBER = "#ffc478"


def strip(name):
    sheet = pg.image.load(ASSETS / f"{name}.png").convert_alpha()
    return [sheet.subsurface(x, 0, 64, 64) for x in range(0, sheet.get_width(), 64)]


class Scene:
    def __init__(self):
        self.runner = strip("runner")
        self.drone = strip("drone")
        self.view = pg.Surface(VIEW)
        self.backdrops = [self.backdrop(i, palette) for i, palette in enumerate(HORIZONS)]

    def backdrop(self, index, palette):
        high, low, rock, forest, earth = palette
        rng = Random(50 + index)
        sky = pg.Surface(VIEW)
        for y in range(0, GROUND, 3):
            pg.draw.rect(sky, pg.Color(high).lerp(pg.Color(low), y / GROUND), (0, y, VIEW[0], 3))
        pg.draw.circle(sky, "#f1c18b", (269, 72), 26)
        for _ in range(26):
            x, y = rng.randrange(14, 355), rng.randrange(12, 108)
            pg.draw.line(sky, "#b4ae91", (x, y), (x + rng.randrange(1, 5), y))
        layers = []
        for layer, color in enumerate((rock, forest)):
            tile = pg.Surface(VIEW, pg.SRCALPHA)
            if layer == 0:
                profile = [(x, 127 + rng.randrange(-22, 11)) for x in range(0, 377, 16)]
                pg.draw.polygon(tile, color, [(0, 200), *profile, (376, 200)])
            else:
                for x in range(6, 376, 24):
                    height = rng.randrange(34, 83)
                    y = GROUND - height
                    pg.draw.rect(tile, color, (x, y, 6, height))
                    pg.draw.polygon(tile, color, [(x-14,y+20),(x-8,y+1),(x+2,y-9),(x+11,y),(x+18,y+20)])
                    pg.draw.line(tile, color, (x+2,y+32), (x-11,y+19), 3)
            layers.append(tile)
        ground = pg.Surface(VIEW, pg.SRCALPHA)
        pg.draw.rect(ground, earth, (0, GROUND, 376, 37))
        pg.draw.rect(ground, forest, (0, GROUND, 376, 4))
        for _ in range(110):
            x, y = rng.randrange(376), rng.randrange(GROUND, 227)
            pg.draw.rect(ground, rng.choice((rock, forest, "#101e2c")), (x, y, rng.randrange(2, 10), 2))
        if index == 2 or index == 4:
            tile = layers[1]
            for x in (75, 282):
                pg.draw.rect(tile, earth, (x, 145, 29, 47))
                pg.draw.rect(tile, rock, (x + 3, 149, 6, 35))
                pg.draw.rect(tile, AMBER, (x + 15, 155, 7, 3))
                pg.draw.line(tile, earth, (x+16,145), (x+16,131), 3)
        return sky, *layers, ground

    def draw(self, sector, time, altitude, encounter=None, preview=False, elevation=0):
        sky, ridge, forest, ground = self.backdrops[sector]
        self.view.blit(sky, (0, 0))
        for tile, speed in ((ridge, 11), (forest, 27), (ground, 108)):
            offset = -int(time * speed) % VIEW[0]
            self.view.blit(tile, (offset, 0))
            self.view.blit(tile, (offset - VIEW[0], 0))
        obstacle = 434 - (time % 6) * 108
        ox = round(obstacle)
        pg.draw.polygon(self.view, "#121e2d", [(ox,193),(ox+6,181),(ox+19,181),(ox+26,193)])
        pg.draw.line(self.view, "#729083", (ox+6,181), (ox+19,181), 2)
        jump = max(0, 1 - abs(obstacle - 76) / 49)
        height = round(sin(jump * pi / 2) * 27) + elevation
        tick = int(time / 0.09)
        self.view.blit(self.runner[tick % len(self.runner)], (42, GROUND - 60 - height))
        phase = time % 3
        x = round(351 - 65 * phase)
        dy = GROUND - altitude - 35 + round(sin(time * 4) * 4)
        self.view.blit(self.drone[tick % len(self.drone)], (x - 28, dy))
        if phase > 2.35 and not preview:
            amount = min(1, (phase - 2.35) / .55)
            origin = (96, GROUND - 35 - height)
            aim = (x + 4, dy + 30)
            end = tuple(round(a + (b - a) * amount) for a,b in zip(origin, aim))
            pg.draw.line(self.view, "#209c96", origin, end, 4)
            pg.draw.line(self.view, MINT, origin, end, 1)
        if encounter is not None and phase < 0.42:
            fx = (154, GROUND - encounter.altitude - 5)
            color = MINT if encounter.neutralized else AMBER
            pg.draw.circle(self.view, color, fx, round(8 + phase * 30), 1)
            for dx, dy in ((-8, -7), (9, -6), (-10, 9), (11, 8)):
                pg.draw.rect(self.view, color, (fx[0]+dx,fx[1]+dy,3,2))
        return self.view

