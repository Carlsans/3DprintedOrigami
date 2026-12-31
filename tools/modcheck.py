#!/usr/bin/env python3
"""Checks what tools/modproof.py wrote, without its simulator or contact library.

    python3 tools/modcheck.py RESULT [RESULT ...]      # RESULT.json and RESULT.npz
    python3 tools/modcheck.py --break RESULT           # must turn down models broken on purpose

For every result it works out again, from the shapes alone:
  drawing   the tiles are the printed ones: same area as the drawing, corners on the solid
  apart     no two sheets are ever closer than their thickness, in any picture
  through   and none passes through another between two pictures
  flat      nothing is stretched, or bent for good (PETG: 2.5 %)
  sits      at the end no edge gapes and no corner is out of place by 0.5 mm or more
  wobble    how far a corner of a stiff tile can go in the play of the slits, without
            friction, whatever pushes it (linear programme): the shape alone holds it

Folded units (fold3, fold6, fold12, fold30 and the bigger ones) are two stiff wings and a hinge here; only
their crease may bend further than the limit.
"""
import argparse, json, os, sys

import numpy as np
from scipy.spatial import cKDTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import polyhedra as ph  # noqa: E402

MOST, LIMIT = 0.5, 2.5                                                     # mm, %
SCAD = os.path.join(HERE, "../modular/twist-tiles/twisttiles.scad")
FOLD = os.path.join(HERE, "../modular/fold-units/foldunit.scad")
BASE = {"fold3": "dihedron", "fold6": "tetrahedron", "fold12": "octahedron", "fold30": "icosahedron",
        "fold36": "raised-cube", "fold48": "big-octahedron", "fold90": "raised-dodecahedron", "fold120": "big-icosahedron"}


def fitted(X, Y, Z=None):
    """X moved as one stiff body onto Y; or Z, moved along with X."""
    a, b = X.mean(0), Y.mean(0)
    U, _, W = np.linalg.svd((X - a).T @ (Y - b))
    D = np.diag([1, 1, np.sign(np.linalg.det(U @ W))])
    return ((X if Z is None else Z) - a) @ U @ D @ W + b


def near_triangle(p, a, b, c):
    """Points of the triangles nearest to p, all (n, 3): nearest of the inside and three sides."""
    ab, ac, n = b - a, c - a, np.cross(b - a, c - a)
    nn = (n * n).sum(1)
    w = p - a
    v = (np.cross(w, ac) * n).sum(1) / nn
    u = (np.cross(ab, w) * n).sum(1) / nn
    best = a + v[:, None] * ab + u[:, None] * ac
    d = np.where((v >= 0) & (u >= 0) & (u + v <= 1), np.linalg.norm(p - best, axis=1), np.inf)
    for q, r in ((a, b), (b, c), (c, a)):
        e = r - q
        s = np.clip(((p - q) * e).sum(1) / (e * e).sum(1), 0, 1)
        x = q + s[:, None] * e
        k = np.linalg.norm(p - x, axis=1)
        best = np.where((k < d)[:, None], x, best)
        d = np.minimum(d, k)
    return best


def near_edges(p, q, r, s):
    """Nearest points of the lines p-q and r-s, all (n, 3)."""
    d1, d2, w = q - p, s - r, p - r
    a, e, f, c, b = (d1 * d1).sum(1), (d2 * d2).sum(1), (d2 * w).sum(1), (d1 * w).sum(1), (d1 * d2).sum(1)
    den = a * e - b * b
    u = np.where(den > 1e-9 * a * e, np.clip((b * f - c * e) / np.where(den > 0, den, 1), 0, 1), 0.0)
    v = np.clip((b * u + f) / e, 0, 1)
    u = np.clip((b * v - c) / a, 0, 1)
    return p + u[:, None] * d1, r + v[:, None] * d2


