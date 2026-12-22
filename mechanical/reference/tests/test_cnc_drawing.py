"""The seven JLCCNC drawing schedules use the same holes as the model."""

from dataclasses import replace

import cnc_drawing as drawings
import pytest
from test_cnc_build import PIECES


def test_hole_schedules_and_hinge_lands():
    tables = {name: drawings.inspect_part(name, PIECES[name][0]) for name in drawings.PARTS}
    drawings.match(tables)
    assert sum(len(table) for table in tables.values()) == 68
    assert sum(h.kind == "F" for h in tables["tray-a"]) == 4
    # A mirrored or stale drawing must fail even when its hole count matches.
    hole = tables["frame-front"][0]
    tables["frame-front"][0] = replace(hole, x=hole.x + 0.15)
    with pytest.raises(ValueError, match="Fastener mismatch"):
        drawings.match(tables)
