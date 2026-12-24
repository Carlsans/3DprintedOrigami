#!/usr/bin/env python3
"""Fold a crease pattern in 3D: a bar-and-hinge simulation (the model of
Origami Simulator, Ghassaei et al. 2018), solved by energy minimisation.

    python3 tools/fold3d.py patterns/miura-ori/miuraori.scad --fold 0.6 --png out.png

The flat sheet is cut into triangles (each panel of the crease pattern is
triangulated). Every triangle edge is a bar that resists stretching, every
crease is a hinge pulled towards its fold angle (fold * 180 degrees, signed by
mountain/valley) and every triangulation diagonal is a stiffer hinge that keeps
the panels flat. The fold amount is raised in small steps; each step starts
from the previous shape, like folding by hand.

What it reports about the folding (fold_report):
  * creases that end up folded the wrong way (a sign the pattern buckles into
    another mode than the one drawn);
  * how far the panels must bend and the paper stretch to get there (zero for
    rigid-foldable patterns like Miura-ori, larger for twists and the hypar,
    which only fold with bending panels, as paper and thin plastic do);
  * panels passing through each other.

Only numpy is needed (no scipy): the minimiser is a small L-BFGS.
"""
import argparse
import math
import os
import sys
from collections import defaultdict

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import verify_creases as vc  # noqa: E402

BOUNDARY = vc.BOUNDARY


# ------------------------------------------------------------- triangulation
def triangulate(P):
    """Ear clipping of a simple CCW polygon (n x 2). Collinear vertices (where
    a crease ends on the other side of a panel edge) are never clipped on their
    own, so no triangle is degenerate. Returns index triples."""
    idx = list(range(len(P)))
    scale = np.ptp(P, axis=0).max() + 1e-12
    eps = 1e-9 * scale * scale
    tris = []

    def cross(a, b, c):
        return (P[b][0] - P[a][0]) * (P[c][1] - P[a][1]) - (P[b][1] - P[a][1]) * (P[c][0] - P[a][0])

    def min_angle(a, b, c):
        out = math.pi
        for u, v, w in ((a, b, c), (b, c, a), (c, a, b)):
            d1, d2 = P[v] - P[u], P[w] - P[u]
            cs = d1 @ d2 / (np.linalg.norm(d1) * np.linalg.norm(d2))
            out = min(out, math.acos(max(-1, min(1, cs))))
        return out

    while len(idx) > 3:
        n = len(idx)
        best, best_q = None, -1
        for k in range(n):
            a, b, c = idx[k - 1], idx[k], idx[(k + 1) % n]
            if cross(a, b, c) <= eps:
                continue
            ok = True
            for p in idx:
                if p in (a, b, c):
                    continue
                if cross(a, b, p) >= -eps and cross(b, c, p) >= -eps and cross(c, a, p) >= -eps:
                    ok = False
                    break
            if ok:
                q = min_angle(a, b, c)
                if q > best_q:
                    best, best_q = k, q
        if best is None:
            raise ValueError("can't triangulate a panel")
        k = best
        tris.append((idx[k - 1], idx[k], idx[(k + 1) % n]))
        del idx[k]
    if abs(cross(*idx)) > eps:
        tris.append(tuple(idx))
    return tris


# ---------------------------------------------------------------------- mesh
def fold_fractions(mid, fold, tol=1e-3):
    """Part of a full fold each crease ends at (3D patterns, CP_FOLD lines):
    mid = midpoints of the crease edges (flat), fold = [(p, q, fraction)]."""
    frac = np.ones(len(mid))
    if not fold or not len(mid):
        return frac
    A = np.array([f[0] for f in fold], float)
    B = np.array([f[1] for f in fold], float)
    F = np.array([f[2] for f in fold], float)
    d = B - A
    for h, m in enumerate(np.asarray(mid, float)):
        t = np.clip(((m - A) * d).sum(1) / (d * d).sum(1), 0, 1)
        dist = np.linalg.norm(A + t[:, None] * d - m, axis=1)
        k = int(dist.argmin())
        if dist[k] < tol:
            frac[h] = F[k]
    return frac


