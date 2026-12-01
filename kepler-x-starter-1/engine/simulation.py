"""Advance a student solver and produce a replayable, scored flight."""

from collections.abc import Callable
from dataclasses import dataclass
from enum import Enum
from math import isfinite
from numbers import Real

import config
from engine.evaluator import exact_step, landing_stars

Solver = Callable[[float, float, float, dict[str, float]], tuple[float, float]]


class Outcome(Enum):
    LANDED = "Pendaratan aman"
    IMPACT = "Benturan keras"
    INACCURATE = "Galat terlalu besar"
    BATTERY = "Baterai habis"
    TIMEOUT = "Batas waktu simulasi"
    MISSING_SOLVER = "Solver masih kosong"
    INVALID_SOLVER = "Solver tidak valid"


@dataclass(frozen=True)
class Sample:
    time: float
    altitude: float
    velocity: float
    battery: int


@dataclass(frozen=True)
class Flight:
    samples: tuple[Sample, ...]
    outcome: Outcome
    error_percent: float | None = None
    contact_speed: float | None = None
    stars: int = 0
    detail: str = ""
    demo: bool = False

    @property
    def hp(self):
        return 0 if self.outcome in {Outcome.IMPACT, Outcome.BATTERY} else 100


def phase_at(time):
    schedule = config.THRUST_SCHEDULE
    for (start, thrust), (end, _) in zip(schedule, schedule[1:]):
        if start <= time < end:
            return thrust, end
    return schedule[-1][1], config.MAX_FLIGHT_TIME


def run_flight(method, h, solver: Solver | None = None, *, demo=False, mission=config.STANDARD_MISSION):
    """Simulate one mission with exact segments for the labelled demo."""
    if method not in config.METHOD_COST or not isfinite(h) or h <= 0:
        raise ValueError("Metode atau ukuran langkah tidak valid")

    y0, v0 = mission.altitude, config.INITIAL_VELOCITY
    samples = [Sample(0.0, y0, v0, mission.battery)]
    exact_y, exact_v = y0, v0
    error = 0.0
    cost = 0 if demo else config.METHOD_COST[method]
    if not demo and solver is None:
        return Flight(tuple(samples), Outcome.MISSING_SOLVER)

    while samples[-1].time < config.MAX_FLIGHT_TIME:
        current = samples[-1]
        if current.battery < cost:
            return Flight(tuple(samples), Outcome.BATTERY, error)

        thrust, phase_end = phase_at(current.time)
        limit = min(phase_end, config.MAX_FLIGHT_TIME)
        proposed = current.time + h
        next_time = limit if proposed >= limit - 1e-10 else proposed
        dt = next_time - current.time
        if dt <= 0:
            return Flight(tuple(samples), Outcome.INVALID_SOLVER, detail="Ukuran langkah terlalu kecil.")

        next_exact_y, next_exact_v = exact_step(exact_y, exact_v, dt, thrust, mission=mission)
        if demo:
            value = next_exact_y, next_exact_v
        else:
            params = {"g": mission.gravity, "m": mission.mass, "c": mission.drag, "a_thrust": thrust}
            try:
                value = solver(current.altitude, current.velocity, dt, params)
            except NotImplementedError:
                return Flight(tuple(samples), Outcome.MISSING_SOLVER)
            except Exception as exc:
                return Flight(tuple(samples), Outcome.INVALID_SOLVER, detail=f"{type(exc).__name__}: {exc}")

        if value is None:
            return Flight(tuple(samples), Outcome.MISSING_SOLVER)
        if not isinstance(value, (tuple, list)) or len(value) != 2 or not all(
            isinstance(item, Real) and not isinstance(item, bool) and isfinite(item) for item in value
        ):
            return Flight(tuple(samples), Outcome.INVALID_SOLVER, detail="Kembalikan dua angka hingga (y, v).")

        y, v = value
        battery = current.battery - cost
        if y <= 0:
            ratio = current.altitude / (current.altitude - y)
            contact_time = current.time + ratio * dt
            contact_v = current.velocity + ratio * (v - current.velocity)
            contact_speed = abs(contact_v)
            analytic_contact_y, _ = exact_step(exact_y, exact_v, ratio * dt, thrust, mission=mission)
            error = max(error, abs(analytic_contact_y) / y0 * 100)
            samples.append(Sample(contact_time, 0.0, contact_v, battery))
            if contact_speed > config.SAFE_SPEED:
                return Flight(tuple(samples), Outcome.IMPACT, error, contact_speed, demo=demo)
            if error >= config.SUCCESS_ERROR:
                return Flight(tuple(samples), Outcome.INACCURATE, error, contact_speed, demo=demo)
            stars = landing_stars(error, battery, mission=mission)
            return Flight(tuple(samples), Outcome.LANDED, error, contact_speed, stars, demo=demo)

        exact_y, exact_v = next_exact_y, next_exact_v
        error = max(error, abs(y - exact_y) / y0 * 100)
        samples.append(Sample(next_time, y, v, battery))

    return Flight(tuple(samples), Outcome.TIMEOUT, error, demo=demo)
