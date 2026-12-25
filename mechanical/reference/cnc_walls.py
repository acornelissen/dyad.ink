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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    flagged = 0
    for name in PARTS:
        shape = import_step(args.directory / f"{name}.step")
        if not shape.is_valid or len(shape.solids()) != 1:
            raise ValueError(f"{name}: expected one valid solid")
        rows = list(thin_faces(shape))
        flagged += bool(rows)
        print(f"{name}: {len(rows)} candidate patches below {TARGET} mm")
        for depth, area, centre, normal in rows:
            xyz = ", ".join(f"{x:.3f}" for x in centre)
            direction = ", ".join(f"{x:.2f}" for x in normal)
            print(f"  {depth:.3f} mm over {area:.3f} mm², centroid ({xyz}), normal ({direction})")
    if flagged:
        raise SystemExit(f"REVIEW: {flagged} of {len(PARTS)} parts flagged")


if __name__ == "__main__":
    main()
