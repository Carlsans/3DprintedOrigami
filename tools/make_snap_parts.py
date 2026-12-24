#!/usr/bin/env python3
"""STL files of the snap pieces, and print plates for a 220 mm bed (200 mm used).

    python3 tools/make_snap_parts.py               # everything
    python3 tools/make_snap_parts.py snap-tiles    # one folder

Plates hold one kind of piece each, turned but never mirrored, 3 mm apart
(tools/packing.py). Written: <file>-<piece>.stl, <file>-plate220-<piece>.scad and
.stl, and <file>-plates220.png, a top view.
"""
import os
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_plates as mp  # noqa: E402
import packing  # noqa: E402
import verify_creases as vc  # noqa: E402

ROOT = mp.ROOT
BED, MARGIN, GAP = 220.0, 10.0, 3.0
SNAP = {
    "snap-tiles": ("snaptiles.scad", [("triangle", 3), ("square", 4), ("pentagon", 5), ("hexagon", 6)]),
    "snap-pyramids": ("snappyramids.scad", [("3", 3), ("4", 4), ("5", 5)]),
    "clip-tiles": ("cliptiles.scad", [("triangle", 3), ("square", 4), ("pentagon", 5), ("hexagon", 6), ("clip", 0)]),
    "covered-tiles": ("coveredtiles.scad", [(n + c, s) for c in ("", "-cover") for n, s in (("triangle", 3), ("square", 4), ("pentagon", 5), ("hexagon", 6))]),
}
TEST = ("snap-tiles", "covered-tiles")          # with a test piece: sides = 0


def export(scad, stl, *defines):
    cmd = ["openscad", "-q", "-o", stl] + [x for d in defines for x in ("-D", d)] + [scad]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(r.stderr)


def piece(job):
    """One piece: its STL, its plate; returns what to draw."""
    folder, name, sides = job
    base = SNAP[folder][0]
    d = os.path.join(ROOT, "modular", folder)
    scad, stem = os.path.join(d, base), base[:-5]
    defs = [f"sides={sides}"] + ["cover=true"] * name.endswith("-cover")
    export(scad, os.path.join(d, f"{stem}-{name}.stl"), *defs)
    sheet, _, _ = vc.run_openscad(scad, defs)
    p = sheet["params"]
    local = np.array(sheet["outline"]) + [p["ox"], p["oy"]]          # in the piece's own coordinates
    if sides == 0:                                                   # clips: rows are enough
        step = np.ptp(local, axis=0) + GAP
        k = ((BED - 2 * MARGIN + GAP) // step).astype(int)
        placed = [(BED / 2 + (i - (k[0] - 1) / 2) * step[0], BED / 2 + (j - (k[1] - 1) / 2) * step[1], 0) for i in range(k[0]) for j in range(k[1])]
    else:
        placed = packing.most_units(local, BED, MARGIN, GAP)[-1]
    n = len(placed)
    plate = os.path.join(d, f"{stem}-plate220-{name}")
    placed = [(round(float(x), 2), round(float(y), 2), round(float(a) % 360, 1)) for x, y, a in placed]
    polys = [mp.place(local, *q) for q in placed]
    X = np.vstack(polys)
    assert X.min() >= MARGIN - 0.05 and X.max() <= BED - MARGIN + 0.05, name
    assert all(mp.clear(a, b, GAP - 0.05) for i, a in enumerate(polys) for b in polys[i + 1:]), name
    with open(plate + ".scad", "w") as f:
        f.write(f"// Plate for a {BED:g} mm square bed, {MARGIN:g} mm kept free all round: {n} pieces, {GAP:g} mm apart.\n"
                f"// Made by tools/make_snap_parts.py; the bed's corner is at [0, 0].\n"
                f"include <{base}>\n" + "".join(f"{x.replace('=', ' = ')};\n" for x in defs) + "placements = ["
                + ", ".join(f"[{x:.2f}, {y:.2f}, {a:.1f}]" for x, y, a in placed) + "];\n")
    placed = mp.export_units(plate + ".scad", plate + ".stl", placed)
    for s in (f"{stem}-{name}.stl", os.path.basename(plate) + ".stl"):
        if not mp.stl_ok(os.path.join(d, s)):
            raise SystemExit(f"{s}: edges not shared by exactly two triangles")
    print(f"{folder} {name}: {n} on the plate", flush=True)
    return folder, name, n, polys


def draw(folder, drawn):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon, Rectangle
    fig, ax = plt.subplots(1, len(drawn), figsize=(3.2 * len(drawn), 3.5))
    for x, (_, name, n, polys) in zip(ax, drawn):
        x.add_patch(Rectangle((0, 0), BED, BED, fc="#f4f4f4", ec="#888"))
        x.add_patch(Rectangle((MARGIN, MARGIN), BED - 2 * MARGIN, BED - 2 * MARGIN, fc="none", ec="#bbb", ls="--"))
        for P in polys:
            x.add_patch(Polygon(P, fc="#9cc3e6", ec="#245", lw=0.7))
        x.set_xlim(-3, BED + 3); x.set_ylim(-3, BED + 3); x.set_aspect("equal"); x.axis("off")
        x.set_title(f"{name}: {n}", fontsize=11)
    fig.tight_layout()
    fig.savefig(os.path.join(ROOT, "modular", folder, SNAP[folder][0][:-5] + "-plates220.png"), dpi=90)


def main():
    import argparse
    from multiprocessing import Pool
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folders", nargs="*", choices=[[], *SNAP], default=[])
    ap.add_argument("--jobs", type=int, default=2, help="pieces worked on at the same time (a minute or more each)")
    a = ap.parse_args()
    folders = a.folders or list(SNAP)
    for f in [f for f in folders if f in TEST]:
        scad = os.path.join(ROOT, "modular", f, SNAP[f][0])
        export(scad, scad[:-5] + "-test.stl", "sides=0")
        assert mp.stl_ok(scad[:-5] + "-test.stl")
    with Pool(a.jobs) as pool:
        done = pool.map(piece, [(f, *q) for f in folders for q in SNAP[f][1]], chunksize=1)
    for f in folders:
        draw(f, [r for r in done if r[0] == f])


if __name__ == "__main__":
    main()
