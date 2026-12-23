"""Section normal to the CNC pin. Coordinates are (x, z) on B, from B to A."""

from math import asin, cos, pi, radians, sin

import numpy as np

import case
import cnc_case as c
import params as p

MID = c.Z_RECESS - p.LEATHERETTE_TAPE - p.LEATHERETTE_THICKNESS / 2
R = p.CNC_FLEX_RADIUS


def endpoint(angle, x, z):
    t = radians(angle)
    dx, dz = x - c.AX, c.AZ + c.lift("A") - z
    return np.array(
        [c.AX + dx * cos(t) - dz * sin(t), c.AZ + dx * sin(t) + dz * cos(t)]
    )


def rolling(angle):
    """Two reverse bends on either side of a straight crown. Let the lift-off
    point travel inboard as the hinge opens. Split the outer turns unequally
    for A's raised ledge. Solve the remaining length along the angle bisector.
    """
    b = radians(180 - angle) / 2
    # Nominal rolling path, leaving 0.25 mm further travel in reserve.
    x = min(p.CNC_FLEX_RELEASE - 0.25, 0.12 + max(angle, 0) * 0.014)
    z = case.hinge_cable_z()
    h = c.lift("A")
    span = 2 * (x - c.AX) * cos(b) + (2 * (c.AZ - z) + h) * sin(b)
    length = p.CNC_HINGE_FLEX_LENGTH - 2 * (p.REV_A_HINGE_TIP - x)
    extra = length - span - 2 * R * (b - sin(b))
    lo, hi = 0.1, 3.0
    for _ in range(45):
        a = (lo + hi) / 2
        u = asin(h * cos(b) / (4 * R * sin(a)))
        if 4 * R * (a - sin(a) * cos(u)) > extra:
            hi = a
        else:
            lo = a
    crown = length - 2 * R * (b + 2 * a)
    if crown <= 0:
        raise ValueError("Insufficient length for the rolling fold")
    point = complex(x, z)
    path = [complex(p.REV_A_HINGE_TIP, z), point]
    d = 0
    for turn, r in [(b + a - u, R), (u - a, -R), (0, 0), (-a - u, -R), (b + a + u, R)]:
        if r:
            # Positive rotation moves from the spine toward the reading face.
            phase = np.linspace(d, d + turn, 81)[1:]
            path.extend(point - 1j * r * (np.exp(-1j * phase) - np.exp(-1j * d)))
            d += turn
        else:
            path.append(point - crown * np.exp(-1j * d))
        point = path[-1]
    path.append(point - (p.REV_A_HINGE_TIP - x) * np.exp(-1j * d))
    return np.array([(v.real, v.imag) for v in path])


def wrap_path(angle):
    """Single inward fold in the unbonded bridge, from B to A.

    These are trial tangent lengths and radii, not a material simulation.
    Near closure use two bends connected by a straight tangent. As the
    chord shortens, let the ends run straight before turning inward and
    store the excess in a rounded U. The A ledge initially tilts the span.
    Once the two legs form, transfer that offset to unequal leg lengths.
    """
    b = radians(180 - angle) / 2
    tail = np.interp(angle, [0, 70, 110, 140, 180], [0, 0, 1, 1.65, 1.85])
    length = p.CNC_WRAP_RUN - 2 * tail
    h = c.lift("A")
    span = -2 * (c.AX + tail) * cos(b) + (2 * (c.AZ - MID) + h) * sin(b)
    offset = h * cos(b)

    # Fit the closed tangent arcs, capping the radius as the fold develops.
    lo, hi = 0.0, np.interp(
        angle, [0, 25, 50, 70, 90, 120, 150, 180], [3, 3, 2.5, 2, 1.4, 1.2, 1, 0.8]
    )
    for _ in range(45):
        r = (lo + hi) / 2
        if length > 2 * r * b + np.hypot(span - 2 * r * sin(b), offset):
            lo = r
        else:
            hi = r

    chord = span - 2 * r * sin(b)
    leg_offset = offset * np.interp(angle, [105, 130], [0, 1])
    diagonal = np.hypot(chord, offset)
    tilt = np.arctan2(-offset, chord) + asin(leg_offset / diagonal)
    slack = length - 2 * b * r - np.sqrt(diagonal**2 - leg_offset**2)
    if slack < -1e-8:
        raise ValueError("Bridge cannot span the two exits")
    # Four equal turns first absorb the spare length. At 90 degrees
    # hold the bend angle and extend the legs instead.
    lo, hi = 0.0, pi / 2
    for _ in range(45):
        a = (lo + hi) / 2
        if 4 * r * (a - sin(a)) < slack:
            lo = a
        else:
            hi = a
    legs = max(0.0, slack - 4 * r * (pi / 2 - 1))
    crown = length - 2 * b * r - 4 * r * a - legs
    if crown < 0 or legs < leg_offset:
        raise ValueError("Insufficient space for the single inward fold")
    d = 0.0
    path = [complex(0.0, MID)]
    for turn, straight in [
        (0, tail),
        (b + a + tilt, 0),
        (0, (legs - leg_offset) / 2),
        (-a, 0),
        (0, crown),
        (-a, 0),
        (0, (legs + leg_offset) / 2),
        (b + a - tilt, 0),
        (0, tail),
    ]:
        if abs(turn) > 1e-9:
            phase = np.linspace(d, d + turn, 81)[1:]
            path.extend(path[-1] - 1j * np.sign(turn) * r * (np.exp(-1j * phase) - np.exp(-1j * d)))
            d += turn
        elif straight:
            path.append(path[-1] - straight * np.exp(-1j * d))
    return np.array([(v.real, v.imag) for v in path]), crown, r, a


def route(angle):
    return rolling(angle), wrap_path(angle)[0]


def flex_envelope(angle):
    """Sweep the full lateral union of both ends. This bounds the 0.60 mm
    jog, without claiming to model copper, contact tabs or a connector.
    The section uses circular edges, not faceted bends.
    """
    from build123d import Edge, Face, Wire, extrude

    xy = rolling(angle)
    y0, y1 = c.flex_span()
    y0 += p.CNC_FLEX_GAP
    y1 -= p.CNC_FLEX_GAP

    def xyz(i):
        return (xy[i, 0], y0, xy[i, 1])

    edges = []
    for start, end in [
        (0, 1),
        (1, 81),
        (81, 161),
        (161, 162),
        (162, 242),
        (242, 322),
        (322, 323),
    ]:
        if end == start + 1:
            edges.append(Edge.make_line(xyz(start), xyz(end)))
        else:
            edges.append(
                Edge.make_three_point_arc(xyz(start), xyz((start + end) // 2), xyz(end))
            )
    from build123d import Kind, Side

    path = Wire(edges)
    contour = path.offset_2d(
        p.HINGE_FLEX_THICKNESS / 2, kind=Kind.INTERSECTION, side=Side.BOTH
    )
    # The default two-sided offset adds semicircular caps at the tips.
    from build123d import GeomType

    contour = Wire(
        [
            Edge.make_line(e @ 0, e @ 1)
            if e.geom_type == GeomType.CIRCLE and e.radius < p.HINGE_FLEX_THICKNESS
            else e
            for e in contour.edges()
        ]
    )
    shape = extrude(Face(contour), amount=y1 - y0, dir=(0, 1, 0))
    shape.label = "Rev A rolling flex clearance envelope"
    return shape
