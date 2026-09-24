"""Every number the reference model uses, in millimetres.

Each value cites its source: a requirement ID in docs/spec.md, or a row of the
confirmed panel geometry table in mechanical/reference/README.md. A value the
spec does not fix is marked PLACEHOLDER with the reason, and is listed in the
README's Placeholders section. Change a placeholder by deciding it, then
update both places.
"""

# --------------------------------------------------------------------------
# Panel: GDEQ0426T82-FL01C (DSP-04, README panel table)
# --------------------------------------------------------------------------

PANEL_THICKNESS = 1.8  # README panel table: thickness 1.8 ±0.1
PANEL_THICKNESS_TOL = 0.1  # README panel table: thickness 1.8 ±0.1

# --------------------------------------------------------------------------
# Stack per half, spec 3.3. Listed from the inner face outwards.
# --------------------------------------------------------------------------

STACK_HALF_A_MODULE = {
    "inner cover": 0.7,  # 3.3
    "panel": PANEL_THICKNESS,  # 3.3
    "clearance": 0.3,  # 3.3
    "pcb": 0.8,  # 3.3
    "module": 3.2,  # 3.3: ESP32-S3 module height
    "floor": 1.0,  # 3.3, MEC-11: floor of at least 1.0 mm
    "leather recess": 0.6,  # 3.3, MEC-11: recess depth 0.6 mm
}

STACK_HALF_A_UNDER_DISPLAY = {
    "inner cover": 0.7,  # 3.3
    "panel": PANEL_THICKNESS,  # 3.3
    "clearance": 0.3,  # 3.3
    "pcb": 0.8,  # 3.3
    "parts": 1.0,  # 3.3 and layout rule: parts 1 mm or lower
    "lcd": 0.7,  # 3.3 (DSP-05 gives 0.705)
    "tape": 0.3,  # 3.3
    "cover window": 0.7,  # 3.3, MEC-13
}

STACK_HALF_B = {
    "inner cover": 0.7,  # 3.3
    "panel": PANEL_THICKNESS,  # 3.3
    "clearance": 0.3,  # 3.3
    "cell": 4.0,  # 3.3: "~4 mm cell"
    "floor": 1.0,  # 3.3, MEC-11
    "leather recess": 0.6,  # 3.3, MEC-11
}

# --------------------------------------------------------------------------
# Case features that set the thickness
# --------------------------------------------------------------------------

COVER_BELOW_RIM = 0.2  # MEC-19: inner covers about 0.2 mm below the rim
LIP_HEIGHT = 1.2  # MEC-20: start at 1.2 mm high
