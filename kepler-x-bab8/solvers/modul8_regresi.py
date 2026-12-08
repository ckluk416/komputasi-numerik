"""Lengkapi tiga fungsi Bab 8 sesuai kontrak pada cetak biru."""


def interpolasi_lagrange(x_data: list[float], y_data: list[float], x_target: float) -> float:
    """Kembalikan nilai polinomial interpolasi Lagrange pada x_target."""
    hasil = 0.0
    for i, (xi, yi) in enumerate(zip(x_data, y_data)):
        basis = 1.0
        for j, xj in enumerate(x_data):
            if j != i:
                basis *= (x_target - xj) / (xi - xj)
        hasil += yi * basis
    return hasil


def regresi_linier(x_data: list[float], y_data: list[float]) -> tuple[float, float]:
    """Kembalikan (a, b) untuk model y = a + b*x."""
    n = len(x_data)
    sx = sum(x_data)
    sy = sum(y_data)
    sxx = sum(x * x for x in x_data)
    sxy = sum(x * y for x, y in zip(x_data, y_data))
    b = (n * sxy - sx * sy) / (n * sxx - sx * sx)
    a = sy / n - b * sx / n
    return a, b


def _eliminasi_gauss(matriks: list[list[float]], vektor: list[float]) -> list[float]:
    n = len(vektor)
    a = [baris[:] + [nilai] for baris, nilai in zip(matriks, vektor)]
    for k in range(n):
        pivot = max(range(k, n), key=lambda i: abs(a[i][k]))
        a[k], a[pivot] = a[pivot], a[k]
        for i in range(k + 1, n):
            faktor = a[i][k] / a[k][k]
            for j in range(k, n + 1):
                a[i][j] -= faktor * a[k][j]
    solusi = [0.0] * n
    for i in range(n - 1, -1, -1):
        jumlah = sum(a[i][j] * solusi[j] for j in range(i + 1, n))
        solusi[i] = (a[i][n] - jumlah) / a[i][i]
    return solusi


def kuadrat_terkecil_orde2(x_data: list[float], y_data: list[float]) -> tuple[float, float, float]:
    """Kembalikan (a0, a1, a2) untuk model y = a0 + a1*x + a2*x²."""
    s = [sum(x ** p for x in x_data) for p in range(5)]
    t = [sum(y * x ** p for x, y in zip(x_data, y_data)) for p in range(3)]
    matriks = [[s[r + c] for c in range(3)] for r in range(3)]
    a0, a1, a2 = _eliminasi_gauss(matriks, t)
    return a0, a1, a2
