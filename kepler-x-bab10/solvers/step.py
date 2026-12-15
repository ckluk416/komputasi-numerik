from dataclasses import dataclass


@dataclass(frozen=True)
class Step:
    candidate: float
    value: float
    accepted: bool
    detail: str

