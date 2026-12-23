#!/usr/bin/env python3
"""Build the dyad.ink project site.

Generates the progress section from progress.json (curated entries) and
git history (auto-generated for months without a curated entry), then
writes the result to _build/.

Run from the repo root:  python3 site/build.py
"""

import html
import json
import re
import shutil
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

SITE = Path(__file__).resolve().parent
ROOT = SITE.parent
BUILD = SITE / "_build"

MONTHS = {
    "01": "Jan", "02": "Feb", "03": "Mar", "04": "Apr",
    "05": "May", "06": "Jun", "07": "Jul", "08": "Aug",
    "09": "Sep", "10": "Oct", "11": "Nov", "12": "Dec",
}

SCOPES = {
    "cnc": "CNC case",
    "case": "print case",
    "model": "reference model",
    "hardware": "boards",
    "main": "main board",
    "half-b": "daughterboard",
    "hinge-flex": "hinge flex",
    "schematic": "schematic",
    "lib": "parts library",
    "spec": "spec",
    "mechanical": "model",
    "assembly": "assembly",
    "figures": "figures",
    "site": "site",
}


def git_log():
    result = subprocess.run(
        ["git", "log", "--format=%ad|%s", "--date=format:%Y-%m"],
        capture_output=True, text=True, check=True, cwd=ROOT,
    )
    entries = []
    for line in result.stdout.strip().split("\n"):
        if "|" not in line:
            continue
        month, subject = line.split("|", 1)
        entries.append((month, subject))
    return entries


def parse_subject(subject):
    m = re.match(r"(\w+)(?:\(([^)]+)\))?: (.+)", subject)
    if m:
        return m.group(1), m.group(2) or "", m.group(3)
    return "", "", subject


def auto_entry(commits):
    """Build a progress entry from a month's parsed commits."""
    by_scope = defaultdict(int)
    feats = []

    for type_, scope, desc in commits:
        label = SCOPES.get(scope, scope) if scope else "general"
        by_scope[label] += 1
        if type_ == "feat" and label not in ("site", "general"):
            feats.append(desc)

    top = sorted(by_scope.items(), key=lambda x: -x[1])[:4]
    scope_str = ", ".join(f"{name}\u00a0({n})" for name, n in top)

    parts = [f"<strong>{len(commits)} commits</strong> across {scope_str}."]
    for desc in feats[:3]:
        d = desc[0].upper() + desc[1:] if desc else desc
        d = d.rstrip(".")
        parts.append(html.escape(d) + ".")

    return " ".join(parts)


def month_label(ym):
    y, m = ym.split("-")
    return f"{MONTHS[m]} {y}"


def build_progress_html(curated, log_entries):
    curated_months = {e["month"] for e in curated}

    by_month = defaultdict(list)
    for month, subject in log_entries:
        by_month[month].append(parse_subject(subject))

    all_months = sorted(set(by_month) | curated_months, reverse=True)

    rows = []
    for ym in all_months:
        label = month_label(ym)

        if ym in curated_months:
            entry = next(e for e in curated if e["month"] == ym)
            text = entry["text"]
        elif ym in by_month:
            text = auto_entry(by_month[ym])
        else:
            continue

        rows.append(
            f'      <div class="log-entry">\n'
            f'        <div class="log-date">{label}</div>\n'
            f'        <div class="log-text">{text}</div>\n'
            f"      </div>"
        )

    return "\n".join(rows)


def main():
    curated = json.loads((SITE / "progress.json").read_text())
    log_entries = git_log()

    progress_html = build_progress_html(curated, log_entries)

    index_text = (SITE / "index.html").read_text()
    index_text = re.sub(
        r"(<!-- PROGRESS -->).*?(<!-- /PROGRESS -->)",
        rf"\1\n{progress_html}\n    \2",
        index_text,
        flags=re.DOTALL,
    )

    if BUILD.exists():
        shutil.rmtree(BUILD)
    BUILD.mkdir()

    (BUILD / "index.html").write_text(index_text)

    for f in SITE.iterdir():
        if f.name in ("_build", "build.py", "progress.json"):
            continue
        if f.name == "index.html":
            continue
        dest = BUILD / f.name
        if f.is_dir():
            shutil.copytree(f, dest)
        else:
            shutil.copy2(f, dest)

    # Publish the same hinge views as the assembly and release guides.
    for render in ("fdm-hinge.png", "cnc-hinge.png"):
        shutil.copy2(ROOT / "docs" / "images" / render, BUILD / "img" / render)

    print(f"Built {len(index_text)} bytes to {BUILD / 'index.html'}")
    months_shown = len(re.findall(r'class="log-entry"', progress_html))
    print(f"Progress: {months_shown} months")


if __name__ == "__main__":
    main()
