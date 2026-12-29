"""Finish a Rev B hinge flex: its outer leads and its stiffener note.

Terminate the outer traces at the heel of each FH34D contact.

Run with KiCad's Python after kforge board join. The rounded track cap
overlaps the pad by half the track width, away from the locking notch.

Then write what the stiffeners are on their own layer, below the board:
JLCPCB asks for the material and thickness there, off the board area.
"""

import sys

import pcbnew
from pcbnew import FromMM

# As kforge.toml has them; test_apertures holds the two together.
STIFFENER_NOTE = "STIFFENER BOTH ENDS\nPI 0.25mm\nBOTTOM SIDE"
STIFFENER_LAYER = pcbnew.User_3


def annotate(board):
    if any(isinstance(d, pcbnew.PCB_TEXT) and d.GetLayer() == STIFFENER_LAYER
           for d in board.GetDrawings()):
        return False
    box = board.GetBoardEdgesBoundingBox()
    text = pcbnew.PCB_TEXT(board)
    text.SetText(STIFFENER_NOTE)
    text.SetLayer(STIFFENER_LAYER)
    text.SetTextSize(pcbnew.VECTOR2I(FromMM(1), FromMM(1)))
    text.SetTextThickness(FromMM(0.15))
    text.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_TOP)
    text.SetPosition(pcbnew.VECTOR2I(box.GetCenter().x, box.GetBottom() + FromMM(3)))
    board.Add(text)
    return True


def finish(path):
    board = pcbnew.LoadBoard(path)
    edits = []
    for ref, sign in (("P1", -1), ("P2", 1)):
        footprint = board.FindFootprintByReference(ref)
        for number in ("1", "30"):
            pad = footprint.FindPadByNumber(number)
            center = pad.GetPosition()
            if sorted((pad.GetSizeX(), pad.GetSizeY())) != [FromMM(0.25), FromMM(1.30)]:
                raise ValueError(f"Unexpected FH34D pad at {ref}.{number}")
            heel = pcbnew.VECTOR2I(center.x + sign * FromMM(0.65), center.y)
            ends = []
            for track in board.GetTracks():
                if track.GetNetCode() != pad.GetNetCode():
                    continue
                for point, other, move in (
                    (track.GetStart(), track.GetEnd(), track.SetStart),
                    (track.GetEnd(), track.GetStart(), track.SetEnd),
                ):
                    if point != center and point != heel:
                        continue
                    if (track.GetWidth() != FromMM(0.25) or other.y != center.y
                            or other.x != center.x + sign * FromMM(3.05)):
                        raise ValueError(f"Unexpected lead at {ref}.{number}")
                    ends.append((point, move))
            if len(ends) != 1:
                raise ValueError(f"Expected one lead at {ref}.{number}")
            point, move = ends[0]
            if point != heel:
                edits.append((move, heel))
    for move, heel in edits:
        move(heel)
    noted = annotate(board)
    if (edits or noted) and not pcbnew.SaveBoard(path, board):
        raise RuntimeError(f"Cannot write {path}")


if __name__ == "__main__":
    finish(sys.argv[1])
