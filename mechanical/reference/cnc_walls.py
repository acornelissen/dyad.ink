"""Screen the seven CNC STEP files for opposing flat cuts less than 0.8 mm apart.

Run with the directory of individual metal STEPs. Distances are nominal, in
file coordinates. Review curved walls, chamfers, thread major diameters and
edge runouts separately. A projected overlap can include intervening voids.
"""

import argparse
from pathlib import Path

from build123d import GeomType, import_step

PARTS = ("tray-a", "tray-b", "bezel-a", "bezel-b", "frame-a", "frame-b", "frame-front")
TARGET = 0.8
EPS = 1e-6


def thin_faces(shape):
    """Project opposite planar faces onto one another along their common normal."""
    planes = []
    for face in shape.faces():
        if face.geom_type == GeomType.PLANE:
            planes.append((face, face.normal_at(), face.center(), face.bounding_box()))
    for i, (a, n, centre, box) in enumerate(planes):
        for b, other, point, bounds in planes[i + 1:]:
            if (n + other).length > EPS:
                continue
            depth = (centre - point).dot(n)
            if not EPS < depth < TARGET - EPS:
                continue
            shift = n * depth
            if any(hi < lo - EPS for hi, lo in zip(box.max, bounds.min + shift)):
                continue
            if any(hi < lo - EPS for hi, lo in zip(bounds.max + shift, box.min)):
                continue
            overlap = a & b.translate(shift)
            if overlap:
                for patch in overlap.faces():
                    yield depth, patch.area, patch.center() - shift * 0.5, n


def is_a06_card_roof(name, patch):
    """Only the enclosed card slot in tray A, in exported STEP coordinates."""
    depth, area, centre, normal = patch
    return (
        name == "tray-a"
        and abs(depth - 0.565) < EPS
        and abs(area - 9.72 * 4.40) < EPS
        and abs(abs(normal.Z) - 1) < EPS
        and all(abs(a - b) < 0.0001 for a, b in zip(centre, (-70.8456, -1.0, 6.0175)))
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--a06", action="store_true", help="Require exactly the A-06 enclosed microSD roof exception")
    args = parser.parse_args()
    roofs = 0
    flagged = 0
    for name in PARTS:
        shape = import_step(args.directory / f"{name}.step")
        if not shape.is_valid or len(shape.solids()) != 1:
            raise ValueError(f"{name}: expected one valid solid")
        rows = list(thin_faces(shape))
        accepted = sum(is_a06_card_roof(name, row) for row in rows) if args.a06 else 0
        roofs += accepted
        flagged += len(rows) > accepted
        print(f"{name}: {len(rows)} candidate patches below {TARGET} mm")
        for depth, area, centre, normal in rows:
            xyz = ", ".join(f"{x:.3f}" for x in centre)
            direction = ", ".join(f"{x:.2f}" for x in normal)
            print(f"  {depth:.3f} mm over {area:.3f} mm², centroid ({xyz}), normal ({direction})")
    if args.a06 and roofs != 1:
        raise SystemExit("REVIEW: expected one enclosed A-06 card roof")
    if flagged:
        raise SystemExit(f"REVIEW: {flagged} of {len(PARTS)} parts flagged")
    if args.a06:
        print("PASS 7 parts with one declared exception: 0.565 mm microSD roof, pending shop review")


if __name__ == "__main__":
    main()