class Mesh:
    """Triangle mesh of the sheet with bars and hinges.

    X0      flat positions (n x 3)
    tris    triangles (CCW seen from the printed face)
    bars    (a, b) pairs with rest lengths L0
    hinges  j, k (edge), i, l (flaps; i left of j->k), mv (+1 mountain,
            -1 valley, 0 facet), length, hfold (part of a full fold the
            crease ends at: 1 except in 3D patterns)
    edges   crease and boundary edges to draw, with their kind
    """

    def __init__(self, g, faces, inner, seam=None, fold=None):
        used = sorted({v for f in inner for v in faces[f]})
        ren = {v: k for k, v in enumerate(used)}
        pts2 = np.array([g.pts[v] for v in used])
        self.flat2d = pts2.copy()
        # seam: identify vertices of the right edge with the left edge (tubes)
        if seam is not None:
            w = seam
            left = {round(p[1], 4): k for k, p in enumerate(pts2) if abs(p[0]) < 1e-4}
            alias = {}
            for k, p in enumerate(pts2):
                if abs(p[0] - w) < 1e-4:
                    key = round(p[1], 4)
                    if key not in left:
                        raise ValueError(f"seam: no vertex at height {p[1]:.3f} on the left edge")
                    alias[k] = left[key]
            keep = [k for k in range(len(pts2)) if k not in alias]
            pos = {k: n for n, k in enumerate(keep)}
            final = {k: pos[alias.get(k, k)] for k in range(len(pts2))}
            ren = {v: final[ren[v]] for v in used}
            self.flat2d = pts2[keep]
        self.n = len(self.flat2d)
        self.tris = []
        self.tri_uv = []            # flat 2D coordinates of each triangle's corners (rest shape)
        for f in inner:
            loop = faces[f]
            P = np.array([g.pts[v] for v in loop])
            for a, b, c in triangulate(P):
                self.tris.append((ren[loop[a]], ren[loop[b]], ren[loop[c]]))
                self.tri_uv.append((P[a], P[b], P[c]))
        self.tris = np.array(self.tris)
        self.tri_uv = np.array(self.tri_uv)

        # edge -> kind (from the crease graph), in renamed indices
        kind = {}
        for (i, j), mv in g.edges.items():
            if i in ren and j in ren:
                kind[frozenset((ren[i], ren[j]))] = mv
        # half-edges of the triangles
        half = defaultdict(list)       # frozenset edge -> [(tri, a, b, opposite)]
        for t, (a, b, c) in enumerate(self.tris):
            for u, v, w in ((a, b, c), (b, c, a), (c, a, b)):
                half[frozenset((u, v))].append((t, u, v, w))
        bars, L0 = [], []
        hj, hk, hi, hl, hmv, hlen, hmid = [], [], [], [], [], [], []
        draw = []
        for e, lst in half.items():
            t, u, v, w = lst[0]
            ruv = self.tri_uv[t]
            corner = {self.tris[t][q]: ruv[q] for q in range(3)}
            length = float(np.linalg.norm(corner[u] - corner[v]))
            bars.append((u, v))
            L0.append(length)
            mv = kind.get(e, 0)
            if mv not in (0, BOUNDARY) or len(lst) == 1 or mv == BOUNDARY:
                # creases, free edges, and the joined edges of a tube (the seam)
                draw.append((u, v, mv if len(lst) == 2 and mv != BOUNDARY else BOUNDARY))
            if len(lst) == 2:
                (_, u1, v1, w1), (_, u2, v2, w2) = lst
                # triangle 1 has u1 -> v1 CCW with w1 on its left; triangle 2 runs v1 -> u1
                hj.append(u1); hk.append(v1); hi.append(w1); hl.append(w2)
                hmv.append(0 if mv == BOUNDARY else mv)
                hlen.append(length)
                hmid.append((corner[u] + corner[v]) / 2)
        # bars across each triangle are its edges; rest lengths from the flat pattern
        self.bars = np.array(bars)
        self.L0 = np.array(L0)
        self.hj, self.hk, self.hi, self.hl = map(np.array, (hj, hk, hi, hl))
        self.hmv = np.array(hmv)
        self.hlen = np.array(hlen)
        self.hfold = np.where(self.hmv != 0, fold_fractions(hmid, fold), 1.0)
        self.draw_edges = draw
        self.scale = float(np.median(self.L0))

    def initial(self, seam=None):
        if seam is None:
            return np.column_stack([self.flat2d, np.zeros(self.n)])
        # rolled into a cylinder round the y axis, printed face outside
        r = seam / (2 * math.pi)
        a = self.flat2d[:, 0] / r
        return np.column_stack([r * np.cos(a), self.flat2d[:, 1], -r * np.sin(a)])