class Shape:
    def __init__(self, tris, part):
        self.T, self.part = tris, part
        e = np.sort(np.concatenate([tris[:, [0, 1]], tris[:, [1, 2]], tris[:, [2, 0]]]), 1)
        self.E, k = np.unique(e, axis=0, return_counts=True)
        self.rim = self.E[k == 1]
        side = {}
        for t in tris.tolist():
            for i in range(3):
                side.setdefault(tuple(sorted((t[i], t[(i + 1) % 3]))), []).append(t[(i + 2) % 3])
        self.H = np.array([(*e, *o) for e, o in side.items() if len(o) == 2])

    def close(self, X, reach):
        """Pairs of nearest points of different pieces, closer than reach: (points on one, on
        the other, vertices and weights of both)."""
        out = []
        size = max(np.linalg.norm(X[self.E[:, 0]] - X[self.E[:, 1]], axis=1).max(), 1.0)
        mid = X[self.T].mean(1)
        tree = cKDTree(mid)
        hit = tree.query_ball_point(X, reach + size)
        v = np.repeat(np.arange(len(X)), [len(h) for h in hit])
        f = np.concatenate([np.array(h, int) for h in hit]) if len(v) else np.zeros(0, int)
        ok = self.part[v] != self.part[self.T[f, 0]]
        v, f = v[ok], f[ok]
        q = near_triangle(X[v], *X[self.T[f]].transpose(1, 0, 2))
        out.append((X[v], q, self.part[v], self.part[self.T[f, 0]]))
        pairs = cKDTree(X[self.E].mean(1)).query_pairs(reach + size, output_type="ndarray")
        pairs = pairs[self.part[self.E[pairs[:, 0], 0]] != self.part[self.E[pairs[:, 1], 0]]]
        a, b = self.E[pairs[:, 0]], self.E[pairs[:, 1]]
        p, q = near_edges(X[a[:, 0]], X[a[:, 1]], X[b[:, 0]], X[b[:, 1]])
        out.append((p, q, self.part[a[:, 0]], self.part[b[:, 0]]))
        p, q, i, j = (np.concatenate(z) for z in zip(*out))
        d = np.linalg.norm(p - q, axis=1)
        k = d < reach
        return p[k], q[k], i[k], j[k], d[k]

    def cut(self, X):
        """How many edges of one piece go through a triangle of another."""
        reach = np.linalg.norm(X[self.E[:, 0]] - X[self.E[:, 1]], axis=1).max()
        hit = cKDTree(X[self.T].mean(1)).query_ball_point(X[self.E].mean(1), 1.2 * reach)
        e = np.repeat(np.arange(len(self.E)), [len(h) for h in hit])
        f = np.concatenate([np.array(h, int) for h in hit])
        ok = self.part[self.E[e, 0]] != self.part[self.T[f, 0]]
        e, f = e[ok], f[ok]
        p, d = X[self.E[e, 0]], X[self.E[e, 1]] - X[self.E[e, 0]]
        a, b, c = X[self.T[f]].transpose(1, 0, 2)
        n = np.cross(b - a, c - a)
        dn = (d * n).sum(1)
        s = ((a - p) * n).sum(1) / np.where(dn == 0, 1e-30, dn)
        w = p + s[:, None] * d - a
        nn = (n * n).sum(1)
        v, u = (np.cross(w, c - a) * n).sum(1) / nn, (np.cross(b - a, w) * n).sum(1) / nn
        return int(((s > 0) & (s < 1) & (v > 0) & (u > 0) & (u + v < 1)).sum())

    def strain(self, X, X0, t, crease=None):
        """Stretch of the edges, and bending strain at the surface, %. crease: the hinges that are one."""
        L0, L = (np.linalg.norm(Y[self.E[:, 0]] - Y[self.E[:, 1]], axis=1) for Y in (X0, X))
        i, j, k, l = self.H.T
        e = X[j] - X[i]
        n1, n2 = np.cross(e, X[k] - X[i]), np.cross(X[l] - X[i], e)
        le = np.linalg.norm(e, axis=1)
        A1, A2 = np.linalg.norm(n1, axis=1), np.linalg.norm(n2, axis=1)
        th = np.arctan2((np.cross(n1, n2) * e).sum(1) / le, (n1 * n2).sum(1))
        return 100 * float(np.percentile(abs(L / L0 - 1), 99.5)), 100 * float(np.percentile((abs(th) * 3 * le / (A1 + A2) * t / 2)[slice(None) if crease is None else ~crease], 99.5))


