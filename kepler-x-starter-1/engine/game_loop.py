"""Keyboard controls and replay timing for the three game screens."""

from bisect import bisect_right
from dataclasses import dataclass
from enum import Enum, auto

import pygame

import config
from engine.simulation import Flight, Outcome, Sample, run_flight
from solvers.modul7_pdb import euler_step, rk4_step

REPLAY_TIME_MS = 5200
EFFECT_TIME_MS = 650
SOLVERS = {"Euler": euler_step, "RK4": rk4_step}


class Screen(Enum):
    MENU = auto()
    FLIGHT = auto()
    RESULT = auto()


@dataclass
class Game:
    screen: Screen = Screen.MENU
    method: str = "RK4"
    step_index: int = 0
    mission_index: int = 0
    elapsed_ms: int = 0
    flight: Flight | None = None
    sample_times: tuple[float, ...] = ()
    running: bool = True

    @property
    def step(self):
        return config.STEP_SIZES[self.step_index]

    @property
    def mission(self):
        return config.MISSIONS[self.mission_index]

    def start(self, *, demo=False):
        self.flight = run_flight(self.method, self.step, SOLVERS[self.method], demo=demo, mission=self.mission)
        self.sample_times = tuple(sample.time for sample in self.flight.samples)
        self.elapsed_ms = 0
        self.screen = Screen.FLIGHT if len(self.sample_times) > 1 else Screen.RESULT

    def handle(self, event):
        if event.type == pygame.QUIT:
            self.running = False
            return
        if event.type != pygame.KEYDOWN:
            return

        key = event.key
        if key == pygame.K_ESCAPE:
            if self.screen == Screen.MENU:
                self.running = False
            else:
                self.screen, self.flight, self.elapsed_ms = Screen.MENU, None, 0
        elif self.screen == Screen.MENU:
            if key in (pygame.K_LEFT, pygame.K_RIGHT):
                self.method = "Euler" if self.method == "RK4" else "RK4"
            elif key in (pygame.K_UP, pygame.K_DOWN):
                offset = -1 if key == pygame.K_UP else 1
                self.step_index = (self.step_index + offset) % len(config.STEP_SIZES)
            elif key in (pygame.K_q, pygame.K_e):
                offset = -1 if key == pygame.K_q else 1
                self.mission_index = (self.mission_index + offset) % len(config.MISSIONS)
            elif key == pygame.K_r:
                self.method, self.step_index, self.mission_index = "RK4", 0, 0
            elif key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_d):
                self.start(demo=key == pygame.K_d)
        elif self.screen == Screen.RESULT and key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            self.screen, self.flight, self.elapsed_ms = Screen.MENU, None, 0

    def update(self, elapsed_ms):
        self.elapsed_ms += elapsed_ms
        if self.screen == Screen.FLIGHT and self.elapsed_ms >= REPLAY_TIME_MS + EFFECT_TIME_MS:
            self.screen = Screen.RESULT

    def sample(self):
        if self.flight is None:
            return Sample(0.0, self.mission.altitude, config.INITIAL_VELOCITY, self.mission.battery), 0
        if self.screen == Screen.RESULT or self.elapsed_ms >= REPLAY_TIME_MS or len(self.sample_times) == 1:
            return self.flight.samples[-1], len(self.sample_times) - 1

        time = self.sample_times[-1] * self.elapsed_ms / REPLAY_TIME_MS
        index = max(0, bisect_right(self.sample_times, time) - 1)
        before, after = self.flight.samples[index:index + 2]
        ratio = (time - before.time) / (after.time - before.time)
        altitude = before.altitude + ratio * (after.altitude - before.altitude)
        velocity = before.velocity + ratio * (after.velocity - before.velocity)
        return Sample(time, altitude, velocity, before.battery), index

    @property
    def effect(self):
        if self.screen != Screen.FLIGHT or self.elapsed_ms < REPLAY_TIME_MS:
            return None
        if self.flight.outcome == Outcome.LANDED:
            return "dust_landing", "dust"
        if self.flight.outcome in {Outcome.IMPACT, Outcome.BATTERY}:
            return "explosion", "explode"
        return None