# ------------------------------------------------------------------ physics
def dihedral_and_grad(X, j, k, i, l):
    """Fold angle (0 flat, + valley seen from the printed face) and its gradient."""
    rij = X[i] - X[j]
    rkj = X[k] - X[j]
    rkl = X[k] - X[l]
    m = np.cross(rij, rkj)
    n = np.cross(rkj, rkl)
    lkj = np.linalg.norm(rkj, axis=1)
    c = (m * n).sum(1)
    s = (np.cross(m, n) * rkj).sum(1) / lkj
    theta = np.arctan2(s, c)                       # pi when flat
    phi = (math.pi - theta + math.pi) % (2 * math.pi) - math.pi
    m2 = (m * m).sum(1) + 1e-30
    n2 = (n * n).sum(1) + 1e-30
    gi = (lkj / m2)[:, None] * m
    gl = -(lkj / n2)[:, None] * n
    a = ((rij * rkj).sum(1) / lkj ** 2)[:, None]
    b = ((rkl * rkj).sum(1) / lkj ** 2)[:, None]
    gj = (a - 1) * gi - b * gl
    gk = (b - 1) * gl - a * gi
    return phi, -gj, -gk, -gi, -gl


class Model:
    """table > 0: the sheet lies on a table (z = 0) under gravity of that
    strength, which keeps flat tessellations flat while their pleats fold."""

    def __init__(self, mesh, k_axial=300.0, k_crease=1.0, k_facet=4.0, table=0.0):
        self.m = mesh
        self.ka = k_axial
        self.table = table
        crease = mesh.hmv != 0
        self.kh = np.where(crease, k_crease, k_facet) * mesh.hlen / mesh.scale
        self.crease = crease

    def targets(self, fold):
        return -self.m.hmv * self.m.hfold * fold * math.pi

    def energy(self, x, target):
        m = self.m
        X = x.reshape(-1, 3)
        G = np.zeros_like(X)
        d = X[m.bars[:, 1]] - X[m.bars[:, 0]]
        L = np.linalg.norm(d, axis=1)
        strain = (L - m.L0) / m.L0
        E = self.ka * (m.L0 / m.scale * strain ** 2).sum()
        f = (2 * self.ka * strain / m.scale / L)[:, None] * d
        np.add.at(G, m.bars[:, 1], f)
        np.add.at(G, m.bars[:, 0], -f)
        phi, gj, gk, gi, gl = dihedral_and_grad(X, m.hj, m.hk, m.hi, m.hl)
        dphi = phi - target
        E += (self.kh * dphi ** 2).sum()
        w = (2 * self.kh * dphi)[:, None]
        np.add.at(G, m.hj, w * gj)
        np.add.at(G, m.hk, w * gk)
        np.add.at(G, m.hi, w * gi)
        np.add.at(G, m.hl, w * gl)
        if self.table:
            z = X[:, 2]
            low = np.minimum(z, 0.0)
            E += self.table * z.sum() / m.n + 100.0 * (low ** 2).sum() / m.scale
            G[:, 2] += self.table / m.n + 200.0 * low / m.scale
        return E, G.ravel()

    def angles(self, X):
        m = self.m
        return dihedral_and_grad(X, m.hj, m.hk, m.hi, m.hl)[0]


