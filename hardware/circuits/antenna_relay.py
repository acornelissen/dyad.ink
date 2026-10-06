"""The antenna relay board: two U.FL receptacles joined by a 50 ohm trace.

docs/schematic.md 3.10 (dip-4dx). On M2 the antenna's 100 mm cable can't
reach U1's U.FL from the top-edge window, so a stock U.FL lead runs from U1
to J1 here, and the antenna plugs into J2.
"""

from skidl import subcircuit

from parts import ufl


@subcircuit
def antenna_relay(n):
    """n is the board's name-to-net map."""
    j1, j2 = ufl(ref="J1"), ufl(ref="J2")
    n["RF"] += j1[1], j2[1]
    n["GND"] += j1[2], j2[2]
