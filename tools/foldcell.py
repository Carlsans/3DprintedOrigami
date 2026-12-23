#!/usr/bin/env python3
"""Prove a whole tessellation by folding one repeat of it.

    python3 tools/foldcell.py patterns/grid-hexagon-twists/gridhexagontwists.scad
    ... --sheet 200 200          # another size, cut from the same cell

The pattern (lib/periodic.scad) repeats on a lattice, so its fold is looked for
among the ones that repeat too: the unknowns are the points of one cell and the
two lattice vectors, and every other cell is an exact copy. Contact is checked
between the cell and its copies all round.

What that proves: the infinite sheet folds. A sheet of any size is cut out of
it, and cutting paper adds neither stretch nor collisions. The sheet is cut and
checked all the same, from scratch, by the verify() every proof here goes
through (tools/foldproof.py), and only then filmed.

The fold follows the recipe of tools/foldblocks.py, worked out for all creases
of the cell at once. Nothing is random: the same file gives the same fold.
"""
import argparse
import copy
import itertools
import json
import math
import os
import re
import sys
import time
from collections import defaultdict
from types import SimpleNamespace

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fold3d  # noqa: E402
import foldblocks as fb  # noqa: E402
import foldproof as fp  # noqa: E402
import foldsim  # noqa: E402
import numpy as np  # noqa: E402
import rigid  # noqa: E402
import rigidify as rg  # noqa: E402
import scipy.sparse as sp  # noqa: E402
import verify_creases as vc  # noqa: E402

BOUNDARY = foldsim.BOUNDARY


# ------------------------------------------------------------------ the cell
class Cell:
    """One repeat of a pattern as a mesh on the torus. A point is (number,
    i, j): point `number` of the cell moved by i A + j B.

    stars   at each crease vertex, its creases in order and the angles between
    faces   the panels, as loops of points
    tris    the mesh, refined; kind: edge -> crease number + 1 (0: none)"""

    def __init__(self, cell, scale, refine=1):
        self.A, self.B, P = scale * np.array(cell["A"]), scale * np.array(cell["B"]), scale * np.array(cell["points"])
        self.creases, self.mv = cell["creases"], np.array([c[4] for c in cell["creases"]])
        at = [[] for _ in P]
        for e, (a, b, i, j, _) in enumerate(self.creases):
            d = P[b] + i * self.A + j * self.B - P[a]
            t = math.atan2(d[1], d[0]) % (2 * math.pi)
            at[a].append((t, e, 0, b, (i, j)))
            at[b].append(((t + math.pi) % (2 * math.pi), e, 1, a, (-i, -j)))
        for s in at:
            s.sort()
        self.stars = [([x[1] for x in s], [(s[(k + 1) % len(s)][0] - s[k][0]) % (2 * math.pi) for k in range(len(s))]) for s in at]
        # panels: arriving at a vertex, leave by the next crease clockwise
        slot = {(x[1], x[2]): (v, k) for v, s in enumerate(at) for k, x in enumerate(s)}
        self.faces, seen = [], set()
        for start in slot.values():
            if start in seen:
                continue
            loop, cur, here = [], start, (0, 0)
            while cur not in seen:
                seen.add(cur)
                v, k = cur
                loop.append((v, *here))
                x = at[v][(k - 1) % len(at[v])]
                here = (here[0] + x[4][0], here[1] + x[4][1])
                cur = slot[(x[1], 1 - x[2])]
            assert here == (0, 0), "a panel goes round the torus"
            self.faces.append(loop)
        # triangles
        self.P = P
        self.kind = {}
        for e, (a, b, i, j, _) in enumerate(self.creases):
            self.kind[self.edge((a, 0, 0), (b, i, j))] = e + 1
        tris, owner = [], []
        for f, loop in enumerate(self.faces):
            Q = np.array([self.at(p) for p in loop])
            for t in fold3d.triangulate(Q):
                tris.append(tuple(loop[k] for k in t))
                owner.append(f)
        pts = [tuple(p) for p in P]
        for _ in range(refine):
            mid, new, kind, own = {}, [], {}, []
            where = lambda p: np.array(pts[p[0]]) + p[1] * self.A + p[2] * self.B

            def half(p, q):
                key = self.edge(p, q)
                lo = min(p, q)
                if key not in mid:
                    lead = key[0]
                    mid[key] = (len(pts), lead)
                    a, b = (lead, 0, 0), key[1]
                    pts.append(tuple(0.5 * (where(a) + where(b))))
                n = mid[key][0]
                # the copy of the midpoint that lies between p and q
                d = 0.5 * (where(p) + where(q)) - np.array(pts[n])
                ij = np.linalg.solve(np.column_stack([self.A, self.B]), d)
                r = np.round(ij).astype(int)
                assert np.abs(ij - r).max() < 1e-6
                m = (n, int(r[0]), int(r[1]))
                k = self.kind.get(key, 0)
                if k:
                    kind[self.edge(p, m)] = kind[self.edge(m, q)] = k
                return m
            for (a, b, c), f in zip(tris, owner):
                ab, bc, ca = half(a, b), half(b, c), half(c, a)
                new += [(a, ab, ca), (ab, b, bc), (ca, bc, c), (ab, bc, ca)]
                own += [f] * 4
            tris, self.kind, owner = new, kind, own
        self.P, self.tris, self.owner, self.n = np.array(pts), tris, owner, len(pts)

    def at(self, p):
        return self.P[p[0]] + p[1] * self.A + p[2] * self.B

    @staticmethod
    def edge(p, q):
        """One name for an edge and all its copies: from the lower point of cell 0."""
        a = (p[0], (q[0], q[1] - p[1], q[2] - p[2]))
        b = (q[0], (p[0], p[1] - q[1], p[2] - q[2]))
        return min(a, b)

    def recipe(self):
        """(delay of every crease, how far off the ratios are on average (a
        factor), the worst panel's mismatch), over the whole cell at once."""
        rows, val, step = [], [], {}
        for v, (ks, sec) in enumerate(self.stars):
            rel = rigid.vertex_relations(ks, sec, [self.mv[k] for k in ks]) if len(set(ks)) == 4 else None
            if rel is None:
                raise SystemExit(f"vertex {v} doesn't fold flat")
            (a, c, _), (e, f, _), (_, _, d) = rel
            d = max(d, -fb.LATE)
            here = {a: 0.0, c: 0.0, e: d, f: d}
            step[v] = here
            for x, y in itertools.combinations(ks, 2):
                rows.append((x, y))
                val.append(here[y] - here[x])
        A = np.zeros((len(rows) + 1, len(self.creases)))
        for r, (x, y) in enumerate(rows):
            A[r, x] -= 1
            A[r, y] += 1
        A[-1] = 1e-3
        val = np.r_[val, 0.0]
        off = np.linalg.lstsq(A, val, rcond=None)[0]
        left = A @ off - val
        return off - off.max(), math.exp(np.sqrt((left[:-1] ** 2).mean()))


