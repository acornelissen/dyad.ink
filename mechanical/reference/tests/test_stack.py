"""The stack through each half, spec section 3.3, against PHY-02.

PHY-02 limits the closed body to 17 mm and the closed device over the grip
lips to 20 mm. The body is two halves, each as thick as its thickest column
in the section 3.3 table.
"""

import pytest

import model
import params

# Floating point sums of one-decimal layers; far below any machining tolerance.
EPS = 1e-9


def test_stack_columns_add_up_to_the_spec_layers():
    # Spec 3.3, summed by hand from the table rows.
    assert model.stack_total(params.STACK_HALF_A_MODULE) == pytest.approx(8.4)
    assert model.stack_total(params.STACK_HALF_A_UNDER_DISPLAY) == pytest.approx(6.3)
    assert model.stack_total(params.STACK_HALF_B) == pytest.approx(8.4)


def test_outer_layers_match_mec11():
    # MEC-11: recess depth 0.6 mm and a floor of at least 1.0 mm under it.
    assert params.STACK_HALF_A_MODULE["leather recess"] == pytest.approx(0.6)
    assert params.STACK_HALF_A_MODULE["floor"] >= 1.0
    assert params.STACK_HALF_B["leather recess"] == pytest.approx(0.6)
    assert params.STACK_HALF_B["floor"] >= 1.0


def test_stack_table_closed_meets_phy02_at_nominal_panel():
    closed = 2 * model.stack_half_thickness(params.PANEL_THICKNESS)
    assert closed <= 17.0 + EPS  # PHY-02


def test_stack_table_closed_meets_phy02_at_worst_case_panel():
    # README panel table: thickness 1.8 +0.1. Lands exactly on 17.0.
    worst = params.PANEL_THICKNESS + params.PANEL_THICKNESS_TOL
    closed = 2 * model.stack_half_thickness(worst)
    assert closed <= 17.0 + EPS  # PHY-02


@pytest.mark.xfail(
    strict=True,
    reason=(
        "PHY-02 vs MEC-19: the 3.3 stack is 8.4 mm per half, and MEC-19 "
        "recesses each inner cover about 0.2 mm below the rim, which the "
        "stack table does not include. 2 x (8.4 + 0.2) = 17.2 mm > 17 mm."
    ),
)
def test_closed_body_with_mec19_rim_meets_phy02_at_nominal_panel():
    assert model.closed_body_thickness(params.PANEL_THICKNESS) <= 17.0 + EPS


@pytest.mark.xfail(
    strict=True,
    reason=(
        "PHY-02 vs MEC-19 at the panel's +0.1 mm tolerance: "
        "2 x (8.5 + 0.2) = 17.4 mm > 17 mm."
    ),
)
def test_closed_body_with_mec19_rim_meets_phy02_at_worst_case_panel():
    worst = params.PANEL_THICKNESS + params.PANEL_THICKNESS_TOL
    assert model.closed_body_thickness(worst) <= 17.0 + EPS


def test_closed_over_lips_meets_phy02_at_worst_case_panel():
    # PHY-02: 20 mm over the lips. MEC-20: a 1.2 mm lip on each outer face.
    worst = params.PANEL_THICKNESS + params.PANEL_THICKNESS_TOL
    over_lips = model.closed_body_thickness(worst) + 2 * params.LIP_HEIGHT
    assert over_lips <= 20.0 + EPS
