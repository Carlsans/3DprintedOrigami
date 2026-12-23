#!/usr/bin/env python3
"""The same pattern at several difficulty levels, and as a small test piece.

    python3 tools/levels.py                # the STL files of every level
    python3 tools/levels.py slats          # only this pattern
    python3 tools/levels.py slats --list   # the OpenSCAD settings

The creases are the same at every level; only the grid unit and the piece of
the pattern on the sheet change. A larger grid gives fewer and larger twists,
that are easier to handle, and panels that bend less (bending goes with
thickness / size). Each sheet is placed to hold as many whole twists as it
can with its edges at least 0.8 mm clear of the crease vertices.

  test    80 x 80 mm, grid 10: one hexagon twist and the triangle twists round
          it, to try the print settings and both twists before a whole sheet
  easy    200 x 200 mm, grid 14
  medium  200 x 200 mm, grid 10
  hard    200 x 200 mm, grid 7

tools/check_all.py checks every level, tools/make_guides.py makes a guide for
each one, and each one's whole fold is proved (<name>-<level>-proof.json).
"""
import argparse
import glob
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SIZES = {"test": (10, 80), "easy": (14, 200), "medium": (10, 200), "hard": (7, 200)}    # grid unit, sheet (mm)

# folder: {level: (shift, hexagon twists whole on the sheet, triangle twists)}
LEVELS = {
    "grid-hexagon-dots": {
        "test": ((0.3071, 0.4837), 1, 6),
        "easy": ((0.0988, 0.3171), 1, 22),
        "medium": ((0.1404, 0.9421), 3, 43),
        "hard": ((0.5185, 0.1305), 8, 87),
    },
    "grid-hexagon-rosettes": {
        "test": ((0.7654, 0.0254), 1, 6),
        "easy": ((0.1404, 0.6504), 1, 28),
        "medium": ((0.0988, 0.7338), 2, 56),
        "hard": ((0.9685, 0.1305), 6, 101),
    },
    "grid-hexagon-islands": {
        "test": ((0.3487, 0.4004), 1, 6),
        "easy": ((0.4737, 0.6088), 1, 24),
        "medium": ((0.0571, 0.7754), 2, 42),
        "hard": ((0.6685, 0.2305), 6, 87),
    },
    "grid-hexagon-ripples": {
        "test": ((0.7238, 0.5254), 1, 5),
        "easy": ((0.0571, 0.3171), 1, 27),
        "medium": ((0.5571, 0.6921), 3, 52),
        "hard": ((0.1185, 0.6305), 5, 107),
    },
    "grid-hexagon-slats": {
        "test": ((0.9321, 0.9838), 1, 4),
        "easy": ((0.4213, 0.0762), 0, 24),    # no hexagon twist: it closes further (foldsim.py)
        "medium": ((0.9321, 0.7754), 1, 47),
        "hard": ((0.8185, 0.4305), 5, 94),
    },
    "grid-hexagon-pairs": {
        "test": ((0.1821, 0.8171), 1, 6),
        "easy": ((0.4321, 0.8588), 4, 20),
        "medium": ((0.5988, 0.4837), 5, 40),
        "hard": ((0.2185, 0.6805), 10, 70),
    },
    "grid-hexagon-rows-double": {
        "test": ((0.0571, 0.5254), 1, 5),
        "easy": ((0.3071, 0.9838), 2, 22),
        "medium": ((0.3904, 0.1921), 4, 38),
        "hard": ((0.9185, 0.7805), 12, 73),
    },
    "grid-hexagon-rows-wide": {
        "test": ((0.8071, 0.1087), 1, 8),
        "easy": ((0.0571, 0.0254), 1, 33),
        "medium": ((0.8071, 0.3171), 4, 60),
        "hard": ((0.9185, 0.9305), 7, 123),
    },
}


def defines(folder, level):
    """The OpenSCAD settings of a level."""
    g, w = SIZES[level]
    u, v = LEVELS[folder][level][0]
    return [f"grid={g}", f"sheetwidth={w}", f"sheetheight={w}", f"shift=[{u},{v}]"]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pattern", nargs="?", default="", help="part of a folder's name (default: all)")
    ap.add_argument("--level", choices=SIZES, action="append", help="only this level")
    ap.add_argument("--list", action="store_true", help="only print the settings")
    a = ap.parse_args()
    for folder in LEVELS:
        if a.pattern not in folder:
            continue
        scad = glob.glob(os.path.join(ROOT, "patterns", folder, "*.scad"))[0]
        for level in a.level or LEVELS[folder]:
            d = defines(folder, level)
            print(folder, level, *(f"-D '{x}'" for x in d), flush=True)
            if not a.list:
                r = subprocess.run(["openscad", "-o", f"{scad[:-5]}-{level}.stl", "--export-format", "binstl",
                                    *(y for x in d for y in ("-D", x)), scad], capture_output=True, text=True)
                if r.returncode:
                    sys.exit(r.stderr)


if __name__ == "__main__":
    main()
