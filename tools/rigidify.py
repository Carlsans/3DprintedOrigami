#!/usr/bin/env python3
"""Make a twist tessellation that folds rigidly, by moving its crease vertices.

    python3 tools/rigidify.py 3.6.3.6                 # search: list rigid versions
    python3 tools/rigidify.py 3.6.3.6 --pick 0 --scad patterns/x/x.scad
    python3 tools/rigidify.py --shift patterns/x/x.scad --cellsize 20 --sheet 150 150

The starting point is the shrink-rotate (twist / flagstone) tessellation of a
tiling with unit edges, named by its vertex type: 4.4.4.4 (squares), 3.6.3.6
(triangles and hexagons), 3.4.6.4 (triangles, squares, hexagons), 3.3.3.4.4,
3.3.4.3.4, 4.8.8, ..., and tilings with several kinds of vertex, such as
3.4.4.6+3.6.3.6 (a row of squares between strips of triangles and
hexagons). Every tile shrinks and turns in place; the pleats between
neighbouring tiles and the polygons left at the tiling's vertices are the
other panels. Every crease vertex has four creases.

What must hold, at every crease vertex and around every panel:
  1. Kawasaki: opposite angles add up to 180 degrees (flat-foldable).
  2. Mountains and valleys: three of one kind, one of the other (the "odd"
     crease). The odd crease is one of the pair of opposite creases that fold
     slower (the minor pair), the one whose two angles add up to less than 180
     degrees. Every crease has one kind at both of its ends: around every
     panel, the number of corners where a side of the panel is that vertex's
     odd crease must be even.
  3. Rigid folding: at a vertex the minor creases fold slower than the major
     ones by the factor mu = |cos((a + b) / 2) / cos((a - b) / 2)| (a, b the
     angles on either side of a minor crease; tan(minor / 2) = mu tan(major / 2)
     all along the fold). Going round a panel, each corner multiplies the fold
     rate by mu or by 1 / mu; back at the start it must be 1. If every panel
     closes, the whole sheet folds from flat to flat with every panel flat.
Rules 2 and 3 only depend on which pair is major at each vertex: first, the
choices that pass rule 2 and could pass rule 3 (the log mu must solve a
linear system with every mu < 1) are listed; then for each the vertices are
moved (damped Gauss-Newton from a few starting turns and shrinks) until
Kawasaki and every panel's product hold exactly, keeping every angle over 15
degrees. tools/rigid.py checks the result independently on the final sheet.

The rigid versions form a family (one cell has as many unknowns as
conditions, less one redundant). The search then slides along it, keeping
every condition and every angle over 30 degrees (--even), to bring the fold
rates of the creases closer together: a mechanism whose slowest crease
folds 16 times slower than its fastest is rigid on paper, but a printed sheet
pushed to fold all its creases together bends instead (tools/foldsim.py: 3 %
peak strain, against under 1 % once the rates are within a factor of 2).
Solutions are listed with the most even fold rates first (those with an
angle under 25 degrees last).

The result is one periodic cell (lattice vectors, vertices, creases with
mountains and valleys); with --scad it is written between the lines
"// cell: begin" and "// cell: end" of a pattern file, which tiles it with
lib/periodic.scad. --shift finds where to put the sheet's edges over the
pattern so that no crease ends just next to another one (thin slivers along
the edge print badly and upset the checks).
"""
import argparse
import itertools
import math
import os
import re
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import verify_creases as vc  # noqa: E402

S3, R2 = math.sqrt(3), math.sqrt(2)


def _ring(n, r, start):
    return [(r * math.cos(math.radians(start + 360 / n * k)), r * math.sin(math.radians(start + 360 / n * k)))
            for k in range(n)]