def lbfgs(f, x, iters=2000, memory=20, gtol=1e-7, ftol=1e-9):
    """Minimise f (returns energy, gradient) from x. Stops when the gradient is
    tiny or the energy has stopped going down (relative change < ftol over 10
    iterations)."""
    E, g = f(x)
    history = [E]
    S, Y = [], []
    gscale = max(1.0, np.abs(g).max())
    for it in range(iters):
        q = g.copy()
        alphas = []
        for s, y in reversed(list(zip(S, Y))):
            a = (s @ q) / (y @ s)
            alphas.append(a)
            q -= a * y
        if S:
            q *= (S[-1] @ Y[-1]) / (Y[-1] @ Y[-1])
        for (s, y), a in zip(zip(S, Y), reversed(alphas)):
            b = (y @ q) / (y @ s)
            q += s * (a - b)
        d = -q
        if d @ g >= 0:
            d = -g
            S, Y = [], []
        step = 1.0 if S else min(1.0, 0.1 / (np.abs(d).max() + 1e-30))
        while True:
            xn = x + step * d
            En, gn = f(xn)
            if En <= E + 1e-4 * step * (d @ g) or step < 1e-12:
                break
            step *= 0.5
        s, y = xn - x, gn - g
        x, E, g = xn, En, gn
        if y @ s > 1e-16:
            S.append(s)
            Y.append(y)
            if len(S) > memory:
                S.pop(0)
                Y.pop(0)
        history.append(E)
        if np.abs(g).max() < gtol * gscale or step < 1e-12:
            break
        if len(history) > 10 and history[-11] - E < ftol * max(abs(E), 1e-12):
            break
    return x, E


def simulate(mesh, folds, seam=None, model=None, step=0.04, seed=1, start=None):
    """Fold progressively; returns {fold: X} for the requested fold amounts.
    start: a 3D shape to begin from (e.g. an exact tube); the creases then go
    from their angles in that shape (fold 0) to fully folded (fold 1)."""
    model = model or Model(mesh)
    X = mesh.initial(seam) if start is None else start.copy()
    rng = np.random.default_rng(seed)
    X = X + rng.normal(scale=1e-3 * mesh.scale, size=X.shape)
    x = X.ravel()
    base = model.angles(start) if start is not None else np.zeros(len(mesh.hmv))
    full = model.targets(1.0)

    def targets(t):
        return base + t * (full - base) if start is not None else model.targets(t)
    out = {}
    wanted = sorted(folds)
    t = 0.0
    while wanted:
        t = min(t + step, wanted[0])
        x, _ = lbfgs(lambda y: model.energy(y, targets(t)), x)
        if abs(t - wanted[0]) < 1e-9:
            out[wanted.pop(0)] = x.reshape(-1, 3).copy()
    return out, model


# ------------------------------------------------------------- tube shapes
def kresling_tube(mesh, sides, panel, shift, rowheight):
    """Exact deployed Kresling tube: every triangle keeps its flat shape.
    Each storey turns by phi and rises by h, found from the two slanted crease
    lengths. Returns vertex positions, or None if no such tube exists."""
    n = int(round(sides))
    R = panel / (2 * math.sin(math.pi / n))
    dA2 = shift ** 2 + rowheight ** 2
    dB2 = (shift - panel) ** 2 + rowheight ** 2
    sv = (dA2 - dB2) / (4 * R * R * math.sin(math.pi / n))
    if abs(sv) > 1:
        return None
    phi = math.asin(sv) + math.pi / n
    h2 = dA2 - (2 * R * math.sin(phi / 2)) ** 2
    if h2 <= 0:
        return None
    h = math.sqrt(h2)

    def lattice(i, j):
        a = 2 * math.pi * i / n + j * phi
        return np.array([R * math.cos(a), R * math.sin(a), j * h])

    X = np.zeros((mesh.n, 3))
    for k, (x, y) in enumerate(mesh.flat2d):
        jf = y / rowheight
        i_f = (x - jf * shift) / panel
        j0 = min(int(math.floor(jf + 1e-9)), int(round(mesh.flat2d[:, 1].max() / rowheight)) - 1)
        j0 = max(j0, 0)
        i0 = int(math.floor(i_f + 1e-9))
        a, b = i_f - i0, jf - j0
        if a + b <= 1 + 1e-9:
            X[k] = (1 - a - b) * lattice(i0, j0) + a * lattice(i0 + 1, j0) + b * lattice(i0, j0 + 1)
        else:
            a2, b2 = 1 - a, 1 - b
            X[k] = (a + b - 1) * lattice(i0 + 1, j0 + 1) + a2 * lattice(i0, j0 + 1) + b2 * lattice(i0 + 1, j0)
    return X


