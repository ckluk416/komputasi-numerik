from dataclasses import dataclass
from math import exp, sqrt
from random import Random

from optimization import Optimizer

DURATION = 300
STEP_SECONDS = 5
ENCOUNTER_SECONDS = 3
DEFAULT_BUDGET = 3.2
SECTORS = ("Kanopi Selvara", "Tebing Lumut", "Reruntuhan Sinyal",
           "Jembatan Akar", "Stasiun Arunika")


@dataclass(frozen=True)
class Encounter:
    neutralized: bool
    altitude: int


class Mission:
    def __init__(self, method, start, seed, rate, budget=DEFAULT_BUDGET):
        self.optimizer = Optimizer(method, start, seed, rate)
        self.initial_cost = self.optimizer.value
        self.budget = budget
        self.elapsed = 0.0
        self.next_step = STEP_SECONDS
        self.next_drone = ENCOUNTER_SECONDS
        self.paused = False
        self.neutralized = 0
        self.escaped = 0
        self.encounter = None
        self.rng = Random(seed + 1000)
        self.altitude = self.rng.randrange(24, 65)

    @property
    def failed(self):
        return self.initial_cost > self.budget and self.elapsed >= STEP_SECONDS

    @property
    def finished(self):
        return self.failed or self.elapsed >= DURATION

    @property
    def sector(self):
        return min(len(SECTORS) - 1, int(self.elapsed // 60))

    def advance(self, seconds):
        if self.paused or self.finished:
            return
        limit = STEP_SECONDS if self.initial_cost > self.budget else DURATION
        end = min(limit, self.elapsed + seconds)
        while min(self.next_step, self.next_drone) <= end:
            if self.next_step <= self.next_drone:
                if limit == STEP_SECONDS:
                    break
                self.optimizer.advance(self.next_step // STEP_SECONDS)
                self.next_step += STEP_SECONDS
            else:
                x = self.optimizer.x
                penalty = (x * x - 1) ** 2 + 0.45 * (2 - x)
                probability = 0.40 + 0.60 * exp(-sqrt(penalty) / 2)
                success = self.rng.random() < probability
                self.encounter = Encounter(success, self.altitude)
                self.altitude = self.rng.randrange(24, 65)
                self.neutralized += int(success)
                self.escaped += int(not success)
                self.next_drone += ENCOUNTER_SECONDS
        self.elapsed = end