# name: (A, B, vertices of the tiling with unit edges); the tiles are the faces
# of the graph joining vertices one unit apart
TILINGS = {
    "4.4.4.4": ((1, 0), (0, 1), [(0, 0)]),
    "3.3.3.3.3.3": ((1, 0), (0.5, S3 / 2), [(0, 0)]),
    "6.6.6": ((S3, 0), (S3 / 2, 1.5), [(0, 0), (0, 1)]),
    "3.6.3.6": ((2, 0), (1, S3), [(0, 0), (1, 0), (0.5, S3 / 2)]),
    "3.3.3.4.4": ((1, 0), (0.5, 1 + S3 / 2), [(0, 0), (0, 1)]),
    "3.3.4.3.4": (((1 + S3) / R2, 0), (0, (1 + S3) / R2), _ring(4, 1 / R2, 60)),
    "3.4.6.4": ((1 + S3, 0), ((1 + S3) / 2, (1 + S3) * S3 / 2), _ring(6, 1, 30)),
    # 2-uniform: the trihexagonal tiling with a row of squares along every
    # horizontal line of edges
    "3.4.4.6+3.6.3.6": ((2, 0), (1, 1 + S3), [(0, 0), (1, 0), (0.5, S3 / 2), (0, S3), (1, S3)]),
    # the same with two rows of squares, and with two strips of triangles and hexagons
    "3.4.4.6+3.6.3.6+4.4.4.4": ((2, 0), (1, 2 + S3), [(0, 0), (1, 0), (0.5, S3 / 2), (0, S3), (1, S3),
                                                     (0, S3 + 1), (1, S3 + 1)]),
    "3.4.4.6+3.6.3.6/2": ((2, 0), (0, 1 + 2 * S3), [(0, 0), (1, 0), (0.5, S3 / 2), (0, S3), (1, S3),
                                                   (1.5, 1.5 * S3), (0, 2 * S3), (1, 2 * S3)]),
    "4.8.8": ((1 + R2, 0), (0, 1 + R2), _ring(8, 1 / (2 * math.sin(math.pi / 8)), 22.5)),
    "3.12.12": ((2 + S3, 0), ((2 + S3) / 2, (2 + S3) * S3 / 2), _ring(12, 1 / (2 * math.sin(math.pi / 12)), 15)),
    "4.6.12": ((3 + S3, 0), ((3 + S3) / 2, (3 + S3) * S3 / 2), _ring(12, 1 / (2 * math.sin(math.pi / 12)), 15)),
}


def tiling(name, cells=(1, 1), R=3, tol=1e-6):
    """lattice vectors and the tiles (counterclockwise polygons) of one cell of
    cells[0] x cells[1] tiling cells"""
    A, B, V = TILINGS[name]
    A, B = np.array(A, float), np.array(B, float)
    shifts = [(i, j) for i in range(-R, R + 1) for j in range(-R, R + 1)]
    verts = []
    for v in V:
        v = np.array(v, float)
        if not any(np.abs(v - w - i * A - j * B).max() < tol for w in verts for i, j in shifts):
            verts.append(v)
    nb = [[] for _ in verts]
    for a, p in enumerate(verts):
        for b, q in enumerate(verts):
            for s in shifts:
                d = q + s[0] * A + s[1] * B - p
                if abs(np.linalg.norm(d) - 1) < tol:
                    nb[a].append((math.atan2(d[1], d[0]), b, s))
        nb[a].sort()
    tiles, seen = [], set()
    for a in range(len(verts)):
        for (_, b, s) in nb[a]:
            if (a, b, s) in seen:
                continue
            cur, off, poly = (a, b, s), np.zeros(2, int), []
            while True:
                seen.add(cur)
                u, w, sh = cur
                poly.append(verts[u] + off[0] * A + off[1] * B)
                off = off + np.array(sh)
                lst = nb[w]
                k = [i for i, (_, x, sx) in enumerate(lst) if x == u and sx == (-sh[0], -sh[1])][0]
                _, x, sx = lst[(k - 1) % len(lst)]
                cur = (w, x, sx)
                if cur == (a, b, s):
                    break
            P = np.array(poly)
            area = 0.5 * np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1])
            tiles.append(P if area > 0 else P[::-1])
    tiles = [t + i * A + j * B for i in range(cells[0]) for j in range(cells[1]) for t in tiles]
    return cells[0] * A, cells[1] * B, tiles


def rotation_matrix(deg):
    a = math.radians(deg)
    return np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])


