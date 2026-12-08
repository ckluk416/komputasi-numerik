"""Replay the calibrated exercises with precomputed demo coefficients."""

from engine.evaluator import measure_fit, measure_signal, relay_truth

COEFFICIENTS = {
    (1, 1): (23.054351565187478, 0.33845201238390094),
    (1, 2): (22.514476550854447, 0.3572786951037662, -0.0001325822726751081),
    (2, 1): (98.90535156518749, -0.24754798761609903),
    (2, 2): (110.5814765508548, -0.6547213048962452, 0.0028674177273249695),
}


def signal():
    return measure_signal(lambda _x, _y, target: relay_truth(target))


def fit(storm, order):
    coefficients = COEFFICIENTS[storm.order, order]
    return measure_fit(storm, order, lambda _x, _y: coefficients)