class Block:
    """A block of copies of the cell as one sheet: contact sees all of it, the
    elastic energy only one copy of everything."""

    def __init__(self, cell, reach=1, gap=5.0):
        self.cell = cell
        num, self.nodes = {}, []
        R = range(-reach, reach + 1)

        def node(p):
            if p not in num:
                num[p] = len(self.nodes)
                self.nodes.append(p)
            return num[p]
        tris = [tuple(node((p[0], p[1] + i, p[2] + j)) for p in t) for i in R for j in R for t in cell.tris]
        mine = np.array([i == 0 and j == 0 for i in R for j in R for _ in cell.tris])
        V = np.array([cell.at(p) for p in self.nodes])
        self.move = gap - V.min(0)
        V = V + self.move
        draw, line = [], {}
        for t in tris:
            for k in range(3):
                a, b = t[k], t[(k + 1) % 3]
                e = cell.kind.get(cell.edge(self.nodes[a], self.nodes[b]), 0)
                if e:
                    draw.append((a, b, int(cell.mv[e - 1])))
                    line[frozenset((a, b))] = e - 1
        self.V, self.tris, self.n = V, np.array(tris), len(V)
        size = V.max(0) + gap
        s = foldsim.Sheet(SimpleNamespace(flat2d=V, tris=self.tris, draw_edges=draw), dict(w=size[0], h=size[1]), refine=0)
        self.edges = np.array(sorted({tuple(sorted((t[i], t[(i + 1) % 3]))) for t in tris for i in range(3)}), np.int32)
        self.whole = s
        # one copy of every hinge: the first, from the middle outwards
        far = [max(abs(self.nodes[a][1]), abs(self.nodes[a][2]), abs(self.nodes[b][1]), abs(self.nodes[b][2])) for a, b in zip(s.hj, s.hk)]
        keep, seen = [], set()
        for h in np.argsort(far, kind="stable"):
            key = cell.edge(self.nodes[s.hj[h]], self.nodes[s.hk[h]])
            if key not in seen:
                seen.add(key)
                keep.append(h)
        keep = np.array(sorted(keep))
        one = copy.copy(s)
        one.tris, one.Bm, one.area = s.tris[mine], s.Bm[mine], s.area[mine]
        for k in ("hj", "hk", "hi", "hl", "hmv", "hlen", "kh", "crease", "full", "inv_full", "curv"):
            setattr(one, k, getattr(s, k)[keep])
        index = -np.ones(len(s.tris), int)
        index[np.flatnonzero(mine)] = np.arange(mine.sum())
        one.ht1, one.ht2 = s.ht1[keep], s.ht2[keep]
        self.s = one
        self.line = np.array([line.get(frozenset((a, b)), -1) for a, b in zip(one.hj, one.hk)])
        # every point from the cell's points and the lattice vectors
        N = cell.n
        r, c, v = [], [], []
        for k, (p, i, j) in enumerate(self.nodes):
            for col, w in ((p, 1.0), (N, float(i)), (N + 1, float(j))):
                if w:
                    r.append(k); c.append(col); v.append(w)
        self.S1 = sp.csr_matrix((v, (r, c)), shape=(self.n, N + 2))
        self.S = sp.kron(self.S1, sp.eye(3)).tocsr()
        self.back = np.linalg.pinv(self.S1.toarray())     # a shape back to the cell's points and the lattice

    def centres(self):
        """Every regular 3-, 4- and 6-sided panel: a twist, or it would do as
        one (for turns(): centre, radius, corners)."""
        out = []
        for loop in self.cell.faces:
            Q = np.array([self.cell.P[p[0]] + p[1] * self.cell.A + p[2] * self.cell.B for p in loop])
            L = np.linalg.norm(np.roll(Q, -1, 0) - Q, axis=1)
            c = Q.mean(0)
            r = np.linalg.norm(Q - c, axis=1)
            if len(loop) in (3, 4, 6) and np.ptp(L) < 1e-6 * L.max() and np.ptp(r) < 1e-6 * r.max():
                out.append((*(c + self.move), r[0], len(loop)))
        return np.array(out).reshape(-1, 4)