class Solid:
    """Where the corners belong, from tools/polyhedra.py alone."""

    def __init__(self, X0, part, solid, L):
        base, tip = (solid.split("@")[0].split("-") + ["90"])[:2]                          # fold30-105: rhombic units with 105 degrees at the tips
        self.folded, self.tip = base in BASE, float(tip)
        if self.folded:                                                    # a corner of a cube stands on every triangle, the units over its sides
            a = 2 * L * np.sin(np.radians(self.tip / 2))                   # or a lower point, if the units are rhombic
            V, B = ph.solid(BASE[base], a)
            T = [V[f].mean(0) + (L * L - a * a / 3) ** 0.5 * ph.face_normal(V, f) for f in B]
            tip = {(f[i], f[(i + 1) % 3]): len(V) + k for k, f in enumerate(B) for i in range(3)}
            F = [(a, tip[a, b], b, tip[b, a]) for a, b in tip if a < b]
            V = np.vstack([V, T])
        else:
            V, F = ph.solid(solid, L)
        self.V, self.face, self.corner, self.off = V, [], [], 0.0
        self.wing = 2 * part                                               # stiff bodies: a tile, or a wing of a unit
        for k in range(part.max() + 1):
            me = np.flatnonzero(part == k)
            c = X0[me].mean(0)
            f = min(F, key=lambda f: np.linalg.norm(V[list(f)].mean(0) - c))      # the face it lies in
            f = list(f)
            if self.folded:
                far = []
                for t in (f[1], f[3]):
                    n = np.cross(V[f[0]] - V[t], V[f[2]] - V[t])
                    far.append(np.abs((X0[me] - V[t]) @ n) / np.linalg.norm(n))
                    out = V[t] - (V[f[0]] + V[f[2]]) / 2
                    far[-1] = np.where((X0[me] - V[f[0]]) @ out > -0.05, far[-1], np.inf)      # only on its own side of the crease
                self.wing[me] += np.argmin(far, 0)
                self.off = max(self.off, np.min(far, 0).max())
            else:
                N = np.linalg.svd(X0[me] - c)[2][2]
                self.off = max(self.off, np.abs((X0[me] - V[f].mean(0)) @ N).max())
            self.face.append(f)
            self.corner.append([int(me[np.argmin(np.linalg.norm(X0[me] - V[v], axis=1))]) for v in f])

    def end(self, Y, X0, k, i, side):
        """How far corner i of piece k is from its place, by the sheet on that side of it. If the
        corner is cut off, the stiff motion of the sheet left near it tells where it would be."""
        q, v = self.corner[k][i], self.V[self.face[k][i]]
        short = np.linalg.norm(X0[q] - v)
        if short < 3:
            return Y[q] - X0[q]
        near = (self.wing // 2 == k) & (np.linalg.norm(X0 - v, axis=1) < short + 10)
        if self.folded:
            near &= self.wing % 2 == (0 if side < 2 else 1)
        return fitted(X0[near], Y[near], v) - v

    def crease(self, X0, part, H):
        """The hinges on the crease of their unit."""
        if not self.folded:
            return None
        a, b = (self.V[np.array([f[i] for f in self.face])][part[H[:, 0]]] for i in (0, 2))
        u = (b - a) / np.linalg.norm(b - a, axis=1)[:, None]
        far = lambda i: np.linalg.norm(np.cross(X0[H[:, i]] - a, u), axis=1)
        return (far(0) < 0.05) & (far(1) < 0.05)

    def sits(self, X, X0):
        c = np.concatenate(self.corner)
        Y = fitted(X[c], X0[c], X)
        where, far = {}, []
        for k, f in enumerate(self.face):
            for i in range(len(f)):
                j = (i + 1) % len(f)
                d = {f[i]: self.end(Y, X0, k, i, i), f[j]: self.end(Y, X0, k, j, i)}
                far += [np.linalg.norm(x) for x in d.values()]
                where.setdefault(frozenset(d), []).append(d)
        gaps = [np.linalg.norm(w[0][v] - w[1][v]) for e, w in where.items() if len(w) == 2 for v in e]
        return float(max(gaps)), float(max(far))


def area(sides, L, defines, angle, scad=SCAD, folded=False):
    """Of the drawing, from the file that is printed; and its thickness."""
    import re, subprocess, tempfile
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(["openscad", "-o", d + "/a.stl", *[x for q in (f"sides={sides}", f"edge={L}", f"angle={angle:.3f}", *defines) for x in ("-D", q)], scad], check=True, capture_output=True)
        P = np.array([[float(x) for x in q] for q in re.findall(r"vertex\s+(\S+)\s+(\S+)\s+(\S+)", open(d + "/a.stl").read())]).reshape(-1, 3, 3)
    t = np.ptp(P[..., 2])
    if folded:                                                             # the first layer: the crease is thinner
        P = P[np.ptp(P[..., 2], axis=1) < 1e-6]
        P = P[P[:, 0, 2] < 1e-6]
        return np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1).sum() / 2, t
    return abs(np.einsum("ij,ij->i", P[:, 0], np.cross(P[:, 1], P[:, 2])).sum() / 6) / t, t