# ------------------------------------------------------------- diagnostics
def really_cross(P, Q):
    """Do two triangles meet? In fractions, so without any rounding. Two that lie
    in exactly one plane don't count: they are pieces of the same flat panel."""
    from fractions import Fraction
    P, Q = ([[Fraction(float(c)) for c in v] for v in t] for t in (P, Q))
    sub = lambda a, b: [x - y for x, y in zip(a, b)]
    cross = lambda a, b: [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
    dot = lambda a, b: sum(x * y for x, y in zip(a, b))
    for A, B in ((P, Q), (Q, P)):                                  # an edge of B through A
        n = cross(sub(A[1], A[0]), sub(A[2], A[0]))
        h = [dot(n, sub(b, A[0])) for b in B]
        for i in range(3):
            u, v = h[i], h[(i + 1) % 3]
            if u * v > 0 or u == v:
                continue
            t = u / (u - v)
            x = [a + t * (b - a) for a, b in zip(B[i], B[(i + 1) % 3])]
            if all(dot(cross(sub(A[(k + 1) % 3], A[k]), sub(x, A[k])), n) >= 0 for k in range(3)):
                return True
    return False


def tri_intersections(X, tris, max_pairs=4_000_000):
    """Pairs of triangles that share no vertex and cross each other. Rounding can
    make two level neighbours look crossed, so every pair found is worked out exactly."""
    T = X[tris]
    lo, hi = T.min(1), T.max(1)
    n = len(tris)
    hits = []
    order = np.argsort(lo[:, 0])
    lo_s, hi_s = lo[order], hi[order]
    # sweep along x: candidate j > i with lo_j.x <= hi_i.x
    ends = np.searchsorted(lo_s[:, 0], hi_s[:, 0], side="right")
    I = np.repeat(np.arange(n), np.maximum(ends - np.arange(n) - 1, 0))
    if len(I) > max_pairs:
        return None
    J = np.concatenate([np.arange(i + 1, e) for i, e in enumerate(ends)]) if len(I) else np.array([], int)
    keep = (lo_s[J] <= hi_s[I]).all(1) & (lo_s[I] <= hi_s[J]).all(1)
    I, J = order[I[keep]], order[J[keep]]
    share = (tris[I][:, :, None] == tris[J][:, None, :]).any((1, 2))
    I, J = I[~share], J[~share]
    if not len(I):
        return []

    def seg_hits(A, B, C):
        """segments of A's edges against triangles C (vectorised Moller-Trumbore)"""
        res = np.zeros(len(A), bool)
        for e in range(3):
            p, q = A[:, e], A[:, (e + 1) % 3]
            d = q - p
            e1, e2 = C[:, 1] - C[:, 0], C[:, 2] - C[:, 0]
            h = np.cross(d, e2)
            a = (e1 * h).sum(1)
            ok = np.abs(a) > 1e-12
            f = np.where(ok, 1 / np.where(ok, a, 1), 0)
            s = p - C[:, 0]
            u = f * (s * h).sum(1)
            qv = np.cross(s, e1)
            v = f * (d * qv).sum(1)
            t = f * (e2 * qv).sum(1)
            eps = 1e-6
            res |= ok & (u > eps) & (v > eps) & (u + v < 1 - eps) & (t > eps) & (t < 1 - eps)
        return res

    A, B = T[I], T[J]
    hit = seg_hits(A, None, B) | seg_hits(B, None, A)
    found = list(zip(I[hit], J[hit]))
    if len(found) > 500:                                           # no doubt about so many
        return found
    return [(i, j) for i, j in found if really_cross(X[tris[i]], X[tris[j]])]


def fold_report(mesh, model, X, fold):
    """Numbers that say how well the shape matches the drawn mountain/valley."""
    phi = model.angles(X)
    target = model.targets(fold)
    cr = model.crease
    wrong = int(((np.sign(phi[cr]) != np.sign(target[cr])) & (np.abs(phi[cr]) > math.radians(2))).sum())
    lag = np.degrees(np.abs(phi[cr] - target[cr]))
    facet = np.degrees(np.abs(phi[~cr])) if (~cr).any() else np.zeros(1)
    d = X[mesh.bars[:, 1]] - X[mesh.bars[:, 0]]
    strain = np.abs(np.linalg.norm(d, axis=1) - mesh.L0) / mesh.L0
    inter = tri_intersections(X, mesh.tris)
    return dict(fold=fold, wrong=wrong, creases=int(cr.sum()),
                crease_lag_mean=float(lag.mean()), crease_lag_max=float(lag.max()),
                facet_bend_max=float(facet.max()), facet_bend_mean=float(facet.mean()),
                strain_max=float(strain.max()),
                intersections=None if inter is None else len(inter))


def format_report(r):
    s = (f"fold {r['fold']:.0%}: creases reach their angle within {r['crease_lag_mean']:.1f} deg on average"
         f" (worst {r['crease_lag_max']:.1f}); panels bend up to {r['facet_bend_max']:.1f} deg;"
         f" stretch up to {100 * r['strain_max']:.2f}%")
    if r["wrong"]:
        s += f"; {r['wrong']} of {r['creases']} crease segments fold the wrong way"
    if r["intersections"]:
        s += f"; {r['intersections']} triangle pairs pass through each other"
    elif r["intersections"] is None:
        s += "; intersections not checked (too many candidates)"
    return s


# ---------------------------------------------------------------------- load
def load(scad, defines=(), seam=False):
    """scad: a pattern file, or (sheet, creases) as vc.run_openscad gives them."""
    sheet, creases, holes = vc.run_openscad(scad, list(defines)) if isinstance(scad, str) else (*scad, [])
    g = vc.build_graph(sheet, creases)
    faces, inner, T, worst, unreached = vc.fold(g, sheet.get("cutouts", []))
    mesh = Mesh(g, faces, inner, seam=sheet["w"] if seam else None, fold=sheet.get("fold"))
    return dict(sheet=sheet, creases=creases, holes=holes, g=g, faces=faces, inner=inner, T=T, mesh=mesh)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("scad")
    ap.add_argument("-D", dest="defines", action="append", default=[])
    ap.add_argument("--fold", type=float, action="append", help="fold amount 0..1 (repeatable)")
    ap.add_argument("--seam", action="store_true", help="join the left and right edges (tube)")
    ap.add_argument("--png", help="render the last fold amount here")
    ap.add_argument("--view", default="35,30", help="azimuth,elevation in degrees")
    args = ap.parse_args()
    folds = args.fold or [0.3, 0.6, 0.9]
    d = load(args.scad, args.defines, args.seam)
    mesh = d["mesh"]
    print(f"{args.scad}: {mesh.n} vertices, {len(mesh.tris)} triangles, {int((mesh.hmv != 0).sum())} crease hinges")
    states, model = simulate(mesh, folds, seam=d["sheet"]["w"] if args.seam else None)
    for f in folds:
        print("  " + format_report(fold_report(mesh, model, states[f], f)))
    if args.png:
        import render3d
        az, el = map(float, args.view.split(","))
        img = render3d.render(states[folds[-1]], mesh, az=az, el=el, size=(900, 700))
        render3d.save(img, args.png)
        print("  render:", args.png)


if __name__ == "__main__":
    main()
