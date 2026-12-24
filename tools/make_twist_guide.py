#!/usr/bin/env python3
"""The one-page guide of the first twist tile print: modular/twist-tiles/first-print.pdf (and .png).

    python3 tools/make_twist_guide.py        # pictures: tools/modfilm.py --stills, in modular/twist-tiles/proof
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "modular", "twist-tiles")
INK, SOFT = "#222", "#666"


def picture(fig, box, name, crop=0.0):
    ax = fig.add_axes(box); ax.axis("off")
    im = plt.imread(os.path.join(DIR, "proof", name))
    h, w = im.shape[:2]
    ax.imshow(im[int(crop * h):int((1 - crop) * h)])


def main():
    fig = plt.figure(figsize=(8.27, 11.69))
    say = lambda x, y, s, size=9.5, **k: fig.text(x, y, s, fontsize=size, color=k.pop("color", INK), va="top", linespacing=1.45, **k)
    say(.06, .972, "Twist tiles: first test print", 17, weight="bold")
    say(.06, .943, "twisttiles-first-print.stl: three tetrahedra of 4 flat tiles, no folds, no glue. It works in the simulator;\nthis print is to find out whether it works in your hands.", color=SOFT)
    say(.06, .902, "1.  Print", 12, weight="bold")
    say(.06, .880, "PETG, 0.2 mm layers, 3 layers (0.6 mm), 100 % infill, no brim. The face on the glass goes outside.\n"
                   "The joints are only 0.1 mm loose, so set elephant foot compensation as you normally do, and cut off strings.")
    say(.06, .838, "2.  Choose the row that fits", 12, weight="bold")
    say(.06, .816, "The rows are the same tile, a little smaller each time: one hole: as drawn. Two holes: every line\n"
                   "0.05 mm further in. Three holes: 0.1 mm. Try two tiles of each row together, and take the tightest row\nthat still clicks without forcing. Don't mix rows.")
    say(.06, .756, "3.  Put it together", 12, weight="bold")
    say(.06, .734, "Always the same move, smooth faces outside. Hold the new tile over its place, turn it about 30° to the left\n"
                   "and press it down flat. Then twist it to the right, like closing a jar, until it clicks. Push on the hooks.")
    w, h, y0 = .225, .137, .545
    for r, (tile, text) in enumerate((("tile2", "Second tile:\none side catches."), ("tile3", "Third tile:\ntwo sides at once."), ("tile4", "Last tile: all three\nsides at once, from\noutside only."))):
        y = y0 - r * (h - .006)
        say(.06, y + .095, text, 10)
        for i, what in enumerate(("over its place", "turned left, pressed flat", "twisted right: home")):
            picture(fig, [.27 + i * (w + .005), y, w, h], f"tetrahedron-{tile}-{i + 1}.png")
            if r == 0:
                fig.text(.27 + i * (w + .005) + w / 2, y0 + h + .006, what, fontsize=9, color=SOFT, ha="center")
    picture(fig, [.05, .165, .22, .115], "joint-2.png", .06); picture(fig, [.27, .165, .22, .115], "joint-3.png", .06)
    say(.51, .272, "One joint from close by. Each tile's neck stands in the\nother tile's slit. At the end of the twist the neck climbs\nover a low tooth: that is the click.\n\n"
                   "To open it again: twist to the left.")
    say(.06, .150, "4.  Tell me what happened", 12, weight="bold")
    say(.06, .128, "Which row fits:  1    2    3    none, too tight    none, too loose\n"
                   "Does the last tile go in from outside?  ______     Does it click?  ______\n"
                   "Widest gap along an edge:  ______ mm     Does it stay together when you shake it?  ______\n"
                   "Anything that bent for good (white marks) or broke?  __________________________________")
    say(.06, .036, "Simulated for this print: 5 to 7 N to press, 2 to 5 N on each hook to twist, and edges closed to about 0.5 mm if the slits come out as drawn.\n"
                   "With slits 0.05 mm looser the edges gape 0.6 mm, with 0.15 mm looser 1.5 mm. That is why there are three rows.", 8, color=SOFT)
    fig.savefig(os.path.join(DIR, "first-print.pdf")); fig.savefig(os.path.join(DIR, "first-print.png"), dpi=110)


if __name__ == "__main__":
    main()