def wobble(S, X0, C, t, reach=1.5):
    """Stiff tiles, no friction: the furthest any corner can go before sheets touch."""
    from scipy.optimize import linprog
    p, q, i, j, d = S.close(X0, t + reach)
    n = (p - q) / d[:, None]
    m, eq = S.part.max() + 1, None
    if C.folded:                                                           # wings, joined by their creases
        side = lambda x, k: np.array([2 * u + int(np.argmax([(y - C.V[C.face[u][0]]) @ (C.V[C.face[u][w]] - (C.V[C.face[u][0]] + C.V[C.face[u][2]]) / 2) for w in (1, 3)])) for y, u in zip(x, k)])
        i, j, m, eq = side(p, i), side(q, j), 2 * m, []
        for u, f in enumerate(C.face):
            for v in (C.V[f[0]], C.V[f[2]]):
                for a in np.eye(3):
                    row = np.zeros(6 * m)
                    row[12 * u:12 * u + 6], row[12 * u + 6:12 * u + 12] = (*a, *np.cross(v, a)), (*-a, *-np.cross(v, a))
                    eq.append(row)
        eq = np.array(eq)
    G = np.zeros((len(d), 6 * m))
    r = np.arange(len(d))[:, None]
    G[r, 6 * i[:, None] + np.arange(3)] = -n
    G[r, 6 * i[:, None] + np.arange(3, 6)] = -np.cross(p, n)
    G[r, 6 * j[:, None] + np.arange(3)] = n
    G[r, 6 * j[:, None] + np.arange(3, 6)] = np.cross(q, n)
    key = np.unique(np.round(np.column_stack([G, d]), 2), axis=0, return_index=True)[1]
    G, h = G[key], (d - t)[key]
    bounds = [(0, 0)] * 6 + [(-5, 5), (-5, 5), (-5, 5), (-.2, .2), (-.2, .2), (-.2, .2)] * (m - 1)      # the first tile stays where it is
    worst = 0.0
    k, me = 1, S.part == 1                                                 # one beside the held one
    x = X0[C.corner[k]]
    if C.folded:                                                           # the wing that shares a side with wing 0
        f = C.face[0]
        u, g = next((u, g) for u, g in enumerate(C.face) if u and f[1] in g and f[0] in g)
        w = 1 if f[1] == g[1] else 3
        k, x = 2 * u + (w == 3), C.V[[g[0], g[w], g[2]]]
        me = C.wing == k
    c = X0[me].mean(0)
    N = np.linalg.svd(X0[me] - c)[2][2]
    for y in x:
        out = (y - c) / np.linalg.norm(y - c)
        for u in (N, -N, np.cross(N, out), -np.cross(N, out), out, -out):
            f = np.zeros(6 * m)
            f[6 * k:6 * k + 3], f[6 * k + 3:6 * k + 6] = -u, -np.cross(y, u)
            r = linprog(f, A_ub=G, b_ub=np.maximum(h, 0), A_eq=eq, b_eq=None if eq is None else np.zeros(len(eq)), bounds=bounds, method="highs")
            worst = max(worst, -r.fun if r.success else np.inf)
    return float(worst)


