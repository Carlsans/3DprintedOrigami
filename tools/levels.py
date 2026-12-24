#!/usr/bin/env python3
"""The same pattern at several difficulty levels, and as a small test piece.

    python3 tools/levels.py                # the STL files of every level
    python3 tools/levels.py slats          # only this pattern
    python3 tools/levels.py slats --list   # the OpenSCAD settings
    python3 tools/levels.py --level default # the sheets the files make as they are, all patterns

The creases are the same at every level; only the grid unit and the piece of
the pattern on the sheet change. A larger grid gives fewer and larger twists,
that are easier to handle, and panels that bend less (bending goes with
thickness / size). Each sheet is placed to hold as many whole twists as it
can with its edges at least 0.8 mm clear of the crease vertices.

  test    80 x 80 mm, grid 10: a hexagon twist and the triangle twists round it
          (or whichever twists the pattern has), to try the print settings and
          the twists before a whole sheet
  easy    200 x 200 mm, grid 14
  medium  200 x 200 mm, grid 10
  hard    200 x 200 mm, grid 7

tools/make_thick.py makes the thicker version (0.3 + 0.2 mm) of every STL file.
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
    "grid-triangle-twists": {
        "test": ((0.1404, 0.3587), 0, 12),
        "easy": ((0.0571, 0.7754), 0, 43),
        "medium": ((0.0988, 0.3587), 0, 88),
        "hard": ((0.0988, 0.0254), 0, 189),
    },
    "grid-hexagon-twists": {
        "test": ((0.8904, 0.5254), 7, 0),
        "easy": ((0.0154, 0.2338), 27, 0),
        "medium": ((0.0154, 0.2338), 55, 0),
        "hard": ((0.1821, 0.9838), 118, 0),
    },
    "grid-trihexagonal-twists": {
        "test": ((0.1404, 0.4004), 1, 6),
        "easy": ((0.0154, 0.3587), 9, 19),
        "medium": ((0.1821, 0.2754), 18, 40),
        "hard": ((0.4321, 0.3171), 40, 80),
    },
    "grid-hexagon-columns": {
        "test": ((0.2654, 0.9838), 2, 4),
        "easy": ((0.3071, 0.2338), 7, 15),
        "medium": ((0.1821, 0.7754), 15, 27),
        "hard": ((0.1821, 0.4004), 28, 58),
    },
    "grid-hexagon-stairs": {
        "test": ((0.7654, 0.1087), 1, 4),
        "easy": ((0.0988, 0.5671), 2, 18),
        "medium": ((0.5988, 0.3587), 6, 29),
        "hard": ((0.7654, 0.3171), 11, 60),
    },
    "grid-hexagon-rows": {
        "test": ((0.0154, 0.8588), 1, 5),
        "easy": ((0.4321, 0.4004), 3, 18),
        "medium": ((0.1821, 0.2754), 6, 36),
        "hard": ((0.0154, 0.8588), 12, 74),
    },
    "grid-hexagon-columns-spaced": {
        "test": ((0.2654, 0.1087), 1, 7),
        "easy": ((0.5571, 0.1087), 3, 17),
        "medium": ((0.0154, 0.2338), 5, 31),
        "hard": ((0.3071, 0.3171), 12, 68),
    },
    "grid-hexagon-diagonals": {
        "test": ((0.5154, 0.9838), 1, 4),
        "easy": ((0.0154, 0.4004), 2, 19),
        "medium": ((0.2654, 0.4837), 3, 40),
        "hard": ((0.9321, 0.8588), 8, 79),
    },
    "grid-snub-hexagonal": {
        "test": ((0.6821, 0.9421), 1, 6),
        "easy": ((0.0571, 0.7338), 2, 23),
        "medium": ((0.5154, 0.8171), 4, 47),
        "hard": ((0.0571, 0.8588), 9, 94),
    },
    "grid-hexagon-zigzag": {
        "test": ((0.7654, 0.4004), 2, 4),
        "easy": ((0.8071, 0.3587), 7, 11),
        "medium": ((0.5154, 0.0254), 16, 17),
        "hard": ((0.3071, 0.0671), 33, 35),
    },
    "grid-hexagon-rows-spaced": {
        "test": ((0.9321, 0.6088), 1, 5),
        "easy": ((0.3487, 0.6921), 2, 27),
        "medium": ((0.3071, 0.1504), 4, 54),
        "hard": ((0.3071, 0.1504), 9, 111),
    },
    "grid-hexagon-rows-offset": {
        "test": ((0.7654, 0.2338), 1, 5),
        "easy": ((0.2238, 0.7754), 2, 22),
        "medium": ((0.1404, 0.0671), 2, 48),
        "hard": ((0.3487, 0.9004), 8, 92),
    },
    "grid-hexagon-scatter": {
        "test": ((0.7654, 0.1504), 1, 6),
        "easy": ((0.9738, 0.0254), 2, 23),
        "medium": ((0.1821, 0.8588), 4, 45),
        "hard": ((0.3904, 0.4004), 10, 90),
    },
    "grid-hexagon-columns-wide": {
        "test": ((0.8488, 0.9421), 1, 7),
        "easy": ((0.0988, 0.5254), 1, 23),
        "medium": ((0.0988, 0.2754), 4, 39),
        "hard": ((0.2238, 0.8171), 8, 79),
    },
    "grid-hexagon-chains": {
        "test": ((0.4321, 0.1087), 2, 4),
        "easy": ((0.3487, 0.4004), 7, 15),
        "medium": ((0.9321, 0.8588), 15, 30),
        "hard": ((0.8488, 0.5254), 30, 63),
    },
    "grid-hexagon-bands": {
        "test": ((0.0988, 0.3587), 1, 6),
        "easy": ((0.0988, 0.3587), 4, 12),
        "medium": ((0.0154, 0.1921), 9, 18),
        "hard": ((0.5571, 0.9838), 18, 40),
    },
    "grid-hexagon-sparse": {
        "test": ((0.9738, 0.6921), 1, 5),
        "easy": ((0.0154, 0.1504), 2, 25),
        "medium": ((0.3904, 0.9004), 3, 48),
        "hard": ((0.0154, 0.4837), 8, 99),
    },
    "grid-hexagon-weave": {
        "test": ((0.7654, 0.2338), 1, 4),
        "easy": ((0.1404, 0.4837), 3, 14),
        "medium": ((0.0154, 0.6088), 8, 24),
        "hard": ((0.0988, 0.5254), 17, 51),
    },
    "grid-hexagon-clusters": {
        "test": ((0.8904, 0.0671), 1, 4),
        "easy": ((0.8488, 0.1087), 4, 14),
        "medium": ((0.0154, 0.9004), 7, 25),
        "hard": ((0.8904, 0.8171), 13, 59),
    },
    "grid-hexagon-braid": {
        "test": ((0.4737, 0.9838), 2, 3),
        "easy": ((0.0571, 0.6504), 4, 16),
        "medium": ((0.0154, 0.9004), 7, 29),
        "hard": ((0.0571, 0.2338), 18, 53),
    },
}


def defines(folder, level):
    """The OpenSCAD settings of a level."""
    if level == "default":
        return []
    g, w = SIZES[level]
    u, v = LEVELS[folder][level][0]
    return [f"grid={g}", f"sheetwidth={w}", f"sheetheight={w}", f"shift=[{u},{v}]"]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pattern", nargs="?", default="", help="part of a folder's name (default: all)")
    ap.add_argument("--level", choices=["default", *SIZES], action="append", help="only this level")
    ap.add_argument("--list", action="store_true", help="only print the settings")
    a = ap.parse_args()
    for folder in sorted(os.listdir(os.path.join(ROOT, "patterns"))):
        if a.pattern not in folder:
            continue
        scad = glob.glob(os.path.join(ROOT, "patterns", folder, "*.scad"))[0]
        for level in a.level or LEVELS.get(folder, ()):
            if level != "default" and folder not in LEVELS:
                continue
            d = defines(folder, level)
            name = scad[:-5] + ("" if level == "default" else f"-{level}")
            print(folder, level, *(f"-D '{x}'" for x in d), flush=True)
            if not a.list:
                r = subprocess.run(["openscad", "-o", name + ".stl", "--export-format", "binstl",
                                    *(y for x in d for y in ("-D", x)), scad], capture_output=True, text=True)
                if r.returncode:
                    sys.exit(r.stderr)


if __name__ == "__main__":
    main()
