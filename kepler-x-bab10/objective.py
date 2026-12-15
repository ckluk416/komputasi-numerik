LOW, HIGH = -2.0, 2.0


def clamp(x):
    return min(HIGH, max(LOW, x))


def cost(x):
    return (x * x - 1) ** 2 + 1.3 - 0.25 * x


def gradient(x):
    return 4 * x * (x * x - 1) - 0.25


def curvature(x):
    return 12 * x * x - 4

