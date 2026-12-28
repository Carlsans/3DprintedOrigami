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
        self.L = L
        self.F = [f[:1] + f[:0:-1] for f in F]                       # counter-clockwise seen from inside
        self.N = [ph.face_normal(self.V, f) for f in F]
        self.C = [self.V[f].mean(0) for f in F]
        self.beside = {(f[i], f[(i + 1) % len(f)]): k for k, f in enumerate(self.F) for i in range(len(f))}

    def only(self, keep):
        """Leave out all faces but these."""
        self.F, self.N, self.C = ([q[k] for k in keep] for q in (self.F, self.N, self.C))
        self.beside = {(f[i], f[(i + 1) % len(f)]): k for k, f in enumerate(self.F) for i in range(len(f))}

    def outline(self, k):
        """Corners of the flat piece k."""
        return polygon(len(self.F[k]), self.L)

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


# One square with a fold from corner to corner, a unit on every edge of these. As in every
# Sonobe model, a pyramid of three wings stands on each triangle, and wings meet at 90 degrees.
# fold30-105: rhombic units instead, with 105 degrees at the tips: lower pyramids, a flatter fold.
FOLDED = {"fold3": "dihedron", "fold6": "tetrahedron", "fold12": "octahedron", "fold30": "icosahedron",
          "fold36": "raised-cube", "fold48": "big-octahedron", "fold90": "raised-dodecahedron", "fold120": "big-icosahedron"}


def is_folded(solid):
    return solid.split("-")[0].split("@")[0] in FOLDED


def tip_of(solid):
    return float((solid.split("@")[0].split("-") + ["90"])[1])


