"""Both slicer formats should contain the same non-degenerate triangles."""

import struct
from xml.etree import ElementTree
from zipfile import ZipFile

import numpy as np
import pytest

import build_case


@pytest.mark.parametrize("stem", ["button-top", "jig-5-display"])
def test_print_mesh(tmp_path, monkeypatch, stem):
    monkeypatch.setattr(build_case, "OUT", tmp_path)
    shape = build_case.plunger_piece(stem) if stem == "button-top" else build_case.display_jig_piece()
    build_case.write_print(shape, stem)

    stl = (tmp_path / f"{stem}.stl").read_bytes()
    count = struct.unpack_from("<I", stl, 80)[0]
    triangles = np.array(list(struct.iter_unpack("<12x9f2x", stl[84:]))).reshape(-1, 3, 3)
    assert len(triangles) == count > 0
    a, b, c = triangles.transpose(1, 0, 2)
    assert np.all(np.linalg.norm(np.cross(b - a, c - a), axis=1) > 0)

    with ZipFile(tmp_path / f"{stem}.3mf") as archive:
        model = ElementTree.fromstring(archive.read("3D/3dmodel.model"))
    assert len(model.findall(".//{*}triangle")) == count
