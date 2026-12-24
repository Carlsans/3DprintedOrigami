#!/usr/bin/env python3
"""The one-page guide of the calibration sheet: modular/calibration/calibration.pdf (and .png).

    python3 tools/make_calibration_guide.py
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, Polygon, Rectangle

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "modular", "calibration", "calibration")
BLUE, ORANGE, GREY, INK = "#5b94c8", "#e08a28", "#c9c9c4", "#222"
STEPS = [
    ("1. Stiffness (strip A)",
     ["Hold the strip flat under a book at the edge of a table, with exactly",
      "110 mm sticking out. Measure how far its tip hangs below the table top.",
      "Turn the strip over and do it again."],
     ["smooth side up: ______ mm", "smooth side down: ______ mm"]),
    ("2. Friction (two covers that didn't work)",
     ["Tape one cover to a flat book. Lay another on it, with a coin taped on top.",
      "Raise one end of the book slowly until the piece slides. Measure the height",
      "of that end and the length of the book."],
     ["smooth on smooth: height ______  length ______ mm", "rough on smooth: height ______  length ______ mm"]),
    ("3. Slits (strip A in comb B)",
     ["The slits go from 0.5 mm (next to the cut corner) to 1.2 mm in steps of 0.1.",
      "Which is the first one the end of the strip goes into with a light push,",
      "upright? And the first one where it can then lean over to 45°, both ways?"],
     ["upright: ______ mm", "leaning to 45°: ______ mm"]),
    ("4. Springback (strips C)",
     ["Fold a strip to a right angle, groove inside. Hold it 10 seconds, let go, and",
      "measure from tip to tip (flat is 60 mm, a right angle 42 mm). Then fold it",
      "shut completely, let go, and measure again."],
     ["narrow groove (cut corner): right angle ______  shut ______ mm", "wide groove: right angle ______  shut ______ mm"]),
    ("5. Pull (strips D)",
     ["Fold both tongues, snap the strips together as you did the triangles, and lay",
      "them out flat. Tie one hole to a heavy bottle standing on the kitchen scale.",
      "Pull the other hole slowly straight up until the joint opens."],
     ["scale before: ______ g   lowest reading: ______ g", "which way did it open? ______________________"]),
]


def draw(ax, k):
    ax.set_aspect("equal"); ax.axis("off")
    bar = lambda P, c, w=5: ax.plot(*np.array(P, float).T, color=c, lw=w, solid_capstyle="butt")
    text = lambda x, y, s, **q: ax.text(x, y, s, fontsize=8, color=INK, **q)
    arrow = lambda a, b: ax.annotate("", b, a, arrowprops=dict(arrowstyle="<->", color=INK, lw=0.9))
    if k == 0:
        ax.add_patch(Rectangle((-45, -30), 45, 30, color=GREY)); ax.add_patch(Rectangle((-32, 1.5), 30, 13, color="#8d6e63"))
        x = np.linspace(0, 110, 30); bar(np.column_stack([np.r_[-40, x], np.r_[0.8, 0.8 - 14 * (x / 110) ** 2 * (6 - 4 * x / 110 + (x / 110) ** 2) / 3]]), BLUE, 3)
        ax.plot([0, 122], [0.8, 0.8], ":", color=INK, lw=0.8); arrow((117, 1.5), (117, -14)); text(121, -8, "sag")
        arrow((0, 9), (110, 9)); text(42, 12, "110 mm"); ax.set_xlim(-46, 135); ax.set_ylim(-32, 22)
    elif k == 1:
        a = np.radians(17); u, n = np.array([np.cos(a), np.sin(a)]), np.array([-np.sin(a), np.cos(a)])
        ax.plot([-5, 135], [0, 0], color=INK, lw=1)
        ax.add_patch(Polygon([0 * u, 120 * u, 120 * u + 9 * n, 9 * n], color="#8d6e63"))
        bar([15 * u + 10.5 * n, 105 * u + 10.5 * n], BLUE); bar([50 * u + 13.5 * n, 85 * u + 13.5 * n], ORANGE)
        ax.add_patch(Polygon([60 * u + 15 * n, 75 * u + 15 * n, 75 * u + 19 * n, 60 * u + 19 * n], color="#777"))
        arrow((121, 0), (121, 120 * u[1])); text(125, 14, "height"); text(38, 3, "length", rotation=17, va="bottom")
        ax.set_xlim(-8, 152); ax.set_ylim(-6, 62)
    elif k == 2:
        for x0, lean in ((0, 0), (62, 45)):
            bar([(x0 - 24, 0), (x0 - 2.5, 0)], BLUE, 6); bar([(x0 + 2.5, 0), (x0 + 24, 0)], BLUE, 6)
            d = np.array([np.sin(np.radians(lean)), np.cos(np.radians(lean))]); bar([-13 * d + (x0, 0), 32 * d + (x0, 0)], ORANGE, 4)
        text(0, -22, "upright", ha="center"); text(62, -22, "leaning", ha="center"); ax.set_xlim(-30, 95); ax.set_ylim(-27, 36)
    elif k == 3:
        for x0, half, s in ((0, 52, "right angle, let go"), (88, 24, "shut, let go")):
            a = np.radians(half); P = np.array([[-30 * np.sin(a), 30 * np.cos(a)], [0, 0], [30 * np.sin(a), 30 * np.cos(a)]]) + (x0, 0)
            bar(P, BLUE, 4); arrow(tuple(P[0] + (0, 4)), tuple(P[2] + (0, 4))); text(x0, -9, s, ha="center")
        ax.set_xlim(-32, 118); ax.set_ylim(-14, 40)
    else:
        ax.add_patch(Rectangle((-25, -6), 50, 6, color="#777")); text(28, -5, "scale")
        ax.add_patch(Rectangle((-10, 0), 20, 26, color="#9ec7e8")); ax.add_patch(Rectangle((-4, 26), 8, 6, color="#9ec7e8"))
        ax.plot([0, 0], [32, 44], color=INK, lw=1); ax.add_patch(Rectangle((-13, 40), 26, 14, color=BLUE)); ax.add_patch(Rectangle((-13, 54.6), 26, 14, color=ORANGE))
        for y in (43.5, 65): ax.add_patch(Circle((0, y), 1.8, color="white"))
        ax.plot([0, 0], [65, 78], color=INK, lw=1); ax.annotate("", (0, 88), (0, 77), arrowprops=dict(arrowstyle="->", color=INK, lw=1.4)); text(4, 80, "pull"); text(16, 53, "joint")
        ax.set_xlim(-55, 70); ax.set_ylim(-9, 90)


def main():
    fig = plt.figure(figsize=(8.27, 11.69))
    fig.text(0.07, 0.962, "Calibration sheet", fontsize=19, weight="bold", color=INK)
    fig.text(0.07, 0.934, "Print calibration.stl like any other sheet, in the PETG you use for the modules. Then fill in the blanks:\n"
             "a photo of this page, or the numbers typed in the chat, is enough. A ruler and a scale are all you need.", fontsize=9.5, color=INK, va="center")
    for k, (title, how, blanks) in enumerate(STEPS):
        y = 0.895 - 0.178 * k
        fig.add_artist(plt.Line2D([0.07, 0.93], [y + 0.012] * 2, color="#ccc", lw=0.8))
        fig.text(0.07, y - 0.012, title, fontsize=12.5, weight="bold", color=INK)
        fig.text(0.07, y - 0.058, "\n".join(how), fontsize=9.3, color=INK, va="center", linespacing=1.35)
        for i, b in enumerate(blanks):
            fig.text(0.09, y - 0.108 - 0.027 * i, b, fontsize=10.5, color=INK)
        draw(fig.add_axes([0.64, y - 0.155, 0.30, 0.150]), k)
    fig.savefig(OUT + ".pdf")
    fig.savefig(OUT + ".png", dpi=90)


if __name__ == "__main__":
    main()
