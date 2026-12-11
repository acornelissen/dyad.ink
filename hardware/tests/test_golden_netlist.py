"""The golden netlist has to be right about itself before it can be right
about a board.

These run from day one, with no schematic captured, so an authoring mistake in
the file surfaces when it is written rather than when the first sheet fails to
match it. kforge's SCH-GOLDEN checks the file against a board; this checks the
file against itself.
"""

import re
from collections import Counter, defaultdict
from pathlib import Path

import pytest
from kforge.golden import load_golden

GOLDEN = Path(__file__).resolve().parents[1] / "tests" / "golden-netlist.yaml"

# Rev B's hinge connector is a 30-way FH34SRJ; the flex maps J6 pin n to J1
# pin 31 - n. Pin 26 is the spare (docs/schematic.md 3.7).
HINGE_WAYS = 30
MIRROR = HINGE_WAYS + 1
SPARE = {"26"}
FLEX_CONTACTS = {str(n) for n in range(1, HINGE_WAYS + 1)} - SPARE


@pytest.fixture(scope="module")
def golden():
    return load_golden(GOLDEN)


def test_it_covers_every_kicad_project(golden):
    assert set(golden.boards) == {"main", "half-b", "hinge-flex", "antenna-relay"}


def test_no_pin_is_claimed_by_two_nets(golden):
    """A pin on two golden nets is a short the file itself declares, and no
    schematic could ever satisfy both."""
    for name, board in golden.boards.items():
        owners = defaultdict(list)
        for net, members in board.nets.items():
            for m in members:
                owners[m].append(net)
        clashes = {m: nets for m, nets in owners.items() if len(nets) > 1}
        assert not clashes, f"{name}: {clashes}"


def test_no_pin_is_both_wired_and_declared_no_connect(golden):
    for name, board in golden.boards.items():
        wired = {m for members in board.nets.values() for m in members}
        both = wired & set(board.no_connect)
        assert not both, f"{name}: {sorted(both)}"


def test_no_two_nets_share_a_leaf_name(golden):
    """SCH-GOLDEN resolves a sheet-local net like PREVGH by its last path
    segment. Two golden nets whose names collide on that segment would be
    unresolvable on the board."""
    for name, board in golden.boards.items():
        leaves = Counter(n.rsplit("/", 1)[-1] for n in board.nets)
        dupes = {leaf: n for leaf, n in leaves.items() if n > 1}
        assert not dupes, f"{name}: {dupes}"


def test_every_hinge_signal_appears_on_both_sides(golden):
    """The hinge flex is a straight single-layer strip, and J6 and J1 face
    each other across the spine, so the strip's conductor on J6 pin n lands
    on J1 pin 31 - n (docs/schematic.md 3.7, Rev B's 30-way). A net on J6
    pin n of main must be on J1 pin 31 - n of half-b. A pinout that drifts
    between the two documents is invisible until the flex is made."""
    main = golden.boards["main"].nets
    half_b = golden.boards["half-b"].nets

    def pins(nets, ref):
        out = {}
        for net, members in nets.items():
            for m in members:
                r, _, pin = m.partition(":")
                if r == ref:
                    out[pin] = net
        return out

    a = pins(main, "J6")
    b = {str(MIRROR - int(p)): net for p, net in pins(half_b, "J1").items() if int(p) <= HINGE_WAYS}
    shared = set(a) & set(b)
    mismatched = {p: (a[p], b[p]) for p in shared if a[p] != b[p]}
    assert not mismatched, f"hinge pin nets disagree: {mismatched}"
    # Pins 31 and 32 are the connector's mounting tabs, not flex contacts.
    flex = FLEX_CONTACTS
    assert flex <= shared, f"hinge pins missing on a side: {sorted(flex - shared, key=int)}"


def test_the_spare_hinge_contact_is_unconnected_everywhere(golden):
    """Pin 26 of J6 is the spare, between GND and FL_COOL_RET (schematic.md
    3.7). Left unconnected on both boards and the flex, so it never sits on a
    net beside the frontlight chain by accident."""
    nc = {name: board.no_connect for name, board in golden.boards.items()}
    for p in SPARE:
        assert f"J6:{p}" in nc["main"]
        assert f"J1:{MIRROR - int(p)}" in nc["half-b"]
        assert f"P1:{p}" in nc["hinge-flex"]
        assert f"P2:{MIRROR - int(p)}" in nc["hinge-flex"]


def test_flex_ends_carry_what_their_connectors_carry(golden):
    """Finger n of P1 sits on main's J6 pin n and finger n of P2 on half-b's
    J1 pin n. Each finger's net must be the net its connector pin carries,
    or the flex joins two different signals across the hinge."""

    def pins(nets, ref):
        return {
            m.partition(":")[2]: net
            for net, members in nets.items()
            for m in members
            if m.partition(":")[0] == ref
        }

    # A conductor of a net on several fingers is named NET_<P1 finger>.
    flex = defaultdict(list)
    for net, members in golden.boards["hinge-flex"].nets.items():
        flex[re.sub(r"^(GND|VBAT|3V3)_\d+$", r"\1", net)] += members
    for end, board, conn in (("P1", "main", "J6"), ("P2", "half-b", "J1")):
        fingers = pins(flex, end)
        connector = pins(golden.boards[board].nets, conn)
        expected = FLEX_CONTACTS if end == "P1" else {str(MIRROR - int(p)) for p in FLEX_CONTACTS}
        assert set(fingers) == expected, end
        wrong = {p: (fingers[p], connector.get(p)) for p in fingers if fingers[p] != connector.get(p)}
        assert not wrong, f"{end} against {board} {conn}: {wrong}"
