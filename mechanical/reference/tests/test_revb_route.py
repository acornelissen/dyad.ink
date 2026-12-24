"""Check the rolling bend against the actual Rev B flex drawing."""
import numpy as np
import pytest

import params as p
import revb_route as route


def test_trial_uses_the_short_fh34d_layout():
    assert route.LENGTH == p.REV_B_HINGE_FLEX_LENGTHS[0] == 20.5
    assert -2 * route.AX == pytest.approx(5.47)
    assert route.BRIDGE == 24.8


@pytest.mark.parametrize("seat", [1.4, 1.5, 1.6])
def test_rolling_fold_reaches_target_without_peeling_tape(seat):
    result = route.sweep(seat=seat)
    assert result["flat_rim"] > 0.15
    assert result["wrap_to_flex"] > 0.80
    assert result["flex_to_wall"] > 0.20
    assert result["straight_min"] >= 2.90
    # Measure the sampled arcs independently of the specified radius.
    for angle in range(181):
        pts = route.fold(angle, seat=seat)
        assert pts[1, 0] <= route.TAPE_START - 0.30
        a, b = np.diff(pts, axis=0)[:-1], np.diff(pts, axis=0)[1:]
        area2 = np.abs(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0])
        lengths = [np.linalg.norm(v, axis=1) for v in (a, b, a + b)]
        assert np.all(2 * 2.10 * area2 <= np.prod(lengths, axis=0) + 1e-11)
