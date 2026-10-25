"""Scoring bars for the clear sheet (dip-3wu).

Each bar hooks over a straight edge of the sheet; the knife runs along its
far edge. In a bar's frame the sheet's edge bears on the hook at x = 0, the
score line is at x = width, and the bar's underside, which lies on the
sheet, is at z = 0.
"""

import pytest
from build123d import Vector

import case
import params as p


def size(face):
    bb = face.bounding_box()
    return bb.size.X, bb.size.Y


COVER_W, COVER_L = size(case.cover_outline())
WINDOW_W, WINDOW_L = size(case.window_outline())
SHEET_SHORT = min(p.SHEET_SIZE)
BARS = case.scoring_bars()


def test_bars_cut_the_covers_and_the_window():
    assert [width for _, width, _ in BARS] == pytest.approx([COVER_L, COVER_W, WINDOW_L, WINDOW_W])


def test_cut_plan_fits_one_sheet():
    # Strip across the short side, two covers off it, the window from the offcut.
    assert COVER_L <= max(p.SHEET_SIZE)
    offcut = SHEET_SHORT - 2 * COVER_W
    assert offcut >= WINDOW_W
    assert COVER_L >= WINDOW_L


def test_each_score_line_spans_the_piece_it_cuts():
    lines = [line for _, _, line in BARS]
    assert lines == pytest.approx([SHEET_SHORT, COVER_L, SHEET_SHORT - 2 * COVER_W, WINDOW_L])


@pytest.mark.parametrize("name, width, line", BARS)
def test_bar_puts_the_score_line_at_its_width(name, width, line):
    bar = case.scoring_bar(width, line)
    bb = bar.bounding_box()
    assert bb.max.X == pytest.approx(width)
    assert bb.min.X == pytest.approx(-p.JIG_HOOK_WIDTH)
    mid = line / 2 + p.JIG_OVERRUN
    assert bar.is_inside(Vector(width - 0.05, mid, p.JIG_THICKNESS / 2))
    assert not bar.is_inside(Vector(width + 0.05, mid, p.JIG_THICKNESS / 2))


@pytest.mark.parametrize("name, width, line", BARS)
def test_bar_runs_past_both_ends_of_the_line(name, width, line):
    bb = case.scoring_bar(width, line).bounding_box()
    assert bb.size.Y == pytest.approx(line + 2 * p.JIG_OVERRUN)


@pytest.mark.parametrize("name, width, line", BARS)
def test_only_the_hook_reaches_below_the_bar(name, width, line):
    bar = case.scoring_bar(width, line)
    bb = bar.bounding_box()
    z = -p.JIG_HOOK_DROP / 2
    mid = line / 2 + p.JIG_OVERRUN
    assert bb.min.Z == pytest.approx(-p.JIG_HOOK_DROP)
    assert bar.is_inside(Vector(-p.JIG_HOOK_WIDTH / 2, mid, z))
    assert not bar.is_inside(Vector(0.05, mid, z))
    assert p.JIG_HOOK_DROP < 0.5  # thinnest sheet the guide allows


@pytest.mark.parametrize("name, width, line", BARS)
def test_bar_prints_as_one_solid(name, width, line):
    assert len(case.scoring_bar(width, line).solids()) == 1
