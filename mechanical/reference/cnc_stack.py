"""Screen both Rev A display stacks against the lower drawing limits, in mm."""

import argparse
from decimal import Decimal, InvalidOperation

# A uses the pocket above the J1 ledge. B uses the full bezel stock.
MIN_DEPTH = Decimal("2.00") - Decimal("0.03") + Decimal("0.40") - Decimal("0.03")


def remaining(value):
    try:
        thickness = Decimal(value)
    except InvalidOperation as exc:
        raise ValueError("Expected a measured thickness in mm") from exc
    if not thickness.is_finite() or thickness <= 0:
        raise ValueError("Expected a finite positive thickness in mm")
    return MIN_DEPTH - thickness


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stacks", nargs=2, metavar="MM", help="Upper bounds for A then B, including both tapes")
    args = parser.parse_args()
    try:
        gaps = [remaining(value) for value in args.stacks]
    except ValueError as exc:
        parser.error(str(exc))
    for half, gap in zip("AB", gaps):
        print(f"{half}: {gap} mm remaining before local flatness and assembly error")
    if min(gaps) <= 0:
        raise SystemExit("HOLD: no guaranteed clearance. Resolve seat depth before machining.")
    print("Check local flatness and finished clearance with the shop before ordering.")
