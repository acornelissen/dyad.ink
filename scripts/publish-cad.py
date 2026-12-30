"""Refresh the public case files after building and reviewing all three cases."""

import shutil
import sys
from pathlib import Path

from build123d import Mesher, export_step, import_step

ROOT = Path(__file__).resolve().parents[1] / "mechanical"
sys.path.insert(0, str(ROOT / "reference"))
import build_case as case  # noqa: E402


def copy(source, dest, *files):
    dest.mkdir(parents=True, exist_ok=True)
    for name in files:
        shutil.copyfile(ROOT / "exports" / source / name, dest / name)


def publish():
    publish_reva()
    publish_revb()
    publish_cnc()


def publish_reva():
    a = ROOT / "rev-a" / "fdm"
    copy("case", a, "case-closed.step", "cover-window.dxf", "inner-cover.dxf", "leatherette-wrap.dxf")
    parts = {"frame-front": case.front_frame_piece(), "jig-5-display": case.display_jig_piece()}
    for kind in case.PLUNGER_KINDS:
        parts[kind] = case.plunger_piece(kind)
    for half in "AB":
        for name in ("tray", "bezel", "frame"):
            parts[f"{name}-{half.lower()}"] = case.print_piece(half, name)
        parts[f"rim-{half.lower()}-wrap"] = case.rim_piece(half)
    for stem, shape in parts.items():
        copy("case", a, stem + ".3mf", stem + ".stl")
        if not export_step(shape, a / (stem + ".step"), timestamp=case.STEP_TIMESTAMP):
            raise RuntimeError(stem)


def publish_revb():
    b = ROOT / "rev-b" / "fdm"
    copy("revb-fdm", b, "book-180.step", "one-piece.dxf", "fasteners.pdf")
    for half in "AB":
        parts = ("shell", "carrier", "backer", "keepers", "buttons")
        for name in parts + (("mask", "tabs") if half == "A" else ()):
            stem = f"{half}-{name}"
            copy("revb-fdm", b, stem + ".step", stem + ".stl")
            mesh = Mesher()
            mesh.add_shape(import_step(b / (stem + ".step")), linear_deflection=0.01, angular_deflection=0.1)
            mesh.write(b / (stem + ".3mf"))


def publish_cnc():
    cnc = ROOT / "rev-a" / "cnc"
    copy("cnc", cnc, "case-closed.step", "leatherette-wrap.dxf", "plunger-sprue.step", "plunger-sprue.stl")
    for stem in ("tray-a", "tray-b", "bezel-a", "bezel-b", "frame-a", "frame-b", "frame-front"):
        copy("cnc/JLCCNC-A-06/01-metal", cnc / "01-metal", stem + ".step", stem + ".pdf")


if __name__ == "__main__":
    if sys.argv[1:] == ["--cnc-only"]:
        publish_cnc()
    elif sys.argv[1:] == ["--reva-only"]:
        publish_reva()
    elif sys.argv[1:] == ["--revb-only"]:
        publish_revb()
    elif not sys.argv[1:]:
        publish()
    else:
        raise SystemExit("Usage: publish-cad.py [--cnc-only | --reva-only | --revb-only]")
