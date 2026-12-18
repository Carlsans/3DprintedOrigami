#!/usr/bin/env python3
"""Print plates of modular units for a small square bed.

    python3 tools/make_plates.py                 # every unit, 110 mm bed
    python3 tools/make_plates.py sonobe          # only folders containing "sonobe"
    python3 tools/make_plates.py --bed 120 --margin 5 --gap 3
    python3 tools/make_plates.py --bed 220 --margin 10 --most 16   # -plate220 files

For each unit variant (tools/modular_info.py), as many units as fit are
nested on the bed, and kept as close to its centre as possible: the edges of
a bed are where the size, the levelling and the adhesion are least certain.
  * Every unit stays at least --margin mm inside the bed (default 5).
  * Units are at least --gap mm apart (default 3).
  * Among the layouts with the most units, the one whose farthest point is
    closest to the bed centre wins.

The search: units are added one at a time, each tried at many angles and slid
in towards the group from many directions until it nearly touches; the best
few partial layouts are kept at each step (a beam search). The finished group
is then turned as a whole and centred on the bed.

Writes modular/<folder>/<file>-plate[-variant].scad (the unit file, included,
with the variant's settings and the unit positions), its STL, and a top view
<file>-plates.png of all the folder's plates.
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


def slide(local, group, a, phi, gap, centre):
    """Bring a unit turned by a in from direction phi towards centre until it
    is gap away from the group; returns its position or None."""
    u = np.array([math.cos(math.radians(phi)), math.sin(math.radians(phi))])
    shape = local @ rot(a).T
    reach = max(np.linalg.norm(G - centre, axis=1).max() for G in group)
    far = reach + np.linalg.norm(shape, axis=1).max() + gap + 1
    ok = lambda t: all(clear(shape + centre + u * t, G, gap) for G in group)
    t_free, t = far, far
    step = 6.0
    while t > -far:
        t -= step
        if not ok(t):
            break
        t_free = t
    else:
        return centre + u * t_free
    lo, hi = t, t_free          # lo collides, hi is free
    for _ in range(12):
        mid = (lo + hi) / 2
        if ok(mid):
            hi = mid
        else:
            lo = mid
    return centre + u * hi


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


def square_needed(polys, step=3.0):
    """Side of the smallest square (any rotation) holding the group, plus a
    little of its spread so that, of equal squares, the rounder group wins."""
    X = np.vstack(polys)
    best = min((np.ptp(X @ rot(psi).T, 0)).max() for psi in np.arange(0, 90, step))
    return best + 1e-3 * float(np.linalg.norm(X - X.mean(0), axis=1).max())


def polish(local, placed, gap, rounds=400, seed=0):
    """Small random moves of single units that shrink the square the group
    needs, keeping the gaps: tidies the coarse layout of the search."""
    rng = np.random.default_rng(seed)
    placed = [list(p) for p in placed]
    polys = [place(local, *p) for p in placed]
    score = square_needed(polys)
    step, astep = 2.0, 4.0
    for it in range(rounds):
        k = int(rng.integers(len(placed)))
        c = np.vstack(polys).mean(0)
        x, y, a = placed[k]
        to_c = c - [x, y]
        d = np.linalg.norm(to_c)
        move = rng.normal(0, step, 2) + (to_c / d * step * 0.5 if d > 1e-9 else 0)
        cand = [x + move[0], y + move[1], a + (rng.normal(0, astep) if rng.random() < 0.5 else 0.0)]
        P = place(local, *cand)
        if not all(clear(P, Q, gap) for j, Q in enumerate(polys) if j != k):
            continue
        trial = polys[:k] + [P] + polys[k + 1:]
        sc = square_needed(trial)
        if sc < score - 1e-6:
            placed[k], polys, score = cand, trial, sc
        if it % 100 == 99:
            step, astep = step * 0.6, astep * 0.6
    # snap angles that ended near a multiple of 15 degrees, if that still fits
    for k in range(len(placed)):
        a = placed[k][2]
        snap = round(a / 15) * 15
        if abs(a - snap) < 2.5:
            P = place(local, placed[k][0], placed[k][1], snap)
            if all(clear(P, Q, gap) for j, Q in enumerate(polys) if j != k):
                trial = polys[:k] + [P] + polys[k + 1:]
                if square_needed(trial) < score + 0.3:
                    placed[k][2] = snap
                    polys, score = trial, square_needed(trial)
    return [tuple(p) for p in placed], polys


def symmetry(local):
    """The smallest turn (90, 180 or 360 degrees) that maps the outline onto itself."""
    c = local.mean(0)
    for turn in (90, 180):
        Q = (local - c) @ rot(turn).T + c
        if all(np.linalg.norm(local - q, axis=1).min() < 1e-6 for q in Q):
            return turn
    return 360

def min_shift(A, B, u, gap):
    """Bring the polygons B in along direction u (from far, on the +u side)
    until they are gap away from A: the shift t of B + t*u."""
    X = np.vstack(A + B)
    far = 2 * np.ptp(X, 0).max() + gap + 1
    ok = lambda t: all(clear(Q + u * t, P, gap) for Q in B for P in A)
    t_free, t = far, far
    while t > -far:
        t -= 3.0
        if not ok(t):
            break
        t_free = t
    lo, hi = t, t_free
    for _ in range(14):
        mid = (lo + hi) / 2
        if ok(mid):
            hi = mid
        else:
            lo = mid
    return hi


def edge_dirs(P):
    out = []
    for p, q in zip(P, np.roll(P, -1, 0)):
        a = math.degrees(math.atan2(q[1] - p[1], q[0] - p[0])) % 180
        if all(min(abs(a - b), 180 - abs(a - b)) > 1 for b in out):
            out.append(a)
    for a in (0.0, 90.0):
        if all(min(abs(a - b), 180 - abs(a - b)) > 1 for b in out):
            out.append(a)
    return out


def lattice(local, n, gap):
    """Layouts in rows: a motif (one unit, or two nested units) repeated along
    two directions of the unit's own edges. Returns [(square, placed, polys)]."""
    sym = symmetry(local)
    motifs = [[(0.0, 0.0, 0.0)]]
    for rel in (180.0, 90.0):
        if rel % sym == 0:
            continue
        pairs = []
        for phi in np.arange(0, 360, 30):
            u = np.array([math.cos(math.radians(phi)), math.sin(math.radians(phi))])
            t = min_shift([place(local, 0, 0, 0)], [place(local, 0, 0, rel)], u, gap)
            pl = [(0.0, 0.0, 0.0), (float(u[0] * t), float(u[1] * t), rel)]
            pairs.append((square_needed([place(local, *p) for p in pl]), pl))
        pairs.sort(key=lambda t: t[0])
        motifs += [pl for _, pl in pairs[:2]]
    dirs = edge_dirs(local)
    out = []
    for motif in motifs:
        m = len(motif)
        mp_ = [place(local, *p) for p in motif]
        for d1 in dirs:
            u1 = np.array([math.cos(math.radians(d1)), math.sin(math.radians(d1))])
            t1 = min_shift(mp_, mp_, u1, gap)
            for c in range(1, -(-n // m) + 1):
                row = [(x + u1[0] * t1 * i, y + u1[1] * t1 * i, a) for i in range(c) for x, y, a in motif]
                rp = [place(local, *p) for p in row]
                rows = -(-n // len(row))
                for d2 in dirs + [d1 + 90.0]:
                    if rows > 1 and min(abs(d2 - d1) % 180, 180 - abs(d2 - d1) % 180) < 1:
                        continue
                    u2 = np.array([math.cos(math.radians(d2)), math.sin(math.radians(d2))])
                    t2 = min_shift(rp, rp, u2, gap) if rows > 1 else 0.0
                    allp = [(x + u2[0] * t2 * j, y + u2[1] * t2 * j, a) for j in range(rows) for x, y, a in row]
                    # keep the n units nearest the middle of the block
                    pts = np.array([[x, y] for x, y, _ in allp])
                    mid = pts.mean(0)
                    order = np.argsort(np.linalg.norm(pts - mid, axis=1), kind="stable")[:n]
                    pl = [allp[k] for k in sorted(order)]
                    polys = [place(local, *p) for p in pl]
                    if all(clear(polys[i], polys[j], gap - 1e-6) for i in range(n) for j in range(i + 1, n)):
                        out.append((square_needed(polys), pl, polys))
                    if rows == 1:
                        break
    out.sort(key=lambda t: t[0])
    return out


def nest(local, n, bed, margin, gap, beam=4, angle_step=10, dir_step=12, free=None):
    """Best layout of n copies of polygon local: (radius, [(x, y, angle)], polys)
    or None. Layouts in rows first; the free search too when free is True (by
    default only if no row layout fits)."""
    if n > 1:
        rows = lattice(local, n, gap)
        cand = [polish(local, pl, gap, rounds=150) for _, pl, _ in rows[:3]]
        best = finish(cand, bed, margin)
        if best is not None and not free:
            return best
    else:
        best = None
    free_best = nest_free(local, n, bed, margin, gap, beam, angle_step, dir_step)
    if free_best is not None and (best is None or free_best[0] < best[0]):
        return free_best
    return best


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


def nest_free(local, n, bed, margin, gap, beam=4, angle_step=10, dir_step=12):
    """The free search: units added one at a time."""
    angles0 = np.arange(0, 180, angle_step)
    layouts = [([(0.0, 0.0, float(a))], [place(local, 0, 0, a)]) for a in angles0]
    # with one unit, only the final fit matters
    if n == 1:
        cand = layouts
    else:
        # keep a few first angles (the shape's own symmetry makes many alike)
        layouts = layouts[:: max(1, len(layouts) // 6)]
        for k in range(1, n):
            cand = []
            for placed, polys in layouts:
                centre, _ = enclosing_circle(np.vstack(polys))
                for a in np.arange(0, symmetry(local), angle_step):
                    for phi in np.arange(0, 360, dir_step):
                        p = slide(local, polys, a, phi, gap, centre)
                        if p is None:
                            continue
                        P = place(local, p[0], p[1], a)
                        cand.append((square_needed(polys + [P]), placed + [(p[0], p[1], float(a))], polys + [P]))
            cand.sort(key=lambda t: t[0])
            # drop near-duplicates, keep the best few
            kept = []
            for r, pl, po in cand:
                if all(abs(r - r2) > 0.02 for r2, _, _ in kept):
                    kept.append((r, pl, po))
                if len(kept) >= beam * 3:
                    break
            layouts = [(pl, po) for _, pl, po in kept]
            if not layouts:
                return None
        cand = layouts
    if n > 1:
        cand = [polish(local, pl, gap) for pl, _ in cand[:4]]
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


def max_scale(polys, room):
    """How much the group could grow (as a whole) and still fit room x room."""
    X = np.vstack(polys)
    best = 0.0
    for psi in np.arange(0, 180, 1.0):
        Y = X @ rot(psi).T
        best = max(best, room / (Y.max(0) - Y.min(0)).max())
    return best


def biggest(local0, size0, n, bed, margin, gap, quick=True):
    # (the outline scales with the size parameter: the sheet's outline is drawn from it)
    """The largest unit size (the file's size parameter) at which n units fit."""
    room = bed - 2 * margin
    s = size0 * room / (np.ptp(local0, 0).max() * math.sqrt(n))      # a first guess
    for _ in range(6):
        local = local0 * (s / size0)
        rows = lattice(local, n, gap)
        f = max(max_scale(polish(local, pl, gap, rounds=150)[1], room) for _, pl, _ in rows[:3]) if rows else 0.5
        s_new = s * (1 + (f - 1) * 0.9)          # the gap doesn't grow with the units: approach slowly
        if abs(s_new - s) < 0.002 * s:
            break
        s = s_new
    return s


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
    args = ap.parse_args()
    # the 110 mm plates keep plain names; other beds carry the bed size: -plate220
    tag = "" if args.bed == 110 else f"{args.bed:g}"
    # smallest unit worth folding (the size parameter of each file)
    args.smallest = {"side": 40.0, "edge": 20.0}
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
            room = args.bed - 2 * args.margin
            # the largest size for 1..max units; keep the count that prints the most paper
            options = []
            for n in range(1, args.most + 1):
                s_n = biggest(local, size0, n, args.bed, args.margin, args.gap) if n > 1 else \
                    size0 * max_scale([local], room)
                print(f"  {variant or 'default'}: {n} per plate up to {size_key} = {s_n:.1f} mm", flush=True)
                if s_n < args.smallest[size_key]:
                    break
                options.append((n * min(s_n, size0) ** 2, n, s_n))
            if not options:
                print(f"{folder} {variant}: no layout with units of a foldable size")
                continue
            most = max(o[0] for o in options)        # within 3 %, fewer (bigger) units win
            _, n, s_n = min((o for o in options if o[0] >= 0.97 * most), key=lambda t: t[1])
            size = math.floor(min(s_n * 0.997, size0) * 2) / 2      # a little slack, to the half mm
            best = None
            while best is None and size >= args.smallest[size_key]:
                r = nest(local * (size / size0), n, args.bed, args.margin, args.gap)
                if r is None:
                    size -= 0.5
                else:
                    best = (n, r)
            if best is None:
                print(f"{folder} {variant}: final layout failed")
                continue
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