class Wings(Place):
    """Where folded squares go: corner 0 and 2 on an edge of the base, 1 and 3 the tips of
    the pyramids left and right of it. L: side of the square. If the units of a
    model aren't all folded alike, unit 0 (the last one in, for modproof) is of the flattest
    kind, or with fold36@steep of the steepest."""

    def __init__(self, name, L):
        self.tip, self.L = tip_of(name), L
        V, F = ph.solid(FOLDED[name.split("@")[0].split("-")[0]], 2 * L * math.sin(math.radians(self.tip / 2)))
        T = ph.tips(V, F, self.tip)
        self.V, self.F = np.vstack([V, T]), []
        left = {(f[i], f[(i + 1) % 3]): len(V) + k for k, f in enumerate(F) for i in range(3)}
        for (a, b), tip in left.items():
            if a < b:
                self.F.append([a, tip, b, left[b, a]])               # counter-clockwise seen from inside
        self._sides()
        folds = [round(self.fold(k)) for k in range(len(self.F))]
        if len(set(folds)) > 1:
            first = folds.index((min if name.endswith("@steep") else max)(folds))
            self.F = self.F[first:] + self.F[:first]
            self._sides()

    def _sides(self):
        V = self.V
        self.W = [[unit(np.cross(V[f[i]] - V[f[0]], V[f[j]] - V[f[0]])) for i, j in ((2, 1), (3, 2))] for f in self.F]      # normals of the two wings, outwards
        self.N = [unit(a + b) for a, b in self.W]
        self.C = [(V[f[0]] + V[f[2]]) / 2 for f in self.F]
        self.beside = {(f[i], f[(i + 1) % 4]): k for k, f in enumerate(self.F) for i in range(4)}

    def only(self, keep):
        self.F = [self.F[k] for k in keep]
        self._sides()

    def outline(self, k):
        w = math.radians(self.tip / 2)
        return self.L * np.array([(math.sin(w), 0), (0, math.cos(w)), (-math.sin(w), 0), (0, -math.cos(w))])

    def angle(self):
        f = self.F[0]
        g = self.beside[(f[1], f[0])]
        i = self.F[g].index(f[1])
        return 180 - math.degrees(math.acos(np.clip(self.W[0][0] @ self.W[g][i // 2], -1, 1)))

    def fold(self, k=0):
        """Degrees the unit is folded; + : a ridge seen from outside, - : a valley."""
        a, b = self.W[k]
        f = self.F[k]
        way = np.sign((self.V[f[1]] - self.C[k]) @ b)
        return -float(way * math.degrees(math.acos(np.clip(a @ b, -1, 1))))

    def lay(self, k, p, P):
        p = np.asarray(p, float)
        out = np.zeros((len(p), 3))
        for wing, c in ((p[:, 1] >= 0, (0, 1, 2)), (p[:, 1] < 0, (0, 3, 2))):
            M = np.linalg.solve(np.column_stack([P[list(c)], np.ones(3)]), self.V[[self.F[k][i] for i in c]])
            out[wing] = np.column_stack([p[wing], np.ones(wing.sum())]) @ M
        return out

    def by_wing(self):
        """Only one wing of unit 0 has neighbours: the hand turns and lifts that wing in its own plane, and
        the other one comes along. (Turned about the middle of a steep fold it would hit them.)"""
        f = self.F[0]
        w = {i // 2 for i in range(4) if (f[(i + 1) % 4], f[i]) in self.beside}
        assert len(w) == 1, "both wings have neighbours"
        self.N[0], self.one = self.W[0][w.pop()], True

    one = False

    def held(self, k, p, P, turn=0.0, up=0.0, lift=0.0, own=False):
        """Unit k in the hand: both wings swung outwards about the crease, their edges up mm
        above their place, then the whole of it turned about the middle and lifted. own: every
        wing turned in its own plane instead, as it has to go through the slits (the sheet
        can't do that without twisting a little)."""
        p = np.asarray(p, float)
        a = np.arcsin(np.clip(2 * up / (P[1] @ P[1]) ** 0.5, -0.9, 0.9))
        C, N = self.C[k], self.N[k]
        c = unit(self.V[self.F[k][0]] - C)
        d = np.outer(p[:, 0], c)
        for i, wing in enumerate((p[:, 1] >= 0, p[:, 1] < 0)):
            away = unit(self.V[self.F[k][1 + 2 * i]] - C)
            d[wing] += np.abs(p[wing, 1])[:, None] * (away * math.cos(a) + self.W[k][i] * math.sin(a))
        ex, ey = c, self.V[self.F[k][1]] - self.V[self.F[k][3]]
        w = -np.radians(turn) * np.sign(np.cross(ex, ey) @ N)
        n = np.tile(N, (len(p), 1))
        if own and not self.one:
            for i, wing in enumerate((p[:, 1] >= 0, p[:, 1] < 0)):
                away = unit(self.V[self.F[k][1 + 2 * i]] - C)
                n[wing] = self.W[k][i] * math.cos(a) - away * math.sin(a)
        return C + d * np.cos(w) + np.cross(n, d) * np.sin(w) + (d * n).sum(1)[:, None] * n * (1 - np.cos(w)) + lift * N


def place(solid, L):
    return Wings(solid, L) if is_folded(solid) else Place(solid, L)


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


def carry(A, B, p):
    """Point p, moved as one stiff body with the points A that went to B."""
    a, b = A.mean(0), B.mean(0)
    U, _, Vt = np.linalg.svd((A - a).T @ (B - b))
    return (p - a) @ U @ np.diag([1, 1, np.sign(np.linalg.det(U @ Vt))]) @ Vt + b


def ends(M, X, X0):
    """Where both ends of every side are: ends[k][i] = (start, end) of side i of piece k, and
    the same for X0. If a corner is cut off, a point inside it would make every gap look
    smaller than it is: then the sheet there (of a folded unit: that wing) carries the full
    corner along."""
    at, out = M.place, []
    for k, f in enumerate(at.F):
        n, V = len(f), M.pieces[k].V
        P = at.outline(k)
        row = []
        for i in range(n):
            side = []
            for c in (i, (i + 1) % n):
                p = M.corner[k][c]
                short = np.linalg.norm(V[p - M.at[k]] - P[c])
                if short < 3:
                    side.append((X[p], X0[p]))
                    continue
                on = np.linalg.norm(V - P[c], axis=1) < short + 10
                if hasattr(at, "W"):
                    on &= V[:, 1] > -0.05 if i < 2 else V[:, 1] < 0.05
                q = M.at[k] + np.flatnonzero(on)
                full = at.V[f[c]]
                side.append((carry(X0[q], X[q], full), full))
            row.append(side)
        out.append(row)
    return out


def _fitted(M, X, X0):
    """The ends, the model as a whole moved to fit best: how far each is from its place."""
    import foldsim
    E = ends(M, X, X0)
    Y, Y0 = (np.array([e[w] for row in E for side in row for e in side]) for w in (0, 1))
    D = foldsim.kabsch(Y, Y0) - Y0
    start = np.cumsum([0] + [2 * len(f) for f in M.place.F])
    return D, lambda k, i, e: D[start[k] + 2 * i + e]


def seams(M, X, X0):
    """How far neighbouring pieces have parted or slid at the two ends of every edge,
    beyond where they should be (X0), mm. However the model as a whole lies."""
    _, d = _fitted(M, X, X0)
    out, at = [], M.place
    for k, f in enumerate(at.F):
        for i in range(len(f)):
            a, b = f[i], f[(i + 1) % len(f)]
            g = at.beside.get((b, a), -1)
            if g < k:
                continue
            j = at.F[g].index(b)
            out += [np.linalg.norm(d(k, i, 0) - d(g, j, 1)), np.linalg.norm(d(k, i, 1) - d(g, j, 0))]
    return np.array(out)


def drift(M, X, X0):
    """Largest distance of any corner from its exact place, the model as a whole moved to fit best."""
    return np.linalg.norm(_fitted(M, X, X0)[0], axis=1)


def thickness(defines, usual=0.6):
    """Sheet thickness among settings for a drawing."""
    return float(next((d.split("=")[1] for d in defines if d.startswith("sheetthickness=")), usual))


GROOVE = 0.8                                                         # width of a crease in folded units, mm


def hooked(outline, p, q, u):
    """Where on the side p-q small triangles are needed: where its hooks are."""
    d = outline - (p + q) / 2
    x = (d @ u)[d @ np.array([u[1], -u[0]]) > 1]
    if np.abs(x).min() < 5:                                          # one hook, in the middle
        return np.arange(-10, 14, 2)
    at = np.arange(-26, 28, 2)
    return at[np.abs(at[:, None] - x[None]).min(1) <= 5]


def crossing(solid, L, scad, defines=(), h=3.5, fine=1.0, keys=(), key=(), near=False):
    """Flat pieces lying in the faces of the solid, crossing each other along its edges.
    The pieces keys are drawn with the sizes key as well. near: only piece 0 and those
    that share an edge with it, or only so many of them, or only those on these sides (a list)."""
    at = place(solid, L)
    defines = [f"angle={at.angle():.3f}", *defines]
    if near:
        keep = list(dict.fromkeys(at.around(0)))                     # a neighbour may share two edges
        keep = [0, *([keep[i] for i in near] if isinstance(near, (list, tuple)) else keep[:None if near is True else near])]
        at.only(keep)
        keys = [keep.index(k) for k in keys if k in keep]
    t = thickness(defines)
    flats, pieces = {}, []
    for k, f in enumerate(at.F):
        P = at.outline(k)
        n = (len(f), k in keys)
        if n not in flats:
            o = ms.outlines(scad, [f"sides={n[0]}", f"edge={L}", *([f"tip={at.tip}"] if tip_of(solid) != 90 else []), *defines, *(key if n[1] else ())], at=0.1, inset=t / 2)
            assert len(o) == 1, "the piece falls apart"
            U = (np.roll(P, -1, 0) - P) / L
            busy = [(p + q) / 2 + u * x + np.array([u[1], -u[0]]) * y for p, q, u in zip(P, np.roll(P, -1, 0), U) for x in hooked(o[0][0], p, q, u) for y in (-2, 0, 2)]
            folds = ()
            if is_folded(solid):                                         # the crease: one layer left of the two
                cuts = []
                for ring in (o[0][0], *o[0][1]):
                    for p, q in zip(ring, np.roll(ring, -1, 0)):
                        if (p[1] > 0) != (q[1] > 0):
                            cuts.append(p[0] + (q[0] - p[0]) * p[1] / (p[1] - q[1]))
                cuts = sorted(cuts)
                folds = [((a + 0.02, 0.0), (b - 0.02, 0.0)) for a, b in zip(cuts[::2], cuts[1::2])]      # from slot to slot
            flats[n] = ms.meshed(*o[0], folds, h=h, fine=fine, t=t, crease=t / 2, groove=GROOVE, busy=busy)
            if is_folded(solid):                                         # no triangle may reach over the crease
                y = flats[n].V[flats[n].T][:, :, 1]
                assert not ((y.min(1) < -0.06) & (y.max(1) > 0.06)).any(), "triangles across the crease"
        m = flats[n]
        pieces.append((m, at.lay(k, m.V, P)))
    M = ms.Model(pieces)
    M.place, M.L = at, L
    M.corner = [[M.at[k] + int(np.argmin(np.linalg.norm(flats[len(f), k in keys].V - p, axis=1))) for p in at.outline(k)] for k, f in enumerate(at.F)]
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
        at = place(solid, L)
        defines = [f"angle={at.angle():.3f}", *defines]
        self.turns, self.lifts = turns, lifts
        shape = {}
        for n in [("last", len(at.F[0])), *{len(f) for f in at.F}]:
            last = isinstance(n, tuple)
            o = ms.outlines(scad, [f"sides={n[1] if last else n}", f"edge={L}", *([f"tip={at.tip}"] if tip_of(solid) != 90 else []), *defines, *((key or ()) if last else ())], at=0.1, inset=0.0)
            assert len(o) == 1, "the piece falls apart"
            shape[n if not last else "last"] = [Path(np.vstack([c, c[:1]])) for c in (o[0][0], *o[0][1])]
        inside = lambda n, q: shape[n][0].contains_points(q) & ~np.any([h.contains_points(q) for h in shape[n][1:]], axis=0) if len(shape[n]) > 1 else shape[n][0].contains_points(q)
        folded, f = is_folded(solid), at.F[0]
        s = np.arange(-22, 22, 0.1)
        self.way = np.zeros((len(turns), len(lifts)))
        half = (thick or thickness(defines)) / 2
        # a folded unit: its wings are swung out about the crease instead of lifted, and each edge
        # turns in the plane of its wing (the wings are limp enough to twist that far). The two edges
        # of one wing differ, the other wing is the same turned round
        for e in ((0, 1) if folded else (0,)):
            a, b = f[e], f[(e + 1) % len(f)]
            g = at.beside[(b, a)]
            j = at.F[g].index(b)
            o1, a1, b1 = self._frame(lambda p: at.lay(g, p, at.outline(g)), 1 if j < 2 else -1)
            N1 = at.W[g][j // 2] if folded else at.N[g]
            mid, d = (at.V[a] + at.V[b]) / 2, unit(at.V[b] - at.V[a])
            P = at.outline(0)
            for i, turn in enumerate(turns):
                c, k = np.cos(-np.radians(turn)), np.sin(-np.radians(turn))
                for l, z in enumerate(lifts):
                    if folded:
                        o0, a0, b0 = self._frame(lambda p: at.held(0, p, P, 0, z), 1)
                        N0 = np.cross(a0, b0) * np.sign(np.cross(a0, b0) @ at.N[0])
                        d = unit(np.cross(N0, N1)) * np.sign(np.cross(N0, N1) @ d)
                    else:
                        o0, a0, b0 = self._frame(lambda p: at.lay(0, p, P), 1)
                        N0, o0 = at.N[0], o0 + z * at.N[0]
                    A = np.array([N0, N1, d])
                    for h0 in (-half, half):                               # the two faces of each sheet
                        for h1 in (-half, half):
                            X = np.linalg.solve(A, [N0 @ o0 + h0, N1 @ o1 + h1, d @ mid]) + s[:, None] * d
                            u = np.column_stack([(X - o0) @ a0, (X - o0) @ b0]) @ np.array([[c, -k], [k, c]])
                            v = np.column_stack([(X - o1) @ a1, (X - o1) @ b1])
                            hit = inside("last", u) & inside(len(at.F[g]), v)
                            if folded:                                     # only as far as the crease
                                hit &= (u[:, 1] > 0) & (v[:, 1] * (1 if j < 2 else -1) > 0)
                            self.way[i, l] = max(self.way[i, l], 0.1 * hit.sum())

    @staticmethod
    def _frame(lay, wing=1):
        o, ex, ey = (lay(np.array(p, float)[None])[0] for p in ((0, 0), (1, 0), (0, wing)))
        return o, ex - o, (ey - o) * wing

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
