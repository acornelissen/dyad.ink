"""Run after python3 site/build.py to check both published revision views."""
import hashlib
import re
import unittest
from zipfile import ZipFile
from pathlib import Path

BUILD = Path(__file__).resolve().parents[1] / "site" / "_build"


class RevisionViews(unittest.TestCase):
    def test_installer(self):
        self.assertIn('href="install/"', (BUILD / "index.html").read_text())
        self.assertNotIn('href="install/"', (BUILD / "rev-b.html").read_text())
        self.assertIn('https://install.dyad.ink/', (BUILD / "install" / "index.html").read_text())

    def test_downloads(self):
        for rev, page in (("a", "index.html"), ("b", "rev-b.html")):
            links = re.findall(r'href="downloads/([^"]+)"', (BUILD / page).read_text())
            kinds = ["boards", "fdm", "cnc"] if rev == "a" else ["boards", "fdm"]
            self.assertCountEqual(links, [f"rev-{rev}-{kind}.zip" for kind in kinds])
            for link in links:
                with ZipFile(BUILD / "downloads" / link) as archive:
                    self.assertIsNone(archive.testzip())
                    files = {path.split("/", 1)[1] for path in archive.namelist()}
                    self.assertIn("LICENSE", files)
                    if link.endswith("boards.zip"):
                        for board in ("main", "half-b"):
                            for ext in ("pro", "pcb", "sch"):
                                self.assertIn(f"hardware/{board}/{board}.kicad_{ext}", files)
                        library = "diptynch" if rev == "a" else "dyadink"
                        self.assertIn(f"hardware/lib/{library}.kicad_sym", files)
                    elif link.endswith("cnc.zip"):
                        steps = [f for f in files if f.startswith("01-metal/") and f.endswith(".step")]
                        self.assertEqual(len(steps), 7)
                        self.assertIn("hinge-flex-22.1.dxf", files)
                        for doc in ("README.txt", "ORDER.md", "INSPECTION.md"):
                            self.assertIn(b"A-06", archive.read(f"rev-a-cnc/{doc}"))
                        for step in steps:
                            self.assertIn(step[:-5] + ".pdf", files)
                    else:
                        meshes = [f[:-4] for f in files if f.endswith(".stl")]
                        self.assertEqual(len(meshes), 12)
                        if rev == "b":
                            self.assertNotIn("panel-spacer.dxf", files)
                            self.assertIn("fasteners.pdf", files)
                            for part in ("A-mask", "A-tabs", "A-backer", "B-backer", "A-keepers", "B-keepers"):
                                self.assertIn(part, meshes)
                        for stem in meshes:
                            self.assertIn(stem + ".step", files)
                            self.assertIn(stem + ".3mf", files)
                        self.assertIn("leatherette-wrap.dxf" if rev == "a" else "one-piece.dxf", files)
                        self.assertEqual("Dyad-Rev-A-H2D-PETG-CF-PLA.3mf" in files, rev == "a")

    def test_photos_carry_no_metadata(self):
        """Phone photos record where they were taken. Publish pixels only."""
        photos = list((BUILD / "img").glob("rev-a-*.jpg"))  # the rev-b JPEGs are renders
        self.assertTrue(photos)
        for photo in photos:
            data = photo.read_bytes()
            for tag in (b"Exif\0", b"http://ns.adobe.com/xap/", b"Photoshop 3.0"):
                self.assertFalse(tag in data, f"{photo.name} contains {tag}")

    def test_stylesheet_cache_key(self):
        version = hashlib.sha256((BUILD / "style.css").read_bytes()).hexdigest()[:12]
        for file in ("index.html", "rev-b.html"):
            page = (BUILD / file).read_text()
            links = re.findall(r'<link rel="stylesheet" href="(style[^"]+)"', page)
            self.assertEqual(links, [f"style.css?v={version}"])

    def test_views(self):
        markers = {
            "A": ("rev-a-open.jpg", "rev-a-closed.jpg", "rev-a-back.jpg",
                  "rev-a-half-open.jpg", "rev-a-home.jpg", "wire-open.svg", "A-06", "24-way", "fw-home-a.png", "NextPCB"),
            "B": ("rev-b-main.svg", "rev-b-half-b.svg", "little hooks in the flex cable",
                  "Support will come as soon as it exists.", "JLCPCB",
                  "rev-b-closed.jpg", "rev-b-half-open.jpg", "rev-b-open.jpg",
                  "rev-b-exploded.jpg", "rev-b-fasteners.png", "rev-b-glass.png",
                  "rev-b-lcd.png", "1.00 mm when closed", "rev-b-fdm.md",
                  "78.6 &times; 122 mm", "20.5 mm flex", "Yeah, a prototype."),
        }
        for rev, file in (("A", "index.html"), ("B", "rev-b.html")):
            with self.subTest(revision=rev):
                page = (BUILD / file).read_text()
                self.assertEqual(page.count('aria-current="page"'), 1)
                self.assertIn(f'aria-current="page">Rev {rev}</a>', page)
                for link in ('href="./"', 'href="rev-b.html"', "Hardware on GitHub",
                             "Firmware on GitHub", "Main panels", "800 x 480, 220ppi", 'class="log-entry"'):
                    self.assertIn(link, page)
                for name, items in markers.items():
                    for item in items:
                        self.assertEqual(item in page, name == rev, item)
                for image in re.findall(r'<img src="([^"]+)"', page):
                    self.assertTrue((BUILD / image).is_file(), image)
                # Pictures open in the lightbox, with the file link as the fallback.
                self.assertIn("showModal()", page)
                gallery = re.findall(r'<a href="(img/[^"]+)"><img src="([^"]+)"', page)
                self.assertEqual(len(gallery), 5 if rev == "A" else 4)
                self.assertTrue(all(full == thumb for full, thumb in gallery))
                for asset in re.findall(r'href="(img/[^"]+)"', page):
                    self.assertTrue((BUILD / asset).is_file(), asset)
                self.assertNotIn("case design is still open", page)
                self.assertNotIn("£111.27", page)
                numbers = re.findall(r'<span class="num">(\d+)</span>', page)
                self.assertEqual(list(map(int, numbers)), list(range(1, len(numbers) + 1)))


if __name__ == "__main__":
    unittest.main()
