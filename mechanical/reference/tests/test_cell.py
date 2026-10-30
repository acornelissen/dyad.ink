"""Half B's cell: Jauch LP305166JH+PCM for Rev A (PWR-01, decided 2026-09-27).

Width 51.5 and thickness 3.3 after cycling (3.0 as delivered) are the
maxima on Jauch's datasheet drawing (Jauch no. 248237). Length 67.34 is the
delivered cell, PCM included, measured 2026-10-30: 1.34 mm over the
datasheet's 66.0 (dip-3jm.8).
"""

import params


def test_cell_size_is_the_datasheet_maximum_or_measured():
    assert params.CELL_SIZE == (51.5, 67.34, 3.3)


def test_cell_fits_half_b_stack():
    assert params.CELL_SIZE[2] <= params.STACK_HALF_B["cell"]


def test_cell_fits_behind_the_panel():
    width, length, _ = params.CELL_SIZE
    assert width <= params.PANEL_WIDTH - params.PANEL_WIDTH_TOL
    assert length <= params.PANEL_LENGTH - params.PANEL_LENGTH_TOL