class Pattern:
    """The shrink-rotate tessellation of a tiling, as a periodic crease pattern.
    x = the vertices but the first (which stays put) and the lattice vector B;
    A stays fixed (it sets the scale and the direction)."""

    def __init__(self, name, shrink=0.5, rotation=20.0, cells=(1, 1), tol=1e-6):
        """shrink and rotation: numbers, or dicts by the tiles' number of corners
        (e.g. squares and triangles turning opposite ways)"""
        A, B, tiles = tiling(name, cells)
        self.name, self.cells = name, cells
        self.A = A
        P0, vid = [], {}
        for t, poly in enumerate(tiles):
            c = poly.mean(0)
            sh = shrink[len(poly)] if isinstance(shrink, dict) else shrink
            R = rotation_matrix(rotation[len(poly)] if isinstance(rotation, dict) else rotation)
            for k, V in enumerate(poly):
                vid[(t, k)] = len(P0)
                P0.append(c + sh * R @ (V - c))
        self.P0 = np.array(P0)
        self.n = n = len(P0)
        shifts = [(i, j) for i in range(-2, 3) for j in range(-2, 3)]

        def tile_with_edge(V, W):
            for t, poly in enumerate(tiles):
                m = len(poly)
                for k in range(m):
                    for s in shifts:
                        off = s[0] * A + s[1] * B
                        if np.abs(poly[k] + off - V).max() < tol and np.abs(poly[(k + 1) % m] + off - W).max() < tol:
                            return t, k, s
            raise ValueError("tiling: an edge without a neighbour")

        edges = {}

        def add(i, j, s, kind):
            key = (i, j, s) if (i, j, s) < (j, i, (-s[0], -s[1])) else (j, i, (-s[0], -s[1]))
            edges[key] = kind

        for t, poly in enumerate(tiles):
            m = len(poly)
            for k in range(m):
                add(vid[(t, k)], vid[(t, (k + 1) % m)], (0, 0), "tile")
                t2, k2, s = tile_with_edge(poly[(k + 1) % m], poly[k])
                m2 = len(tiles[t2])
                add(vid[(t, k)], vid[(t2, (k2 + 1) % m2)], s, "pleat")
                add(vid[(t, (k + 1) % m)], vid[(t2, k2)], s, "pleat")
        self.edges = list(edges)
        self.edge_kind = [edges[e] for e in self.edges]
        self.eidx = {e: i for i, e in enumerate(self.edges)}
        inc = [[] for _ in range(n)]
        for ei, (i, j, s) in enumerate(self.edges):
            inc[i].append((j, s, ei))
            inc[j].append((i, (-s[0], -s[1]), ei))
        self.x0 = self.pack(self.P0, B)
        P, Bv = self.unpack(self.x0)
        self.order = []
        for v in range(n):
            if len(inc[v]) != 4:
                raise ValueError("a crease vertex without four creases")
            ang = [math.atan2(*(P[j] + s[0] * A + s[1] * Bv - P[v])[::-1]) for (j, s, _) in inc[v]]
            self.order.append([inc[v][k] for k in np.argsort(ang)])
        self.nbr = np.array([[j for (j, _, _) in o] for o in self.order])
        self.nsh = np.array([[s for (_, s, _) in o] for o in self.order], float)
        self.keys = [[ei for (_, _, ei) in o] for o in self.order]
        ends = {}
        for v in range(n):
            for idx, ei in enumerate(self.keys[v]):
                ends.setdefault(ei, []).append((v, idx))
        self.adj = [[] for _ in range(n)]          # (other vertex, crease index here, there)
        for (u, i), (w, j) in ends.values():
            self.adj[u].append((w, i, j))
            self.adj[w].append((u, j, i))
        self.faces = self._faces()
        # face corners: vertex, position (in order[v]) of the side coming in, shift of the corner
        self.corner_v = [np.array([c[0] for c in f]) for f in self.faces]
        self.corner_in = [np.array([c[2] for c in f]) for f in self.faces]
        self.corner_sh = [np.array([c[1] for c in f], float) for f in self.faces]

    def pack(self, P, B):
        return np.concatenate([P[1:].ravel(), B])

    def unpack(self, x):
        return np.vstack([self.P0[:1], x[:-2].reshape(-1, 2)]), x[-2:]

    def _faces(self):
        """panels, walked with the panel on the left: lists of corners (vertex,
        lattice shift of that copy of it, index in order[vertex] of the side
        coming in)"""
        pos = {}
        for v in range(self.n):
            for idx, (j, s, ei) in enumerate(self.order[v]):
                pos[(v, j, s)] = idx
        seen, faces = set(), []
        for v in range(self.n):
            for (j, s, ei) in self.order[v]:
                if (v, j, s) in seen:
                    continue
                corners, cur, tot = [], (v, j, s), np.zeros(2, int)
                while True:
                    seen.add(cur)
                    a, b, sh = cur
                    tot = tot + np.array(sh)
                    back = pos[(b, a, (-sh[0], -sh[1]))]
                    corners.append((b, (int(tot[0]), int(tot[1])), back))
                    u, su, _ = self.order[b][(back - 1) % 4]
                    cur = (b, u, su)
                    if cur == (v, j, s):
                        break
                    if len(corners) > 60:
                        raise ValueError("panel walk does not close")
                faces.append(corners)
        return faces

    # ---------------------------------------------------------------- geometry
    def sectors(self, x):
        """(n, 4) angles between consecutive creases at every vertex"""
        P, Bv = self.unpack(x)
        Q = P[self.nbr] + self.nsh[..., :1] * self.A + self.nsh[..., 1:] * Bv - P[:, None, :]
        a = np.arctan2(Q[..., 1], Q[..., 0])
        return np.mod(np.roll(a, -1, axis=1) - a, 2 * math.pi)

    def face_matrix(self, maj):
        """rows: panels, columns: vertices; +-1 per corner (maj[v] = 0: creases 0
        and 2 of the vertex are the major pair)"""
        M = np.zeros((len(self.faces), self.n))
        for f in range(len(self.faces)):
            for v, k in zip(self.corner_v[f], self.corner_in[f]):
                M[f, v] += 1 if k % 2 == maj[v] else -1
        return M

    def log_mu(self, sec, maj):
        mi = np.where(np.array(maj) == 0, 1, 0)
        a = sec[np.arange(self.n), mi - 1]
        b = sec[np.arange(self.n), mi]
        return np.log(np.maximum(np.abs(np.cos((a + b) / 2) / np.cos((a - b) / 2)), 1e-300))

    def valid(self, x, minang=10.0):
        """every angle between minang and 180 - minang degrees, every panel counterclockwise"""
        sec = np.degrees(self.sectors(x))
        if sec.min() < minang or sec.max() > 180 - minang or np.abs(sec.sum(1) - 360).max() > 1e-6:
            return False
        P, Bv = self.unpack(x)
        for f in range(len(self.faces)):
            Q = P[self.corner_v[f]] + self.corner_sh[f][:, :1] * self.A + self.corner_sh[f][:, 1:] * Bv
            if np.sum(Q[:, 0] * np.roll(Q[:, 1], -1) - np.roll(Q[:, 0], -1) * Q[:, 1]) <= 0:
                return False
        return True

    # ---------------------------------------------------------------- rule 2
    def natural_odd(self, maj):
        """Rule 2 for given major pairs, the angles of the start deciding: at each
        vertex the odd crease is the minor crease whose two angles add up to less
        than 180 degrees. Returns (odd, kind) if every crease then has one kind
        at both ends, else None."""
        sec = self.sectors(self.x0)
        odd = {}
        for v in range(self.n):
            l = 1 if maj[v] == 0 else 0
            odd[v] = l if sec[v][l - 1] + sec[v][l] < math.pi else l + 2
        kind, todo = {0: 1}, [0]
        while todo:
            v = todo.pop()
            for (w, i, j) in self.adj[v]:
                k = kind[v] * (-1 if odd[v] == i else 1) * (-1 if odd[w] == j else 1)
                if w in kind:
                    if kind[w] != k:
                        return None
                else:
                    kind[w] = k
                    todo.append(w)
        return odd, kind

    def mountains_valleys(self, odd, kind):
        mv = {}
        for v in range(self.n):
            for idx, ei in enumerate(self.keys[v]):
                mv[ei] = kind[v] * (-1 if odd[v] == idx else 1)
        return mv

    # ---------------------------------------------------------------- rule 3
    def residuals(self, x, maj, odd, margin=math.radians(6)):
        sec = self.sectors(x)
        kaw = sec[:, 0] + sec[:, 2] - math.pi
        faces = self.face_matrix_cached(maj) @ self.log_mu(sec, maj)
        l = np.array([odd[v] for v in range(self.n)])
        a, b = sec[np.arange(self.n), l - 1], sec[np.arange(self.n), l]
        ineq = np.maximum(0.0, a + b - (math.pi - margin))      # the odd crease's angles < 180
        return np.concatenate([kaw, faces, ineq])

    def face_matrix_cached(self, maj):
        if getattr(self, "_fm_key", None) != maj:
            self._fm_key, self._fm = maj, self.face_matrix(maj)
        return self._fm

    def solve(self, odd, iters=300, lam=1e-3, minang=10.0):
        maj = tuple(0 if odd[v] % 2 == 1 else 1 for v in range(self.n))
        x = self.x0.copy()
        res = lambda y: self.residuals(y, maj, odd)
        for _ in range(iters):
            r = res(x)
            f0 = r @ r
            if f0 < 1e-26:
                break
            J = np.empty((len(r), len(x)))
            for k in range(len(x)):
                xp = x.copy()
                xp[k] += 1e-7
                J[:, k] = (res(xp) - r) / 1e-7
            d = np.linalg.lstsq(np.vstack([J, lam * np.eye(len(x))]),
                                -np.concatenate([r, lam * (x - self.x0)]), rcond=None)[0]
            step = 1.0
            while step > 1e-6:
                xn = x + step * d
                if self.valid(xn, minang):
                    rn = res(xn)
                    if rn @ rn < f0:
                        break
                step /= 2
            if step <= 1e-6:
                break
            x = x + step * d
        # polish: plain Gauss-Newton (least-norm) steps
        for _ in range(30):
            r = res(x)
            if r @ r < 1e-28:
                break
            J = np.empty((len(r), len(x)))
            for k in range(len(x)):
                xp = x.copy()
                xp[k] += 1e-7
                J[:, k] = (res(xp) - r) / 1e-7
            xn = x - np.linalg.lstsq(J, r, rcond=None)[0]
            if not self.valid(xn, minang) or res(xn) @ res(xn) >= r @ r:
                break
            x = xn
        return x, float(np.abs(res(x)).max())

    def rate_spread(self, x, mv):
        """how much faster the fastest crease folds than the slowest
        (ratio of tan(fold / 2)); big spreads make some creases lag far behind"""
        r = self.log_rates(x, mv)
        return float(np.exp(r.max() - r.min()))

    def log_rates(self, x, mv):
        """log tan(fold / 2) of every crease, up to a common constant"""
        sec = self.sectors(x)
        maj = tuple(0 if mv[self.keys[v][0]] == mv[self.keys[v][2]] else 1 for v in range(self.n))
        lm = self.log_mu(sec, maj)
        rate = {self.keys[0][maj[0]]: 0.0}
        todo = [0]
        while todo:
            v = todo.pop()
            k = self.keys[v]
            a, b = k[maj[v]], k[maj[v] + 2]          # major pair
            c, d = k[1 - maj[v]], k[3 - maj[v]]      # minor pair
            known = [e for e in k if e in rate]
            if not known:
                continue
            e = known[0]
            base = rate[e] if e in (a, b) else rate[e] - lm[v]
            new = {a: base, b: base, c: base + lm[v], d: base + lm[v]}
            for e2, r in new.items():
                if e2 not in rate:
                    rate[e2] = r
                    for w in range(self.n):
                        if e2 in self.keys[w] and w != v:
                            todo.append(w)
        return np.array([rate[e] for e in sorted(rate)])

    def even_out(self, x, mv, odd, minang=15.0, steps=60, log=None):
        """Move along the rigid solutions (keeping every condition) to bring the
        crease fold rates closer together: smaller spread, and the sheet folds
        with less strain when its creases are pushed to fold together."""
        maj = tuple(0 if odd[v] % 2 == 1 else 1 for v in range(self.n))
        res = lambda y: self.residuals(y, maj, odd)

        def soft_spread(y):
            r = self.log_rates(y, mv)
            k = 6.0
            return (np.log(np.exp(k * (r - r.max())).sum()) + k * r.max()
                    + np.log(np.exp(-k * (r - r.min())).sum()) - k * r.min()) / k

        def jac(f, y, m):
            J = np.empty((m, len(y)))
            f0 = f(y)
            for k in range(len(y)):
                yp = y.copy()
                yp[k] += 1e-7
                J[:, k] = (f(yp) - f0) / 1e-7
            return J

        h = 0.02
        for it in range(steps):
            r0 = res(x)
            J = jac(res, x, len(r0))
            act = np.abs(r0) < 1e-6           # equalities, and the inequalities that are tight
            act[: self.n + len(self.faces)] = True
            Ja = J[act]
            g = jac(lambda y: np.array([soft_spread(y)]), x, 1)[0]
            # project the gradient on the tangent of the solutions
            Nsp = np.linalg.svd(Ja)[2][np.linalg.matrix_rank(Ja, 1e-8):]
            d = -(Nsp.T @ (Nsp @ g))
            if np.linalg.norm(d) < 1e-9:
                break
            d *= h / np.abs(d).max()
            xn = x + d
            for _ in range(20):               # back onto the solutions
                rn = res(xn)
                if np.abs(rn).max() < 1e-13:
                    break
                xn = xn - np.linalg.lstsq(jac(res, xn, len(rn)), rn, rcond=None)[0]
            ok = (np.abs(res(xn)).max() < 1e-10 and self.valid(xn, minang)
                  and self.folds_flat(xn, mv) and soft_spread(xn) < soft_spread(x))
            if ok:
                x = xn
                h = min(h * 1.5, 0.1)
            else:
                h /= 2
                if h < 1e-4:
                    break
        return x

    def folds_flat(self, x, mv):
        sec = np.degrees(self.sectors(x))
        return all(vc.crimp_foldable(list(sec[v]), [mv[ei] for ei in self.keys[v]]) for v in range(self.n))


