"""Manufacturing must never replace a previous order or publish a partial set."""
import subprocess
from pathlib import Path

import pytest

from scripts import fab

ROOT = Path(__file__).resolve().parents[2]


def test_release_plan():
    assert [str(b.destination) for b in fab.boards(ROOT)] == [
        "main/jlcpcb", "half-b/jlcpcb",
        "hinge-flex-revb-20.5/jlcpcb-flex", "hinge-flex-revb-27/jlcpcb-flex",
    ]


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
    from zipfile import ZipFile

    board = next(fab.boards(ROOT))
    report = SimpleNamespace(layers=["F.Cu", "B.Cu"], bom_lines=2, placed=2, notes=[])
    monkeypatch.setattr(fab, "export_fab", lambda *args, **kwargs: report)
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
    from kforge.model.from_pcb import load_pcb

    design = load_pcb(ROOT / "hardware/main/main.kicad_pcb")
    rows = {row["Designator"]: row for row in cpl_rows(design, ROOT)}
    # TI DBZ0003A centres U8 between its two rows, irrespective of pin count.
    # J5's twelve matched pads give -0.0001 mm in CPL Y at export precision.
    for ref, dy in (("U8", 0.0), ("J5", -0.0001)):
        part, row = design.parts[ref], rows[ref]
        assert (row["Layer"], row["Rotation"]) == ("Top", "0")
        assert float(row["Mid X"]) == pytest.approx(part.x_mm, abs=0.00005)
        assert float(row["Mid Y"]) == pytest.approx(-part.y_mm + dy, abs=0.00005)
