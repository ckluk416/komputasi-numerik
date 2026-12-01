"""Shared mission and display configuration for Kepler-X."""

from dataclasses import dataclass
from pathlib import Path

ASSET_DIR = Path(__file__).resolve().parent / "assets" / "sprites"
FONT_PATH = ASSET_DIR.parent / "fonts" / "PixelifySans.ttf"
SCREEN_SIZE = (320, 180)
DISPLAY_SCALE = 4
VIEWPORT = (8, 8, 224, 164)

INITIAL_ALTITUDE = 1000.0
INITIAL_VELOCITY = 0.0
GRAVITY = 9.8
MASS = 10.0
DRAG = 12.0
THRUST_SCHEDULE = ((0.0, 0.0), (60.0, 1.2), (108.0, 4.4))
BATTERY_CAPACITY = 600
MAX_FLIGHT_TIME = 260.0
SAFE_SPEED = 5.0
SUCCESS_ERROR = 5.0
PRECISION_ERROR = 1.0
BONUS_BATTERY = 0.40

JOBSHEET_STEPS = (2.0, 1.0, 0.5, 0.1)
STEP_SIZES = JOBSHEET_STEPS + (4.0, 3.0, 1.5, 0.75, 0.25, 0.05)
METHOD_COST = {"Euler": 1, "RK4": 4}


@dataclass(frozen=True)
class Mission:
    name: str
    altitude: float = INITIAL_ALTITUDE
    gravity: float = GRAVITY
    mass: float = MASS
    drag: float = DRAG
    battery: int = BATTERY_CAPACITY


MISSIONS = (
    Mission("Standar"),
    Mission("Gravitasi rendah", gravity=7.0),
    Mission("Gravitasi tinggi", gravity=13.0),
    Mission("Hambatan rendah", drag=6.0),
    Mission("Hambatan tinggi", drag=18.0),
    Mission("Kapal berat", mass=15.0),
    Mission("Awal lebih rendah", altitude=500.0),
    Mission("Baterai terbatas", battery=300),
    Mission("Baterai ekstra", battery=1200),
)
STANDARD_MISSION = MISSIONS[0]