def major_choices(pat, samples=20000, seed=1):
    """Every choice of major pairs that rule 3 allows, at least in sign.
    With y_v = log mu_v, signed by the vertex's choice, the panels need W y = 0
    for one fixed matrix W (the face matrix with every vertex's pair 0, 2
    major); log mu_v < 0 then fixes the choice at v from the sign of y_v. So
    the allowed choices are the sign patterns of the null space of W."""
    W = pat.face_matrix((0,) * pat.n)
    u, s, vt = np.linalg.svd(W)
    N = vt[int((s > 1e-9).sum()):].T                 # n x d
    if N.shape[1] == 0 or (np.abs(N).max(1) < 1e-9).any():
        return [], N.shape[1]
    rng = np.random.default_rng(seed)
    C = rng.standard_normal((N.shape[1], samples))
    Y = N @ C
    Y = Y[:, (np.abs(Y) > 1e-9).all(0)]
    pats = {tuple(int(v) for v in (col > 0)) for col in Y.T}
    # y_v < 0 <=> pair 0, 2 major (maj 0)
    return sorted(pats), N.shape[1]


def search(name, cells=(1, 1), seconds=1800, minang=15.0, want=8, even=30.0,
           log=lambda *a: print(*a, flush=True)):
    """Starts: every tile shrinks and turns about its centre, by amounts that
    depend on its number of corners (so squares and triangles may turn opposite
    ways: that changes which angles are small, and so where the odd creases can
    go). For each start and each choice of major pairs allowed by rule 3, rule 2
    with the odd creases where the start's angles put them; then the vertices
    are moved until everything holds, and the fold rates are evened out."""
    base = Pattern(name, 0.5, 20, cells)
    majs, d = major_choices(base)
    sizes = sorted({len(t) for t in tiling(name, cells)[2]})
    log(f"{name}, cell of {cells[0]} x {cells[1]}: {base.n} vertices, {len(base.faces)} panels; "
        f"{len(majs)} choices of major pairs could fold rigidly ({d} free fold-rate ratios)")
    found, seen, tried, best_err = [], set(), 0, math.inf
    t0 = time.time()
    for rots in itertools.product((30, 15, -15, -30), repeat=len(sizes)):
        for shr in itertools.product((0.4, 0.65), repeat=len(sizes)):
            if len(found) >= want or time.time() - t0 > seconds:
                break
            pat = Pattern(name, dict(zip(sizes, shr)), dict(zip(sizes, rots)), cells)
            if not pat.valid(pat.x0, 5):
                continue
            for maj in majs:
                if maj in seen or len(found) >= want or time.time() - t0 > seconds:
                    continue
                c = pat.natural_odd(maj)
                if not c:
                    continue
                odd, kind = c
                tried += 1
                x, err = pat.solve(odd, minang=5)
                best_err = min(best_err, err)
                mv = pat.mountains_valleys(odd, kind)
                if not (err < 1e-10 and pat.valid(x, minang) and pat.folds_flat(x, mv)):
                    continue
                seen.add(maj)
                m = float(np.degrees(pat.sectors(x)).min())
                before = pat.rate_spread(x, mv)
                x = pat.even_out(x, mv, odd, minang=min(even, m))
                f = dict(pat=pat, x=x, mv=mv, odd=odd, minangle=float(np.degrees(pat.sectors(x)).min()),
                         spread=pat.rate_spread(x, mv), start=(dict(zip(sizes, rots)), dict(zip(sizes, shr))))
                found.append(f)
                log(f"  found: fold rates within x{f['spread']:.2f} (x{before:.1f} before evening out), "
                    f"smallest angle {f['minangle']:.1f} deg; start: turns {f['start'][0]}, shrinks {f['start'][1]}"
                    f"  [{time.time() - t0:.0f} s]")
    log(f"  {tried} choices tried, {len(found)} fold rigidly"
        + ("" if found else f" (smallest residual {best_err:.2g})"))
    found.sort(key=lambda f: (f["minangle"] < 25, f["spread"]))     # skinny angles last
    return found


