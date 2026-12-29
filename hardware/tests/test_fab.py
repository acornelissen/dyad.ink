"""Manufacturing must never replace a previous order or publish a partial set."""
import re
import shutil
import subprocess
from pathlib import Path
from zipfile import ZipFile

import pytest

from kforge.model.from_pcb import load_pcb
from scripts import fab

ROOT = Path(__file__).resolve().parents[2]


def test_release_plan():
    assert [str(b.destination) for b in fab.boards(ROOT)] == [
        "main/jlcpcb", "half-b/jlcpcb",
        "hinge-flex-revb-20.5/jlcpcb-flex", "hinge-flex-revb-27/jlcpcb-flex",
    ]


def nextpcb_copy(tmp_path):
    for path in ("kforge.toml", "kforge.facts", "hardware/lib"):
        source = ROOT / path
        (shutil.copytree if source.is_dir() else shutil.copyfile)(source, tmp_path / path)
    for project in ("main", "half-b", "hinge-flex"):
        shutil.copytree(ROOT / "hardware" / project, tmp_path / "hardware" / project,
                        ignore=shutil.ignore_patterns("production"))
    fab.adapt_for_nextpcb(tmp_path)
    return tmp_path


@pytest.fixture(scope="module")
def nextpcb(tmp_path_factory):
    return nextpcb_copy(tmp_path_factory.mktemp("nextpcb"))


def test_nextpcb_makes_the_rigid_boards_only(nextpcb):
    # Its thinnest flex is 0.1 mm; the Rev B case needs JLCPCB's 0.07.
    assert [str(b.destination) for b in fab.rigid(nextpcb)] == ["main/nextpcb", "half-b/nextpcb"]


@pytest.mark.parametrize("name", ["main", "half-b"])
def test_nextpcb_changes_via_drills_and_nothing_else(nextpcb, name):
    # NextPCB asks for a 0.0889 mm ring; 0.45 mm vias drilled 0.3 leave 0.075.
    def board(repo):
        return (repo / f"hardware/{name}/{name}.kicad_pcb").read_text()

    def vias(text):
        return re.findall(r"\(via\n.*?\n\t\)", text, re.S)

    ours, theirs = vias(board(ROOT)), vias(board(nextpcb))
    assert ours and all("(drill 0.3)" in v for v in ours)
    # KiCad may save them in another order.
    assert sorted(v.replace("(drill 0.3)", "(drill 0.25)") for v in ours) == sorted(theirs)
    before = load_pcb(ROOT / f"hardware/{name}/{name}.kicad_pcb")
    after = load_pcb(nextpcb / f"hardware/{name}/{name}.kicad_pcb")
    assert before.parts == after.parts
    assert sorted(map(repr, before.tracks)) == sorted(map(repr, after.tracks))


@pytest.mark.parametrize("name", ["main", "half-b"])
def test_nextpcb_package(nextpcb, name, monkeypatch):
    # kforge asks LCSC for makers the schematic does not name.
    monkeypatch.setattr("kforge.board.fab.lcsc_makers", lambda *args: ({}, []))
    board = next(b for b in fab.rigid(nextpcb) if b.pcb.stem == name)
    out = nextpcb / "release" / board.destination
    fab.export(nextpcb, board, out)
    assert {"gerbers.zip", "bom.xlsx", "cpl.xlsx"} <= {p.name for p in out.iterdir()}
    with ZipFile(out / "gerbers.zip") as archive:
        drills = "".join(archive.read(n).decode() for n in archive.namelist() if n.endswith(".drl"))
    sizes = {float(d) for d in re.findall(r"^T\d+C([\d.]+)", drills, re.M)}
    assert 0.25 in sizes and 0.3 not in sizes
    bom = (out / "bom.csv").read_text()
    hinge, parts = {"main": ("J6", 104), "half-b": ("J1", 33)}[name]
    assert re.search(rf'FH34D-30S-0\.5SH\(50\).*\b{hinge}\b|\b{hinge}\b.*FH34D-30S-0\.5SH\(50\)', bom)
    assert len((out / "cpl.csv").read_text().splitlines()) == parts + 1


