"""Local finished depth must exceed the full bonded stack on both halves."""

import pytest

import cnc_stack


@pytest.mark.parametrize("value, expected", [("2.30", "0.04"), ("2.34", "0.00"), ("2.40", "-0.06")])
def test_remaining_depth(value, expected):
    assert str(cnc_stack.remaining(value)) == expected


@pytest.mark.parametrize("value", ["0", "-2", "NaN", "Infinity", ""])
def test_bad_measurement(value):
    with pytest.raises(ValueError):
        cnc_stack.remaining(value)