# -------------------------------------------------------------------- export
def cell_data(pat, x, mv):
    """lattice, vertices and creases, scaled so that |A| = 1"""
    P, Bv = pat.unpack(x)
    s = 1 / np.linalg.norm(pat.A)
    return dict(A=pat.A * s, B=Bv * s, points=(P - P.mean(0)) * s,
                creases=[(i, j, si, sj, mv[e]) for e, (i, j, (si, sj)) in enumerate(pat.edges)])


def cell_scad(cell, header):
    f = lambda v: f"[{v[0]:.12f}, {v[1]:.12f}]"
    lines = [f"// cell: begin ({header})",
             "cell = [",
             f"  {f(cell['A'])}, {f(cell['B'])},",
             "  [" + ",\n   ".join(f(p) for p in cell["points"]) + "],",
             "  [" + ",\n   ".join(", ".join(f"[{i}, {j}, {si}, {sj}, {m}]" for (i, j, si, sj, m) in cell["creases"][k:k + 4])
                                  for k in range(0, len(cell["creases"]), 4)) + "]",
             "];",
             "// cell: end"]
    return "\n".join(lines)


def read_cell(scad):
    text = open(scad).read()
    m = re.search(r"// cell: begin.*?\ncell = \[(.*?)\];\n// cell: end", text, re.S)
    if not m:
        raise SystemExit(f"{scad}: no '// cell: begin' ... '// cell: end' block")
    nums = [float(v) for v in re.findall(r"-?\d+(?:\.\d+)?(?:e-?\d+)?", m.group(1))]
    A, B = np.array(nums[0:2]), np.array(nums[2:4])
    body = m.group(1)
    pts_txt = body[body.index("[", body.index("]", body.index("]") + 1) + 1):]
    pts = re.search(r"\[(\s*\[.*?\])\],\s*\[", pts_txt, re.S).group(1)
    points = np.array([float(v) for v in re.findall(r"-?\d+\.\d+(?:e-?\d+)?", pts)]).reshape(-1, 2)
    cr = re.findall(r"\[(\d+), (\d+), (-?\d+), (-?\d+), (-?\d+)\]", body)
    return dict(A=A, B=B, points=points, creases=[tuple(int(v) for v in c) for c in cr])


