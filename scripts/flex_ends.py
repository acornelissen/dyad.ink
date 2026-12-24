"""Terminate Rev B outer traces at the heel of each FH34D contact.

Run with KiCad's Python after kforge board join. The rounded track cap
overlaps the pad by half the track width, away from the locking notch.
"""

import sys

import pcbnew
from pcbnew import FromMM


def finish(path):
    board = pcbnew.LoadBoard(path)
    edits = []
    for ref, sign in (("P1", -1), ("P2", 1)):
        footprint = board.FindFootprintByReference(ref)
        for number in ("1", "30"):
            pad = footprint.FindPadByNumber(number)
            center = pad.GetPosition()
            if sorted((pad.GetSizeX(), pad.GetSizeY())) != [FromMM(0.30), FromMM(1.30)]:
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
    if edits:
        for move, heel in edits:
            move(heel)
        if not pcbnew.SaveBoard(path, board):
            raise RuntimeError(f"Cannot write {path}")


if __name__ == "__main__":
    finish(sys.argv[1])