class CellPath(fp.Path):
    """fp.Path for a sheet of exact copies: the step is worked out for the
    cell's points and the lattice, contact and collisions on all copies."""

    def step(self, X, iters=25, tol=0.01):
        ip, el, F, S = self.ip, self.el, self.F, self.sh.S
        X0, N = X, X.size
        hands = lambda Z: 0.5 * (self.pull * (Z - self.goal) ** 2).sum()
        for it in range(iters):
            c = self.contacts(X)
            W, G, A = el(X, 2)
            W += self.B(c, self.mesh, F(X)) + 0.5 * self.drag * ((X - X0) ** 2).sum() + hands(X)
            G = G + self.B.gradient(c, self.mesh, F(X)) + (self.drag * (X - X0) + self.pull * (X - self.goal)).ravel()
            H = A + sp.diags(self.drag + self.pull.ravel())
            if len(c):
                H = H + self.B.hessian(c, self.mesh, F(X), ip.PSDProjectionMethod.CLAMP)
            g = S.T @ G
            dy = fp.solve(sp.csc_matrix(S.T @ H @ S), -g)
            D = (S @ dy).reshape(-1, 3)
            big = np.abs(D).max()
            if big < tol:
                break
            D = D * min(1.0, 4.0 / big)
            t = ip.compute_collision_free_stepsize(self.mesh, F(X), F(X + D))
            t = 1.0 if t >= 1 else 0.9 * t
            for _ in range(20):
                Y = X + t * D
                if el(Y) + self.B(self.contacts(Y), self.mesh, F(Y)) + 0.5 * self.drag * ((Y - X0) ** 2).sum() + hands(Y) < W:
                    break
                t *= 0.5
            else:
                break
            X = Y
            self.trail.append(X)
            fp.live.show(X)
        self.newton += it + 1
        return X


def view(bl):
    """What the live window shows: all the copies."""
    return SimpleNamespace(V=bl.V, tris=bl.tris, n=bl.n, s=bl.whole, flat=bl.V, edges=bl.edges)


