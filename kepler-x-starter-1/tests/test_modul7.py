"""Public solver checks, runnable independently of the game."""

import pytest

from solvers.modul7_pdb import euler_step, rk4_step


DRAG_THRUST = {"g": 10.0, "m": 4.0, "c": 2.0, "a_thrust": 3.0}
VACUUM = {"g": 10.0, "m": 4.0, "c": 0.0, "a_thrust": 0.0}
EQUILIBRIUM = {"g": 10.0, "m": 4.0, "c": 2.0, "a_thrust": 6.0}


def check_step(method, y, v, h, params, expected):
    inputs = params.copy()
    result = method(y, v, h, inputs)
    assert isinstance(result, tuple) and len(result) == 2, "Kembalikan tuple (y_next, v_next)."
    assert result == pytest.approx(expected, rel=1e-9, abs=1e-9)
    assert inputs == params, "Jangan mengubah isi params."


@pytest.mark.parametrize(
    "y,v,h,params,expected",
    [
        pytest.param(100.0, -4.0, 0.2, DRAG_THRUST, (99.2, -5.0), id="hambatan-dan-thrust"),
        pytest.param(20.0, 0.0, 0.5, VACUUM, (20.0, -5.0), id="jatuh-bebas-dari-diam"),
        pytest.param(80.0, -8.0, 0.25, EQUILIBRIUM, (78.0, -8.0), id="kecepatan-terminal"),
        pytest.param(100.0, -4.0, 0.0, DRAG_THRUST, (100.0, -4.0), id="langkah-nol"),
    ],
)
def test_euler_step(y, v, h, params, expected):
    check_step(euler_step, y, v, h, params, expected)


@pytest.mark.parametrize(
    "y,v,h,params,expected",
    [
        # Rational reference values for the fourth-order polynomial of the linear system.
        pytest.param(100.0, -4.0, 0.2, DRAG_THRUST, (396413 / 4000, -39613 / 8000), id="hambatan-dan-thrust"),
        pytest.param(20.0, 0.0, 0.5, VACUUM, (18.75, -5.0), id="jatuh-bebas-dari-diam"),
        pytest.param(80.0, -8.0, 0.25, EQUILIBRIUM, (78.0, -8.0), id="kecepatan-terminal"),
        pytest.param(100.0, -4.0, 0.0, DRAG_THRUST, (100.0, -4.0), id="langkah-nol"),
    ],
)
def test_rk4_step(y, v, h, params, expected):
    check_step(rk4_step, y, v, h, params, expected)