def sheet_creases(cell, scale, W, H, origin):
    A, B, P = scale * cell["A"], scale * cell["B"], scale * cell["points"]
    Minv = np.linalg.inv(np.array([A, B]).T)
    uv = np.array([Minv @ (np.array(c) - origin) for c in ((0, 0), (W, 0), (0, H), (W, H))])
    lo, hi = np.floor(uv.min(0)).astype(int) - 2, np.ceil(uv.max(0)).astype(int) + 2
    out = []
    for i in range(lo[0], hi[0] + 1):
        for j in range(lo[1], hi[1] + 1):
            o = origin + i * A + j * B
            for (a, b, si, sj, m) in cell["creases"]:
                c = _clip(o + P[a], o + P[b] + si * A + sj * B, W, H)
                if c:
                    out.append((tuple(c[0]), tuple(c[1]), m))
    return out


def _clip(p, q, W, H):
    d = q - p
    t0, t1 = 0.0, 1.0
    for P_, Q_ in ((-d[0], p[0]), (d[0], W - p[0]), (-d[1], p[1]), (d[1], H - p[1])):
        if abs(P_) < 1e-15:
            if Q_ < 0:
                return None
            continue
        r = Q_ / P_
        if P_ < 0:
            t0 = max(t0, r)
        else:
            t1 = min(t1, r)
    if (t1 - t0) * np.linalg.norm(d) < 1e-6:
        return None
    return p + t0 * d, p + t1 * d


