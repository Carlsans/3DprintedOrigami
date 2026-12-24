#!/usr/bin/env python3
"""The thicker version of the STL files: a 0.3 mm smooth layer and a 0.2 mm
grooved layer (0.5 mm in all, 0.3 mm hinges) instead of 0.2 + 0.2 mm.

    python3 tools/make_thick.py                # every pattern and snap piece
    python3 tools/make_thick.py slats          # only files whose path contains "slats"
    python3 tools/make_thick.py --check miura  # compare with OpenSCAD's own export

<name>.stl gives <name>-thick.stl. The sheet's outline and creases are the same,
so only the heights move: 0.2 to 0.3 mm and 0.4 to 0.5 mm. That is what
sheetthickness = 0.5 and creasethickness = 0.3 make in the .scad file, without
rendering it again. The Sonobe and pyramid units are left out: their pockets are
already tight at 0.4 mm.
"""
import argparse
import glob
import os
import re
import subprocess
import sys
import tempfile

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HEIGHTS = ((0.0, 0.0), (0.2, 0.3), (0.4, 0.5))
KIND = np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
FOLDERS = ("patterns/*", "modular/snap-tiles", "modular/snap-pyramids", "modular/clip-tiles", "modular/covered-tiles")


def read(path):
    """The triangles of an STL file, binary or text: (n, 3, 3)."""
    data = open(path, "rb").read()
    if len(data) >= 84 and len(data) == 84 + 50 * int.from_bytes(data[80:84], "little"):
        return np.frombuffer(data, KIND, offset=84)["v"].astype(float)
    v = re.findall(rb"vertex\s+(\S+)\s+(\S+)\s+(\S+)", data)
    return np.array(v, dtype=float).reshape(-1, 3, 3)


def write(path, T):
    out = np.zeros(len(T), KIND)
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    out["n"] = n / np.maximum(np.linalg.norm(n, axis=1), 1e-30)[:, None]
    out["v"] = T
    with open(path, "wb") as f:
        f.write(b"3D printed origami, 0.3 + 0.2 mm".ljust(80) + len(T).to_bytes(4, "little") + out.tobytes())


def thicker(T, name=""):
    z, new = T[..., 2], np.full(T.shape[:2], np.nan)
    for a, b in HEIGHTS:
        new[np.abs(z - a) < 1e-4] = b
    if np.isnan(new).any():
        raise SystemExit(f"{name}: not a 0.2 + 0.2 mm sheet (heights {sorted(set(z.round(4).ravel()))[:6]})")
    T = T.copy()
    T[..., 2] = new
    return T


def volume(T):
    return np.einsum("ij,ij->", T[:, 0], np.cross(T[:, 1], T[:, 2])) / 6


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("only", nargs="?", default="", help="part of a path")
    ap.add_argument("--check", action="store_true", help="also export the default sheets with OpenSCAD at 0.5 / 0.3 mm and compare")
    a = ap.parse_args()
    files = sorted(f for d in FOLDERS for f in glob.glob(os.path.join(ROOT, d, "*.stl"))
                   if a.only in os.path.relpath(f, ROOT) and not f.endswith("-thick.stl"))
    for f in files:
        T = thicker(read(f), os.path.basename(f))
        write(f[:-4] + "-thick.stl", T)
        if a.check and os.path.exists(f[:-4] + ".scad"):
            with tempfile.TemporaryDirectory() as d:
                o = os.path.join(d, "o.stl")
                subprocess.run(["openscad", "-o", o, "--export-format", "binstl", "-D", "sheetthickness=0.5", "-D", "creasethickness=0.3",
                                f[:-4] + ".scad"], check=True, capture_output=True)
                R = read(o)
            box = np.abs(np.r_[T.min((0, 1)) - R.min((0, 1)), T.max((0, 1)) - R.max((0, 1))]).max()
            same = box < 1e-3 and abs(volume(T) / volume(R) - 1) < 1e-4
            print(f"{'same' if same else 'DIFFERENT'}  {os.path.basename(f)}: {volume(T):.1f} mm3, OpenSCAD {volume(R):.1f} mm3")
            if not same:
                sys.exit(1)
    print(f"{len(files)} files made thicker")


if __name__ == "__main__":
    main()
