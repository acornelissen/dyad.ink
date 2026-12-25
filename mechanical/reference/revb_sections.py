"""Section Main at the case and display fasteners. Run with DYADINK_REV=B."""

import matplotlib

matplotlib.use("Agg")
from build123d import GeomType, Plane, section
from matplotlib import pyplot as plt
from matplotlib.patches import Polygon

import revb_case as c

BG, INK, MUTED, RULE, RED = "#faf9f5", "#182e39", "#52646a", "#becbcd", "#ad391d"
COLORS = {
    "shell": "#486375",
    "carrier": "#98c7cf",
    "panel": "#d9dddf",
    "backer": "#a2bb91",
    "keepers": "#eb9e61",
    "retainer_screws": "#c3cbd2",
    "page": "#74d3eb",
    "board": "#29926d",
    "hide": "#ab6547",
    "nuts": "#ebba62",
    "inserts": "#ebba62",
    "case_screws": "#c3cbd2",
    "pcb_screws": "#c3cbd2",
    "lcd": "#a2bb91",
    "mask": "#98c7cf",
    "tabs": "#eb9e61",
    "lcd_screws": "#c3cbd2",
    "window": "#74d3eb",
}


def cut(parts, y):
    plane = Plane((0, y, 0), x_dir=(1, 0, 0), z_dir=(0, -1, 0))
    polygons = []
    for name in COLORS:
        for f in section(parts[name], section_by=plane).faces():
            for w in [f.outer_wire(), *f.inner_wires()]:
                pts = []
                for edge in w.order_edges():
                    steps = 1 if edge.geom_type == GeomType.LINE else 60
                    for j in range(steps):
                        pt = edge.position_at(j / steps)
                        pts.append((pt.X, pt.Z))
                polygons.append((name, pts))
    return polygons


