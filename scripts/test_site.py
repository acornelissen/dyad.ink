"""Run after python3 site/build.py to check both published revision views."""
import re
import unittest
from pathlib import Path

BUILD = Path(__file__).resolve().parents[1] / "site" / "_build"


class RevisionViews(unittest.TestCase):
    def test_views(self):
        markers = {
            "A": ("wire-open.svg", "A-05", "24-way", "fw-home-a.png", "NextPCB"),
            "B": ("rev-b-main.svg", "rev-b-half-b.svg", "FH34D", "GPIO48", "JLCPCB",
                  "rev-b-closed.jpg", "rev-b-half-open.jpg", "rev-b-open.jpg",
                  "rev-b-exploded.jpg", "rev-b-fasteners.png", "rev-b-fdm.md",
                  "78.6 &times; 122 mm", "1.65 mm"),
        }
        for rev, file in (("A", "index.html"), ("B", "rev-b.html")):
            with self.subTest(revision=rev):
                page = (BUILD / file).read_text()
                self.assertEqual(page.count('aria-current="page"'), 1)
                self.assertIn(f'aria-current="page">Rev {rev}</a>', page)
                for link in ('href="./"', 'href="rev-b.html"', "Hardware on GitHub",
                             "Firmware on GitHub", "Main panels", 'class="log-entry"'):
                    self.assertIn(link, page)
                for name, items in markers.items():
                    for item in items:
                        self.assertEqual(item in page, name == rev, item)
                for image in re.findall(r'<img src="([^"]+)"', page):
                    self.assertTrue((BUILD / image).is_file(), image)
                for asset in re.findall(r'href="(img/[^"]+)"', page):
                    self.assertTrue((BUILD / asset).is_file(), asset)
                self.assertNotIn("case design is still open", page)
                self.assertNotIn("£111.27", page)
                numbers = re.findall(r'<span class="num">(\d+)</span>', page)
                self.assertEqual(list(map(int, numbers)), list(range(1, len(numbers) + 1)))


if __name__ == "__main__":
    unittest.main()
