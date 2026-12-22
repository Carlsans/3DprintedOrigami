#!/usr/bin/env python3
"""Twist tessellations on a triangle grid, folded the Happy Folding way.

    python3 tools/gridtwist.py 2,0 0,2 0,0 --chi 60,30      # the 3.6.3.6 tiling: list solutions
    python3 tools/gridtwist.py 2,0 0,2 0,0 --chi 60,30 --pick 0 --mv 1 --scad patterns/x/x.scad
    python3 tools/gridtwist.py --shift patterns/x/x.scad --grid 8 --sheet 150 150

The building blocks are the ones of Sara Adams' "Origami Tessellation Basics"
videos (happyfolding.com), on a precreased triangle grid:
  * a pleat is two neighbouring grid lines, a mountain and a valley: it is one
    grid spacing wide and runs along the grid;
  * a hexagon twist is where three pleats cross (six arms): its hexagon has
    sides of one grid unit, on grid lines, and the pleats leave its sides at 60
    degrees;
  * a triangle twist is where three pleats meet (three arms), squashed into a
    triangle whose sides are off the grid: they join grid points sqrt(3) apart,
    and the pleats leave them at 30 degrees. (A triangle twist whose sides are
    grid lines can't fold flat: tools/layers.py, README.)

Every tiling by triangles and hexagons gives a tessellation: each hexagon of
the tiling becomes a hexagon twist, each triangle a triangle twist, each edge a
pleat joining two twists, each vertex a flat panel between the pleats. Such a
tiling lies on a triangular lattice and is fixed by where its hexagons are: a
set of lattice points, no two neighbours (a hexagon is the six triangles
round its centre). Arguments: the tiling's period, two lattice vectors P and Q
(coordinates along the lattice's 0 and 60 degree directions), and the
hexagon centres in one period.

The twists keep their sizes; what is free is the length of every pleat. Each
pleat's two grid lines must end on the corners of the twists at both ends:
that is one linear equation per pleat, in whole grid units. The tool solves
them exactly and lists the solutions with the shortest pleats (all at least
one grid unit). Every crease vertex is then a corner of a twist, with four
creases that satisfy Kawasaki's theorem. Mountains and valleys are solved
for, vertex by vertex (big-little-big, Maekawa), with every pleat one
mountain and one valley; the patterns written are then checked like the
others (tools/check_all.py: the whole sheet folds flat and its layers stack).

--chi says which way the twists turn: the angle between a pleat and the side
of the twist it leaves, 60 or 120 for hexagons, 30 or 150 for triangles. In a
tiling with both, only 60,30 and 120,150 (both twists turning the same way)
give short pleats. --pick writes solution number PICK, with the MV-th
mountain/valley assignment (the most regular first), as the cell of a pattern
file (lib/periodic.scad), in grid units: the file's `grid` (mm) scales it.
--shift finds where to put the sheet's edges and corners so that none comes
close to a crease vertex (a grid pattern can put a crease exactly through a
corner of the sheet, leaving a sliver of zero width).
"""
import argparse
import re
import itertools
import math
import os
import sys
from fractions import Fraction

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import verify_creases as vc  # noqa: E402
import rigidify as rg  # noqa: E402  (cell file format, sheet shift)

S3 = math.sqrt(3)
DIRS = [(1, 0), (0, 1), (-1, 1), (-1, 0), (0, -1), (1, -1)]   # grid steps at 0, 60, ..., 300 degrees
E1, E2 = (1, 0), (0, 1)


def add(*vs):
    return tuple(sum(c) for c in zip(*vs))


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1])


def mul(k, a):
    return (k * a[0], k * a[1])


def cart(p):
    return np.array([p[0] + p[1] / 2, p[1] * S3 / 2])


def angle(v):
    """direction of a grid vector, degrees"""
    c = cart(v)
    return round(math.degrees(math.atan2(c[1], c[0]))) % 360


