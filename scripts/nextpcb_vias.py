"""Drill a board's 0.45 mm vias 0.25 mm instead of 0.3, for NextPCB.

It asks for a 0.0889 mm ring (3.5 mil, 1 oz) and 0.3 leaves 0.075, which
JLCPCB takes. A smaller drill needs no change to the copper. The board's own
rules follow, so the gates hold the vias to the new size.

Run with KiCad's Python: nextpcb_vias.py BOARD.kicad_pcb (rewritten in place)
"""

import json
import sys
from pathlib import Path

DRILL = 0.25


def redrill(path):
    import pcbnew

    board = pcbnew.LoadBoard(str(path))
    vias = [t for t in board.GetTracks() if t.GetClass() == "PCB_VIA"]
    for via in vias:
        size = via.GetWidth(pcbnew.F_Cu), via.GetDrillValue()
        if size != (pcbnew.FromMM(0.45), pcbnew.FromMM(0.3)):
            raise SystemExit(f"{path}: a via is not 0.45/0.3 mm: {size}")
        via.SetDrill(pcbnew.FromMM(DRILL))
    pcbnew.SaveBoard(str(path), board)

    # After the save, which may write the project file too.
    project = Path(path).with_suffix(".kicad_pro")
    data = json.loads(project.read_text())
    rules = data["board"]["design_settings"]["rules"]
    rules["min_through_hole_diameter"] = DRILL
    rules["min_via_annular_width"] = 0.1
    for net_class in data["net_settings"]["classes"]:
        net_class["via_drill"] = DRILL
    project.write_text(json.dumps(data, indent=2) + "\n")
    print(f"{Path(path).name}: {len(vias)} vias drilled {DRILL} mm")


if __name__ == "__main__":
    redrill(sys.argv[1])