def fold_cell(bl, limit=300.0, log=None):
    delay, off = bl.cell.recipe()
    el = fp.Elastic(bl, 100.0)
    begin, fp.live.begin = fp.live.begin, lambda sh, C: None
    try:
        begin(view(bl), np.zeros((0, 4)))
        K, a = fb.follow(bl, np.where(bl.s.crease, delay[bl.line], 0.0), None, el=el, path=CellPath, limit=limit, log=log)
    finally:
        fp.live.begin = begin
    return K, a, off


def scale_of(scad):
    t = open(scad).read()
    m = re.search(r"^grid\s*=\s*([\d.]+)", t, re.M) or re.search(r"^cellsize\s*=\s*([\d.]+)", t, re.M)
    return float(m.group(1))


# ----------------------------------------------------------------- the sheet
def clip(P, W, H):
    """A convex polygon cut to the sheet [0, W] x [0, H]."""
    for ax, lim, sg in ((0, 0.0, 1), (0, W, -1), (1, 0.0, 1), (1, H, -1)):
        out = []
        for k in range(len(P)):
            p, q = P[k - 1], P[k]
            dp, dq = sg * (p[ax] - lim), sg * (q[ax] - lim)
            if abs(dp) < 1e-9:
                dp = 0.0
            if abs(dq) < 1e-9:
                dq = 0.0
            if dp * dq < 0:
                t = dp / (dp - dq)
                x = p + t * (q - p)
                x[ax] = lim
                out.append(x)
            if dq >= 0:
                out.append(q)
        P = out
        if len(P) < 3:
            return []
    return P


