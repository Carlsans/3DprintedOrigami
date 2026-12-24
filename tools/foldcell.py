#!/usr/bin/env python3
"""Prove a whole tessellation by folding one repeat of it.

    python3 tools/foldcell.py patterns/grid-hexagon-twists/gridhexagontwists.scad
    ... --sheet 200 200          # another size, cut from the same cell
    ... --arrange 300 --out DIR  # other mountains and valleys on the same lines that fold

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
        self.parents = []                                 # (a point and a copy of a point) each added point lies between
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
                    self.parents.append((lead, b))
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
        for k in ("hj", "hk", "hi", "hl", "hmv", "hlen", "kh", "kp", "crease", "full", "inv_full", "curv"):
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

    def finer(self, other, X):
        """The shape X of the same cell with a coarser mesh (other), on this one."""
        Y = other.back @ X
        a, b, Y = Y[-2], Y[-1], list(Y[:-2])
        for p, (q, i, j) in self.cell.parents[len(Y) - (self.cell.n - len(self.cell.parents)):]:
            Y.append(0.5 * (Y[p] + Y[q] + i * a + j * b))
        return self.S1 @ np.vstack([Y, a, b])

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


def strain(el, X):
    """How near the limits of a proof the sheet is stretched (1: at them): 99 %
    of it under 1 %, the worst triangle under 3 %."""
    st = el.stretch(X)
    o = np.argsort(st)
    w = np.cumsum(el.s.area[o])
    return max(st[o][np.searchsorted(w, 0.99 * w[-1])] / fp.LIMITS["stretch_99"], st.max() / fp.LIMITS["stretch_max"])


def drive(bl, X, way, membrane=1000.0, panel=0.02, steps=80, most=0.9, even=3.0, stall=30, limit=300.0, wait=1.0, watch=None, log=None):
    """The cell folded (way 1, from the flat sheet) or opened (way -1, from a
    folded shape) along the recipe, the creases pushed as hard as the paper
    bears it: harder while nothing moves, less when strain() passes most.
    Creases that lag behind the others get up to 1 + even times the push.
    Returns every shape passed, the angle of every crease hinge at each (+: the
    way it is drawn), and whether it got to the end. wait: how much of the
    recipe's waiting is kept (0: all creases together)."""
    delay = wait * bl.cell.recipe()[0]
    cr, full = bl.s.crease, bl.s.full
    delay = np.where(cr, delay[bl.line], 0.0)
    el = fp.Elastic(bl, membrane)
    el.soft, el.stiff, el.right = 1.2, 1.0, 30.0 if way > 0 else 1.0
    el.ref = np.zeros(len(cr)) if way > 0 else full.copy()
    el.ref = el.phi(X)
    P = CellPath(bl, el, drag=1e-6)
    P.ip.set_num_threads(1)
    P.trail = [X]
    begin, t0 = fp.live.begin, time.time()
    begin(view(bl), np.zeros((0, 4)))
    fp.live.stage = "folding the cell" if way > 0 else "opening the cell"
    s0, s1 = -4.5, 5.0 - delay[cr].min()
    push, u, seen, marks = 1.0, 0.0, [], []
    sgn = np.sign(full)
    while time.time() - t0 < limit:
        u = min(1.0, u + 1 / steps)
        s = s0 + u * (s1 - s0) if way > 0 else s1 - u * (s1 - s0)
        share = 2 / math.pi * np.arctan(np.exp(np.minimum(s + delay, 50.0))) * cr
        if u >= 1:
            share = cr * (1.0 if way > 0 else 0.0)
        el.target = full * share
        now = np.clip(el.ref * sgn / math.pi, -1, 1)
        lag = np.clip(way * (share - now), 0, 1) * cr
        el.k = np.where(cr, push * (1 + even * lag) * bl.s.kp, panel * bl.s.kp)
        X = P.step(X, iters=4, tol=2e-3)
        el.ref = el.phi(X)
        a = np.degrees(el.ref * sgn)[cr]
        st = strain(el, X)
        marks += [(a.min(), st)] * (len(P.trail) - len(marks))
        seen.append(a.mean())
        if st > most:
            push = max(push / 1.5, 0.05)
        elif len(seen) > 1 and way * (seen[-1] - seen[-2]) < 0.5:
            push = min(push * 1.15, 1e4)
        fp.live.detail = f"creases {a.mean():.0f} (least {a.min():.0f}), strain {st:.2f}"
        if log:
            log(f"    {'fold' if way > 0 else 'open'} {len(seen)}: wanted {180 * share[cr].mean():4.0f}, is {a.mean():4.0f}, least {a.min():4.0f}, most {a.max():4.0f}, strain {st:.2f}, push {push:.1f}")
        if watch and watch(len(seen), a, st):              # the caller has seen enough
            break
        if way > 0 and a.min() > 172 or way < 0 and np.degrees(np.abs(el.ref).max()) < 0.5:
            break
        if u >= 1 and len(seen) > stall and np.ptp(seen[-stall:]) < 0.5:
            break
    K, end = list(P.trail), way > 0 and a.min() > 170
    if way < 0:
        flat = foldsim.kabsch(np.column_stack([bl.V, np.zeros(bl.n)]), X)
        end = np.degrees(np.abs(el.ref).max()) < 5 and fp.clear(P, X, flat)
        K += [flat] * bool(end)
    return np.array(K), np.array(marks + [marks[-1]] * (len(K) - len(marks))), end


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


