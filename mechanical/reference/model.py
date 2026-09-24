"""The Diptynch reference envelope.

Not the case design. This builds the few solids and outlines that KiCad and
Fusion both need, from the numbers in params.py.
"""

import params as p

# --------------------------------------------------------------------------
# Thickness
# --------------------------------------------------------------------------


def stack_total(stack):
    """Sum of one column of the spec 3.3 stack table."""
    return sum(stack.values())


def stack_half_thickness(panel_thickness=p.PANEL_THICKNESS):
    """Thickest column of the 3.3 stack, with the panel at the given thickness."""
    columns = [p.STACK_HALF_A_MODULE, p.STACK_HALF_A_UNDER_DISPLAY, p.STACK_HALF_B]
    return max(stack_total({**c, "panel": panel_thickness}) for c in columns)


def half_body_thickness(panel_thickness=p.PANEL_THICKNESS):
    """One half from outer face to rim: the stack plus the MEC-19 rim step."""
    return stack_half_thickness(panel_thickness) + p.COVER_BELOW_RIM


def closed_body_thickness(panel_thickness=p.PANEL_THICKNESS):
    """Both halves closed, rim to rim, without the grip lips (PHY-02)."""
    return 2 * half_body_thickness(panel_thickness)
