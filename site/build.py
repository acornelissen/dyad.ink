#!/usr/bin/env python3
"""Build the dyad.ink project site for Rev A and Rev B.

Generates the progress section from progress.json (curated entries) and
revision-tagged git history for months without a curated entry, then
writes the result to _build/.

Run from the repo root:  python3 site/build.py
"""

import hashlib
import html
import json
import re
import shutil
import subprocess
import sys
from collections import defaultdict
from itertools import count
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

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


def build_progress_html(curated, log_entries, revision):
    curated_months = {e["month"] for e in curated}

    by_month = defaultdict(list)
    for month, subject in log_entries:
        # Historical commits mix both revisions. Only include explicitly
        # tagged changes when a month has no curated progress entry.
        if {r.upper() for r in re.findall(r"\brev[ -]?([ab])\b", subject, re.I)} == {revision}:
            by_month[month].append(parse_subject(subject))

    all_months = sorted(set(by_month) | curated_months, reverse=True)

    rows = []
    for ym in all_months:
        label = month_label(ym)

        if ym in curated_months:
            text = " ".join(e["text"] for e in curated
                            if e["month"] == ym and e.get("revision", revision) == revision)
            if not text:
                continue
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


def render(template, revision, progress):
    """Publish only this revision's sections, including its assets and history."""
    def select(match):
        return match[2] if match[1] == revision else ""

    page = re.sub(r"<!-- REV ([AB]) -->\n(.*?)<!-- END REV -->\n", select, template, flags=re.S)
    if "<!-- REV " in page or "<!-- END REV" in page:
        raise ValueError("Unpaired revision marker")
    page = page.replace("{{REV}}", revision)
    for name in ("A", "B"):
        current = ' aria-current="page"' if name == revision else ""
        page = page.replace("{{CURRENT_" + name + "}}", current)
    numbers = count(1)
    page = re.sub(r"\{\{NUM\}\}", lambda _: str(next(numbers)), page)
    if "{{" in page:
        raise ValueError("Unresolved template variable")
    return page.replace("    <!-- PROGRESS -->", progress)


def downloads():
    """Keep board libraries with their projects and package only tracked case files."""
    dest = BUILD / "downloads"
    dest.mkdir()
    # Pin the assembled pair (rev-a.2), even if the tag is moved later.
    for rev, ref in (("a", "54d39072555bed518f5aac4d77cb3924d2a73ef0"), ("b", "HEAD")):
        name = f"rev-{rev}-boards"
        subprocess.run([
            "git", "archive", "--format=zip", f"--prefix={name}/",
            f"--output={dest / (name + '.zip')}", ref, "--",
            "LICENSE", "hardware/main", "hardware/half-b", "hardware/lib",
        ], cwd=ROOT, check=True)
    for name, folder in (("rev-a-fdm", "rev-a/fdm"), ("rev-a-cnc", "rev-a/cnc"),
                         ("rev-b-fdm", "rev-b/fdm")):
        base = ROOT / "mechanical" / folder
        files = subprocess.check_output(["git", "ls-files", "-z"], cwd=base)
        with ZipFile(dest / (name + ".zip"), "w", ZIP_DEFLATED) as archive:
            archive.write(ROOT / "LICENSE", f"{name}/LICENSE")
            for path in files.decode().split("\0"):
                if Path(path).suffix in {".3mf", ".stl", ".step", ".dxf", ".pdf"}:
                    archive.write(base / path, f"{name}/{path}")
            if name == "rev-a-cnc":
                archive.write(ROOT / "mechanical/exports/hinge-flex-22.1.dxf", f"{name}/hinge-flex-22.1.dxf")
                for doc in ("ORDER.md", "INSPECTION.md"):
                    archive.write(ROOT / "mechanical/reference/jlccnc" / doc, f"{name}/{doc}")
            archive.writestr(f"{name}/README.txt", (
                f"dyad.ink {name}\nhttps://dyad.ink/{'rev-b.html' if name.startswith('rev-b') else ''}#case\n"
                f"https://github.com/acornelissen/dyad.ink/tree/main/mechanical/{folder.split('/')[0]}\n"
                + ("CNC A-06. Hold machining until the shop accepts the card roof and the fit checks pass. See ORDER.md and INSPECTION.md. The 22.1 mm flex DXF is a mechanical outline only.\n" if name == "rev-a-cnc" else "")
            ))


def main():
    curated = json.loads((SITE / "progress.json").read_text())
    log_entries = git_log()
    template = (SITE / "index.html").read_text()
    version = hashlib.sha256((SITE / "style.css").read_bytes()).hexdigest()[:12]
    template = template.replace('href="style.css"', f'href="style.css?v={version}"')
    if BUILD.exists():
        shutil.rmtree(BUILD)
    BUILD.mkdir()
    downloads()

    for revision, filename in (("A", "index.html"), ("B", "rev-b.html")):
        progress = build_progress_html(curated, log_entries, revision)
        page = render(template, revision, progress)
        (BUILD / filename).write_text(page)
        print(f"Rev {revision}: built {filename} ({len(page)} characters)")

    for f in SITE.iterdir():
        if f.name in ("_build", "__pycache__", "build.py", "progress.json"):
            continue
        if f.name in ("index.html", "README.md"):
            continue
        dest = BUILD / f.name
        if f.is_dir():
            shutil.copytree(f, dest)
        else:
            shutil.copy2(f, dest)

    # Keep the full-size section drawing identical to the assembly guide.
    for drawing in ("fasteners", "glass", "lcd"):
        shutil.copy2(ROOT / f"docs/images/rev-b-{drawing}.png", BUILD / "img")


if __name__ == "__main__":
    main()
