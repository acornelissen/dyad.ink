"""The committed schematics are generated. This proves they are exactly what
the SKiDL circuits in hardware/circuits/ render to, so nobody can edit a sheet
by hand, or change a circuit without re-rendering, and have it pass."""

import filecmp
import os
import shutil
import subprocess
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
BOARDS = ("main", "half-b", "hinge-flex")

needs_kicad = pytest.mark.skipif(
    shutil.which(os.environ.get("KICAD_CLI", "kicad-cli")) is None
    and not Path(os.environ.get("KICAD_CLI", "")).is_file(),
    reason="kicad-cli not available",
)


@needs_kicad
def test_committed_schematics_match_the_circuits(tmp_path):
    subprocess.run(
        [str(REPO / "scripts" / "capture.sh")],
        cwd=REPO,
        env={**os.environ, "CAPTURE_OUT": str(tmp_path)},
        check=True,
        capture_output=True,
    )
    for board in BOARDS:
        fresh = sorted(p.name for p in (tmp_path / board).glob("*.kicad_sch"))
        committed = sorted(p.name for p in (REPO / "hardware" / board).glob("*.kicad_sch"))
        assert fresh == committed, f"{board}: sheet set differs; run mise run capture"
        _, mismatch, errors = filecmp.cmpfiles(tmp_path / board, REPO / "hardware" / board, fresh, shallow=False)
        assert not mismatch and not errors, f"{board}: {mismatch or errors} out of date; run mise run capture"
