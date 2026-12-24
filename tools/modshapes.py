#!/usr/bin/env python3
"""Modular pieces and where they go: the shapes under test, placed on a solid.

Every function returns a modsim.Model of paper-thin pieces in their places, joints
threaded but not yet touching anything; Sim.inflate then gives them their thickness.
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import modsim as ms  # noqa: E402
import polyhedra as ph  # noqa: E402

ROOT = os.path.dirname(HERE)
unit = lambda v: v / np.linalg.norm(v)


def polygon(n, L):
    """lib/snapjoint.scad, sj_polygon: a regular polygon, the first corner on the x axis."""
    r = L / 2 / math.sin(math.pi / n)
    return np.array([(r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n)) for k in range(n)])


class Place:
    """The faces of a solid as printed pieces see them: smooth side out, so a piece
    drawn with its grooves up lies with its corners the other way round."""

    def __init__(self, solid, L):
        self.V, F = ph.solid(solid, L)
        self.F = [f[:1] + f[:0:-1] for f in F]                       # counter-clockwise seen from inside
        self.N = [ph.face_normal(self.V, f) for f in F]
        self.C = [self.V[f].mean(0) for f in F]
        self.beside = {(f[i], f[(i + 1) % len(f)]): k for k, f in enumerate(self.F) for i in range(len(f))}

    def only(self, keep):
        """Leave out all faces but these."""
        self.F, self.N, self.C = ([q[k] for k in keep] for q in (self.F, self.N, self.C))
        self.beside = {(f[i], f[(i + 1) % len(f)]): k for k, f in enumerate(self.F) for i in range(len(f))}

    def angle(self):
        """Between two faces, degrees (the same all over for the solids used here)."""
        return 180 - math.degrees(math.acos(float(self.N[0] @ self.N[self.around(0)[0]])))

    def around(self, k):
        """The faces that share an edge with face k."""
        f = self.F[k]
        return [self.beside[(f[(i + 1) % len(f)], f[i])] for i in range(len(f))]

    def lay(self, k, p, P):
        """Flat points p of a piece with corners P, in the plane of face k."""
        A = np.column_stack([P, np.ones(len(P))])
        M = np.linalg.lstsq(A, self.V[self.F[k]], rcond=None)[0]
        return np.column_stack([p, np.ones(len(p))]) @ M


def along(profile, s):
    """Points at lengths s along a bent line [(y, z), ...]."""
    Q = np.array(profile, float)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]
    return np.interp(s, d, Q[:, 0]), np.interp(s, d, Q[:, 1])


def snap(solid, L, scad, defines=(), h=3.5, fine=0.9, thin=0.12):
    """Snap tiles (and covered tiles without their covers): every tongue over the
    neighbour's edge, through its slit and under it."""
    at = Place(solid, L)
    flats, pieces = {}, []
    for k, f in enumerate(at.F):
        n = len(f)
        P = polygon(n, L)
        if n not in flats:
            U = (np.roll(P, -1, 0) - P) / L
            folds = [(p + u * (L / 4 - 3.3), p + u * (L / 4 + 3.3)) for p, u in zip(P, U)]
            o = ms.outlines(scad, [f"sides={n}", f"edge={L}", *defines], at=0.1, inset=0.2)
            busy = [p + u * (L / 4 + x) + np.array([u[1], -u[0]]) * y for p, u in zip(P, U) for x in (-3, -1, 1, 3) for y in np.arange(0, 6, 0.8)]
            flats[n] = ms.meshed(*o[0], folds, h=h, fine=fine, busy=busy)
        m = flats[n]
        X = at.lay(k, m.V, P)
        for i in range(n):
            a, b = f[i], f[(i + 1) % n]
            u = (P[(i + 1) % n] - P[i]) / L
            s = -(m.V - P[i]) @ np.array([-u[1], u[0]])               # how far beyond the fold line
            on = s > 1e-6
            g = at.beside[(b, a)]
            e = unit(at.V[b] - at.V[a])
            inn = at.C[g] - at.V[a]
            inn = unit(inn - (inn @ e) * e)
            y, z = along([(0, 0), (0.3, thin), (2.6, thin), (3.7, -thin), (30, -thin)], s[on])
            X[on] = at.V[a] + ((m.V[on] - P[i]) @ u)[:, None] * e + y[:, None] * inn + z[:, None] * at.N[g]
        pieces.append((m, X))
    M = ms.Model(pieces)
    M.place, M.L = at, L
    M.corner = []                                                    # per piece: the points nearest to its corners
    for k, f in enumerate(at.F):
        P, m = polygon(len(f), L), flats[len(f)]
        M.corner.append([M.at[k] + int(np.argmin(np.linalg.norm(m.V - p, axis=1))) for p in P])
    return M