def edge_clearance(cr, W, H):
    """the smallest distance from a crease end on the sheet's edge to another
    crease, or from a crease vertex inside to the edge (mm)"""
    S = np.array([[p[0], p[1], q[0], q[1]] for p, q, _ in cr])
    A, B = S[:, :2], S[:, 2:]
    ends = np.vstack([A, B])
    on = (np.abs(ends[:, 0]) < 1e-6) | (np.abs(ends[:, 0] - W) < 1e-6) | \
         (np.abs(ends[:, 1]) < 1e-6) | (np.abs(ends[:, 1] - H) < 1e-6)
    inner = ends[~on]
    d_in = np.min(np.minimum.reduce([inner[:, 0], W - inner[:, 0], inner[:, 1], H - inner[:, 1]])) if len(inner) else 1e9
    E = ends[on]
    if not len(E):
        return float(d_in)
    d = B - A
    t = np.clip(((E[:, None, :] - A[None]) * d[None]).sum(-1) / (d ** 2).sum(-1)[None], 0, 1)
    dist = np.linalg.norm(A[None] + t[..., None] * d[None] - E[:, None, :], axis=-1)
    dist[dist < 1e-6] = np.inf
    return float(min(dist.min(), d_in))


def best_shift(cell, scale, W, H, tries=24):
    """the shift (fractions of A and B) of the pattern under the sheet that keeps
    crease ends on the edge clear of other creases: a coarse grid, then a finer
    one round the best few"""
    score = lambda u, w: edge_clearance(sheet_creases(cell, scale, W, H, scale * (u * cell["A"] + w * cell["B"])), W, H)
    grid = sorted(((score(u, w), (u, w)) for u in np.arange(tries) / tries for w in np.arange(tries) / tries),
                  reverse=True)
    best = grid[0]
    h = 1 / tries / 3
    for q0, (u0, w0) in grid[:5]:
        for du in (-h, 0, h):
            for dw in (-h, 0, h):
                u, w = round((u0 + du) % 1, 4), round((w0 + dw) % 1, 4)
                q = score(u, w)
                if q > best[0]:
                    best = (q, (u, w))
    return best[0], (round(float(best[1][0]), 4), round(float(best[1][1]), 4))


