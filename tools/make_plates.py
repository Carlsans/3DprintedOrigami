#!/usr/bin/env python3
"""Print plates of modular units for a square bed.

    python3 tools/make_plates.py                 # every unit, 110 mm bed
    python3 tools/make_plates.py sonobe          # only folders containing "sonobe"
    python3 tools/make_plates.py --bed 120 --margin 5 --gap 3
    python3 tools/make_plates.py --bed 220 --margin 10 --most 16 --prefer more   # -plate220 files

For each unit variant (tools/modular_info.py), as many units as fit are
nested on the bed, and kept as close to its centre as possible: the edges of
a bed are where the size, the levelling and the adhesion are least certain.
  * Every unit stays at least --margin mm inside the bed (default 5).
  * Units are at least --gap mm apart (default 3).
  * Units are turned freely but never mirrored (a mirrored unit would not
    lock with the others).

The size: from the file's own size down, the most units that fit at each size
(tools/packing.py: periodic packings laid over the bed, then a raster nesting
that refills patches of the plate to fit more). The plate prints the most
paper; between plates within 3 % of that, --prefer bigger (default) takes the
fewest, biggest units, --prefer more the most units. At most --most units.
--size fixes the unit size instead (e.g. --only 120 --size 35).
The finished group is turned as a whole and centred on the bed.

Writes modular/<folder>/<file>-plate[-variant].scad (the unit file, included,
with the variant's settings and the unit positions), its STL, and a top view
<file>-plates.png of all the folder's plates. Other beds than 110 mm carry the
bed size in the names: <file>-plate220[-variant].scad, <file>-plates220.png.
"""
import argparse
import math
import os
import re
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import verify_creases as vc  # noqa: E402
from modular_info import MODULES  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


# ---------------------------------------------------------------- geometry
def rot(a):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return np.array([[c, -s], [s, c]])


def seg_dist(P, Q):
    """Smallest distance between the segments of closed polygons P and Q
    (0 if they cross)."""
    A, B = P, np.roll(P, -1, 0)
    C, D = Q, np.roll(Q, -1, 0)

    def pt_seg(X, S0, S1):        # points X (n,2) to segments (m,2): (n,m)
        d = S1 - S0
        L = (d * d).sum(1)
        t = np.clip(((X[:, None, :] - S0[None]) * d[None]).sum(2) / L[None], 0, 1)
        proj = S0[None] + t[..., None] * d[None]
        return np.linalg.norm(X[:, None, :] - proj, axis=2)

    dmin = min(pt_seg(A, C, D).min(), pt_seg(C, A, B).min())
    # proper crossings
    def orient(p, q, r):
        return (q[..., 0] - p[..., 0]) * (r[..., 1] - p[..., 1]) - (q[..., 1] - p[..., 1]) * (r[..., 0] - p[..., 0])
    a, b = A[:, None], B[:, None]
    c, d = C[None], D[None]
    o1, o2 = orient(a, b, c), orient(a, b, d)
    o3, o4 = orient(c, d, a), orient(c, d, b)
    if ((o1 * o2 < 0) & (o3 * o4 < 0)).any():
        return 0.0
    return float(dmin)


def inside(p, P):
    x, y = p
    c = False
    for (x1, y1), (x2, y2) in zip(P, np.roll(P, -1, 0)):
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
            c = not c
    return c


def clear(P, Q, gap):
    """True if polygons P and Q are at least gap apart (and neither holds the other)."""
    if (P.max(0) + gap < Q.min(0)).any() or (Q.max(0) + gap < P.min(0)).any():
        return True
    if seg_dist(P, Q) < gap:
        return False
    return not (inside(P[0], Q) or inside(Q[0], P))


def enclosing_circle(X):
    """Smallest circle holding the points X (Welzl, iterative)."""
    pts = [tuple(p) for p in np.random.default_rng(0).permutation(X)]

    def circle2(a, b):
        c = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        return c, math.dist(a, c)

    def circle3(a, b, c):
        ax, ay = a
        bx, by = b
        cx, cy = c
        d = 2 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
        if abs(d) < 1e-12:
            return max((circle2(p, q) for p, q in ((a, b), (a, c), (b, c))), key=lambda t: t[1])
        ux = ((ax * ax + ay * ay) * (by - cy) + (bx * bx + by * by) * (cy - ay) + (cx * cx + cy * cy) * (ay - by)) / d
        uy = ((ax * ax + ay * ay) * (cx - bx) + (bx * bx + by * by) * (ax - cx) + (cx * cx + cy * cy) * (bx - ax)) / d
        return (ux, uy), math.dist((ux, uy), a)

    def has(circ, p):
        return math.dist(circ[0], p) <= circ[1] + 1e-9

    circ = (pts[0], 0.0)
    for i, p in enumerate(pts):
        if has(circ, p):
            continue
        circ = (p, 0.0)
        for j, q in enumerate(pts[:i]):
            if has(circ, q):
                continue
            circ = circle2(p, q)
            for r in pts[:j]:
                if not has(circ, r):
                    circ = circle3(p, q, r)
    return np.array(circ[0]), circ[1]


