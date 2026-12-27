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

from kforge.board.fab import STIFFENER_NAME, export_fab
from kforge.board.package import MANIFEST, packages, write_manifest
from kforge.config import board_config, board_names

if __package__:
    from . import flex_drawing
else:
    import flex_drawing

ROOT = Path(__file__).resolve().parents[1]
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


def gate(repo, board, stage):
    subprocess.run(
        ["kforge", "gate", "--stage", stage, "--repo", repo,
         "--sch", board.sch, "--pcb", board.pcb], cwd=repo, check=True,
    )


def export(repo, board, out):
    report = export_fab(board.pcb, out, repo=repo)
    if not any(p.folder == out and p.state == "current" for p in packages(repo, board.pcb)):
        raise ValueError(f"{board.pcb}: missing or stale package manifest")
    flex = board.pcb.parent.name == "hinge-flex"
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
        if board.pcb.stem == flex_drawing.BOARD:
            pdf = out / flex_drawing.PDF
            flex_drawing.generate(archive, pdf)
            # Retain the inputs recorded by Forge before plotting. Include
            # the drawing in the package digest without editing the ZIP.
            original = json.loads((out / MANIFEST).read_text())
            # Keep every file kforge wrote (gerbers.zip, assembly.md, ...).
            files = [out / name for name in original["files"] if name != pdf.name]
            write_manifest(out, board.pcb, [*files, pdf], before=original)
            if not any(p.folder == out and p.state == "current" for p in packages(repo, board.pcb)):
                raise ValueError("Drawing package failed manifest verification")
            print(f"Generated {board.destination / pdf.name}")
    for note in report.notes:
        print(f"{board.pcb.name}: {note}")


def publish(repo, release):
    if release.exists() or release.is_symlink():
        raise FileExistsError(release)
    active = list(boards(repo))
    for board in active:
        gate(repo, board, "fab")
    # Keep the staging area inside the isolated snapshot for Forge's manifest
    # discovery and on the release filesystem for a single atomic rename.
    # Preserve the relative PCB paths written into kforge.package.json.
    stage = repo / RELEASE_PATH / release.name
    stage.mkdir(parents=True)
    for board in active:
        export(repo, board, stage / board.destination)
    release.parent.mkdir(parents=True, exist_ok=True)
    stage.rename(release)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("plan", "layout", "fab", "publish", "drawing"))
    action = parser.parse_args().action
    if action == "drawing":
        board = next(b for b in boards(ROOT) if b.pcb.stem == flex_drawing.BOARD)
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "plot"
            export_fab(board.pcb, out, repo=ROOT)
            with ZipFile(out / "gerbers.zip") as archive:
                flex_drawing.generate(archive, out / flex_drawing.PDF)
            target = board.pcb.parent / flex_drawing.PDF
            target.write_bytes((out / flex_drawing.PDF).read_bytes())
            print(target)
        return
    if action in ("layout", "fab"):
        for board in boards(ROOT):
            gate(ROOT, board, action)
        return

    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    release = RELEASES / commit
    for board in boards(ROOT):
        print(f"{board.pcb.name} -> {release / board.destination}", flush=True)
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
        publish(snapshot, release)


if __name__ == "__main__":
    main()
