from random import Random

from objective import cost
from solvers import optimizers

METHODS = ("Gradient Descent", "Newton", "Simulated Annealing")


class Optimizer:
    def __init__(self, method, start, seed, rate=0.08):
        self.method = method
        self.x = self.best_x = start
        self.value = self.best_cost = cost(start)
        self.rate = rate
        self.rng = Random(seed)
        self.evaluations = 1
        self.step = None
        self.history = [self.value]

    def advance(self, iteration):
        if self.method == METHODS[0]:
            self.step = optimizers.gradient_descent_step(self.x, self.rate)
        elif self.method == METHODS[1]:
            self.step = optimizers.newton_step(self.x, self.value, self.rate)
        else:
            self.step = optimizers.annealing_step(self.x, self.value, iteration, self.rng)

        self.evaluations += 1
        if self.step.accepted:
            self.x, self.value = self.step.candidate, self.step.value
            if self.value < self.best_cost:
                self.best_x, self.best_cost = self.x, self.value
        self.history.append(self.value)
        return self.step