# ------------------------------------------------------------------ search
def place(local, x, y, a):
    return local @ rot(a).T + [x, y]


def fit(polys, bed, margin):
    """Turn the whole group and centre it on the bed so that its farthest point
    is as close to the bed centre as possible while it stays inside the bed's
    margin. Returns (radius, angle, shift) or None."""
    X = np.vstack(polys)
    best = None
    for psi in np.arange(0, 180, 1.0):
        Y = X @ rot(psi).T
        lo, hi = Y.min(0), Y.max(0)
        room = bed - 2 * margin
        if (hi - lo > room + 1e-9).any():
            continue
        c, r = enclosing_circle(Y)
        # centre the enclosing circle on the bed, moved as little as needed to fit
        mid = np.array([bed / 2, bed / 2])
        shift = mid - c
        shift = np.clip(shift, margin - lo, bed - margin - hi)
        rad = float(np.linalg.norm(Y + shift - mid, axis=1).max())
        if best is None or rad < best[0] - (0.5 if best[1] == 0 else 1e-9):
            best = (rad, psi, shift)
    return best


def symmetry(local):
    """The smallest turn (90, 180 or 360 degrees) that maps the outline onto itself."""
    c = local.mean(0)
    for turn in (90, 180):
        Q = (local - c) @ rot(turn).T + c
        if all(np.linalg.norm(local - q, axis=1).min() < 1e-6 for q in Q):
            return turn
    return 360

def finish(cand, bed, margin):
    best = None
    for placed, polys in cand:
        f = fit(polys, bed, margin)
        if f is None:
            continue
        rad, psi, shift = f
        if best is None or rad < best[0]:
            R = rot(psi)
            out = []
            for x, y, a in placed:
                q = R @ [x, y] + shift
                out.append((float(q[0]), float(q[1]), float((a + psi) % 360)))
            best = (rad, out, [P @ R.T + shift for P in polys])
    return best


# -------------------------------------------------------------------- main
def stl_ok(path):
    """Every edge of the (ASCII) STL is shared by exactly two triangles."""
    import collections
    import re
    v = re.findall(r"vertex\s+(\S+)\s+(\S+)\s+(\S+)", open(path).read())
    E = collections.Counter()
    for k in range(0, len(v), 3):
        t = v[k:k + 3]
        for i in range(3):
            a, b = t[i], t[(i + 1) % 3]
            E[(min(a, b), max(a, b))] += 1
    return all(c == 2 for c in E.values())


def export_units(path, stl, placed):
    """Write the plate's STL as one body per unit. OpenSCAD 2021's STL export
    can leave a few edges shared by four triangles (the solid itself is fine);
    whether it does depends on a unit's exact position, so each unit is moved
    by a hundredth of a millimetre or two until its own export is clean.
    Returns the placements used."""
    bodies, used = [], []
    tmp = stl + ".part.stl"
    shifts = [(0, 0)] + [(dx, dy) for r in (0.01, 0.02, 0.03) for dx in (-r, 0, r) for dy in (-r, 0, r)
                         if (dx, dy) != (0, 0)]
    for x, y, a in placed:
        for dx, dy in shifts:
            q = (round(x + dx, 2), round(y + dy, 2), a)
            r = subprocess.run(["openscad", "-o", tmp, "-D", f"placements=[[{q[0]:.2f},{q[1]:.2f},{q[2]:.1f}]]",
                                path], capture_output=True, text=True)
            if r.returncode != 0:
                raise SystemExit(r.stderr)
            if stl_ok(tmp):
                break
        else:
            raise SystemExit(f"{stl}: a unit at {x:.2f}, {y:.2f} exports with non-manifold edges")
        used.append(q)
        lines = open(tmp).read().splitlines()
        bodies += [ln for ln in lines if not ln.strip().startswith(("solid", "endsolid"))]
    os.remove(tmp)
    open(stl, "w").write("solid plate\n" + "\n".join(bodies) + "\nendsolid plate\n")
    return used


