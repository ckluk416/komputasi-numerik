"""Analytic reference and mission scoring, independent of Pygame."""

from math import expm1

import config


def exact_step(y, v, dt, thrust, *, mission=config.STANDARD_MISSION):
    """Evaluate the closed form for a constant thrust segment."""
    drag = mission.drag / mission.mass
    acceleration = thrust - mission.gravity
    if drag == 0:
        return y + v * dt + 0.5 * acceleration * dt**2, v + acceleration * dt

    terminal = acceleration / drag
    response = -expm1(-drag * dt)
    return y + terminal * dt + (v - terminal) * response / drag, v + (terminal - v) * response


def landing_stars(error, battery, *, mission=config.STANDARD_MISSION):
    if error >= config.PRECISION_ERROR:
        return 1
    if battery / mission.battery > config.BONUS_BATTERY:
        return 3
    return 2