class Cut:
    """The real sheet, cut out of the endless one: a mesh of its own, and
    where each of its points lies in the cell. Stands in for fp.Sheet."""

    def __init__(self, bl, scad, defines=()):
        cell, self.bl = bl.cell, bl
        d = fold3d.load(scad, list(defines))
        W, H = d["sheet"]["w"], d["sheet"]["h"]
        self.size = (W, H)
        # the pattern's origin on the sheet: the one that puts the cell's vertices on the file's own
        text = open(scad).read()
        u, w = (float(x) for x in re.search(r"^shift\s*=\s*\[([^\]]*)\]", text, re.M).group(1).split(","))
        for x in defines:
            if x.startswith("shift="):
                u, w = (float(y) for y in x[6:].strip("[] ").split(","))
        o = u * cell.A + w * cell.B
        M = np.linalg.inv(np.array([cell.A, cell.B]).T)
        uv = np.array([M @ (np.array(c) - o) for c in ((0, 0), (W, 0), (0, H), (W, H))])
        lo, hi = np.floor(uv.min(0)).astype(int) - 3, np.ceil(uv.max(0)).astype(int) + 3
        pts, grid, home, tris, draw = [], {}, [], [], []

        def put(x, t, base):
            key = (round(x[0] / 1e-5), round(x[1] / 1e-5))
            for a in (0, 1, -1):
                for b in (0, 1, -1):
                    k = grid.get((key[0] + a, key[1] + b))
                    if k is not None:
                        return k
            grid[key] = len(pts)
            pts.append(x)
            # barycentric place in the cell triangle t, moved by base
            Q = np.array([cell.at(p) for p in t]) + o + base[0] * cell.A + base[1] * cell.B
            l = np.linalg.solve(np.array([Q[1] - Q[0], Q[2] - Q[0]]).T, x - Q[0])
            home.append((t, base, (1 - l[0] - l[1], l[0], l[1])))
            return len(pts) - 1
        for i in range(lo[0], hi[0] + 1):
            for j in range(lo[1], hi[1] + 1):
                m = o + i * cell.A + j * cell.B
                for t in cell.tris:
                    Q = [cell.at(p) + m for p in t]
                    R = clip(Q, W, H)
                    if len(R) < 3:
                        continue
                    ids = [put(np.array(x), t, (i, j)) for x in R]
                    ids = [a for k, a in enumerate(ids) if a != ids[k - 1]]
                    for k in range(1, len(ids) - 1):
                        a, b, c = (pts[ids[n]] for n in (0, k, k + 1))
                        if (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) > 1e-7:
                            tris.append((ids[0], ids[k], ids[k + 1]))
                    for k in range(3):                    # the creases on this triangle's sides
                        e = cell.kind.get(cell.edge(t[k], t[(k + 1) % 3]), 0)
                        if e:
                            a, b = Q[k], Q[(k + 1) % 3]
                            on = [n for n in ids if fp._segdist(np.array(pts[n]), a, b) < 1e-6]
                            if len(on) == 2:
                                draw.append((on[0], on[1], int(cell.mv[e - 1])))
        self.V, self.tris, self.n, self.home = np.array(pts), np.array(tris), len(pts), home
        used = np.zeros(self.n, bool)
        used[self.tris] = True
        assert used.all(), "loose points"
        # (a, b, BOUNDARY) for the sheet's own edge
        count = defaultdict(int)
        for t in self.tris.tolist():
            for k in range(3):
                count[tuple(sorted((t[k], t[(k + 1) % 3])))] += 1
        self.edges = np.array(sorted(count), np.int32)
        self.s = foldsim.Sheet(SimpleNamespace(flat2d=self.V, tris=self.tris, draw_edges=draw), d["sheet"], refine=0)
        self.kind = {frozenset((a, b)): k for a, b, k in draw}
        # the file's creases and these are the same
        L = sum(np.linalg.norm(np.array(p) - np.array(q)) for p, q in ((d["g"].pts[a], d["g"].pts[b]) for (a, b), m in d["g"].edges.items() if m != vc.BOUNDARY))
        mine = self.s.hlen[self.s.crease].sum()
        if abs(L - mine) > 1e-3 * L:
            raise SystemExit(f"the cell's creases ({mine:.2f} mm) aren't the file's ({L:.2f} mm)")
        # flat-folded places and the panel each triangle belongs to, from the file
        faces, T, g = d["faces"], d["T"], d["g"]
        poly = {f: np.array([g.pts[v] for v in faces[f]]) for f in d["inner"]}
        self.flat, self.owner = np.zeros((self.n, 2)), np.zeros(len(self.tris), int)
        cen = self.V[self.tris].mean(1)
        own = -np.ones(len(cen), int)
        import layers
        for f, P in poly.items():
            q = layers.points_in_polygon(cen, P)
            own[q] = f
        assert (own >= 0).all(), "a triangle outside every panel"
        self.owner = own
        for t, f in zip(self.tris, own):
            for v in t:
                self.flat[v] = T[f][:2, :2] @ self.V[v] + T[f][:2, 2]
        N = cell.n
        r, c, v = [], [], []
        for k, (t, base, l) in enumerate(home):
            for p, w_ in zip(t, l):
                for col, x in ((p[0], w_), (N, w_ * (p[1] + base[0])), (N + 1, w_ * (p[2] + base[1]))):
                    if x:
                        r.append(k); c.append(col); v.append(x)
        self.S1 = sp.csr_matrix((v, (r, c)), shape=(self.n, N + 2))

    def shape(self, X):
        """The sheet when the block of cells has the shape X."""
        return self.S1 @ (self.bl.back @ X)

    def twists(self):
        """The twists on and round this sheet: centre, radius, corners."""
        cell, out = self.bl.cell, []
        o = self.V[0] - sum(w * cell.at(p) for p, w in zip(self.home[0][0], self.home[0][2])) \
            - self.home[0][1][0] * cell.A - self.home[0][1][1] * cell.B
        for x, y, r, k in self.bl.centres():
            for i in range(-40, 41):
                for j in range(-40, 41):
                    p = np.array([x, y]) - self.bl.move + o + i * cell.A + j * cell.B
                    if (p > -r).all() and (p < np.array(self.size) + r).all():
                        out.append((*p, r, k))
        return np.array(out)


