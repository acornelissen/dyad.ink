"""Gate the active Rev B set and publish one immutable, complete local release."""
import argparse
import io
import json
import subprocess
import tarfile
import tempfile
from dataclasses import dataclass
from pathlib import Path
from zipfile import ZipFile

from kforge.board import kicad_python
from kforge.board.fab import STIFFENER_NAME, export_fab
from kforge.board.package import MANIFEST, packages, record, write_manifest
from kforge.config import board_config, board_names

ROOT = Path(__file__).resolve().parents[1]
RAILS = Path(__file__).with_name("rails.py")
NEXTPCB_VIAS = Path(__file__).with_name("nextpcb_vias.py")
RELEASE_PATH = Path("hardware/releases/production/rev-b")
RELEASES = ROOT / RELEASE_PATH


@dataclass(frozen=True)
class Board:
    sch: Path
    pcb: Path
    destination: Path


def boards(repo):
    for name in ("main", "half-b", "hinge-flex-revb-20.5", "hinge-flex-revb-27"):
        project = "hinge-flex" if name.startswith("hinge-flex-") else name
        folder = repo / "hardware" / project
        pcb = folder / f"{name}.kicad_pcb"
        sch = folder / f"{project}.kicad_sch"
        for path in (pcb, sch):
            if not path.is_file():
                raise FileNotFoundError(path)
        vendor = board_config(repo, board_names(repo, pcb))["fab"]
        if not vendor or Path(vendor).name != vendor or vendor == "..":
            raise ValueError(f"Invalid fab house for {name}")
        yield Board(sch, pcb, Path(name) / vendor)


def rigid(repo):
    return [b for b in boards(repo) if b.pcb.parent.name != "hinge-flex"]


def adapt_for_nextpcb(repo):
    """Turn a snapshot of the repo into the one NextPCB's packages are gated
    and written from. The flexes stay with JLCPCB: NextPCB's thinnest is
    0.1 mm, and the Rev B case bends 0.07."""
    config = repo / "kforge.toml"
    text = config.read_text()
    ours = 'fab = "jlcpcb"\n'
    if text.count(ours) != 2:
        raise ValueError("kforge.toml: expected main and half-b to name jlcpcb")
    config.write_text(text.replace(ours, 'fab = "nextpcb"\n'))
    for board in rigid(repo):
        subprocess.run([kicad_python(), NEXTPCB_VIAS, board.pcb], check=True)


def gate(repo, board, stage):
    subprocess.run(
        ["kforge", "gate", "--stage", stage, "--repo", repo,
         "--sch", board.sch, "--pcb", board.pcb], cwd=repo, check=True,
    )


def export_with_rails(repo, pcb, out):
    """Export a rigid board with its snap-off rails (scripts/rails.py). The
    rails are in the file only while it is plotted, so the gated board is what
    stays on disk and what the manifest records."""
    before, original = record(repo, pcb), pcb.read_bytes()
    try:
        subprocess.run([kicad_python(), RAILS, pcb, pcb], check=True)
        report = export_fab(pcb, out, repo=repo)
    finally:
        pcb.write_bytes(original)
    files = json.loads((out / MANIFEST).read_text())["files"]
    write_manifest(out, pcb, [out / name for name in files], before=before)
    return report


def export(repo, board, out):
    flex = board.pcb.parent.name == "hinge-flex"
    report = (export_fab(board.pcb, out, repo=repo) if flex
              else export_with_rails(repo, board.pcb, out))
    if not any(p.folder == out and p.state == "current" for p in packages(repo, board.pcb)):
        raise ValueError(f"{board.pcb}: missing or stale package manifest")
    if not flex and (not report.bom_lines or not report.placed):
        raise ValueError(f"{board.pcb}: missing BOM or placements")
    # KiCad uses both Protel and .gbr extensions. Check the actual layer stems.
    expected = {layer.replace(".", "_") for layer in report.layers}
    if flex:
        expected.remove("User_3")
        expected.add(STIFFENER_NAME)
    with ZipFile(out / "gerbers.zip") as archive:
        plotted = {Path(n).stem.removeprefix(board.pcb.stem + "-")
                   for n in archive.namelist() if not n.endswith((".drl", ".gbrjob"))}
        if plotted != expected or archive.testzip() is not None:
            raise ValueError(f"{board.pcb}: check Gerbers, differing layers {plotted ^ expected}")
    for note in report.notes:
        print(f"{board.pcb.name}: {note}")


def publish(repo, release, nextpcb=False):
    if release.exists() or release.is_symlink():
        raise FileExistsError(release)
    if nextpcb:
        adapt_for_nextpcb(repo)
    active = list(rigid(repo) if nextpcb else boards(repo))
    for board in active:
        gate(repo, board, "fab")
    # Keep the staging area inside the isolated snapshot for Forge's manifest
    # discovery and on the release filesystem for a single atomic rename.
    # Preserve the relative PCB paths written into kforge.package.json.
    stage = repo / RELEASE_PATH / release.name
    stage.mkdir(parents=True)
    for board in active:
        export(repo, board, stage / board.destination)
        if nextpcb:
            # Written from the redrilled board, so FAB-PACKAGE would call it a
            # stale package of the board in the repo. Keep the record by
            # another name.
            folder = stage / board.destination
            (folder / MANIFEST).rename(folder / "package-record.json")
    release.parent.mkdir(parents=True, exist_ok=True)
    stage.rename(release)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("plan", "layout", "fab", "publish"))
    parser.add_argument("--nextpcb", action="store_true",
                        help="plan or publish main and half-b for NextPCB instead")
    args = parser.parse_args()
    action, nextpcb = args.action, args.nextpcb
    if nextpcb and action not in ("plan", "publish"):
        parser.error("--nextpcb goes with plan or publish, which gates its own copy")
    if action in ("layout", "fab"):
        for board in boards(ROOT):
            gate(ROOT, board, action)
        return

    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    release = RELEASES / (f"{commit}-nextpcb" if nextpcb else commit)
    for board in rigid(ROOT) if nextpcb else boards(ROOT):
        folder = board.destination.with_name("nextpcb") if nextpcb else board.destination
        print(f"{board.pcb.name} -> {release / folder}", flush=True)
    if action == "plan":
        return
    if subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT):
        raise SystemExit("Publish only from a clean checkout. Use a separate worktree for an order.")
    if RELEASES.resolve() != RELEASES:
        raise SystemExit("Refusing a redirected release directory.")
    RELEASES.mkdir(parents=True, exist_ok=True)
    # Historical packages are ignored by git but visible to FAB-PACKAGE.
    # Build from the commit alone, keeping old orders outside the gate scan.
    with tempfile.TemporaryDirectory(dir=RELEASES) as tmp:
        snapshot = Path(tmp)
        data = subprocess.check_output(["git", "archive", commit], cwd=ROOT)
        with tarfile.open(fileobj=io.BytesIO(data)) as archive:
            archive.extractall(snapshot, filter="data")
        publish(snapshot, release, nextpcb)


if __name__ == "__main__":
    main()