def drawing():
    parts = c.parts("A")
    fig = plt.figure(figsize=(16, 11.6), facecolor=BG)

    def text(x, y, s, size=11, color=INK, bold=False):
        fig.text(
            x / 16,
            y / 11.6,
            s,
            fontsize=size,
            color=color,
            weight="bold" if bold else "normal",
            va="center",
        )

    def rule(x, y, X, Y):
        fig.add_artist(
            plt.Line2D([x / 16, X / 16], [y / 11.6, Y / 11.6], color=RULE, lw=0.8)
        )

    def view(x, y, w, h, lim, z, shapes):
        a = fig.add_axes([x / 16, y / 11.6, w / 16, h / 11.6], xlim=lim, ylim=z)
        a.set_aspect("equal")
        a.axis("off")
        for name, pts in shapes:
            a.add_patch(
                Polygon(
                    pts,
                    facecolor=COLORS[name],
                    edgecolor=INK,
                    lw=0.65 if w < 6 else 0.38,
                )
            )
        return a

    text(
        0.5,
        11.18,
        "dyad.ink    /    REV B     •     FDM                                      MAIN HALF    /    SECTION STUDY",
        10,
        MUTED,
        True,
    )
    text(12.9, 11.18, "Reading face up     /     mm", 10, MUTED)
    text(
        0.47,
        10.68,
        "Separate clamps for the board and the display carrier",
        23,
        INK,
        True,
    )
    for i, (key, title) in enumerate(
        [
            ("shell", "Rear shell"),
            ("carrier", "Carrier"),
            ("board", "PCB"),
            ("page", "Glass"),
            ("hide", "Leatherette"),
            ("pcb_screws", "Screw"),
            ("nuts", "Nut or insert"),
        ]
    ):
        x = 0.52 + i * 2.16
        text(x, 10.19, "■", 15, COLORS[key])
        text(x + 0.25, 10.18, title)
    rule(0.5, 9.86, 15.5, 9.86)
    board = c.positions("A")["H2"]
    outer = next(p for p in c.SCREWS if p[1] == 85)
    spine = (c.SPINE_X, c.EARS[1])
    sections = []
    titles = ["01    PCB boss", "02    Outer edge", "03    Spine"]
    sizes = [
        "M2 × 6   /   captive hex nut",
        "M2 × 5   /   4 mm heat-set insert",
        "M1.6 × 8   /   3 mm heat-set insert",
    ]
    notes = [
        "The nut bears on the PCB. The carrier\nclears the nut by 0.60 mm above it.",
        "The post seats on the shell. The stepped\nedge locates the carrier during assembly.",
        "Three ears per half reduce the longest\nspan along the spine to 38 mm.",
    ]
    for i, ((x, y), left) in enumerate(zip((board, outer, spine), (63.8, 68.2, -4.65))):
        X = 0.5 + 5.1 * i
        text(X, 9.51, titles[i], 15, INK, True)
        text(X, 9.13, sizes[i], 11, MUTED)
        rows = cut(parts, y)
        sections.append(rows)
        a = view(X, 3.98, 4.73, 4.98, (left, left + 11.6), (-1.1, 11.25), rows)
        if i:
            rule(X - 0.2, 3.4, X - 0.2, 9.64)

        def label(u, v, s, color=INK, size=9, a=a):
            a.text(
                u,
                v,
                s,
                color=color,
                ha="center",
                va="center",
                fontsize=size,
                weight="bold",
            )

        if i == 0:
            label(65.53, 8.6, "Panel")
            label(65.53, 6.9, "0.60 floor")
            label(65.6, 6.0, "0.80 PCB", "white")
            label(65.16, 4.39, "0.20 gap", RED)
            a.plot([65.16, 66.4, 66.4], [4.82, 5.14, 6.5], lw=1, c=RED)
            a.scatter([66.4], [6.5], s=10, c=RED, zorder=5)
            label(73.55, 8.8, "Carrier")
            label(73.72, 3.47, "Shell", "white")
            label(x, 3.93, "M2")
        elif i == 1:
            label(71.35, 9.21, "Carrier")
            label(70.14, 6, "PCB", "white")
            label(70.45, 3.9, "Hard stop", RED)
            a.plot([71.75, 72.91, 73.04], [3.9, 3.9, 3.45], c=RED, lw=1)
            a.scatter([73.04], [3.45], s=10, c=RED, zorder=5)
            label(x, 2.6, "M2")
        else:
            label(2.0, 9.23, "Carrier")
            label(4.06, 6.0, "PCB", "white")
            label(3.74, 3.45, "Ear seat", RED)
            a.plot([2.74, 1.03, 0.99], [3.45, 4.2, 5.6], c=RED, lw=1)
            a.scatter([0.99], [5.6], s=10, c=RED, zorder=5)
            a.text(
                x,
                3.34,
                "M1.6",
                rotation=90,
                weight="bold",
                fontsize=9,
                ha="center",
                va="center",
            )
        text(X, 3.65, notes[i], 11)
    rule(0.5, 3.19, 15.5, 3.19)
    text(0.5, 2.88, "Across Main at H2", 13, INK, True)
    text(10.71, 2.88, "Spine at left     /     Rear screws beneath the wrap", 10, MUTED)
    view(0.5, 0.55, 15, 2.16, (-4.5, 80), (-0.85, 13.3), sections[0])
    text(
        0.5,
        0.28,
        "Nominal CAD sections    •    Screw threads, adhesive and components omitted. Insert envelopes include the knurls. Actual print flatness remains unmeasured.",
        10,
        MUTED,
    )
    from matplotlib.backends.backend_pdf import PdfPages

    with PdfPages(c.OUT / "fasteners.pdf") as pdf:
        fig.savefig(c.OUT / "fasteners.png", dpi=165)
        pdf.savefig(fig)
        plt.close(fig)
        fig = plt.figure(figsize=(16, 11.6), facecolor=BG)
        text(
            0.5,
            11.15,
            "dyad.ink    /    REV B     •     READING GLASS                                 MAIN HALF    /    SECTIONS IN mm",
            11,
            MUTED,
            True,
        )
        text(0.46, 10.55, "The backer holds the glass off the panel", 26, INK, True)
        text(0.5, 9.95, "01    Long edge    /    reading face up", 15, INK, True)
        a = view(
            0.5,
            4.5,
            10,
            5.15,
            (3.2, 11.2),
            (6.24, 10.36),
            [
                (n, p)
                for n, p in cut(parts, 76)
                if n in ("carrier", "board", "backer", "panel", "page")
            ],
        )
        for x, y, s in [
            (7.35, 9.75, "0.30 tempered glass"),
            (7.35, 8.15, "1.80 panel and frontlight"),
            (7.35, 6.90, "0.60 backer floor"),
            (4.28, 8.3, "Rail"),
        ]:
            a.text(
                x,
                y,
                s,
                ha="center" if x < 5 else "left",
                va="center",
                fontsize=12,
                color=INK,
                weight="bold",
            )
        a.annotate(
            "0.40 printed lip",
            xy=(5.9, 9.4),
            xytext=(7.35, 9.40),
            ha="left",
            va="center",
            fontsize=12,
            weight="bold",
            color=RED,
            arrowprops=dict(arrowstyle="->", lw=1.6, color=RED),
        )
        for i, (key, label, desc) in enumerate(
            [
                ("carrier", "Front rim", "0.40 thick, 2.50 overlap"),
                ("backer", "One printed backer", "The lips run along both sides."),
                ("panel", "2.00 high slot", "0.10 spare at maximum thickness"),
                ("page", "Glass to panel", "0.60 seated, 0.40 at the stops"),
                ("board", "Board below", "0.20 nominal clearance"),
            ]
        ):
            y = 9.3 - i * 1.02
            text(10.84, y, "■", 19, COLORS[key])
            text(11.28, y, label, 13, INK, True)
            text(11.28, y - 0.34, desc, 11, MUTED)
        rule(0.5, 4.23, 15.5, 4.23)
        text(
            0.5,
            3.85,
            "02    Lower spine corner    /    through the screw and backer ear",
            15,
            INK,
            True,
        )
        view(
            0.5,
            0.55,
            8.8,
            2.94,
            (0, 13.2),
            (6.15, 10.56),
            [(n, p) for n, p in cut(parts, 5.5) if n not in ("shell", "board", "hide")],
        )
        text(9.7, 3.05, "Slide the panel into the backer", 14, INK, True)
        text(9.7, 2.65, "Feed the plain end first. Leave both tails out.", 12)
        text(9.7, 2.08, "Lower the assembly onto the glass", 14, INK, True)
        text(9.7, 1.68, "Fit the four orange corner retainers last.", 12)
        text(9.7, 1.28, "The lower pair close the end of the slot.", 12)
        text(
            9.7, 0.72, "Nominal CAD sections. Check the printed slot first.", 10, MUTED
        )
        pdf.savefig(fig)
        fig.savefig(c.OUT / "glass.png", dpi=145)
        plt.close(fig)

        fig = plt.figure(figsize=(16, 11.6), facecolor=BG)
        text(
            0.5,
            11.15,
            "dyad.ink    /    REV B     •     COVER LCD                                MAIN HALF    /    SECTION IN mm",
            11,
            MUTED,
            True,
        )
        text(0.46, 10.55, "The LCD and window lift out separately", 26, INK, True)
        text(
            0.5,
            9.95,
            "Inside of the shell facing up    /    section through a retaining tab",
            15,
            INK,
            True,
        )
        view(
            0.5,
            3.1,
            15,
            6.6,
            (5.5, 20),
            (-0.5, 5.88),
            [
                (n, p)
                for n, p in cut(parts, 54)
                if n
                in ("shell", "window", "mask", "lcd", "tabs", "lcd_screws", "board")
            ],
        )
        for i, (key, label) in enumerate(
            [
                ("shell", "Shell and screw post"),
                ("window", "0.30 cover glass"),
                ("mask", "Removable LCD frame"),
                ("lcd", "0.705 LCD"),
                ("tabs", "Printed retaining tab"),
                ("lcd_screws", "M1.6 × 3 screw"),
            ]
        ):
            x = 0.5 + 5 * (i % 3)
            y = 2.65 - 0.55 * (i // 3)
            text(x, y, "■", 18, COLORS[key])
            text(x + 0.4, y, label, 13)
        rule(0.5, 1.65, 15.5, 1.65)
        text(
            0.5,
            1.18,
            "Fit the glass first, then the frame and LCD. Point each tab inward. Seat it on the post without pressing on the display.",
            14,
            INK,
            True,
        )
        text(
            0.5,
            0.6,
            "Nominal clearances at the seated position    /    0.15 above the glass    •    0.10 above the frame    •    0.245 above the LCD. Check with the real parts.",
            12,
            MUTED,
        )
        pdf.savefig(fig)
        fig.savefig(c.OUT / "lcd.png", dpi=145)
        plt.close(fig)


if __name__ == "__main__":
    drawing()
