"""A nominal pocket depth misses cuts made from the other face."""

import pytest
from build123d import Box, Pos, Rot

from cnc_walls import thin_faces


@pytest.mark.parametrize("angle", [0, 90, 37])
def test_opposing_cuts_leave_a_tenth_only_where_they_overlap(angle):
    stock = Box(10, 10, 2)
    # Each pocket alone leaves 1 mm or more. Their common footprint is 2 × 4.
    part = stock - Pos(-1, 0, 1) * Box(4, 4, 2) - Pos(1, 0, -1) * Box(4, 4, 1.8)
    [(depth, area, _, _)] = thin_faces(Rot(Y=angle) * part)
    assert depth == pytest.approx(0.1)
    assert area == pytest.approx(8)


def test_target_and_non_overlapping_pockets_pass():
    assert not list(thin_faces(Box(10, 10, 0.8)))
    part = Box(12, 10, 2) - Pos(-3, 0, 1) * Box(4, 4, 2) - Pos(3, 0, -1) * Box(4, 4, 1.8)
    assert not list(thin_faces(part))


def test_card_exception_cannot_mask_a_thinner_or_displaced_patch():
    from build123d import Vector

    from cnc_walls import is_a06_card_roof

    centre = Vector(-70.8456, -1, 6.0175)
    normal = Vector(0, 0, 1)
    patch = (0.565, 42.768, centre, normal)
    assert is_a06_card_roof("tray-a", patch)
    assert not is_a06_card_roof("tray-b", patch)
    assert not is_a06_card_roof("tray-a", (0.50, *patch[1:]))
    assert not is_a06_card_roof("tray-a", (0.565, 42.768, centre + normal, normal))
