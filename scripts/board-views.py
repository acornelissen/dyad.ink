"""Plot the component sides for the Rev B guide and project site."""
import re
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def plot(board):
    pcb = ROOT / "hardware" / board / f"{board}.kicad_pcb"
    with tempfile.TemporaryDirectory() as tmp:
        svg = Path(tmp) / f"{board}.svg"
        subprocess.run([
            "kicad-cli", "pcb", "export", "svg", "--mode-single",
            "--exclude-drawing-sheet", "--fit-page-to-board", "--black-and-white",
            "--layers", "F.Mask,F.Silkscreen,Edge.Cuts", "-o", svg, pcb,
        ], check=True)
        data = svg.read_text()
    # Give the edge strokes and overhanging switch outlines some breathing room.
    body = data.split("</title>", 1)[1].split("</desc>", 1)[1]
    body = re.sub(r"[ \t]+\n", "\n", body)
    # Keep the 0.05 mm edge outline visible when scaled down on phones.
    body = body.replace("stroke-width:0.0500", "stroke-width:0.2000")
    out = ROOT / "site" / "img" / f"rev-b-{board}.svg"
    out.write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="-2 -2 74.37 113.53">\n'
        f"<title>Rev B {board}, component side</title>{body}"
    )


if __name__ == "__main__":
    for name in ("half-b", "main"):
        plot(name)