def polish(bl, K, most=0.9, far=1.5, rounds=30, link=1e-3, membrane=1000.0, seconds=300.0, log=None):
    """The motion of the cell with every step clear and the sheet stretched
    less than the limits of a proof (strain() under most), also between two
    shapes: shapes left out where they aren't needed, added half way and
    relaxed where they are. The way over a hard spot settles into the one that
    stretches the sheet least."""
    t0 = time.time()
    el = fp.Elastic(bl, membrane)
    el.k = np.where(bl.s.crease, 0.1 * bl.s.kp, 0.02 * bl.s.kp)
    At, el.At0 = el.At, el.At / membrane
    P = CellPath(bl, el, drag=0.0)
    P.ip.set_num_threads(1)
    fp.live.stage = "tightening"
    K = [np.array(X) for X in K]
    size = lambda a, b: np.linalg.norm(b - a, axis=1).max()
    here = [strain(el, X) for X in K]
    keep, i = [K[0]], 0                                   # the longest steps that are clear and stretch no more than the way itself
    while i < len(K) - 1:
        good, step = i + 1, 8
        while step:
            j = min(good + step, len(K) - 1)
            if j > good and size(K[i], K[j]) <= far and strain(el, 0.5 * (K[i] + K[j])) < max(0.7 * most, 1.05 * max(here[i:j + 1])) and fp.clear(P, K[i], K[j]):
                good = j
            else:
                step //= 2
        i = good
        keep.append(K[i])
    K, was_ = keep, 1e9
    for n in range(rounds):
        end = np.array([strain(el, X) for X in K])
        mid = np.array([strain(el, 0.5 * (a + b)) for a, b in zip(K[:-1], K[1:])])
        fp.live.detail = f"{len(K)} shapes, strain {max(end.max(), mid.max()):.2f}"
        if log:
            log(f"    polish {n}: {len(K)} shapes, {(mid > most).sum()} steps over, worst {end.max():.2f} / {mid.max():.2f} between, {time.time() - t0:.0f} s")
        top = max(end.max(), mid.max())
        if top < most or time.time() - t0 > seconds:
            break
        if top > 0.99 * was_:                             # stalled: a stiffer sheet with freer folds
            if At.max() > 200 * el.At0.max() * membrane:
                break
            At, el.k, link = 2.5 * At, 0.6 * el.k, 0.6 * link
        was_ = top
        out = [K[0]]
        for k in range(len(K) - 1):                       # half way: only where the step itself is what stretches
            M = 0.5 * (K[k] + K[k + 1])
            if mid[k] > most and mid[k] > 1.1 * max(end[k], end[k + 1]) and size(K[k], K[k + 1]) > 0.02 and fp.clear(P, K[k], M) and fp.clear(P, M, K[k + 1]):
                out.append(M)
            out.append(K[k + 1])
        K, refs = out, []
        el.ref = np.zeros(len(bl.s.full))
        for X in K:
            el.ref = el.phi(X)
            refs.append(el.ref)
        for par in (1, 2):
            for k in list(range(par, len(K) - 1, 2)) + ([len(K) - 1] if par == 2 else []):
                last = k == len(K) - 1
                a, b = K[k - 1], K[k] if last else K[k + 1]
                worst = lambda Z: max(strain(el, Y) for Y in ((Z, 0.5 * (a + Z)) if last else (Z, 0.5 * (a + Z), 0.5 * (Z + b))))
                was = worst(K[k])
                if was < 0.8 * most:
                    continue
                el.ref = el.target = refs[k]
                st = el.stretch(K[k]) / (0.01 * most)
                el.At = At * (1 + 10 * np.maximum(st - 0.5, 0) ** 2)
                P.el = el if last else fp.Between(el, (a, b))
                P.goal, P.pull = (K[k] if last else 0.5 * (a + b)), np.full((bl.n, 3), link)
                soft = el.k
                if last:                                  # the end stays as folded as it is
                    el.k = np.where(bl.s.crease, 100 * bl.s.kp, soft)
                Y = P.step(K[k], iters=6, tol=2e-3)
                el.At, el.k = At, soft
                for t in (1.0, 0.5, 0.25, 0.1):
                    Z = K[k] + t * (Y - K[k])
                    if worst(Z) < was * 0.999 and fp.clear(P, a, Z) and (last or fp.clear(P, Z, b)):
                        K[k] = Z
                        break
            if time.time() - t0 > seconds:
                break
    return np.array(K)