def seams(M, X, X0):
    """How far neighbouring pieces have parted or slid at the two ends of every edge,
    beyond where they should be (X0), mm. However the model as a whole lies."""
    import foldsim
    c = np.concatenate(M.corner)
    Y = np.array(X)
    Y[c] = foldsim.kabsch(X[c], X0[c])
    X, out, at = Y, [], M.place
    for k, f in enumerate(at.F):
        for i in range(len(f)):
            a, b = f[i], f[(i + 1) % len(f)]
            g = at.beside.get((b, a), -1)
            if g < k:
                continue
            j = at.F[g].index(b)
            n = len(at.F[g])
            for p, q in ((M.corner[k][i], M.corner[g][(j + 1) % n]), (M.corner[k][(i + 1) % len(f)], M.corner[g][j])):
                out.append(np.linalg.norm((X[p] - X[q]) - (X0[p] - X0[q])))
    return np.array(out)


def drift(M, X, X0, rigid=True):
    """Largest distance of any corner from its exact place, the model as a whole moved to fit best."""
    import foldsim
    c = np.concatenate(M.corner)
    Y = foldsim.kabsch(X[c], X0[c]) if rigid else X[c]
    return np.linalg.norm(Y - X0[c], axis=1)


def thickness(defines, usual=0.6):
    """Sheet thickness among settings for a drawing."""
    return float(next((d.split("=")[1] for d in defines if d.startswith("sheetthickness=")), usual))


def crossing(solid, L, scad, defines=(), h=3.5, fine=1.0, keys=(), key=(), near=False):
    """Flat pieces lying in the faces of the solid, crossing each other along its edges.
    The pieces keys are drawn with the sizes key as well. near: only piece 0 and those
    that share an edge with it, or only so many of them."""
    at = Place(solid, L)
    defines = [f"angle={at.angle():.3f}", *defines]
    if near:
        keep = [0, *at.around(0)[:None if near is True else near]]
        at.only(keep)
        keys = [keep.index(k) for k in keys if k in keep]
    t = thickness(defines)
    flats, pieces = {}, []
    for k, f in enumerate(at.F):
        n = len(f)
        P = polygon(n, L)
        n = (n, k in keys)
        if n not in flats:
            o = ms.outlines(scad, [f"sides={n[0]}", f"edge={L}", *defines, *(key if n[1] else ())], at=0.1, inset=t / 2)
            assert len(o) == 1, "the piece falls apart"
            U = (np.roll(P, -1, 0) - P) / L
            busy = [(p + q) / 2 + u * x + np.array([u[1], -u[0]]) * y for p, q, u in zip(P, np.roll(P, -1, 0), U) for x in np.arange(-10, 14, 2) for y in (-2, 0, 2)]
            flats[n] = ms.meshed(*o[0], (), h=h, fine=fine, t=t, busy=busy)
        m = flats[n]
        pieces.append((m, at.lay(k, m.V, P)))
    M = ms.Model(pieces)
    M.place, M.L = at, L
    M.corner = [[M.at[k] + int(np.argmin(np.linalg.norm(flats[len(f), k in keys].V - p, axis=1))) for p in polygon(len(f), L)] for k, f in enumerate(at.F)]
    return M