def polish(bl, K, limit=0.007, far=1.5, rounds=12, link=1e-3, seconds=120.0, log=None):
    """The motion of the cell with every step clear and stretching the sheet
    less than limit, also between two shapes: shapes left out where they
    aren't needed, added half way and relaxed where they are."""
    t0 = time.time()
    el = fp.Elastic(bl, 1000.0)
    el.k = np.where(bl.s.crease, 0.1 * bl.s.kh, 0.02 * bl.s.kh)
    P = CellPath(bl, el, drag=0.0)
    P.ip.set_num_threads(1)
    K = [np.array(X) for X in K]
    half = lambda a, b: el.stretch(0.5 * (a + b)).max()
    keep, i = [K[0]], 0                                   # the longest steps that are clear and stretch little
    while i < len(K) - 1:
        good, step = i + 1, 8
        while step:
            j = min(good + step, len(K) - 1)
            if j > good and np.linalg.norm(K[j] - K[i], axis=1).max() <= far and max(half(K[i], K[j]), el.stretch(K[j]).max()) < 0.7 * limit and fp.clear(P, K[i], K[j]):
                good = j
            else:
                step //= 2
        i = good
        keep.append(K[i])
    K = keep
    for n in range(rounds):
        end = np.array([el.stretch(X).max() for X in K])
        mid = np.array([half(a, b) for a, b in zip(K[:-1], K[1:])])
        if log:
            log(f"    polish {n}: {len(K)} shapes, worst {100 * end.max():.2f} % / {100 * mid.max():.2f} % between, {time.time() - t0:.0f} s")
        if max(end.max(), mid.max()) < limit or time.time() - t0 > seconds:
            break
        out = [K[0]]
        for k in range(len(K) - 1):
            M = 0.5 * (K[k] + K[k + 1])
            if max(mid[k], end[k], end[k + 1]) > limit and np.linalg.norm(K[k + 1] - K[k], axis=1).max() > 0.02 and fp.clear(P, K[k], M) and fp.clear(P, M, K[k + 1]):
                out.append(M)
            out.append(K[k + 1])
        K, refs, r = out, [], bl.s.full.copy()
        el.ref = np.zeros(len(r))
        for X in K:
            el.ref = el.phi(X)
            refs.append(el.ref)
        for par in (1, 2, 1, 2):
            for k in list(range(par, len(K) - 1, 2)) + ([len(K) - 1] if par == 2 else []):
                last = k == len(K) - 1
                a, b = K[k - 1], K[k] if last else K[k + 1]
                was = fp._worst(el, a, K[k], b)
                if was < 0.8 * limit:
                    continue
                el.ref = el.target = refs[k]
                P.el = el if last else fp.Between(el, (a, b))
                P.goal, P.pull = (K[k] if last else 0.5 * (a + b)), np.full((bl.n, 3), link)
                Y = P.step(K[k], iters=10, tol=1e-3)
                for t in (1.0, 0.5, 0.25):
                    Z = K[k] + t * (Y - K[k])
                    if fp._worst(el, a, Z, Z if last else b) < was * 0.999 and fp.clear(P, a, Z) and (last or fp.clear(P, Z, b)):
                        K[k] = Z
                        break
    return np.array(K)


def prove(scad, sizes=((None, None),), limit=300.0, jobs=2, log=print):
    """(result per sheet, [(Cut, path)]): fold the cell, cut the sheets, check them."""
    t0 = time.time()
    cell = Cell(rg.read_cell(scad), scale_of(scad))
    bl = Block(cell)
    K, a, off = fold_cell(bl, limit=limit)
    log(f"  cell: {len(K)} shapes, creases {a.mean():.0f} on average, {a.min():.0f} at least, {time.time() - t0:.0f} s")
    K = polish(bl, K, log=log)
    out = []
    for W, H in sizes:
        cut = Cut(bl, scad, [f"sheetwidth={W}", f"sheetheight={H}"] if W else ())
        C = cut.twists()
        Q = np.array([cut.shape(X) for X in K])
        v = fp.verify(cut, Q, jobs, C)
        log(f"  sheet {cut.size[0]:g} x {cut.size[1]:g}: {cut.n} points, {v['steps']} steps, " + ("PASSED" if fp.passed(v) else "NOT PROVED " + "; ".join(fp.failures(v)))
            + f" | creases {v['end_mean']:.0f} mean, {v['end_min']:.0f} least, closed {v['closed']}, stretch {100 * v['stretch_99']:.2f}/{100 * v['stretch_max']:.2f} %, "
            f"{v['twists']} twists turned {v['twist_least']:.2f} at least, {time.time() - t0:.0f} s")
        out.append((v, cut, Q, C, off))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("scad", nargs="+")
    ap.add_argument("--sheet", type=float, nargs=2, action="append", help="sheet size, mm (default: the file's); may be repeated")
    ap.add_argument("--limit", type=float, default=300, help="seconds for the fold of the cell")
    a = ap.parse_args()
    for f in a.scad:
        print(os.path.basename(f), flush=True)
        prove(f, [tuple(s) for s in a.sheet] if a.sheet else [(None, None)], a.limit, log=lambda *x: print(*x, flush=True))


if __name__ == "__main__":
    main()