# ------------------------------------------------- other mountains and valleys
HARD = {"MMV": 0, "MMM": 2, "MMMVVV": 0, "MMMMVV": 1, "MMMMMV": 3, "MMMVMV": 6, "MMVMMV": 6, "MMVMVV": 6, "MVMVMV": 9, "MMMMMM": 9}


def kind_of(mv):
    """A twist's sides, the same name turned round or seen from the back."""
    n = len(mv)
    return min("".join("MV"[t * mv[(k + r) % n] < 0] for k in range(n)) for r in range(n) for t in (1, -1))


def choices(cell, want=12, alike=4, near=None, wrong=()):
    """Mountains and valleys for the same crease lines, the easiest twists
    first, or those nearest to the arrangement near, best with the creases that
    went wrong in it (wrong) the other way: [(how hard, the kinds of
    twists, the mountains/valleys)]. The sides
    of the twists come first in the cell, then the pleats, two lines each."""
    import heapq
    c = Cell(cell, 1.0, 0)
    ns, nc = len(c.P), len(c.creases)
    partner = {e: ns + ((e - ns) ^ 1) for e in range(ns, nc)}
    twists, done = [], set()
    for e in range(ns):                                   # sides in order round each twist
        if e not in done:
            t, v = [e], c.creases[e][1]
            while v != c.creases[e][0]:
                f = next(x for x in range(ns) if c.creases[x][0] == v)
                t.append(f)
                v = c.creases[f][1]
            twists.append(t)
            done |= set(t)
    options = []
    for t in twists:
        corner = [(ks, [math.degrees(x) for x in sec]) for ks, sec in (c.stars[c.creases[e][0]] for e in t)]
        free = sorted({min(k, partner[k]) for ks, _ in corner for k in ks if k >= ns})
        got = []
        for sides in itertools.product((1, -1), repeat=len(t)):
            hard = HARD.get(kind_of(sides), 9)
            for bits in itertools.product((1, -1), repeat=len(free)):
                mv = dict(zip(t, sides))
                for k, m in zip(free, bits):
                    mv[k], mv[partner[k]] = m, -m
                if all(vc.crimp_foldable(sec, [mv[k] for k in ks]) for ks, sec in corner):
                    if near is not None:                  # 1 per twist changed, and a little per crease
                        other = sum(near[k] != m for k, m in mv.items())
                        got.append(((other > 0) + 0.02 * other + 0.05 * hard + 1.5 * sum(mv.get(k) == near[k] for k in wrong), kind_of(sides), mv))
                    else:
                        got.append((hard, kind_of(sides), mv))
        options.append(sorted(got, key=lambda g: g[0]))
    order, left = [0], set(range(1, len(twists)))         # neighbours one after the other
    pleats = [set(k for k in o[0][2] if k >= ns) for o in options]
    while left:
        k = max(left, key=lambda x: (len(pleats[x] & set().union(*(pleats[y] for y in order))), -x))
        order.append(k)
        left.remove(k)
    least = [min(o[0] for o in options[k]) for k in order]
    rest = np.r_[np.cumsum(least[::-1])[::-1], 0]
    heap, out, tick = [(float(rest[0]), 0, 0, {}, ())], [], itertools.count(1)
    while heap and len(out) < want and next(tick) < 200000:
        cost, _, d, mv, kinds = heapq.heappop(heap)
        if d == len(order):
            v = [mv[e] for e in range(nc)]
            key = tuple(sorted(kinds))
            if [-x for x in v] not in [o[2] for o in out] and sum(o[1] == key for o in out) < alike:
                out.append((cost, key, v))
            continue
        for hard, kind, m in options[order[d]]:
            if all(mv.get(k, x) == x for k, x in m.items()):
                # few different kinds of twists look better: a small cost for every new one
                heapq.heappush(heap, (cost - least[d] + hard + 0.1 * (near is None and kind not in kinds), -next(tick), d + 1, {**mv, **m}, kinds + (kind,)))
    return out