def check(name, change=None, log=print, play=True):
    r = json.load(open(name + ".json"))
    d = np.load(name + ".npz")
    X0, part, T, film = d["X0"].astype(float), d["part"], d["tris"], d["frames"].astype(float)
    if change:
        film = change(film, part, T)
    S = Shape(T, part)
    C = Solid(X0, part, r["solid"], r["edge"])
    bad, say = [], {}

    def test(what, ok, text):
        say[what] = text
        if not ok:
            bad.append(what)

    f0 = C.face[0]
    angle, shape = 90.0, []
    if C.folded and C.tip != 90:                                           # between the wings that meet at a side
        shape = [f"tip={C.tip}"]
        f1 = next(f for f in C.face[1:] if len({f0[0], f0[1]} & set(f)) == 2)
        n0 = np.cross(C.V[f0[1]] - C.V[f0[0]], C.V[f0[2]] - C.V[f0[0]])
        other = f1[1] if f1[1] in f0[:2] else f1[3]
        n1 = np.cross(C.V[other] - C.V[f1[0]], C.V[f1[2]] - C.V[f1[0]]) * (1 if other == f1[1] else -1)
        angle = 180 - np.degrees(np.arccos(n0 @ n1 / np.linalg.norm(n0) / np.linalg.norm(n1)))
    if not C.folded:
        f1 = next(f for f in C.face[1:] if len(set(f) & set(f0)) == 2)
        n0, n1 = (ph.face_normal(C.V, f) for f in (f0, f1))
        angle = 180 - np.degrees(np.arccos(n0 @ n1))
    A, t = area(len(f0), r["edge"], [*shape, *r["sizes"]], angle, os.path.join(os.path.dirname(FOLD), r.get("scad") or os.path.basename(FOLD)) if C.folded else SCAD, C.folded)
    crease = C.crease(X0, part, S.H)
    me = T[part[T[:, 0]] == 0]
    mesh = 0.5 * np.linalg.norm(np.cross(X0[me[:, 1]] - X0[me[:, 0]], X0[me[:, 2]] - X0[me[:, 0]]), axis=1).sum()
    rim = S.rim[part[S.rim[:, 0]] == 0]
    mesh += t / 2 * np.linalg.norm(X0[rim[:, 0]] - X0[rim[:, 1]], axis=1).sum()        # the mesh is drawn half a sheet inside
    test("drawing", abs(mesh / A - 1) < 0.01 and C.off < 1e-3, f"{mesh:.0f} mm2 of {A:.0f}, {t:g} mm thick, {C.off:.4f} mm off its face")
    last = "last" in r
    use = [k for k in range(len(film)) if k or not last]
    least = min((S.close(film[k], 1.2 * t)[4].min(initial=np.inf), k) for k in range(len(film)))
    test("apart", least[0] > 0.97 * t, f"never closer than {least[0]:.3f} mm")
    cuts = 0
    for k in range(len(film)):
        cuts += S.cut(film[k])
        if last and k and k <= r.get("home_frame", len(film)):
            for q in (0.25, 0.5, 0.75):
                cuts += S.cut((1 - q) * film[k - 1] + q * film[k])
    test("through", cuts == 0, f"{cuts} edges through a sheet, {len(film)} pictures")
    end = r.get("home_frame", len(film) - 1 if last else 2)
    between = set(r["last"].get("between", ())) if last else ()            # on the way of a jump, not at rest: only good for what goes through what
    way = [S.strain(film[k], X0, t, crease) for k in ([k for k in use[:end + 1] if k not in between] if last else [end])]
    test("flat", max(w[0] for w in way) < 1 and max(w[1] for w in way) < LIMIT, f"stretched {max(w[0] for w in way):.2f} %, bent {max(w[1] for w in way):.2f} %")
    g, o = C.sits(film[end], X0)
    test("sits", g < MOST and o < MOST, f"edges gape {g:.2f} mm, corners {o:.2f} mm out of place")
    if play and not last:
        w = wobble(S, X0, C, t)
        test("wobble", w < 3 * MOST, f"a stiff tile's corner can go {w:.2f} mm from its neighbour")
    log(f"{os.path.basename(name)}: {'OK' if not bad else 'TURNED DOWN: ' + ', '.join(bad)}")
    for k, v in say.items():
        log(f"    {'  ' if k not in bad else '! '}{k:8s}{v}")
    return not bad, bad, say


def broken(name):
    """The same model, spoilt: every one must be turned down, and for the right reason."""
    r = json.load(open(name + ".json"))

    def moved(film, part, T):                                              # one tile 1 mm out of place
        film = film.copy()
        film[-1 if "last" in r else 2][part == 1] += (0.6, 0.6, 0.53)
        return film

    def through(film, part, T):                                            # one tile halfway into the model
        film = film.copy()
        me = part == 0
        c = film[:, ~me].mean(1, keepdims=True)
        film[:, me] += 0.3 * (c - film[:, me].mean(1, keepdims=True))
        return film

    def stretched(film, part, T):
        film = film.copy()
        me = part == 1
        film[:, me] = (film[:, me] - film[:, me].mean(1, keepdims=True)) * 1.03 + film[:, me].mean(1, keepdims=True)
        return film

    fine = True
    for what, change, why in (("a tile 1 mm out of place", moved, "sits"), ("a tile pushed into the others", through, "through"), ("a tile 3 % too big", stretched, "flat")):
        ok, bad, _ = check(name, change, log=lambda *a: None, play=False)
        good = why in bad
        fine &= good
        print(f"    {what}: {'turned down (' + ', '.join(bad) + ')' if good else 'NOT NOTICED'}")
    return fine


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("result", nargs="+")
    ap.add_argument("--break", dest="spoil", action="store_true")
    a = ap.parse_args()
    a.result = [q[:-5] if q.endswith(".json") else q for q in a.result]
    ok = [broken(q) if a.spoil else check(q)[0] for q in a.result]
    sys.exit(0 if all(ok) else 1)
