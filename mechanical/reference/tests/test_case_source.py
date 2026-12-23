"""Only the reviewed Rev A component capture may drive the two case designs."""
import json

import pytest

import board_parts


def test_reject_different_board_without_writing(tmp_path):
    saved = tmp_path / "board_parts.json"
    original = board_parts.OUT.read_bytes()
    saved.write_bytes(original)
    data = json.loads(original)
    data["B"].pop()
    with pytest.raises(ValueError, match="half-b"):
        board_parts.verify(data, saved)
    assert saved.read_bytes() == original