def doubled(cell, along):
    """The same pattern with a repeat of two cells, along A (0) or B (1): more
    room for the mountains and valleys. (The sheet's shift halves along it.)"""
    n = len(cell["points"])
    step = np.array(cell["AB"[along]], float)
    out = dict(cell, points=np.concatenate([cell["points"], np.array(cell["points"]) + step]))
    out["AB"[along]] = 2 * step
    sides, pleats = [], []
    for k in (0, 1):
        for e, (i, j, *s, m) in enumerate(cell["creases"]):
            to = k + s[along]
            s[along] = to // 2
            (sides if e < n else pleats).append((i + k * n, j + (to % 2) * n, *s, m))
    out["creases"] = sides + pleats
    return out


WAITS = (1.0, 0.5, 0.2, 0.0)        # how much of the recipe's waiting to keep: too much of it stops some folds that close easily without


def best_wait(cell, scale, mv, waits=WAITS, limit=35.0):
    """(how much waiting, its trial): the first that folds the cell shut, or
    else the one that folds it furthest."""
    best = None
    for w in waits:
        t = trial(cell, scale, mv, limit, w)
        if best is None or t[3] or t[0] > best[1][0]:
            best = w, t
        if t[3]:
            break
    return best


def trial(cell, scale, mv, limit=35.0, wait=1.0):
    """A short coarse fold of the cell with these mountains and valleys:
    (score, least crease angle, hardest strain, does it fold shut, the creases
    that went the wrong way). The score is the angle every crease reached within
    the limits, plus how far the fold got on average; a fold that starts the
    wrong way is given up soon (such creases don't come back), its score below 0."""
    b = Block(Cell(dict(cell, creases=[(*c[:4], int(m)) for c, m in zip(cell["creases"], mv)]), scale, 1))
    best, given_up, line = [-99.0, 0.0], [], b.line[b.s.crease]

    def watch(n, a, st):
        least = a.min()
        if st <= 1.05 and least >= best[0]:
            best[:] = [least, a.mean()]
        if n >= 32 and least < -2 or n >= 60 and least < 4 or n >= 100 and least < 15:
            worst = np.full(line.max() + 1, 999.0)        # of the pieces of every crease
            np.minimum.at(worst, line, a)
            given_up.append((float(np.minimum(worst, 0).sum()), [int(e) for e in np.flatnonzero(worst < min(-1.0, 0.3 * least))] or [int(worst.argmin())]))
        return bool(given_up)
    K, m, end = drive(b, np.column_stack([b.V, np.zeros(b.n)]), 1, membrane=100.0, panel=0.05, most=2.0, limit=limit, wait=wait, watch=watch)
    if given_up:
        bad, wrong = given_up[0]
        return (best[0] if best[0] > 3 else 0.0) + 0.1 * bad - 0.5 * len(wrong), best[0], 9.0, False, wrong
    i = len(K) if end else int(m[:, 0].argmax()) + 1
    return best[0] + 0.02 * best[1], float(m[i - 1, 0]), float(m[:i, 1].max()), bool(end), []


def _trial(job):
    cell, scale, mv, name, slot = job
    fp.live.name = f"{name}_try{slot}"
    try:
        return best_wait(cell, scale, mv, WAITS[1:])[1]
    except Exception as e:                                # a cell the solver gives up on isn't a candidate
        return -99.0, 0.0, 9.0, False, []


