"""Load native-resolution PNGs and Aseprite animation tags."""

import json
from dataclasses import dataclass
from pathlib import Path

import pygame

import config


@dataclass(frozen=True)
class Animation:
    frames: tuple[tuple[pygame.Surface, int], ...]

    @property
    def duration(self):
        return sum(duration for _, duration in self.frames)

    def at(self, elapsed_ms, *, loop=True):
        remaining = max(0, elapsed_ms)
        if loop:
            remaining %= self.duration
        for surface, duration in self.frames:
            if remaining < duration:
                return surface
            remaining -= duration
        return self.frames[-1][0]


class Assets:
    def __init__(self, directory: Path = config.ASSET_DIR):
        self.stills = {name: self._image(directory, name) for name in (
            "bg_radar_grid", "radar_sweep", "ui_cockpit_frame"
        )}
        self.animations = {name: self._atlas(directory, name) for name in (
            "relay_node", "storm_ping", "ship_radar_icon", "shield_arc",
            "storm_bolt", "spark_effect", "explosion", "ui_icons"
        )}

    @staticmethod
    def _image(directory, name):
        return pygame.image.load(str(directory / f"{name}.png")).convert_alpha()

    @classmethod
    def _atlas(cls, directory, name):
        image = cls._image(directory, name)
        with (directory / f"{name}.json").open(encoding="utf-8") as source:
            data = json.load(source)

        entries = data["frames"]
        if isinstance(entries, dict):
            entries = sorted(entries.values(), key=lambda entry: entry["frame"]["x"])

        frames = []
        for entry in entries:
            if entry.get("rotated") or entry.get("trimmed"):
                raise ValueError(f"Atlas {name} harus berupa strip tanpa rotasi atau trim")
            box = entry["frame"]
            rect = pygame.Rect(box["x"], box["y"], box["w"], box["h"])
            duration = entry["duration"]
            if not image.get_rect().contains(rect) or rect.width <= 0 or rect.height <= 0 or duration <= 0:
                raise ValueError(f"Frame atau durasi di atlas {name} tidak valid")
            frames.append((image.subsurface(rect).copy(), duration))

        animations = {}
        for tag in data["meta"]["frameTags"]:
            first, last = tag["from"], tag["to"]
            if not 0 <= first <= last < len(frames) or tag.get("direction", "forward") != "forward":
                raise ValueError(f"Rentang atau arah tag {tag['name']} di atlas {name} tidak valid")
            animations[tag["name"]] = Animation(tuple(frames[first:last + 1]))
        return animations

    def animation(self, atlas, tag):
        return self.animations[atlas][tag]
