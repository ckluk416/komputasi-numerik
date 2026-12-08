"""Compose the radar at 320 × 180, then draw legible type at window size."""

import pygame as pg

from config import BOLT_MS, DISPLAY_SCALE, FONT_PATH, RESOLUTION, SHIP_X, VIEWPORT
from engine.asset_loader import Assets
from engine.evaluator import RELAY_X, RELAY_Y
from engine.game_loop import Phase

VOID, PANEL, MUTED, SILVER = "#0d0b1a", "#1a1633", "#4f5475", "#8b9bb4"
WHITE, CYAN, TEAL = "#e4f0ff", "#00e5ff", "#007799"
GREEN, RED, AMBER = "#38e54d", "#ff3b5c", "#ffb703"


class Renderer:
    def __init__(self, window):
        self.window = window
        self.canvas = pg.Surface(RESOLUTION).convert()
        self.assets = Assets()
        self.fonts = {size: pg.font.Font(FONT_PATH, size * DISPLAY_SCALE) for size in (8, 9, 10, 11, 13, 16)}
        self.labels = []

    def text(self, value, x, y, color=WHITE, size=10, width=None):
        font = self.fonts[size]
        if width is not None and font.size(value)[0] > width * DISPLAY_SCALE:
            while value and font.size(value + "…")[0] > width * DISPLAY_SCALE:
                value = value[:-1]
            value += "…"
        self.labels.append((font.render(value, True, color), (x * DISPLAY_SCALE, y * DISPLAY_SCALE)))

    @staticmethod
    def pixel(x, y, shift=0):
        return VIEWPORT[0] + round(x) + shift, VIEWPORT[1] + round(max(-480, min(480, y)))

    def sprite(self, atlas, tag, x, y, clock, shift=0, *, loop=True):
        frame = self.assets.animation(atlas, tag).at(clock, loop=loop)
        point = frame.get_rect(center=self.pixel(x, y, shift))
        self.canvas.blit(frame, point)

    def curve(self, points, color, shift=0):
        pg.draw.lines(self.canvas, color, False, [self.pixel(x, y, shift) for x, y in points], 2)

    def draw(self, game, time):
        self.labels.clear()
        self.canvas.fill(VOID)
        self.canvas.set_clip(VIEWPORT)
        self.canvas.blit(self.assets.stills["bg_radar_grid"], VIEWPORT[:2])
        sweep = (time // 12) % 230
        self.canvas.blit(self.assets.stills["radar_sweep"], (sweep - 215, VIEWPORT[1]))
        if game.phase == Phase.RELAY:
            self.relay(game, time)
        else:
            self.storm(game, time)
        self.canvas.set_clip(None)
        self.canvas.blit(self.assets.stills["ui_cockpit_frame"], (0, 0))
        self.hud(game)
        pg.transform.scale(self.canvas, self.window.get_size(), self.window)
        self.window.blits(self.labels, doreturn=False)
        pg.display.flip()

    def relay(self, game, time):
        self.text("01   SAMBUNGKAN RELAY", 18, 13, CYAN, 13)
        self.text("Interpolasi Lagrange", 18, 29, SILVER, 10)
        active = game.signal is not None and game.signal.valid
        color = CYAN if active else RED
        if game.signal is not None:
            points = game.signal.points
            if active:
                self.curve(points, color)
                flow = points[(time // 20) % len(points)]
                pg.draw.circle(self.canvas, WHITE, self.pixel(*flow), 2)
            else:
                self.curve(points[:47], color)
                self.curve(points[54:], color)
                if game.spark_ms:
                    self.sprite("spark_effect", "spark", *points[50], 360 - game.spark_ms, loop=False)
        for num, (x, y) in enumerate(zip(RELAY_X, RELAY_Y), 1):
            self.sprite("relay_node", "active" if active else "off", x, y, time)
            rx, ry = self.pixel(x, y)
            self.text(f"R{num}", rx - 5, ry + 9, GREEN if active else SILVER, 8)
        self.banner(game.message, "ENTER Lanjut  /  N Ulang" if active else "ENTER Uji solusi  /  D Demo",
                    GREEN if active else RED if game.signal is not None else WHITE)

    def storm(self, game, time):
        storm = game.storm
        hit_time = game.elapsed - BOLT_MS
        impact = game.phase == Phase.FLIGHT and hit_time >= 0
        missed = game.fit is not None and not game.fit.blocked
        shift = 3 if (hit_time // 30) % 2 == 0 else -3
        if not (impact and missed and hit_time < 240):
            shift = 0
        self.text("02   KALIBRASI PERISAI", 18, 13, CYAN, 13)
        self.text(f"Badai {storm.name.lower()}  /  18 titik sensor", 18, 29, SILVER, 9)
        actual = storm.truth(SHIP_X)
        for i, (x, y) in enumerate(storm.samples):
            self.sprite("storm_ping", "ping", x, y, time + 29 * i, shift)
        if game.fit is not None:
            self.curve(game.fit.points, GREEN, shift)
            shield_y = max(4, min(154, game.fit.predicted))
            block = impact and game.fit.blocked
            self.sprite("shield_arc", "block" if block else "ready", SHIP_X - 12, shield_y,
                        hit_time if block else time, shift)
        if game.hp > 0:
            self.sprite("ship_radar_icon", "hit" if impact and missed else "idle",
                        SHIP_X, actual, time, shift)
        if game.phase == Phase.FLIGHT and not impact:
            x = SHIP_X * game.elapsed / BOLT_MS
            self.sprite("storm_bolt", "fly", x, storm.truth(x), time)
        if impact:
            if game.hp == 0:
                self.sprite("explosion", "explode", SHIP_X, actual, hit_time, shift, loop=False)
            elif not missed:
                self.sprite("spark_effect", "spark", SHIP_X - 12, actual, hit_time, loop=False)
                if hit_time < 190:
                    # Deflect the bolt up and back along the leading side of the shield.
                    x = SHIP_X - 17 - hit_time / 7
                    self.sprite("storm_bolt", "fly", x, actual - hit_time / 9, time)
            else:
                self.sprite("spark_effect", "spark", SHIP_X, actual, hit_time, shift, loop=False)
        hints = {
            Phase.STORM: "KIRI/KANAN Model  /  C Badai  /  ENTER Uji",
            Phase.FLIGHT: "Petir menuju posisi kapal",
            Phase.RESULT: "R Uji lagi  /  N Ulang" if game.hp > 0 else "N Ulang dari awal",
        }
        self.banner(game.message, hints[game.phase], RED if missed else GREEN if game.fit else WHITE)

    def banner(self, message, hint, color):
        pg.draw.rect(self.canvas, VOID, (14, 131, 211, 32))
        pg.draw.line(self.canvas, TEAL, (14, 131), (224, 131))
        self.text(message, 18, 135, color, 10, 203)
        self.text(hint, 18, 150, SILVER, 9, 203)

    def hud(self, game):
        self.text("RADAR", 242, 12, CYAN, 13)
        self.text("DEMO ACUAN" if game.demo else "KEPLER-X / 08", 242, 28, SILVER, 8)
        self.text("RELAY" if game.phase == Phase.RELAY else "BADAI", 242, 39, WHITE, 10)
        for tag, value, y in (("hp", game.hp, 60), ("battery", game.battery, 79)):
            icon = self.assets.animation("ui_icons", tag).at(0)
            self.canvas.blit(icon, (240, y))
            self.text(f"{value}/100", 259, y + 3, WHITE, 10)
        if game.phase == Phase.RELAY:
            self.text("Interpolasi", 242, 116, SILVER, 9)
            self.text("5 relay", 242, 130, WHITE, 11)
            self.text("100 sampel", 242, 148, SILVER, 9)
            return
        self.text("LINIER" if game.order == 1 else "ORDE 2", 242, 113, CYAN, 11)
        if game.fit is None:
            self.text(f"Badai {game.storm.name.lower()}", 242, 132, SILVER, 8, 69)
            self.text("x kapal 200", 242, 145, WHITE, 9)
        else:
            self.text(f"RMSE {game.fit.rmse:.2f}", 242, 128, WHITE, 9, 69)
            self.text(f"Selisih {game.fit.miss:.1f}", 242, 141, WHITE, 9, 69)
            if game.phase == Phase.RESULT:
                self.text(f"Bintang {game.stars}/3", 242, 156, AMBER, 9)