def arrange(cell, scale, tries=300, jobs=4, name="", start=(), stop=3, log=print):
    """Mountains and valleys with which the cell folds shut, the least strained
    first, then up to three that fold every crease some way within the limits
    (their strain is given as 10 and more). The easiest arrangements are folded, then the nearest neighbours of
    those that fold furthest (the creases that went wrong turned over), again
    and again. An arrangement whose neighbourhood gave nothing better is left
    after a while, for fresh starts. [(strain, mountains/valleys)]"""
    from concurrent.futures import ProcessPoolExecutor
    import multiprocessing as mp
    done, found, spent, tried_from, fresh = {}, [], set(), {}, None
    todo = [tuple(m) for m in start] + [tuple(o[2]) for o in choices(cell, 4 * jobs, alike=3 * jobs)]
    with ProcessPoolExecutor(jobs, mp_context=mp.get_context("fork")) as pool:
        while todo and len(done) < tries and len(found) < stop:
            got = list(pool.map(_trial, [(cell, scale, m, name, k % jobs) for k, m in enumerate(todo)]))
            for m, r in zip(todo, got):
                done[m] = r
                if r[3]:
                    found.append((r[2], m))
            top = sorted((m for m in done if m not in spent), key=lambda m: -done[m][0])[:max(3, jobs // 2)]
            log(f"  {len(done)} tried, {len(found)} fold shut, furthest " + ", ".join(f"{done[m][0]:.1f}" for m in top[:3]))
            todo, k = [], 0
            top = [m for m in top if m not in spent]
            while top and len(todo) < 2 * jobs and k < 6:         # neighbours of the best ones, further out each round
                for m in top:
                    new = [tuple(o[2]) for o in choices(cell, 8 * (k + 1), alike=999, near=m, wrong=done[m][4])]
                    new = [n for n in new if n not in done and tuple(-x for x in n) not in done and n not in todo]
                    todo += new[:2]
                k += 1
            tried_from.update((m, tried_from.get(m, 0) + 1) for m in top)
            spent |= {m for m, c in tried_from.items() if c >= 8 and not done[m][3]}
            if len(todo) < 2 * jobs:                      # nothing new near the best: fresh starts, spread over the easy ones
                if fresh is None:
                    fresh = [tuple(o[2]) for o in choices(cell, 1500, alike=600)]
                    fresh = [m for a in range(37) for m in fresh[a::37]]
                while fresh and len(todo) < 2 * jobs:
                    m = fresh.pop(0)
                    if m not in done and tuple(-x for x in m) not in done and m not in todo:
                        todo.append(m)
    part = sorted((m for m in done if not done[m][3] and done[m][0] > 24), key=lambda m: -done[m][0])[:3]
    return sorted(found) + [(100 - done[m][0], m) for m in part]


def valid(bl, K, most=0.97):
    """(shapes up to which the motion keeps the limits, the least and the mean
    crease angle there): what is left of a motion with a hard spot in it."""
    el = fp.Elastic(bl, 1000.0)
    el.ref = np.zeros(len(bl.s.full))
    cr, sgn = bl.s.crease, np.sign(bl.s.full)
    best, last = (0, 0.0, 0.0), None
    for k, X in enumerate(K):
        if strain(el, X) > most or last is not None and strain(el, 0.5 * (last + X)) > most:
            break
        el.ref = el.phi(X)
        a = np.degrees(el.ref * sgn)[cr]
        if a.min() > best[1]:
            best = k + 1, float(a.min()), float(a.mean())
        last = X
    return best


def cell_path(cell, scale, seconds=300.0, routes=((100.0, 2.5), (10.0, 20.0)), log=print):
    """The fold of the cell: a coarse, soft sheet finds the way (nothing random:
    the recipe, pushed as hard as the sheet bears), then the way is tightened
    with a fine sheet that hardly stretches. (Block, shapes, least and mean
    crease angle, how far over the limits the hardest spot stayed)"""
    t0, best = time.time(), None
    wait = best_wait(cell, scale, [c[4] for c in cell["creases"]])[0]
    b1, b2 = Block(Cell(cell, scale, 1)), Block(Cell(cell, scale, 2))
    flat = np.column_stack([b1.V, np.zeros(b1.n)])
    for membrane, most in routes:
        K, m, end = drive(b1, flat, 1, membrane=membrane, panel=0.05, most=most, limit=seconds / 5, wait=wait)
        i = len(K) if end else int(m[:, 0].argmax()) + 1
        log(f"  route, sheet {membrane:g}, waiting {wait:g}: {i} shapes, creases {m[i - 1, 0]:.0f} at least, strain {m[:i, 1].max():.2f}, {time.time() - t0:.0f} s")
        if m[i - 1, 0] < fp.LIMITS["end_min"]:
            continue
        K = polish(b2, [b2.finer(b1, X) for X in K[:i]], seconds=seconds, log=None)
        el = fp.Elastic(b2)
        peak = max(max(strain(el, X) for X in K), max(strain(el, 0.5 * (a + b)) for a, b in zip(K[:-1], K[1:])))
        n, least, mean = valid(b2, K)
        log(f"  tightened: {len(K)} shapes, hardest spot {peak:.2f} of the limit; valid for {n}: creases {least:.0f} at least, {mean:.0f} on average, {time.time() - t0:.0f} s")
        if best is None or least > best[2]:
            best = b2, K[:n], least, mean, peak
        if least > fp.CLOSED:
            break
    return best


def prove(scad, sizes=((None, None),), seconds=300.0, jobs=2, log=print):
    """[(result, Cut, path, twists)] per sheet: fold the cell, cut the sheets
    out of it, check them from scratch."""
    t0 = time.time()
    got = cell_path(rg.read_cell(scad), scale_of(scad), seconds, log=log)
    if got is None or got[2] < fp.LIMITS["end_min"]:
        log("  NOT PROVED: no motion of the cell keeps the limits until every crease is folded")
        return []
    bl, K = got[:2]
    out = []
    for W, H in sizes:
        cut = Cut(bl, scad, [f"sheetwidth={W}", f"sheetheight={H}"] if W else ())
        C = cut.twists()
        Q = np.array([cut.shape(X) for X in K])
        v = fp.verify(cut, Q, jobs, C)
        log(f"  sheet {cut.size[0]:g} x {cut.size[1]:g}: {cut.n} points, {v['steps']} steps, " + ("PASSED" if fp.passed(v) else "NOT PROVED " + "; ".join(fp.failures(v)))
            + f" | creases {v['end_mean']:.0f} mean, {v['end_min']:.0f} least, stretch {100 * v['stretch_99']:.2f}/{100 * v['stretch_max']:.2f} %, "
            f"{v['twists']} twists turned {v['twist_least']:.2f} at least, {time.time() - t0:.0f} s")
        out.append((v, cut, Q, C))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("scad", nargs="+")
    ap.add_argument("--sheet", type=float, nargs=2, action="append", help="sheet size, mm (default: the file's); may be repeated")
    ap.add_argument("--seconds", type=float, default=300, help="for tightening the fold of the cell")
    ap.add_argument("--arrange", type=int, metavar="TRIES", help="look for other mountains and valleys that fold; copies of the file go to --out")
    ap.add_argument("--jobs", type=int, default=4, help="with --arrange")
    ap.add_argument("--out", help="folder for the paths (.npz) and results (.json)")
    a = ap.parse_args()
    for f in a.scad:
        name = os.path.basename(os.path.dirname(os.path.abspath(f)))
        fp.live.name = name
        if a.arrange:
            cell = rg.read_cell(f)
            print(name, flush=True)
            for k, (st, mv) in enumerate(arrange(cell, scale_of(f), a.arrange, a.jobs, name, log=lambda x: print(x, flush=True))):
                print(f"  {name}-{k}: " + (f"folds shut, strain {st:.2f}" if st < 10 else f"folds every crease about {100 - st:.0f} degrees within the limits"), flush=True)
                if a.out:                                 # beside the patterns' folder, so that ../../lib is found
                    d = os.path.join(a.out, f"{name}-{k}")
                    os.makedirs(d, exist_ok=True)
                    g = os.path.join(d, os.path.basename(f))
                    open(g, "w").write(open(f).read())
                    rg.write_scad(g, rg.cell_scad(dict(cell, creases=[(*c[:4], m) for c, m in zip(cell["creases"], mv)]), "tools/foldcell.py --arrange"))
            continue
        said = []
        got = prove(f, [tuple(s) for s in a.sheet] if a.sheet else [(None, None)], a.seconds, log=lambda x: said.append(x))
        print("\n".join([name] + said), flush=True)
        if a.out and got:
            v, cut, Q, C = got[0]
            np.savez_compressed(os.path.join(a.out, f"cell-{name}.npz"), K=Q, C=C)
            json.dump({k: x for k, x in v.items() if not isinstance(x, np.ndarray)}, open(os.path.join(a.out, f"cell-{name}.json"), "w"), indent=1, default=float)


if __name__ == "__main__":
    main()
