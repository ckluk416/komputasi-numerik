"""Draw the instrument panel and flight at the native pixel resolution."""

import pygame

import config
from engine.asset_loader import Assets
from engine.game_loop import REPLAY_TIME_MS, Screen
from engine.simulation import Outcome, phase_at

WHITE = "#e4f0ff"
SILVER = "#8b9bb4"
DARK = "#0d0b1a"
PANEL = "#1a1633"
EDGE = "#4f5475"
CYAN = "#00e5ff"
GREEN = "#38e54d"
AMBER = "#ffb703"
RED = "#ff3b5c"

PAD_CENTER_X = 120
PAD_TOP = 141
ALTITUDE_TOP = 40
HULL_FOOT = 22
BILLBOARD_POSITION = (174, 118)


def flight_y(altitude, initial_altitude):
    fraction = min(1, max(0, altitude / initial_altitude))
    return PAD_TOP - round(fraction * (PAD_TOP - ALTITUDE_TOP))


def step_label(step):
    return f"{step:g}".replace(".", ",")


class Renderer:
    def __init__(self, display):
        self.display = display
        self.canvas = pygame.Surface(config.SCREEN_SIZE).convert()
        self.assets = Assets()
        self.fonts = {
            size: pygame.font.Font(config.FONT_PATH, size * config.DISPLAY_SCALE)
            for size in (10, 11, 12, 14, 17, 22, 26)
        }
        self.labels = []

    def text(self, value, x, y, color=WHITE, *, size=11, width=None):
        font = self.fonts[size]
        scale = config.DISPLAY_SCALE
        if width is not None and font.size(value)[0] > width * scale:
            while value and font.size(value + "…")[0] > width * scale:
                value = value[:-1]
            value += "…"
        self.labels.append((font.render(value, True, color), (x * scale, y * scale)))

    def draw(self, game):
        self.labels.clear()
        sample, index = game.sample()
        self._scene(game, sample, index)
        self.canvas.blit(self.assets.stills["ui_cockpit_frame"], (0, 0))
        if game.screen == Screen.MENU:
            self._menu(game)
            self._mission_panel(game.mission)
        else:
            self._panel(game, sample)
            if game.screen == Screen.RESULT:
                self._result(game.flight)
            elif game.flight.demo:
                self.text("DEMO ANALITIK", 16, 15, CYAN, size=14)

        pygame.transform.scale(self.canvas, self.display.get_size(), self.display)
        # Draw type at window resolution so the sprite scale does not enlarge glyph jaggies.
        self.display.blits(self.labels, doreturn=False)
        pygame.display.flip()

    def _scene(self, game, sample, index):
        self.canvas.blit(self.assets.stills["bg_atmosphere"], (0, 0))
        self.canvas.blit(self.assets.stills["ground_surface"], (0, 148))
        self.canvas.blit(self.assets.stills["billboard_komnum_jtk"], BILLBOARD_POSITION)
        pad = self.assets.animation("landing_pad", "blink").at(game.elapsed_ms)
        self.canvas.blit(pad, (PAD_CENTER_X - pad.get_width() // 2, PAD_TOP - 1))

        if game.flight is not None:
            dot = self.assets.animation("trajectory_dot", game.method.lower()).at(0)
            trail_y = sorted({
                flight_y(point.altitude, game.mission.altitude) for point in game.flight.samples[:index + 1]
            })
            previous = -4
            for y in trail_y:
                if y - previous >= 4:
                    self.canvas.blit(dot, (PAD_CENTER_X - 2, y - 10))
                    previous = y

        y = flight_y(sample.altitude, game.mission.altitude)
        effect = game.effect
        lost_ship = game.flight is not None and game.flight.outcome in {Outcome.IMPACT, Outcome.BATTERY}
        show_ship = not lost_ship or (game.screen == Screen.FLIGHT and game.elapsed_ms < REPLAY_TIME_MS)
        if show_ship:
            thrust, _ = phase_at(sample.time)
            tag = "idle"
            if game.screen == Screen.FLIGHT and game.elapsed_ms < REPLAY_TIME_MS:
                if thrust > 0:
                    tag = "thrust_high" if thrust >= config.THRUST_SCHEDULE[-1][1] else "thrust_low"
            ship = self.assets.animation("ship_lander", tag).at(game.elapsed_ms)
            self.canvas.blit(ship, (PAD_CENTER_X - ship.get_width() // 2, y - HULL_FOOT))

        if effect is not None:
            animation = self.assets.animation(*effect)
            elapsed = game.elapsed_ms - REPLAY_TIME_MS
            if elapsed < animation.duration:
                fx = animation.at(elapsed, loop=False)
                offset = 13 if effect[0] == "dust_landing" else fx.get_height() // 2 + 8
                self.canvas.blit(fx, (PAD_CENTER_X - fx.get_width() // 2, y - offset))

    def _panel(self, game, sample):
        self.text("KOKPIT", 243, 12, SILVER, size=14)
        self.text(game.method, 243, 25, CYAN if game.method == "RK4" else RED, size=17)
        self.text(f"h = {step_label(game.step)} s", 243, 41, size=14)

        flight_complete = game.screen == Screen.RESULT or game.elapsed_ms >= REPLAY_TIME_MS
        hp = game.flight.hp if game.flight is not None and flight_complete else 100
        entries = (
            ("battery", f"{sample.battery}/{game.mission.battery}"),
            ("hp", f"HP {hp}"),
            ("speed", f"{abs(sample.velocity):.1f} m/s"),
            ("altitude", f"{sample.altitude:.1f} m"),
        )
        for (tag, value), row in zip(entries, (60, 84, 116, 141)):
            icon = self.assets.animation("ui_icons", tag).at(0)
            self.canvas.blit(icon, (241, row))
            self.text(value, 259, row + 3, width=56)

        battery = sample.battery / game.mission.battery
        pygame.draw.rect(self.canvas, EDGE, (260, 75, 46, 4))
        self.canvas.fill(GREEN if battery > 0.4 else AMBER, (261, 76, round(44 * battery), 2))
        self.text(game.mission.name, 243, 158, SILVER, size=10, width=68)

    def _card(self, x, y, w, h):
        pygame.draw.rect(self.canvas, DARK, (x, y, w, h))
        pygame.draw.rect(self.canvas, EDGE, (x + 1, y + 1, w - 2, h - 2))
        pygame.draw.rect(self.canvas, PANEL, (x + 2, y + 2, w - 4, h - 4))

    def _menu(self, game):
        self._card(13, 11, 214, 158)
        self.text("KEPLER-X", 22, 15, size=26)
        self.text("METODE  [< >]", 22, 45, SILVER, size=11)
        self.text("h [ATAS/BAWAH]", 116, 45, SILVER, size=11)
        self.text(game.method, 22, 57, CYAN if game.method == "RK4" else RED, size=22)
        self.text(f"{step_label(game.step)} s", 116, 57, WHITE, size=22)

        rows = (("Jobsheet", config.JOBSHEET_STEPS, 87, 31),
                ("Tambahan", config.STEP_SIZES[len(config.JOBSHEET_STEPS):], 103, 23))
        for label, steps, y, spacing in rows:
            self.text(label, 22, y, SILVER, size=11)
            for index, step in enumerate(steps):
                x = 85 + spacing * index
                if step == game.step:
                    pygame.draw.rect(self.canvas, CYAN, (x - 2, y, 23, 13))
                self.text(step_label(step), x, y, DARK if step == game.step else WHITE, size=10)

        self.text("MISI [Q/E]", 22, 121, SILVER, size=11)
        self.text(game.mission.name, 93, 118, AMBER, size=14, width=125)
        self.text("h = durasi simulasi per langkah", 22, 138, SILVER, size=10)
        self.text("ENTER Mulai   D Demo   R Reset", 22, 151, CYAN, size=11)

    def _mission_panel(self, mission):
        self.text("PARAMETER", 242, 12, CYAN, size=12)
        entries = (
            ("Gravitasi", f"{mission.gravity:g} m/s²"),
            ("Massa", f"{mission.mass:g} kg"),
            ("Hambatan", f"{mission.drag:g} kg/s"),
            ("Ketinggian", f"{mission.altitude:g} m"),
            ("Baterai", f"{mission.battery} unit"),
        )
        for (label, value), y in zip(entries, (28, 58, 83, 113, 140)):
            self.text(label, 243, y, SILVER, size=10)
            self.text(value.replace(".", ","), 243, y + 10, WHITE, size=14, width=68)

    def _result(self, flight):
        self._card(18, 47, 202, 101)
        success = flight.outcome == Outcome.LANDED
        self.text("HASIL DEMO" if flight.demo else "HASIL MISI", 28, 55, SILVER, size=14)
        self.text(flight.outcome.value, 28, 70, GREEN if success else AMBER, size=17, width=182)
        if flight.outcome == Outcome.MISSING_SOLVER:
            self.text("Isi solvers/modul7_pdb.py.", 28, 96)
            self.text("Tekan D dari menu untuk demo.", 28, 110, SILVER)
        elif flight.detail:
            self.text(flight.detail.replace("\n", " ")[:80], 28, 99, width=182)
        else:
            if flight.error_percent is not None:
                self.text(f"Galat {flight.error_percent:.3f}%", 28, 91)
            if flight.contact_speed is not None:
                self.text(f"Kontak {flight.contact_speed:.2f} m/s", 28, 105)
            self.text(f"Bintang {flight.stars}/3", 143, 105, AMBER)
        self.text("ENTER / ESC: kembali ke menu", 28, 131, CYAN)
