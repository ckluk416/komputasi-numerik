"""Render an animated top-down scan and a native-resolution cockpit."""

from math import ceil

import pygame as pg

from config import DISPLAY_SCALE, FONT_PATH, RESOLUTION, VIEWPORT
from engine.asset_loader import Assets
from engine.game_loop import Phase

VOID, DARK, MUTED, SILVER = "#0d0b1a", "#1a1633", "#4f5475", "#8b9bb4"
WHITE, CYAN, GREEN = "#e4f0ff", "#00e5ff", "#38e54d"
RED, AMBER = "#ff3b5c", "#ffb703"


class Renderer:
    def __init__(self, window):
        self.window = window
        self.canvas = pg.Surface(RESOLUTION).convert()
        self.assets = Assets()
        self.fonts = {size: pg.font.Font(FONT_PATH, size * DISPLAY_SCALE) for size in (8, 9, 10, 11, 13, 16)}
        self.labels = []

    def text(self, label, x, y, color=WHITE, size=10, width=67):
        font = self.fonts[size]
        if font.size(label)[0] > width * DISPLAY_SCALE:
            while label and font.size(label + "…")[0] > width * DISPLAY_SCALE:
                label = label[:-1]
            label += "…"
        self.labels.append((font.render(label, True, color), (x * DISPLAY_SCALE, y * DISPLAY_SCALE)))

    def sprite(self, atlas, tag, x, y, ms=0):
        frame = self.assets.animation(atlas, tag).at(ms)
        self.canvas.blit(frame, frame.get_rect(center=(VIEWPORT[0] + int(x), VIEWPORT[1] + int(y))))

    def draw(self, game, time):
        self.labels.clear()
        self.canvas.fill(VOID)
        self.canvas.set_clip(VIEWPORT)
        for asset in ("map_crystal_lake", "scan_grid_overlay"):
            self.canvas.blit(self.assets.stills[asset], VIEWPORT[:2])
        for n, (x, y) in enumerate(((25, 40), (195, 44), (198, 127))):
            self.sprite("radiation_hazard", "pulse", x, y, time + n * 75)
        if game.visible:
            self.samples(game)
        self.canvas.set_clip(None)
        self.canvas.blit(self.assets.stills["ui_cockpit_frame"], (0, 0))
        self.map_labels(game)
        self.hud(game, time)
        pg.transform.scale(self.canvas, self.window.get_size(), self.window)
        self.window.blits(self.labels, doreturn=False)
        pg.display.flip()

    def samples(self, game):
        step = max(1, ceil(game.n / 520))
        for x, y, hit in game.scan.points[:game.visible:step]:
            self.canvas.set_at((VIEWPORT[0] + int(x), VIEWPORT[1] + int(y)), GREEN if hit else RED)
        if game.phase == Phase.SCANNING:
            x = 16 + 192 * game.visible / game.n
            y = 82 + 14 * ((game.visible // 75) % 3 - 1)
            self.canvas.blit(self.assets.stills["radar_sweep"], (VIEWPORT[0] + int(x) - 223, VIEWPORT[1]))
            for i, (px, py, hit) in enumerate(game.scan.points[max(0, game.visible-8):game.visible]):
                self.sprite("drone_ping", "hit" if hit else "miss", px, py, game.elapsed + i * 19)
            self.sprite("drone_swarm_icon", "fly", x, y, game.elapsed)

    def map_labels(self, game):
        pg.draw.rect(self.canvas, VOID, (13, 11, 214, 23))
        pg.draw.rect(self.canvas, VOID, (13, 152, 214, 19))
        self.text("DANAU KRISTAL", 18, 13, CYAN, 13, 132)
        self.text("DEMO" if game.demo else "PETA / 09", 168, 17, SILVER, 8, 56)
        self.text("Hit", 18, 29, GREEN, 8, 19)
        self.text("Miss", 41, 29, RED, 8, 25)
        if game.phase is Phase.READY and game.scan is None:
            hint = "KIRI/KANAN Drone  S Seed  D Demo"
        elif game.phase is Phase.RESULT:
            hint = "ENTER Uji lagi   N Reset"
        else:
            hint = "N Reset"
        self.text(hint, 18, 163, SILVER, 8, 203)
        color = GREEN if game.stars else RED if game.phase is Phase.RESULT else WHITE
        pg.draw.rect(self.canvas, DARK, (13, 152, 214, 11))
        self.text(game.message, 18, 152, color, 9, 203)

    def hud(self, game, time):
        self.text("PEMINDAIAN", 242, 12, CYAN, 11)
        phase = {
            Phase.READY: "01 LUAS", Phase.SCANNING: "01 LUAS", Phase.AREA: "01 LUAS",
            Phase.VOLUME: "02 VOLUME", Phase.RESULT: "HASIL MISI",
        }[game.phase]
        self.text(phase, 242, 28, SILVER, 9)
        self.text(f"N {game.n}", 242, 42, WHITE, 11)
        icon = self.assets.animation("ui_icons", "battery").at(0)
        self.canvas.blit(icon, (239, 59))
        self.text(f"{game.battery}%", 259, 62, AMBER if game.battery <= 30 else WHITE, 11, 54)
        pg.draw.rect(self.canvas, MUTED, (242, 78, 66, 5))
        pg.draw.rect(self.canvas, GREEN if game.battery > 30 else AMBER,
                     (243, 79, round(64 * game.battery / 100), 3))
        self.text(f"Seed {game.seed}", 242, 87, SILVER, 9)
        if game.visible:
            self.text(f"Hit {game.hits[game.visible]}/{game.visible}", 242, 99, WHITE, 8)
            self.text(f"L {game.displayed_area:.0f} m²", 242, 115, CYAN, 9)
        if game.phase in {Phase.VOLUME, Phase.RESULT} and game.volume is not None:
            failed = game.phase is Phase.RESULT and game.volume_error >= 5
            color = RED if failed and (time // 180) % 2 == 0 else WHITE
            self.text(f"V {game.volume:.0f} m³", 242, 128, color, 9)
        if game.phase is Phase.RESULT:
            if game.volume is not None:
                self.text(f"Galat L {game.area_error:.1f}%", 242, 140, SILVER, 8)
                self.text(f"Galat V {game.volume_error:.1f}%", 242, 151, SILVER, 8)
            self.text(f"Bintang {game.stars}/3", 242, 163, AMBER, 8)
        elif game.phase in {Phase.READY, Phase.AREA}:
            self.text("ENTER", 242, 143, AMBER, 11)
            self.text("SCAN" if game.phase is Phase.READY else "HITUNG VOLUME", 242, 158, WHITE, 8)
