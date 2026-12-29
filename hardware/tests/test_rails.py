"""The rigid boards' packages carry snap-off rails; the boards do not.

Exported with KiCad from a copy of each board, as the release does it.
"""

import json
import re
import shutil
import subprocess
from zipfile import ZipFile

import pytest

from kforge.board import kicad_python
from kforge.board.fab import cpl_rows
from kforge.board.package import packages
from kforge.kicad import kicad_cli
from kforge.model.from_pcb import load_pcb
from scripts import fab, rails


@pytest.fixture(scope="module", params=["main", "half-b"])
def package(request, tmp_path_factory):
    repo = tmp_path_factory.mktemp(request.param)
    for path in ("kforge.toml", "kforge.facts", "hardware/lib"):
        source = fab.ROOT / path
        (shutil.copytree if source.is_dir() else shutil.copyfile)(source, repo / path)
    folder = f"hardware/{request.param}"
    shutil.copytree(
        fab.ROOT / folder, repo / folder, ignore=shutil.ignore_patterns("production")
    )
    board = next(b for b in fab.boards(fab.ROOT) if b.pcb.stem == request.param)
    copy = fab.Board(
        repo / board.sch.relative_to(fab.ROOT),
        repo / board.pcb.relative_to(fab.ROOT),
        board.destination,
    )
    out = repo / "release" / board.destination
    fab.export(repo, copy, out)
    return repo, copy, out


def plotted(out, layer):
    with ZipFile(out / "gerbers.zip") as archive:
        (name,) = [n for n in archive.namelist() if layer in n]
        return archive.read(name).decode()


def test_the_board_itself_is_left_alone(package):
    repo, board, out = package
    original = fab.ROOT / board.pcb.relative_to(repo)
    assert board.pcb.read_bytes() == original.read_bytes()
    assert [p.state for p in packages(repo, board.pcb)] == ["current"]


def test_rails_stand_five_millimetres_past_a_two_millimetre_gap(package):
    _, _, out = package
    points = re.findall(r"^X(-?\d+)Y(-?\d+)", plotted(out, "Edge_Cuts"), re.M)
    xs, ys = ([int(p[i]) / 1e6 for p in points] for i in (0, 1))
    # The boards are 70.37 x 109.53; the rails add nothing top or bottom.
    assert max(xs) - min(xs) == pytest.approx(70.37 + 2 * 7, abs=0.01)
    assert max(ys) - min(ys) == pytest.approx(109.53, abs=0.01)


def test_placement_file_is_the_boards_own(package):
    # A part that moved with the rails would be placed off its pads.
    repo, board, out = package
    design = load_pcb(board.pcb)
    rows = cpl_rows(design, repo)
    text = (out / "cpl.csv").read_text().splitlines()
    assert len(text) == len(rows) + 1
    assert all(row["Designator"] in text[n + 1] and row["Mid X"] in text[n + 1]
               for n, row in enumerate(rows))


def test_railed_board_passes_kicads_rules(package, tmp_path):
    # Closed outline, copper off the new edges, nothing under a snap hole.
    _, board, _ = package
    railed = board.pcb.with_name("railed.kicad_pcb")
    for suffix in (".kicad_pro", ".kicad_dru"):
        shutil.copyfile(board.pcb.with_suffix(suffix), railed.with_suffix(suffix))
    try:
        subprocess.run([kicad_python(), fab.RAILS, board.pcb, railed], check=True)
        report = tmp_path / "drc.json"
        subprocess.run([kicad_cli(), "pcb", "drc", "--severity-all", "--format", "json",
                        "-o", report, railed], check=True)
        found = json.loads(report.read_text())
        assert found["violations"] == [] and found["unconnected_items"] == []
    finally:
        for path in board.pcb.parent.glob("railed.*"):
            path.unlink()


def test_tabs_meet_jlcpcbs_mouse_bite_rule():
    # jlcpcb.com/capabilities/pcb-capabilities, "Mouse bites Panel", read
    # 2026-12-29: a tab with snap holes is at least 5 mm wide, its holes 0.5
    # to 0.8 mm, 0.2 to 0.3 mm apart.
    assert rails.NECK >= 5.0
    assert 0.5 <= rails.BITE <= 0.8
    assert 0.2 <= rails.PITCH - rails.BITE <= 0.3 + 1e-9


def flashes(out, layer, size):
    """Where a layer flashes a round aperture of this diameter."""
    rows, current, found = plotted(out, layer).splitlines(), None, set()
    tools = {m[1] for r in rows if (m := re.match(rf"%ADD(\d+)C,{size}\*%", r))}
    for row in rows:
        if m := re.match(r"D(\d+)\*", row):
            current = m[1]
        elif current in tools and (m := re.match(r"X(-?\d+)Y(-?\d+)D03\*", row)):
            found.add((int(m[1]) / 1e6, int(m[2]) / 1e6))
    return found


def test_rails_carry_fiducials(package):
    # jlcpcb.com/capabilities/pcb-capabilities, "Mouse bites Panel": 1 mm,
    # centred 3.85 mm from the panel's edge; the usual 2 mm mask opening.
    # Three, so the board has one way round.
    _, _, out = package
    xs = [int(x) / 1e6 for x in re.findall(r"^X(-?\d+)Y", plotted(out, "Edge_Cuts"), re.M)]
    from_edge = {at: min(at[0] - min(xs), max(xs) - at[0])
                 for at in flashes(out, "F_Cu", "1.000000")}
    on_rails = {at for at, inset in from_edge.items() if inset < rails.RAIL}
    assert len(on_rails) == 3
    assert all(from_edge[at] == pytest.approx(3.85, abs=0.01) for at in on_rails)
    assert on_rails <= flashes(out, "F_Mask", "2.000000")
