"""The CNC case's thread drawings (cnc_drawing, MEC-02): every tapped hole
of the pieces written as STEP is on its part's drawing, where the model
puts it, with the full thread each screw needs."""

import pytest

import build_cnc
import cnc_case
import cnc_drawing
import params as p

PIECES = dict(build_cnc.pieces())


@pytest.mark.parametrize("stem, count", [("tray-a", 9), ("tray-b", 5), ("frame-a", 2), ("frame-b", 2)])
def test_every_tapped_hole_is_found(stem, count):
    assert len(cnc_drawing.thread_holes(PIECES[stem])) == count


def test_only_the_trays_and_lower_frames_are_threaded():
    assert sorted(stem for stem, _ in cnc_drawing.threaded(PIECES.items())) == ["frame-a", "frame-b", "tray-a", "tray-b"]


def test_tray_b_holes_are_where_the_model_puts_them():
    # Half B's tray is written in its own frame, only lowered on to the bed.
    rows = cnc_drawing.rows("tray-b", PIECES["tray-b"])
    found = sorted((cnc_case.FORE - r["x"], r["y"] + cnc_case.BOTTOM_Y) for r in rows)
    model = sorted(cnc_case.screw_points("B"))
    assert len(found) == len(model)
    for f, m in zip(found, model):
        assert f == pytest.approx(m, abs=0.01)


def test_half_a_mirrors_half_b_about_its_datums():
    """The fore-edge screws stand the same distance in from datum A on both
    halves, though Half A's tray is turned about the hinge."""
    def near(rows, x, y):
        return any(abs(r["x"] - x) < 0.01 and abs(r["y"] - y) < 0.01 for r in rows)

    a = [r for r in cnc_drawing.rows("tray-a", PIECES["tray-a"]) if r["hole"].top]
    b = cnc_drawing.rows("tray-b", PIECES["tray-b"])
    fore = [(x, y) for x, y in cnc_case.screw_points("B") if x > cnc_case.FORE / 2]
    assert len(fore) == 3
    for x, y in fore:
        xa, yb = cnc_case.FORE - x, y - cnc_case.BOTTOM_Y
        assert near(a, xa, yb) and near(b, xa, yb), (x, y)


@pytest.mark.parametrize("stem", ["tray-a", "tray-b", "frame-a", "frame-b"])
def test_each_screw_gets_its_full_thread(stem):
    for r in cnc_drawing.rows(stem, PIECES[stem]):
        h = r["hole"]
        assert r["thread"] <= h.depth + 1e-9
        if stem.startswith("frame"):
            assert (h.depth, r["thread"], h.top) == pytest.approx((p.CNC_RING_TAP[1], 1.8, True))
            assert r["bottoming"]
        elif h.top:
            assert (h.depth, r["thread"]) == pytest.approx((p.CNC_SCREW_TAP[1], 3.3))
        else:
            assert (h.depth, r["thread"]) == pytest.approx((4.0, 3.5))


def test_drawing_writes(tmp_path):
    table = cnc_drawing.draw("tray-a", PIECES["tray-a"], tmp_path / "tray-a-threads.pdf", date="2026-11-27")
    assert len(table) == 9
    assert (tmp_path / "tray-a-threads.pdf").stat().st_size > 10_000
