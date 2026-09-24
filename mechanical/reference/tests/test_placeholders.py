"""The README's Placeholders list and params.py name the same values.

A placeholder is an undecided number. If the two lists drift, one of them
presents an undecided value as settled.
"""

import re
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]


def params_placeholders():
    """Names of constants whose preceding line is a PLACEHOLDER comment."""
    lines = (HERE / "params.py").read_text().splitlines()
    names = set()
    for comment, line in zip(lines, lines[1:]):
        if comment.startswith("# PLACEHOLDER:"):
            names.add(re.match(r"([A-Z_0-9]+) =", line).group(1))
    return names


def readme_placeholders():
    """Names in backticks at the start of each bullet under ## Placeholders."""
    text = (HERE / "README.md").read_text()
    section = text.split("## Placeholders", 1)[1].split("\n## ", 1)[0]
    return set(re.findall(r"^- `([A-Z_0-9]+)`", section, flags=re.MULTILINE))


def test_every_placeholder_comment_names_a_constant():
    text = (HERE / "params.py").read_text()
    assert text.count("# PLACEHOLDER:") == len(params_placeholders())


def test_readme_lists_exactly_the_params_placeholders():
    assert readme_placeholders() == params_placeholders()