def step(deg):
    """the grid step at `deg` degrees (a multiple of 60)"""
    deg %= 360
    assert deg % 60 == 0, deg
    return DIRS[deg // 60]


# ------------------------------------------------------------------ the tiling
class Tiling:
    """Triangles and hexagons on the unit triangular lattice, periodic with
    lattice vectors P, Q; hexagons round the points `hexes`."""

    def __init__(self, P, Q, hexes):
        self.P, self.Q = tuple(P), tuple(Q)
        self.det = P[0] * Q[1] - P[1] * Q[0]
        if self.det <= 0:
            raise ValueError("P, Q must be counter-clockwise and independent")
        pts = set()
        r = abs(P[0]) + abs(P[1]) + abs(Q[0]) + abs(Q[1]) + 2
        for i in range(-r, r + 1):
            for j in range(-r, r + 1):
                pts.add(self.reduce((i, j))[0])
        self.points = sorted(pts)
        assert len(self.points) == self.det
        self.hexes = sorted({self.reduce(h)[0] for h in hexes})
        hs = set(self.hexes)
        for h in self.hexes:
            for d in DIRS:
                if self.reduce(add(h, d))[0] in hs:
                    raise ValueError(f"hexagons round {h} and {add(h, d)} overlap")
        owned = set()
        self.tiles = []                       # (kind, corners as lattice points, counter-clockwise)
        for h in self.hexes:
            self.tiles.append(("hex", [add(h, d) for d in DIRS]))
            for kind, v in (("U", h), ("U", sub(h, E1)), ("U", sub(h, E2)),
                            ("D", sub(h, E1)), ("D", sub(h, E2)), ("D", sub(sub(h, E1), E2))):
                owned.add((kind, self.reduce(v)[0]))
        for v in self.points:
            if ("U", v) not in owned:
                self.tiles.append(("tri", [v, add(v, E1), add(v, E2)]))
            if ("D", v) not in owned:
                self.tiles.append(("tri", [add(v, E1), add(v, E1, E2), add(v, E2)]))
        sides = {}
        for t, (_, cs) in enumerate(self.tiles):
            for k in range(len(cs)):
                a, b = cs[k], cs[(k + 1) % len(cs)]
                ra, sh = self.reduce(a)
                sides[(ra, sub(b, a))] = (t, k, sh)
        self.bands = []                       # (t, k, t2, k2, (n, m)): side k of t meets side k2 of t2 + nP + mQ
        for t, (_, cs) in enumerate(self.tiles):
            for k in range(len(cs)):
                a, b = cs[k], cs[(k + 1) % len(cs)]
                rb, shb = self.reduce(b)
                t2, k2, sh2 = sides[(rb, sub(a, b))]
                if (t, k) < (t2, k2):
                    self.bands.append((t, k, t2, k2, sub(shb, sh2)))

    def reduce(self, p):
        """p = r + n P + m Q with r in the cell: (r, (n, m))"""
        P, Q, d = self.P, self.Q, self.det
        n = math.floor(Fraction(p[0] * Q[1] - p[1] * Q[0], d))
        m = math.floor(Fraction(P[0] * p[1] - P[1] * p[0], d))
        return (p[0] - n * P[0] - m * Q[0], p[1] - n * P[1] - m * Q[1]), (n, m)

    def vertex_types(self):
        """vertex configurations and how many per period, e.g. {'3.6.3.6': 3}"""
        out = {}
        for r in self.points:
            if r in self.hexes:               # a hexagon's centre is no vertex
                continue
            ring = []
            for kind, cs in self.tiles:
                for c in cs:
                    if self.reduce(c)[0] == r:
                        cc = np.mean([cart(x) for x in cs], axis=0) - cart(c)
                        ring.append((math.atan2(cc[1], cc[0]), 6 if kind == "hex" else 3))
            seq = [n for _, n in sorted(ring)]
            rots = lambda q: [tuple(q[i:] + q[:i]) for i in range(len(q))]
            key = ".".join(map(str, min(rots(seq) + rots(seq[::-1]))))
            out[key] = out.get(key, 0) + 1
        return out


# ------------------------------------------------------------- the twists
def twist_side(kind, d, chi):
    """corner offsets (counter-clockwise) of the side of a twist that faces the
    tiling's side of direction d, and the direction of its pleat"""
    g = (d - 120) % 360                       # the pleat: 30 degrees off the side's outward normal
    s = (g + chi) % 360                       # direction of the twist's side
    if kind == "hex":                         # corners at 0, 60, ..., 300 degrees, one unit out
        m = ((s - 120) % 360) // 60
        return step(60 * m), step(60 * (m + 1)), g, m
    x = (s - 150) % 360                       # triangle: corners at 120 m + delta, one unit out
    delta, m = x % 120, x // 120
    return step(120 * m + delta), step(120 * (m + 1) + delta), g, (m, delta)


class GridTwist:
    def __init__(self, tiling, chi_hex=120, chi_tri=30):
        self.T = tiling
        self.chi = dict(hex=chi_hex, tri=chi_tri)
        self.sides = []                       # per tile, per side: (oa, ob, g)
        self.corners = []                     # per tile: corner offsets, counter-clockwise
        for kind, cs in tiling.tiles:
            sd = []
            for k in range(len(cs)):
                d = angle(sub(cs[(k + 1) % len(cs)], cs[k]))
                oa, ob, g, _ = twist_side(kind, d, self.chi[kind])
                sd.append((oa, ob, g))
            self.sides.append(sd)
            self.corners.append([s[0] for s in sd])
        self._system()

    def _system(self):
        """band equations: C[t2] + n A + m B - C[t] - lam g = oa - o2b"""
        T, E = len(self.T.tiles), len(self.T.bands)
        nv = 2 * (T - 1) + 4 + E
        rows, rhs, self.extra = [], [], []
        col_c = lambda t: None if t == 0 else 2 * (t - 1)
        cA, cB, cl = 2 * (T - 1), 2 * (T - 1) + 2, 2 * (T - 1) + 4
        for e, (t, k, t2, k2, (n, m)) in enumerate(self.T.bands):
            oa, ob, g = self.sides[t][k]
            o2a, o2b, g2 = self.sides[t2][k2]
            assert (g2 - g) % 360 == 180, (g, g2)
            w = add(sub(o2a, o2b), sub(oa, ob))   # the second line is lam + mu long
            gv = step(g)
            mu = w[0] // gv[0] if gv[0] else w[1] // gv[1]
            assert mul(mu, gv) == w, (w, gv)
            self.extra.append(mu)
            target = sub(oa, o2b)
            for c in range(2):
                row = [0] * nv
                if col_c(t2) is not None:
                    row[col_c(t2) + c] += 1
                if col_c(t) is not None:
                    row[col_c(t) + c] -= 1
                row[cA + c] += n
                row[cB + c] += m
                row[cl + e] -= gv[c]
                rows.append(row)
                rhs.append(target[c])
        self.nv, self.cA, self.cB, self.cl = nv, cA, cB, cl
        # exact reduced row echelon form
        M = [[Fraction(v) for v in r] + [Fraction(b)] for r, b in zip(rows, rhs)]
        piv, r = [], 0
        for c in range(nv):
            p = next((i for i in range(r, len(M)) if M[i][c] != 0), None)
            if p is None:
                continue
            M[r], M[p] = M[p], M[r]
            f = M[r][c]
            M[r] = [v / f for v in M[r]]
            for i in range(len(M)):
                if i != r and M[i][c] != 0:
                    f = M[i][c]
                    M[i] = [a - f * b for a, b in zip(M[i], M[r])]
            piv.append(c)
            r += 1
        self.consistent = all(any(v != 0 for v in row[:-1]) or row[-1] == 0 for row in M)
        self.M, self.piv = M[:r], piv
        self.free = [c for c in range(nv) if c not in piv]

    def solutions(self, lmax=4, limit=200000):
        """integer solutions with every pleat 1 .. lmax units long (both lines)"""
        if not self.consistent:
            return []
        if any(c < self.cl for c in self.free):
            raise RuntimeError("twist positions not fixed by the pleats")
        out = []
        ranges = [range(1, lmax + 1)] * len(self.free)
        for count, vals in enumerate(itertools.product(*ranges)):
            if count >= limit:
                break
            x = [None] * self.nv
            for c, v in zip(self.free, vals):
                x[c] = Fraction(v)
            ok = True
            for row, c in zip(self.M, self.piv):
                v = row[-1] - sum(row[f] * x[f] for f in self.free)
                if v.denominator != 1:
                    ok = False
                    break
                x[c] = v
            if not ok:
                continue
            x = [int(v) for v in x]
            lam = x[self.cl:]
            if min(lam) < 1 or min(l + mu for l, mu in zip(lam, self.extra)) < 1:
                continue
            if max(max(lam), max(l + mu for l, mu in zip(lam, self.extra))) > lmax:
                continue
            A, B = tuple(x[self.cA:self.cA + 2]), tuple(x[self.cB:self.cB + 2])
            if A[0] * B[1] - A[1] * B[0] <= 0:
                continue
            out.append(x)
        def area(x):
            a, b = cart(x[self.cA:self.cA + 2]), cart(x[self.cB:self.cB + 2])
            return round(abs(a[0] * b[1] - a[1] * b[0]), 6)
        out.sort(key=lambda x: (max(x[self.cl:]), area(x), sum(x[self.cl:]), x))
        return out

    def valid_solutions(self, lmax=5, limit=400000, want=60):
        """solutions() whose creases don't cross: the shortest pleats first,
        then the smallest repeat"""
        out = []
        for x in self.solutions(lmax, limit):
            if not crossings(self.cell(x)):
                out.append(x)
                if len(out) >= want:
                    break
        return out

    def cell(self, x):
        """points (grid units), creases [i, j, si, sj, kind]: kind 0 twist side, 1 pleat line"""
        T = len(self.T.tiles)
        C = [(0, 0)] + [tuple(x[2 * t:2 * t + 2]) for t in range(T - 1)]
        A, B = tuple(x[self.cA:self.cA + 2]), tuple(x[self.cB:self.cB + 2])
        idx, pts = {}, []
        for t in range(T):
            for c, o in enumerate(self.corners[t]):
                idx[(t, c)] = len(pts)
                pts.append(add(C[t], o))
        creases = []
        for t in range(T):
            n = len(self.corners[t])
            for c in range(n):
                creases.append((idx[(t, c)], idx[(t, (c + 1) % n)], 0, 0, 0))
        for e, (t, k, t2, k2, (n, m)) in enumerate(self.T.bands):
            oa, ob, g = self.sides[t][k]
            o2a, o2b, _ = self.sides[t2][k2]
            ca, cb = self.corners[t].index(oa), self.corners[t].index(ob)
            c2a, c2b = self.corners[t2].index(o2a), self.corners[t2].index(o2b)
            creases.append((idx[(t, ca)], idx[(t2, c2b)], n, m, 1))
            creases.append((idx[(t, cb)], idx[(t2, c2a)], n, m, 1))
        return dict(A=A, B=B, points=pts, creases=creases, C=C)


def crossings(cell, reach=2):
    """pairs of creases that cross or overlap (anything but meeting at an end),
    over a block of cells: an empty list means a valid crease pattern"""
    A, B = cart(cell["A"]), cart(cell["B"])
    P = [cart(p) for p in cell["points"]]
    segs = []
    for u in range(-reach, reach + 1):
        for w in range(-reach, reach + 1):
            o = u * A + w * B
            for e, (i, j, si, sj, _) in enumerate(cell["creases"]):
                segs.append((o + P[i], o + P[j] + si * A + sj * B, (e, u, w)))
    S = np.array([[a[0], a[1], b[0], b[1]] for a, b, _ in segs])
    bad = []
    lo, hi = np.minimum(S[:, :2], S[:, 2:]), np.maximum(S[:, :2], S[:, 2:])
    cr = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    centre = [k for k, (_, _, (e, u, w)) in enumerate(segs) if u == 0 and w == 0]
    for k in centre:
        a, b, _ = segs[k]
        near = np.where((lo[:, 0] <= hi[k, 0] + 1e-9) & (hi[:, 0] >= lo[k, 0] - 1e-9) &
                        (lo[:, 1] <= hi[k, 1] + 1e-9) & (hi[:, 1] >= lo[k, 1] - 1e-9))[0]
        for m in near:
            if m == k:
                continue
            c, d, _ = segs[m]
            d1, d2, d3, d4 = cr(a, b, c), cr(a, b, d), cr(c, d, a), cr(c, d, b)
            if abs(d1) < 1e-9 and abs(d2) < 1e-9:             # collinear: overlap?
                t = sorted(float(np.dot(q - a, b - a) / np.dot(b - a, b - a)) for q in (c, d))
                if t[1] > 1e-9 and t[0] < 1 - 1e-9:
                    bad.append((segs[k][2], segs[m][2]))
            elif d1 * d2 < -1e-12 and d3 * d4 < -1e-12:
                bad.append((segs[k][2], segs[m][2]))
            elif (abs(d1) < 1e-9) != (abs(d2) < 1e-9) and d3 * d4 < -1e-12:
                bad.append((segs[k][2], segs[m][2]))             # an end on the other's middle
            elif (abs(d3) < 1e-9) != (abs(d4) < 1e-9) and d1 * d2 < -1e-12:
                bad.append((segs[k][2], segs[m][2]))
    return bad


# ---------------------------------------------------- mountains and valleys
def vertex_stars(cell):
    """for each point: its creases (index, direction in degrees), sorted"""
    A, B = cart(cell["A"]), cart(cell["B"])
    P = [cart(p) for p in cell["points"]]
    star = [[] for _ in P]
    for e, (i, j, si, sj, _) in enumerate(cell["creases"]):
        d = P[j] + si * A + sj * B - P[i]
        star[i].append((e, math.degrees(math.atan2(d[1], d[0])) % 360))
        star[j].append((e, math.degrees(math.atan2(-d[1], -d[0])) % 360))
    for s in star:
        s.sort(key=lambda t: t[1])
    return star


def mv_solutions(cell, want=64, pleats=True):
    """mountain/valley assignments (1 / -1 per crease) that fold flat at every
    vertex; with `pleats`, the two lines of every pleat are one of each"""
    star = vertex_stars(cell)
    ncr = len(cell["creases"])
    allowed = []
    for s in star:
        if len(s) != 4:
            raise RuntimeError(f"a vertex with {len(s)} creases")
        dirs = [a for _, a in s]
        sec = [(dirs[(i + 1) % 4] - dirs[i]) % 360 for i in range(4)]
        # crimp_foldable wants crease i between sectors i-1 and i
        ok = [mv for mv in itertools.product((1, -1), repeat=4) if vc.crimp_foldable(sec, list(mv))]
        allowed.append(([e for e, _ in s], ok))
    pairs = []
    if pleats:
        cr = cell["creases"]
        lines = [e for e in range(ncr) if cr[e][4] == 1]
        pairs = [(lines[k], lines[k + 1]) for k in range(0, len(lines), 2)]
    partner = {}
    for a, b in pairs:
        partner[a], partner[b] = b, a
    # order the creases so that vertices close early
    order, seen = [], set()
    for es, _ in allowed:
        for e in es:
            for f in (e, partner.get(e)):
                if f is not None and f not in seen:
                    seen.add(f)
                    order.append(f)
    by_crease = [[] for _ in range(ncr)]
    for v, (es, _) in enumerate(allowed):
        for e in es:
            by_crease[e].append(v)
    mv = [0] * ncr
    out = []

    def ok_vertex(v):
        es, okl = allowed[v]
        cur = [mv[e] for e in es]
        return any(all(c == 0 or c == o for c, o in zip(cur, opt)) for opt in okl)

    def rec(k):
        if len(out) >= want:
            return
        if k == len(order):
            out.append(list(mv))
            return
        e = order[k]
        if mv[e]:
            return rec(k + 1)
        for val in (-1, 1):
            mv[e] = val
            p = partner.get(e)
            if p is not None:
                mv[p] = -val
            if all(ok_vertex(v) for v in by_crease[e] + (by_crease[p] if p is not None else [])):
                rec(k + 1)
            mv[e] = 0
            if p is not None:
                mv[p] = 0

    rec(0)
    return out


def rank_mv(gt, cell, mvs):
    """order assignments: twists whose sides are all one kind first, then the
    fewest different twists (up to rotation), then mountains on the front"""
    sides = [e for e, c in enumerate(cell["creases"]) if c[4] == 0]
    groups, k = [], 0
    for kind, cs in gt.T.tiles:
        groups.append(sides[k:k + len(cs)])
        k += len(cs)

    def key(m):
        pats = [tuple(m[e] for e in g) for g in groups]
        mixed = sum(len(set(p)) > 1 for p in pats)
        canon = {min(p[i:] + p[:i] for i in range(len(p))) for p in pats}
        return (mixed, len(canon), -sum(m[e] for e in sides))
    return sorted(mvs, key=key)


def export(gt, x, mv):
    cell = gt.cell(x)
    pts = np.array([cart(p) for p in cell["points"]])
    return dict(A=cart(cell["A"]), B=cart(cell["B"]), points=pts,
                creases=[(i, j, si, sj, m) for (i, j, si, sj, _), m in zip(cell["creases"], mv)])


def sheet_clearance(cell, grid, W, H, shift):
    """how far the sheet's edges stay from trouble (mm): crease ends on the edge
    from other creases, crease vertices from the edge, and the sheet's corners
    from every crease (a crease through a corner leaves a sliver of nothing)"""
    origin = grid * (shift[0] * cell["A"] + shift[1] * cell["B"])
    cr = rg.sheet_creases(cell, grid, W, H, origin)
    q = rg.edge_clearance(cr, W, H)
    S = np.array([[p[0], p[1], r[0], r[1]] for p, r, _ in cr])
    a, b = S[:, :2], S[:, 2:]
    d = b - a
    for c in ((0, 0), (W, 0), (0, H), (W, H)):
        c = np.array(c, float)
        t = np.clip(((c - a) * d).sum(1) / (d ** 2).sum(1), 0, 1)
        q = min(q, float(np.linalg.norm(a + t[:, None] * d - c, axis=1).min()))
    return q


def best_shift(cell, grid, W, H, tries=20):
    """a shift of the sheet over the pattern with clear edges and corners"""
    best = (-1, (0, 0))
    for u in range(tries):
        for w in range(tries):
            sh = (round((u + 0.37) / tries, 4), round((w + 0.61) / tries, 4))
            q = sheet_clearance(cell, grid, W, H, sh)
            if q > best[0]:
                best = (q, sh)
    return best


def parse_pt(s):
    a, b = s.split(",")
    return (int(a), int(b))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("P", nargs="?", help="period of the tiling, e.g. 2,0")
    ap.add_argument("Q", nargs="?", help="second period, e.g. 0,2")
    ap.add_argument("hexes", nargs="*", help="hexagon centres in one period, e.g. 0,0")
    ap.add_argument("--chi", default="120,30", help="twist turns: hexagon 60|120, triangle 30|150")
    ap.add_argument("--lmax", type=int, default=5, help="longest pleat tried (grid units)")
    ap.add_argument("--pick", type=int, help="write solution number PICK ...")
    ap.add_argument("--mv", type=int, default=0, help="... with mountain/valley assignment number MV ...")
    ap.add_argument("--scad", help="... into this pattern file")
    ap.add_argument("--shift", metavar="SCAD", help="best shift of the sheet over the cell of SCAD")
    ap.add_argument("--grid", type=float, default=8, help="for --shift: grid unit in mm")
    ap.add_argument("--sheet", type=float, nargs=2, default=(150, 150), help="for --shift: sheet size, mm")
    # a point like -1,2 would read as an option: a leading space makes it
    # positional, so no "--" is needed (one is ignored, options may follow it)
    a = ap.parse_args([" " + v if re.fullmatch(r"-\d+,-?\d+", v) else v for v in sys.argv[1:] if v != "--"])
    a.hexes = [h.strip() for h in a.hexes]
    a.P, a.Q = (v.strip() if v else v for v in (a.P, a.Q))
    if a.shift:
        cell = rg.read_cell(a.shift)
        q, (u, w) = best_shift(cell, a.grid, *a.sheet)
        print(f"shift = [{u}, {w}];   // crease ends on the edge at least {q:.2f} mm from other creases")
        return
    if not a.P:
        ap.error("give the tiling's periods P, Q and its hexagon centres")
    T = Tiling(parse_pt(a.P), parse_pt(a.Q), [parse_pt(h) for h in a.hexes])
    ch, ct = (int(v) for v in a.chi.split(","))
    gt = GridTwist(T, ch, ct)
    print(f"tiling: {sum(k == 'hex' for k, _ in T.tiles)} hexagons and {sum(k == 'tri' for k, _ in T.tiles)} "
          f"triangles per period; vertices {T.vertex_types()}")
    sols = gt.valid_solutions(a.lmax)
    if not sols:
        print("no solution with pleats up to", a.lmax, "grid units" if gt.consistent else "(inconsistent)")
        sys.exit(1)
    for k, x in enumerate(sols[:10]):
        lam = x[gt.cl:]
        print(f"  #{k}: pleats {sorted(set(lam))} units, period {tuple(x[gt.cA:gt.cA + 2])} {tuple(x[gt.cB:gt.cB + 2])}")
    if a.pick is not None:
        x = sols[a.pick]
        mvs = rank_mv(gt, gt.cell(x), mv_solutions(gt.cell(x), want=4000))
        print(f"  {len(mvs)} mountain/valley assignments{' (at least)' if len(mvs) >= 4000 else ''}")
        cell = export(gt, x, mvs[a.mv])
        hx = " ".join(a.hexes)
        block = rg.cell_scad(cell, f"tools/gridtwist.py --chi {a.chi} --pick {a.pick} --mv {a.mv} -- {a.P} {a.Q} {hx}".rstrip())
        if a.scad:
            rg.write_scad(a.scad, block)
            print(f"{a.scad}: cell written")
        else:
            print(block)


if __name__ == "__main__":
    main()