# ------------------------------------------------ the way in, for stiff pieces
class WayIn:
    """How a last piece can be twisted into its place, all sides at once.

    Two flat sheets meet in a line. Whatever both have on that line is in the way.
    For every turn and height of the last piece this adds up what is in the way at one
    edge (all edges are alike), then looks for the way in that needs the least: 0 means
    stiff pieces go in without bending at all."""

    def __init__(self, solid, L, scad, defines=(), key=None, thick=None, turns=np.arange(-6, 46, 1.0), lifts=np.arange(-1.5, 9.01, 0.25)):
        from matplotlib.path import Path
        at = Place(solid, L)
        defines = [f"angle={at.angle():.3f}", *defines]
        self.turns, self.lifts = turns, lifts
        shape = {}
        for n in [("last", len(at.F[0])), *{len(f) for f in at.F}]:
            last = isinstance(n, tuple)
            o = ms.outlines(scad, [f"sides={n[1] if last else n}", f"edge={L}", *defines, *((key or ()) if last else ())], at=0.1, inset=0.0)
            assert len(o) == 1, "the piece falls apart"
            shape[n if not last else "last"] = [Path(np.vstack([c, c[:1]])) for c in (o[0][0], *o[0][1])]
        inside = lambda n, q: shape[n][0].contains_points(q) & ~np.any([h.contains_points(q) for h in shape[n][1:]], axis=0) if len(shape[n]) > 1 else shape[n][0].contains_points(q)
        f = at.F[0]
        n = len(f)
        P = polygon(n, L)
        frame = lambda k: self._frame(at, k, polygon(len(at.F[k]), L))
        o0, a0, b0 = frame(0)
        N0 = at.N[0]
        a, b = f[0], f[1]
        g = at.beside[(b, a)]
        o1, a1, b1 = frame(g)
        N1 = at.N[g]
        mid, d = (at.V[a] + at.V[b]) / 2, unit(at.V[b] - at.V[a])
        s = np.arange(-22, 22, 0.1)
        self.way = np.zeros((len(turns), len(lifts)))
        half = (thick or thickness(defines)) / 2
        for i, turn in enumerate(turns):
            c, k = np.cos(-np.radians(turn)), np.sin(-np.radians(turn))
            for j, z in enumerate(lifts):
                worst = 0.0
                for p in (-half, half):                                    # the two faces of each sheet
                    for q in (-half, half):
                        A = np.array([N0, N1, d])
                        x0 = np.linalg.solve(A, [N0 @ o0 + z + p, N1 @ o1 + q, d @ mid])
                        X = x0 + s[:, None] * d
                        u = np.column_stack([(X - o0) @ a0, (X - o0) @ b0]) @ np.array([[c, -k], [k, c]])
                        v = np.column_stack([(X - o1) @ a1, (X - o1) @ b1])
                        worst = max(worst, 0.1 * (inside("last", u) & inside(len(at.F[g]), v)).sum())
                self.way[i, j] = worst

    @staticmethod
    def _frame(at, k, P):
        o, ex, ey = (at.lay(k, np.array(p, float)[None], P)[0] for p in ((0, 0), (1, 0), (0, 1)))
        return o, ex - o, ey - o

    def roomy(self, turn=2, lift=2):
        """The way for a hand, which isn't exact: what is in the way within so many steps of
        turn and lift counts too, less than what is in the way itself."""
        W = self.way
        wide = W.copy()
        for a in range(-turn, turn + 1):
            for b in range(-lift, lift + 1):
                i = np.clip(np.arange(W.shape[0]) + a, 0, W.shape[0] - 1)
                j = np.clip(np.arange(W.shape[1]) + b, 0, W.shape[1] - 1)
                wide = np.maximum(wide, W[np.ix_(i, j)])
        return self.best(W + 0.2 * wide, total=True)

    def best(self, W=None, total=False):
        """The least that is ever in the way (mm of edge), and the way: [(turn, lift, in the
        way)]. total: the least all along the way, not the least at the worst place."""
        import heapq
        W = self.way if W is None else W
        join = (lambda w, v: w + v + 0.002) if total else max
        i0, j0 = int(np.argmin(np.abs(self.turns))), int(np.argmin(np.abs(self.lifts)))
        D = np.full(W.shape, np.inf)
        back = {}
        D[i0, j0] = W[i0, j0]
        Q = [(D[i0, j0], 0.0, i0, j0)]
        while Q:
            w, l, i, j = heapq.heappop(Q)
            if w > D[i, j]:
                continue
            if j == len(self.lifts) - 1:
                way = [(i, j)]
                while way[-1] in back:
                    way.append(back[way[-1]])
                return w, [(float(self.turns[a]), float(self.lifts[b]), float(W[a, b])) for a, b in way]
            for a, b in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1), (i + 1, j + 1), (i - 1, j + 1)):
                if 0 <= a < W.shape[0] and 0 <= b < W.shape[1] and join(w, W[a, b]) < D[a, b] - 1e-9:
                    D[a, b] = join(w, W[a, b])
                    back[(a, b)] = (i, j)
                    heapq.heappush(Q, (D[a, b], l + 1, a, b))
        return np.inf, []