def test_release_is_atomic(tmp_path, monkeypatch):
    old = tmp_path / "hardware/main/production/nextpcb/gerbers.zip"
    old.parent.mkdir(parents=True)
    old.write_bytes(b"order")
    release = tmp_path / "hardware/releases/production/rev-b/test"
    snapshot = tmp_path / "snapshot"
    active = list(fab.boards(ROOT))
    monkeypatch.setattr(fab, "boards", lambda repo: active)
    events = []

    def gate(repo, board, stage):
        events.append("gate")
        if len(events) == 4:
            raise subprocess.CalledProcessError(1, "gate")

    def write(repo, board, out):
        events.append("write")
        out.mkdir(parents=True)
        (out / "proof").write_bytes(b"staged")

    monkeypatch.setattr(fab, "gate", gate)
    monkeypatch.setattr(fab, "export", write)
    with pytest.raises(subprocess.CalledProcessError):
        fab.publish(snapshot, release)
    assert events == ["gate"] * 4
    assert not release.exists()
    fab.publish(snapshot, release)
    assert events[4:] == ["gate"] * 4 + ["write"] * 4
    with pytest.raises(FileExistsError):
        fab.publish(snapshot, release)
    assert len(events) == 12
    assert old.read_bytes() == b"order"


def test_missing_copper_layer_stops_release(tmp_path, monkeypatch):
    from types import SimpleNamespace

    board = next(fab.boards(ROOT))
    report = SimpleNamespace(layers=["F.Cu", "B.Cu"], bom_lines=2, placed=2, notes=[])
    monkeypatch.setattr(fab, "export_with_rails", lambda *args: report)
    monkeypatch.setattr(fab, "packages", lambda *args: [
        SimpleNamespace(folder=tmp_path, state="current")
    ])
    with ZipFile(tmp_path / "gerbers.zip", "w") as archive:
        archive.writestr("main-F_Cu.gtl", "front")
    with pytest.raises(ValueError, match="B_Cu"):
        fab.export(ROOT, board, tmp_path)


def test_main_placement_origins():
    """Check the exported centres even if a future measurement replaces the facts."""
    from kforge.board.fab import cpl_rows

    design = load_pcb(ROOT / "hardware/main/main.kicad_pcb")
    rows = {row["Designator"]: row for row in cpl_rows(design, ROOT)}
    # TI DBZ0003A centres U8 between its two rows, irrespective of pin count.
    # J5's twelve matched pads give -0.0001 mm in CPL Y at export precision.
    for ref, dy in (("U8", 0.0), ("J5", -0.0001)):
        part, row = design.parts[ref], rows[ref]
        assert (row["Layer"], row["Rotation"]) == ("Top", "0")
        assert float(row["Mid X"]) == pytest.approx(part.x_mm, abs=0.00005)
        assert float(row["Mid Y"]) == pytest.approx(-part.y_mm + dy, abs=0.00005)
    # J1's signal pads are trimmed back from its notch, so their centres say
    # nothing about its seat. Its shell pads and lead ends put EasyEDA's
    # origin within 0.02 of ours.
    assert float(rows["J1"]["Mid X"]) == pytest.approx(design.parts["J1"].x_mm, abs=0.02)
    assert float(rows["J1"]["Mid Y"]) == pytest.approx(-design.parts["J1"].y_mm, abs=0.02)


@pytest.mark.parametrize("length", [20.5, 27])
def test_fh34d_outer_tracks_meet_the_finger_heels(length):
    board = load_pcb(ROOT / f"hardware/hinge-flex/hinge-flex-revb-{length}.kicad_pcb")
    for ref, inward in (("P1", -1), ("P2", 1)):
        part = board.parts[ref]
        for number in ("1", "30"):
            pad = next(p for p in part.lands if p.number == number)
            assert (pad.size_x_mm, pad.size_y_mm) == (0.25, 1.30)
            assert pad.y_mm == 0.95
            tracks = [t for t in board.tracks if t.net == pad.net]
            assert len(tracks) == 3
            assert all(t.width_mm == 0.25 for t in tracks)
            # The lead cap overlaps the pad by 0.125 mm at its rear edge.
            nearest = min(inward * (x - part.x_mm) for t in tracks
                          for x in (t.start_x_mm, t.end_x_mm))
            assert nearest == pytest.approx(1.60)
