"""Lengkapi kedua fungsi sesuai kontrak pada jobsheet Bab 7."""


def euler_step(y: float, v: float, h: float, params: dict[str, float]) -> tuple[float, float]:
    """Hitung pasangan (y_next, v_next) dengan satu langkah Euler eksplisit."""
    # TODO: Gunakan kondisi (y, v) yang sama untuk kedua turunan awal.
    raise NotImplementedError("Lengkapi euler_step di solvers/modul7_pdb.py")


def rk4_step(y: float, v: float, h: float, params: dict[str, float]) -> tuple[float, float]:
    """Hitung pasangan (y_next, v_next) dengan satu langkah RK4 klasik."""
    # TODO: Hitung empat tahap untuk sistem ketinggian dan kecepatan.
    raise NotImplementedError("Lengkapi rk4_step di solvers/modul7_pdb.py")