def write_scad(scad, block):
    text = open(scad).read() if os.path.exists(scad) else ""
    if "// cell: begin" in text:
        text = re.sub(r"// cell: begin.*?// cell: end", lambda m: block, text, flags=re.S)
    else:
        text += ("\n" if text else "") + block + "\n"
    open(scad, "w").write(text)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("tiling", nargs="?", help="vertex type: " + ", ".join(TILINGS))
    ap.add_argument("--cells", default="1x1", help="search a bigger cell, e.g. 2x1 (more freedom)")
    ap.add_argument("--seconds", type=float, default=1800, help="time limit of the search")
    ap.add_argument("--minangle", type=float, default=15, help="smallest angle allowed between creases")
    ap.add_argument("--want", type=int, default=8, help="stop the search after this many")
    ap.add_argument("--even", type=float, default=30, help="smallest angle kept while evening out the fold rates")
    ap.add_argument("--pick", type=int, help="write solution number PICK (0 = most even fold rates; "
                                             "angles under 25 degrees listed last) ...")
    ap.add_argument("--scad", help="... into this pattern file")
    ap.add_argument("--shift", metavar="SCAD", help="best shift of the sheet over the cell of SCAD")
    ap.add_argument("--cellsize", type=float, default=20, help="for --shift: |A| in mm")
    ap.add_argument("--sheet", type=float, nargs=2, default=(150, 150), help="for --shift: sheet size, mm")
    a = ap.parse_args()
    if a.shift:
        cell = read_cell(a.shift)
        q, (u, w) = best_shift(cell, a.cellsize, *a.sheet)
        print(f"shift = [{u}, {w}];   // crease ends on the edge at least {q:.2f} mm from other creases")
        return
    if not a.tiling:
        ap.error("name a tiling, or use --shift")
    cells = tuple(int(c) for c in a.cells.split("x"))
    found = search(a.tiling, cells, a.seconds, a.minangle, want=a.want, even=a.even)
    if not found:
        print("no rigid version found (try a bigger --cells, or more --seconds)")
        sys.exit(1)
    for k, f in enumerate(found):
        print(f"  #{k}: fold rates within x{f['spread']:.2f}, smallest angle {f['minangle']:.1f} deg")
    if a.pick is not None:
        f = found[a.pick]
        cell = cell_data(f["pat"], f["x"], f["mv"])
        block = cell_scad(cell, f"tools/rigidify.py {a.tiling} --cells {a.cells} --want {a.want}"
                                + (f" --even {a.even:g}" if a.even != 30 else "") + f" --pick {a.pick}")
        if a.scad:
            write_scad(a.scad, block)
            print(f"{a.scad}: cell written")
        else:
            print(block)


if __name__ == "__main__":
    main()
