"""Rev B trial XZ centre lines. Fixed half first, angle in degrees from closed."""

from math import cos, pi, radians, sin

import numpy as np
from shapely import LineString, box

AX, AZ = -2.735, 10.4
RIM = 10.2
SLOT = 5.6 - 0.50
# J6/J1 lie 4.5 from the spine. FH34D's local STEP is a bounding
# box with mouth face at -1.55. Borrow the Rev A seat depth as a
# trial only. Neither the stop nor the slot is detailed in the box.
TIP = 4.50 - 1.55 + 1.50
LENGTH = 22.6
BRIDGE = 24.8
MID = -0.1 - 0.5 / 2


def reflect(path, angle):
    t = radians(angle)
    axis = np.array([AX, AZ])
    return axis + (path - axis) @ np.array([[cos(t), sin(t)], [sin(t), -cos(t)]])


def radius(angle):
    return np.interp(angle, [100, 140, 180], [2.1, 1.9, 1.65])


def fold(angle, leather=False):
    """Solve the first half of a symmetric constant-length rolling fold.

    The crown joins two equal pairs of reverse bends. On the wrap
    allow straight legs once the turns either side reach 90 degrees.
    Add an outward S at each shoulder to keep the wrap below the flex.
    """
    b = radians(180 - angle) / 2
    if leather:
        x, z = 0.0, MID
        start = [complex(x, z)]
        length = BRIDGE
        shoulder = 0.62
        turn = np.interp(angle, [55, 140, 180], [0, 1.45, 1.5])
        r = np.interp(
            angle,
            [0, 65, 85, 105, 125, 140, 150, 160, 170, 180],
            [4.5, 4, 3.55, 3.1, 2.65, 2.2, 1.95, 1.6, 1.16, 0.72],
        )
    else:
        x, z = min(0.70, max(angle, 0) * 0.014), SLOT
        start = [complex(TIP, z), complex(x, z)]
        length = LENGTH - 2 * (TIP - x)
        shoulder = turn = 0
        r = radius(angle)
    d = 0.0

    def arc(delta, rad):
        nonlocal d
        if abs(delta) > 1e-9:
            phase = np.linspace(d, d + delta, 81)[1:]
            start.extend(start[-1] - 1j * rad * (np.exp(-1j * phase) - np.exp(-1j * d)))
            d += delta

    arc(-turn, -shoulder)
    arc(turn, shoulder)
    length -= 4 * shoulder * turn
    span = 2 * ((start[-1].real - AX) * cos(b) + (AZ - start[-1].imag) * sin(b))
    if leather and b > 1e-5:
        r = min(r, (length - span) / (2 * (b - sin(b))))
    slack = length - span - 2 * r * (b - sin(b))
    if slack < -1e-7 or r <= 0:
        raise ValueError(f"Cannot span exits at {angle}")
    lo, hi = 0.0, pi / 2 if leather else pi
    for _ in range(45):
        a = (lo + hi) / 2
        if 4 * r * (a - sin(a)) < slack:
            lo = a
        else:
            hi = a
    legs = max(0.0, slack - 4 * r * (a - sin(a)))
    crown = length - 2 * r * (b + 2 * a) - legs
    if crown <= 0:
        raise ValueError(f"Negative crown at {angle}: {crown}")
    arc(b + a, r)
    if legs > 1e-9:
        start.append(start[-1] - legs / 2 * np.exp(-1j * d))
    arc(-a, -r)
    side = np.array([(p.real, p.imag) for p in start])
    return np.vstack([side, reflect(side[::-1], angle)])


def route(angle):
    return {"flex": fold(angle), "wrap": fold(angle, True)}


def sweep():
    """Check both half sections at 0.1 degree steps, angles inclusive.

    The flex occupies the union of both socket widths and the jog. Bound
    the case by solid walls on either side of the slot through x=1.7,
    then by the PCB and the space beneath the connector. The FH34D
    seating zone itself is intentionally open. Thickness in the straight
    sections bounds the stiffeners. Tape, connector latch action and
    compression of the leatherette are outside this kinematic check.
    """
    walls = (
        box(0, 0, 1.7, 4.85),
        box(0, 5.8, 1.7, RIM),
        box(1.7, 5.6, 6, RIM),
        box(1.7, 0, 6, 4.85),
    )
    minimum = {
        "wrap_to_flex": float("inf"),
        "flex_to_wall": float("inf"),
        "wrap_to_wall": float("inf"),
    }
    for tenth in range(1801):
        angle = tenth / 10
        paths = route(angle)
        flex, wrap = paths["flex"], paths["wrap"]
        for name, path, length, half in (
            ("flex", flex, LENGTH, 0.035),
            ("wrap", wrap, BRIDGE, 0.25),
        ):
            line = LineString(path)
            if not line.is_simple or abs(line.length - length) > 0.002:
                raise ValueError(f"{name} length or intersection at {angle}")
            if (
                line.buffer(half, cap_style="flat").area
                < 2 * half * line.length - 0.002
            ):
                raise ValueError(f"{name} self contact at {angle}")
            # Each path is symmetric about the moving bisector, so testing
            # the whole path against the fixed half checks both halves.
            key = name + "_to_wall"
            gap = min(line.distance(w) for w in walls) - half
            if name == "flex":
                straight = LineString(path[:2])
                if straight.length < 2.8:
                    raise ValueError(f"Stiffener bends at {angle}")
                gap = min(gap, min(straight.distance(w) for w in walls) - 0.165)
            minimum[key] = min(minimum[key], gap)
        gap = LineString(flex).distance(LineString(wrap)) - 0.035 - 0.25
        minimum["wrap_to_flex"] = min(minimum["wrap_to_flex"], gap)
        if min(minimum.values()) <= 0:
            raise ValueError(f"Contact at {angle}: {minimum}")
    minimum["flat_rim"] = RIM - max(flex[:, 1]) - 0.035
    if minimum["flat_rim"] <= 0:
        raise ValueError("Flat loop above rim")
    minimum["trial_radius"] = radius(180)
    return {k: round(float(v), 4) for k, v in minimum.items()}


if __name__ == "__main__":
    print(sweep())
