"""Exercise the review sheet with real KiCad plots from the ordered board."""

import hashlib
import json
import shutil
from zipfile import ZipFile

import pytest

from scripts import fab, flex_drawing


@pytest.fixture(scope="module")
def package(tmp_path_factory):
    repo = tmp_path_factory.mktemp("flex")
    shutil.copyfile(fab.ROOT / "kforge.toml", repo / "kforge.toml")
    original = next(b for b in fab.boards(fab.ROOT) if b.pcb.stem == flex_drawing.BOARD)
    folder = repo / "hardware/hinge-flex"
    folder.mkdir(parents=True)
    for path in (original.pcb, original.pcb.with_suffix(".kicad_pro"), original.sch):
        shutil.copyfile(path, folder / path.name)
    board = fab.Board(
        folder / original.sch.name, folder / original.pcb.name, original.destination
    )
    out = repo / "release" / board.destination
    fab.export(repo, board, out)
    return out


def test_drawing_matches_tracked_copy_and_manifest(package):
    pdf = package / flex_drawing.PDF
    assert (
        pdf.read_bytes() == (fab.ROOT / "hardware/hinge-flex" / pdf.name).read_bytes()
    )
    manifest = json.loads((package / "kforge.package.json").read_text())
    for file in (pdf, package / "gerbers.zip"):
        assert (
            manifest["files"][file.name]
            == hashlib.sha256(file.read_bytes()).hexdigest()
        )
    with ZipFile(package / "gerbers.zip") as archive:
        assert not any(name.endswith(".pdf") for name in archive.namelist())


@pytest.mark.parametrize(
    "layer,old,new,reason",
    [
        ("Edge_Cuts", b"Y-23230000", b"Y-23240000", "Notch|quarter circle"),
        ("F_Cu", b"1.300000X0.300000", b"1.300000X0.250000", "apertures"),
        ("F_Mask", b"X20950000", b"X20960000", "Mask"),
    ],
)
def test_changed_gerbers_refuse_old_dimensions(
    package, tmp_path, layer, old, new, reason
):
    changed = tmp_path / "changed.zip"
    with ZipFile(package / "gerbers.zip") as source, ZipFile(changed, "w") as output:
        for name in source.namelist():
            data = source.read(name)
            if layer in name:
                assert old in data
                data = data.replace(old, new, 1)
            output.writestr(name, data)
    pdf = tmp_path / flex_drawing.PDF
    with ZipFile(changed) as archive, pytest.raises(ValueError, match=reason):
        flex_drawing.generate(archive, pdf)
    assert not pdf.exists()
