"""Lengkapi kedua fungsi sesuai kontrak pada jobsheet Bab 7."""


def _turunan(y: float, v: float, params: dict[str, float]) -> tuple[float, float]:
    """Kembalikan (dy/dt, dv/dt) untuk keadaan (y, v)."""
    dy = v
    dv = -params["g"] - (params["c"] / params["m"]) * v + params["a_thrust"]
    return dy, dv


def euler_step(y: float, v: float, h: float, params: dict[str, float]) -> tuple[float, float]:
    """Hitung pasangan (y_next, v_next) dengan satu langkah Euler eksplisit."""
    dy, dv = _turunan(y, v, params)
    return y + h * dy, v + h * dv


def rk4_step(y: float, v: float, h: float, params: dict[str, float]) -> tuple[float, float]:
    """Hitung pasangan (y_next, v_next) dengan satu langkah RK4 klasik."""
    k1y, k1v = _turunan(y, v, params)
    k2y, k2v = _turunan(y + h / 2 * k1y, v + h / 2 * k1v, params)
    k3y, k3v = _turunan(y + h / 2 * k2y, v + h / 2 * k2v, params)
    k4y, k4v = _turunan(y + h * k3y, v + h * k3v, params)

    y_next = y + h / 6 * (k1y + 2 * k2y + 2 * k3y + k4y)
    v_next = v + h / 6 * (k1v + 2 * k2v + 2 * k3v + k4v)
    return y_next, v_next