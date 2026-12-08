from dataclasses import dataclass
from enum import Enum, auto

from config import BOLT_MS, IMPACT_MS
from engine import demo
from engine.evaluator import STORMS, Fit, Signal, measure_fit, measure_signal, score


class Phase(Enum):
    RELAY = auto()
    STORM = auto()
    FLIGHT = auto()
    RESULT = auto()


@dataclass
class Game:
    solver: object
    phase: Phase = Phase.RELAY
    storm_index: int = 0
    order: int = 1
    hp: int = 100
    battery: int = 100
    stars: int = 0
    demo: bool = False
    elapsed: int = 0
    spark_ms: int = 0
    signal: Signal | None = None
    fit: Fit | None = None
    message: str = "Tekan Enter untuk menguji relay."

    @property
    def storm(self):
        return STORMS[self.storm_index]

    def command(self, key):
        if key == "n":
            self.__init__(self.solver)
        elif key == "d" and self.phase == Phase.RELAY:
            self.demo = True
            self.link()
        elif key == "enter" and self.phase == Phase.RELAY:
            if self.signal is not None and self.signal.valid:
                self.phase = Phase.STORM
                self.message = "Pilih badai dan model."
            else:
                self.link()
        elif self.phase == Phase.STORM:
            if key in {"left", "right"}:
                self.order = 3 - self.order
            elif key == "c":
                self.storm_index = (self.storm_index + 1) % len(STORMS)
            elif key == "enter":
                self.launch()
        elif key == "r" and self.phase == Phase.RESULT and self.hp > 0:
            self.phase = Phase.STORM
            self.fit = None
            self.message = "Pilih badai dan model."

    def link(self):
        try:
            self.signal = demo.signal() if self.demo else measure_signal(self.solver.interpolasi_lagrange)
        except NotImplementedError:
            self.message = "Isi interpolasi_lagrange."
        except Exception as error:
            self.message = f"Interpolasi gagal. {error}"
        else:
            self.message = self.signal.message
            if not self.signal.valid:
                self.spark_ms = 360

    def launch(self):
        if self.demo:
            self.fit = demo.fit(self.storm, self.order)
        elif not self.fit_student_model():
            return
        self.elapsed = 0
        self.phase = Phase.FLIGHT
        self.message = "Perisai mengikuti prediksi."

    def fit_student_model(self):
        method = self.solver.regresi_linier if self.order == 1 else self.solver.kuadrat_terkecil_orde2
        try:
            self.fit = measure_fit(self.storm, self.order, method)
        except NotImplementedError:
            self.message = f"Isi {method.__name__}."
            return False
        except Exception as error:
            self.message = f"Regresi gagal. {error}"
            return False
        return True

    def advance(self, dt):
        self.spark_ms = max(0, self.spark_ms - dt)
        if self.phase != Phase.FLIGHT:
            return
        before = self.elapsed
        self.elapsed += dt
        if before < BOLT_MS <= self.elapsed:
            self.hp, self.battery, self.stars = score(self.fit, self.storm, self.order, self.hp, self.battery)
            self.message = "Perisai menahan badai." if self.fit.blocked else "Meleset. HP berkurang 25."
            if self.hp == 0:
                self.message = "Kapal kehilangan seluruh HP."
        if self.elapsed >= BOLT_MS + IMPACT_MS:
            self.phase = Phase.RESULT
