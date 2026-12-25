"""The checked-in exports match the model.

KiCad and Fusion read the files in mechanical/exports, not this code. These
tests fail when params.py changes and `mise run model` has not been re-run.
"""

from pathlib import Path

import ezdxf
import pytest
from build123d import Compound, import_step, import_stl
from ezdxf import bbox

import build
import model
import params as p

EXPORTS = Path(__file__).resolve().parents[2] / "exports"
BOARD_FILES = build.board_files()

# Rev B writes only its boards; every other export is Rev A's.
rev_a_only = pytest.mark.skipif(p.REV_B, reason="Rev A's export")


def layer_bounds(doc, layer):
    extents = bbox.extents(doc.modelspace().query(f'*[layer=="{layer}"]'))
    return (extents.extmin.x, extents.extmin.y, extents.extmax.x, extents.extmax.y)


def shape_bounds(shapes):
    bb = Compound(children=list(shapes)).bounding_box()
    return (bb.min.X, bb.min.Y, bb.max.X, bb.max.Y)


@pytest.mark.parametrize("half", ["A", "B"])
def test_board_dxf_matches_the_model(half):
    doc = ezdxf.readfile(EXPORTS / BOARD_FILES[half])
    assert layer_bounds(doc, "OUTLINE") == pytest.approx(
        shape_bounds([model.board_outline(half)])
    )
    for layer, shapes in model.board_layers(half).items():
        assert layer_bounds(doc, layer) == pytest.approx(shape_bounds(shapes)), layer


def test_main_board_dxf_keeps_the_cover_display_on_its_own_layer():
    # README outputs: the keep-out under the cover display on a separate layer.
    layers = {e.dxf.layer for e in ezdxf.readfile(EXPORTS / BOARD_FILES["A"]).modelspace()}
    assert {"OUTLINE", "KEEPOUT_COVER_DISPLAY"} <= layers


def test_half_b_dxf_has_no_cover_display_layer():
    layers = {e.dxf.layer for e in ezdxf.readfile(EXPORTS / BOARD_FILES["B"]).modelspace()}
    assert "KEEPOUT_COVER_DISPLAY" not in layers


@rev_a_only
@pytest.mark.parametrize("length", [25.0, 20.5, 22.1])
def test_hinge_flex_dxf_matches_the_model(length):
    doc = ezdxf.readfile(EXPORTS / f"hinge-flex-{length:g}.dxf")
    assert layer_bounds(doc, "OUTLINE") == pytest.approx(
        shape_bounds([model.hinge_flex_outline(length)])
    )


@rev_a_only
def test_relay_board_dxf_matches_the_model():
    doc = ezdxf.readfile(EXPORTS / "board-antenna-relay.dxf")
    assert layer_bounds(doc, "OUTLINE") == pytest.approx(
        shape_bounds([model.relay_board_outline()])
    )


@rev_a_only
def test_step_matches_the_envelope():
    imported = import_step(EXPORTS / "envelope.step")
    expected = model.envelope()
    assert len(imported.solids()) == len(expected.solids())
    got, want = imported.bounding_box(), expected.bounding_box()
    assert (got.size.X, got.size.Y, got.size.Z) == pytest.approx(
        (want.size.X, want.size.Y, want.size.Z), abs=1e-3
    )


@rev_a_only
def test_stl_matches_the_outer_body():
    got = import_stl(EXPORTS / "envelope.stl").bounding_box()
    want = model.envelope_outer_body().bounding_box()
    assert (got.size.X, got.size.Y, got.size.Z) == pytest.approx(
        (want.size.X, want.size.Y, want.size.Z), abs=1e-3
    )


@rev_a_only
@pytest.mark.parametrize("name, w, h", [("panel",65,117),("window",50,75)])
def test_stock_glass_fit_references(name,w,h):
    doc = ezdxf.readfile(EXPORTS / f"cover-glass-{name}.dxf")
    assert {e.dxf.layer for e in doc.modelspace()} == {"OUTLINE"}
    assert layer_bounds(doc,"OUTLINE") == pytest.approx((0,0,w,h))
    glass = import_step(EXPORTS / f"cover-glass-{name}.step")
    assert len(glass.solids()) == 1
    bb = glass.bounding_box()
    assert (bb.size.X,bb.size.Y,bb.size.Z) == pytest.approx((w,h,0.30),abs=1e-4)