def outline_of(scad, defines):
    sheet, _, _ = vc.run_openscad(scad, defines)
    W, H = sheet["w"], sheet["h"]
    out = sheet.get("outline") or [(0, 0), (W, 0), (W, H), (0, H)]
    return np.array(out, float) - [W / 2, H / 2], sheet


def plate_name(scad_base, variant, tag=""):
    return f"{scad_base}-plate{tag}-{variant}" if variant else f"{scad_base}-plate{tag}"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folders", nargs="*")
    ap.add_argument("--bed", type=float, default=110.0)
    ap.add_argument("--margin", type=float, default=5.0)
    ap.add_argument("--gap", type=float, default=3.0)
    ap.add_argument("--most", type=int, default=6, help="most units per plate to try")
    ap.add_argument("--only", default="", help="comma-separated variants to make (default: all)")
    ap.add_argument("--views-only", action="store_true", help="only redraw the top views from the plate files")
    ap.add_argument("--prefer", choices=["bigger", "more"], default="bigger",
                    help="between plates within 3 %% of the most paper: fewer, bigger units or more units")
    ap.add_argument("--size", type=float, help="unit size (side or edge, mm) instead of the scan")
    ap.add_argument("--iters", type=int, default=80, help="refills of the layout search per size")
    args = ap.parse_args()
    # the 110 mm plates keep plain names; other beds carry the bed size: -plate220
    tag = "" if args.bed == 110 else f"{args.bed:g}"
    # smallest unit worth folding (the size parameter of each file)
    args.smallest = {"side": 40.0, "edge": 20.0}
    import packing
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon, Rectangle

    for folder, M in MODULES.items():
        if args.folders and not any(a in folder for a in args.folders):
            continue
        scad = os.path.join(ROOT, "modular", folder, M["scad"])
        base = M["scad"][:-5]
        for variant, defines in M["variants"]:
            if args.views_only or (args.only and variant not in args.only.split(",")):
                continue
            local, sheet = outline_of(scad, defines)
            size_key = "side" if "side" in sheet["params"] else "edge"
            size0 = sheet["params"][size_key]
            # the most units at each size, from the file's size down (tools/packing.py)
            log = lambda m: print(f"  {variant or 'default'}: {m}", flush=True)
            tried = {}

            def count_at(size):
                if size not in tried:
                    n, pl = packing.nest_most(local * (size / size0), args.bed, args.margin, args.gap,
                                              most=args.most, iters=args.iters)
                    tried[size] = (n, pl)
                    log(f"{size_key} {size:g} mm: {n} per plate")
                return tried[size]

            size, paper = size0, 0.0
            if args.size:
                count_at(args.size)
            while not args.size and size >= args.smallest[size_key]:
                if args.most * size ** 2 < 0.97 * paper:
                    break                    # even a full plate of this size prints less
                n, _ = count_at(size)
                paper = max(paper, n * size ** 2)
                if n >= args.most:
                    break
                size -= 1.0
            # where the count goes up between two sizes, try the half millimetre between
            for sz in sorted(tried, reverse=True) if not args.size else ():
                lower = sz - 1.0
                if lower in tried and tried[lower][0] > tried[sz][0]:
                    count_at(sz - 0.5)
            options = [(n * sz ** 2, n, sz) for sz, (n, _) in tried.items() if n > 0]
            if not options:
                print(f"{folder} {variant}: no layout with units of a foldable size")
                continue
            top = max(o[0] for o in options)        # within 3 % of the most paper:
            near = [o for o in options if o[0] >= 0.97 * top]
            if args.prefer == "more":                # the most units (then the biggest)
                _, n, size = max(near, key=lambda t: (t[1], t[2]))
            else:                                    # the fewest, biggest units
                _, n, size = min(near, key=lambda t: (t[1], -t[2]))
            placed = tried[size][1]
            unit_polys = [place(local * (size / size0), *p) for p in placed]
            r = finish([([(x - args.bed / 2, y - args.bed / 2, a) for x, y, a in placed],
                         [P - args.bed / 2 for P in unit_polys])], args.bed, args.margin)
            best = (n, r)
            defines = list(defines) + [f"{size_key}={size:g}"]
            n, (rad, placed, _) = best
            name = plate_name(base, variant, tag)
            pl = ", ".join(f"[{x:.2f}, {y:.2f}, {a:.1f}]" for x, y, a in placed)
            text = (f"// Plate for a {args.bed:g} mm square bed: {n} unit{'s' if n > 1 else ''}"
                    f"{' (' + ', '.join(defines) + ')' if defines else ''}, kept {args.margin:g} mm\n"
                    f"// inside the bed and {args.gap:g} mm apart, as close to the centre as they go (every\n"
                    f"// part within {rad:.1f} mm of it). Made by tools/make_plates.py; the bed's corner is at [0, 0].\n"
                    f"include <{M['scad']}>\n"
                    + "".join(f"{d.split('=')[0].strip()} = {d.split('=')[1].strip()};\n" for d in defines)
                    + f"placements = [{pl}];\n")
            path = os.path.join(ROOT, "modular", folder, name + ".scad")
            stl = path[:-5] + ".stl"
            for attempt in range(5):
                open(path, "w").write(text)
                r = subprocess.run(["openscad", "-o", stl, path], capture_output=True, text=True)
                if r.returncode != 0:
                    raise SystemExit(r.stderr)
                if stl_ok(stl):
                    break
                # OpenSCAD's STL export can leave an edge shared by four triangles
                # (the solid itself is fine); moving the units a hair avoids it
                placed = [(x, y - 0.01, a) for x, y, a in placed]
                pl = ", ".join(f"[{x:.2f}, {y:.2f}, {a:.1f}]" for x, y, a in placed)
                text = text[:text.index("placements = [")] + f"placements = [{pl}];\n"
            else:
                # still not clean: export every unit on its own and join the (disjoint) bodies
                placed = export_units(path, stl, placed)
                pl = ", ".join(f"[{x:.2f}, {y:.2f}, {a:.1f}]" for x, y, a in placed)
                text = text[:text.index("placements = [")] + f"placements = [{pl}];\n"
                open(path, "w").write(text)
                if not stl_ok(stl):
                    raise SystemExit(f"{stl}: the STL has non-manifold edges")
            print(f"{folder} {variant or 'default'}: {n} per plate, within {rad:.1f} mm of the centre "
                  f"-> {os.path.relpath(stl, ROOT)}", flush=True)
        # top views, of every plate of this bed on disk
        results = []
        for variant, defines in M["variants"]:
            path = os.path.join(ROOT, "modular", folder, plate_name(base, variant, tag) + ".scad")
            if not os.path.exists(path):
                continue
            txt = open(path).read()
            local, sheet = outline_of(scad, defines)
            size_key = "side" if "side" in sheet["params"] else "edge"
            size0 = sheet["params"][size_key]
            size = float(re.search(rf"^{size_key} = ([\d.]+);", txt, re.M).group(1))
            placed = eval(re.search(r"^placements = (\[.*\]);", txt, re.M).group(1))
            polys = [place(local * (size / size0), x, y, a) for x, y, a in placed]
            rad = max(np.linalg.norm(P - args.bed / 2, axis=1).max() for P in polys)
            results.append((variant, len(placed), rad, polys, size_key, size))
        if results:
            k = len(results)
            fig, axs = plt.subplots(1, k, figsize=(2.6 * k, 2.9))
            axs = np.atleast_1d(axs)
            for ax, (variant, n, rad, polys, size_key, size) in zip(axs, results):
                ax.add_patch(Rectangle((0, 0), args.bed, args.bed, fill=False, lw=1.2))
                ax.add_patch(Rectangle((args.margin, args.margin), args.bed - 2 * args.margin,
                                       args.bed - 2 * args.margin, fill=False, lw=0.6, ls=(0, (3, 2)),
                                       edgecolor="0.5"))
                ax.add_patch(plt.Circle((args.bed / 2, args.bed / 2), rad, fill=False, lw=0.6, ls=":",
                                        edgecolor="0.4"))
                for P in polys:
                    ax.add_patch(Polygon(P, closed=True, facecolor="0.85", edgecolor="black", lw=0.8))
                ax.plot([args.bed / 2], [args.bed / 2], "+", color="black", ms=6)
                ax.set_xlim(-2, args.bed + 2)
                ax.set_ylim(-2, args.bed + 2)
                ax.set_aspect("equal")
                ax.axis("off")
                ax.set_title(f"{plate_name(base, variant, tag)}\n{n} units, {size_key} {size:g} mm", fontsize=8)
            fig.tight_layout()
            fig.savefig(os.path.join(ROOT, "modular", folder, f"{base}-plates{tag}.png"), dpi=110)
            plt.close(fig)


if __name__ == "__main__":
    main()
