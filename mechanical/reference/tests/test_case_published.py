"""The published Rev A print files are the model's (dip-3jm.60).

`scripts/publish-cad.py --reva-only` refreshes the parts in rev-a/fdm. The H2D
project holds its own copies of the meshes, with painted supports, and has to
be updated separately.
"""

import re
import zipfile
from functools import cache
from pathlib import Path

import numpy as np
import pytest
from build123d import import_step

import build_case

FDM = Path(__file__).resolve().parents[2] / "rev-a" / "fdm"
PROJECT = FDM / "Dyad-Rev-A-H2D-PETG-CF-PLA.3mf"
STEMS = [
    *(f"{name}-{half}" for name in ("tray", "bezel", "frame") for half in "ab"),
    "frame-front",
    "button-page",
    "button-top",
    "jig-5-display",
    "rim-a-wrap",
    "rim-b-wrap",
]
STALE = "run mise run case, then scripts/publish-cad.py --reva-only"
STALE_PROJECT = "replace the part in the H2D project in Bambu Studio, and repaint a tray's supports"


@cache
def pieces():
    return build_case.print_pieces()


def parse(xml):
    """A 3MF model's one mesh: its triangles' corners, (n, 3, 3)."""
    vertices = re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"', xml)
    triangles = re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"', xml)
    return np.array(vertices, dtype=float)[np.array(triangles, dtype=int)]


def read_3mf(path):
    with zipfile.ZipFile(path) as archive:
        return parse(archive.read("3D/3dmodel.model").decode())


def read_stl(path):
    record = np.dtype([("normal", "<f4", 3), ("corners", "<f4", (3, 3)), ("spare", "<u2")])
    return np.frombuffer(path.read_bytes(), dtype=record, offset=84)["corners"].astype(float)


@cache
def project():
    """name -> (mesh, painted triangles) for each part in the H2D project."""
    out = {}
    with zipfile.ZipFile(PROJECT) as archive:
        root = archive.read("3D/3dmodel.model").decode()
        settings = archive.read("Metadata/model_settings.config").decode()
        for oid, name in re.findall(r'<object id="(\d+)">\s*<metadata key="name" value="([^"]+)"', settings):
            path = re.search(rf'<object id="{oid}" .*?p:path="/([^"]+)"', root, re.S).group(1)
            xml = archive.read(path).decode()
            out.setdefault(name, []).append((parse(xml), xml.count("paint_supports=")))
    return out


def volume(mesh):
    return np.einsum("ij,ij->", mesh[:, 0], np.cross(mesh[:, 1], mesh[:, 2])) / 6


def centred(points):
    points = points.reshape(-1, 3)
    return points - (points.min(0) + points.max(0)) / 2


def farthest(points, others):
    """The most any of points stands from the nearest of others."""
    return max(np.linalg.norm(others - point, axis=1).min() for point in points)


def assert_same(mesh, corners, solid_volume, why):
    """Every corner of the model is a corner of the mesh, so nothing has moved,
    and the volumes agree, so the mesh has nothing the model lacks."""
    gap = farthest(corners, np.unique(mesh.reshape(-1, 3), axis=0))
    assert gap < 0.02, f"a corner is {gap:.2f} mm out: {why}"
    assert volume(mesh) == pytest.approx(solid_volume, rel=2e-3), why


def corners(shape):
    return np.array([(v.X, v.Y, v.Z) for v in shape.vertices()])


def test_every_printed_piece_is_published():
    assert set(pieces()) == set(STEMS)
    for suffix in (".stl", ".3mf"):
        assert {f.stem for f in FDM.glob("*" + suffix)} - {PROJECT.stem} == set(STEMS), suffix


@pytest.mark.parametrize("stem", STEMS)
def test_published_part_is_the_model(stem):
    shape = pieces()[stem]
    for mesh in (read_stl(FDM / f"{stem}.stl"), read_3mf(FDM / f"{stem}.3mf")):
        assert_same(mesh, corners(shape), shape.volume, STALE)
    step = import_step(FDM / f"{stem}.step")
    assert step.volume == pytest.approx(shape.volume, rel=1e-4), STALE
    assert max(farthest(corners(step), corners(shape)), farthest(corners(shape), corners(step))) < 0.02, STALE


def test_published_wrap_is_the_pattern():
    pattern = Path(build_case.__file__).parent / "patterns" / "leatherette-wrap.dxf"
    assert (FDM / "leatherette-wrap.dxf").read_bytes() == pattern.read_bytes(), STALE


@pytest.mark.parametrize("stem", STEMS)
def test_h2d_project_holds_the_published_part(stem):
    # The project centres each part on its own origin.
    published = read_3mf(FDM / f"{stem}.3mf")
    copies = project().get(stem, [])
    assert copies, f"{stem} is not in the project"
    for mesh, _ in copies:
        assert_same(centred(mesh).reshape(-1, 3, 3), np.unique(centred(published).round(4), axis=0), volume(published), STALE_PROJECT)


@pytest.mark.parametrize("stem", ["tray-a", "tray-b"])
def test_h2d_project_keeps_the_trays_painted_supports(stem):
    # Without them the barrel, and on Half A the display's ledge, print in air.
    for _, painted in project()[stem]:
        assert painted > 0, STALE_PROJECT
