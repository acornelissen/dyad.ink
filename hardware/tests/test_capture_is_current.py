"""The committed schematics are generated. This proves they are exactly what
the SKiDL circuits in hardware/circuits/ render to, so nobody can edit a sheet
by hand, or change a circuit without re-rendering, and have it pass."""

import filecmp
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
BOARDS = (REPO / "scripts/schematics.txt").read_text().split()

needs_kicad = pytest.mark.skipif(
    shutil.which(os.environ.get("KICAD_CLI", "kicad-cli")) is None
    and not Path(os.environ.get("KICAD_CLI", "")).is_file(),
    reason="kicad-cli not available",
)


@needs_kicad
def test_committed_schematics_match_the_circuits(tmp_path):
    # What mise run capture does, drawn into tmp_path instead of hardware/.
    kforge = Path(sys.executable).parent / "kforge"
    for board in BOARDS:
        subprocess.run(
            [str(kforge), "sch", "render",
             "--circuit", str(REPO / "hardware/circuits" / f"{board}.py"),
             "--out", str(tmp_path / board), "--name", board,
             "--sym-lib", f"dyadink={REPO / 'hardware/lib/dyadink.kicad_sym'}"],
            cwd=REPO,
            check=True,
            capture_output=True,
        )
    assert set(BOARDS) == {p.parent.name for p in (REPO / "hardware").glob("*/*.kicad_sch")}
    for board in BOARDS:
        fresh = sorted(p.name for p in (tmp_path / board).glob("*.kicad_sch"))
        committed = sorted(p.name for p in (REPO / "hardware" / board).glob("*.kicad_sch"))
        assert fresh == committed, f"{board}: sheet set differs; run mise run capture"
        _, mismatch, errors = filecmp.cmpfiles(tmp_path / board, REPO / "hardware" / board, fresh, shallow=False)
        assert not mismatch and not errors, f"{board}: {mismatch or errors} out of date; run mise run capture"


def test_missing_schematic_fails_the_hardware_check(tmp_path):
    scripts = tmp_path / "scripts"
    scripts.mkdir()
    shutil.copy(REPO / "scripts/check.sh", scripts)
    shutil.copy(REPO / "scripts/schematics.txt", scripts)
    # Stub the toolchain to isolate the script's own missing-input checks.
    uv = tmp_path / "uv"
    uv.write_text("#!/bin/sh\nexit 0\n")
    uv.chmod(0o755)
    result = subprocess.run(
        [str(scripts / "check.sh"), "hardware"], cwd=tmp_path, capture_output=True,
        env={**os.environ, "PATH": f"{tmp_path}:{os.environ['PATH']}"},
    )
    assert result.returncode != 0
    assert b"main.kicad_sch" in result.stderr
