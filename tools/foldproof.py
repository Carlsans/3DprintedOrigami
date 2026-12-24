#!/usr/bin/env python3
"""Prove that a tessellation can be folded, all the way from the flat print to
the flat-folded stack, and film it.

    tools/foldproof.py patterns/grid-hexagon-bands/gridhexagonbands.scad

1. The folded stack is built in 3D from the layer order of tools/layers.py,
   with small gaps, until no two triangles cross.
2. It is opened, with contact switched on (incremental potential contact, the
   ipctk library): every move is cut short before the sheet would touch itself.
   The order is the one used by hand, backwards: every fold is first shaped part
   of the way, all together, then the twists are closed from the sides, because
   every fold depends on the others. If it gets stuck, another way is tried.
3. The way found is tightened on a finer mesh until the sheet hardly stretches.
4. It is turned round (a motion that doesn't cross or stretch the sheet doesn't
   in reverse either) and checked from scratch: starts as the exact flat sheet,
   no shape crosses itself, every step from one shape to the next is free of
   collisions by continuous detection, stretch within LIMITS at every shape and
   half way between, and all creases folded over at the end.

tools/foldcell.py finds the way for a tessellation of any size from one repeat;
its sheets are checked by step 4 here.

Only a path that passes gets a video. What it shows: a thin sheet that may bend
between its creases, as paper does, has a way to fold. What it doesn't: that
0.4 mm PETG panels take that bending (see tools/foldsim.py for that).
A search that finds nothing proves nothing.

Needs numpy, scipy, matplotlib, ipctk, ffmpeg; scikit-sparse makes it faster.
"""
import math
import os
import re
import sys
import time
from collections import defaultdict

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fold3d  # noqa: E402
import foldsim  # noqa: E402
from foldlive import share as live
import layers  # noqa: E402

try:
    from sksparse.cholmod import cho_solve as _chol
except Exception:
    _chol = None


# ------------------------------------------------------------------- sheet
class Sheet:
    """The printed sheet as a triangle mesh that remembers its panels, its
    flat-folded position and the layer order."""

    def __init__(self, scad, defines=(), refine=1, variant=0):
        d = fold3d.load(scad, list(defines))
        self.d, g, faces, inner, T = d, d["g"], d["faces"], d["inner"], d["T"]
        # variant: another valid layer order (the panels handed over shuffled)
        mix = list(np.random.default_rng(variant).permutation(inner)) if variant else inner
        res = layers.solve_layers(g, faces, [int(f) for f in mix], T)
        if not res.get("ok"):
            raise SystemExit("no layer order: " + res["message"])
        self.res = res
        m = d["mesh"]
        # panel of every coarse triangle (Mesh goes through the panels in order)
        owner = []
        for f in inner:
            owner += [f] * (len(faces[f]) - 2)
        assert len(owner) == len(m.tris)
        V, tris = m.flat2d.copy(), m.tris.copy()
        kind = {frozenset((u, v)): k for u, v, k in m.draw_edges}
        owner = np.array(owner)
        for _ in range(refine):
            V, tris, kind = foldsim.subdivide(V, tris, kind)
            owner = np.repeat(owner, 4)
        self.refine = refine
        self.V, self.tris, self.owner, self.kind = V, np.array(tris), owner, kind
        self.n = len(V)
        flat = np.zeros((self.n, 2))
        self.panels_of = defaultdict(set)
        for t, f in zip(self.tris, owner):
            M = T[f]
            for v in t:
                flat[v] = M[:2, :2] @ V[v] + M[:2, 2]
                self.panels_of[v].add(f)
        self.flat = flat                                 # flat-folded positions
        self.up = {}                                     # (a, b) -> panel a lies above panel b
        for m_, order in zip(res["members"], res["orders"]):
            for i, b in enumerate(order):
                for a in order[i + 1:]:
                    self.up[(a, b)] = True
                    self.up[(b, a)] = False
        self.rank = defaultdict(list)
        for order in res["orders"]:
            for i, a in enumerate(order):
                self.rank[a].append(i - (len(order) - 1) / 2)
        self.rank = {a: float(np.mean(r)) for a, r in self.rank.items()}
        self.poly = {f: np.array([T[f][:2, :2] @ np.array(g.pts[v]) + T[f][:2, 2] for v in faces[f]]) for f in inner}
        s = foldsim.Sheet(m, d["sheet"], refine=refine)
        assert np.allclose(s.V2, V)
        self.s = s
        self.edges = np.array(sorted({tuple(sorted((t[i], t[(i + 1) % 3]))) for t in self.tris.tolist() for i in range(3)}),
                              np.int32)


# ----------------------------------------------------------------- elastic
class Elastic:
    """Membrane + hinges, with gradient and positive semi-definite Hessian."""

    def __init__(self, sh, membrane=1.0):
        s = self.s = sh.s
        self.sh, self.n = sh, s.n
        t, B = s.tris, s.Bm
        c = np.zeros((len(t), 3, 2))
        c[:, 1], c[:, 2] = B[:, 0], B[:, 1]
        c[:, 0] = -c[:, 1] - c[:, 2]
        self.c = c
        self.At = s.area * s.tp * membrane
        self.hv = np.stack([s.hj, s.hk, s.hi, s.hl], 1)
        self.ref = np.zeros(len(s.hlen))
        self.k = s.kp.copy()
        self.target = np.zeros(len(s.hlen))
        self.soft, self.stiff, self.right = 0.0, 0.0, 1.0   # right: how firmly creases are kept from going the wrong way
        self.ti = self._idx(t)
        self.hi_ = self._idx(self.hv)

    @staticmethod
    def _idx(v):
        dof = (3 * v[:, :, None] + np.arange(3)).reshape(len(v), -1)
        m = dof.shape[1]
        return dof, np.repeat(dof, m, 1).ravel(), np.tile(dof, (1, m)).ravel()

    def phi(self, X, grad=False):
        r = fold3d.dihedral_and_grad(X, *self.hv.T)
        p = self.ref + (r[0] - self.ref + math.pi) % (2 * math.pi) - math.pi
        return (p, np.concatenate(r[1:], 1)) if grad else p

    def hinge(self, phi):
        """Energy, moment and stiffness of every hinge. Panels stiffen as they
        bend past self.soft (they shouldn't fold over), creases when they go
        the wrong way."""
        s = self.s
        d = phi - self.target
        e, m, k = 0.5 * self.k * d * d, self.k * d, self.k.copy()
        if self.soft:
            b = np.maximum(np.abs(phi) - self.soft, 0) * ~s.crease
            w = np.minimum(phi * np.sign(s.full), 0) * s.crease * np.sign(s.full)
            K = self.stiff * s.kp
            Kw = K * self.right
            e = e + 0.5 * (K * b * b + Kw * w * w)
            m = m + K * b * np.sign(phi) + Kw * w
            k = k + K * (b > 0) + Kw * (w != 0)
        return e, m, k

    def __call__(self, X, order=0):
        s, c = self.s, self.c
        F = np.einsum("tvj,tvk->tjk", c, X[s.tris])                 # columns of the deformation gradient
        E = 0.5 * (np.einsum("tik,tjk->tij", F, F) - np.eye(2))
        tr = E[:, 0, 0] + E[:, 1, 1]
        W = (self.At * (s.mu * (E ** 2).sum((1, 2)) + 0.5 * s.lam * tr ** 2)).sum()
        if order == 0:
            return W + self.hinge(self.phi(X))[0].sum()
        phi, g = self.phi(X, True)
        e, m, kt = self.hinge(phi)
        W += e.sum()
        S = 2 * s.mu * E + s.lam * tr[:, None, None] * np.eye(2)
        P = np.einsum("tij,tjk->tik", S, F) * self.At[:, None, None]
        Gt = np.einsum("tvi,tik->tvk", c, P).reshape(-1, 9)
        N = 3 * self.n
        G = np.bincount(self.ti[0].ravel(), Gt.ravel(), N) + \
            np.bincount(self.hi_[0].ravel(), (m[:, None] * g).ravel(), N)
        if order == 1:
            return W, G
        J = np.zeros((len(F), 3, 9))
        J[:, 0] = np.einsum("tv,tk->tvk", c[:, :, 0], F[:, 0]).reshape(-1, 9)
        J[:, 1] = np.einsum("tv,tk->tvk", c[:, :, 1], F[:, 1]).reshape(-1, 9)
        J[:, 2] = 0.5 * (np.einsum("tv,tk->tvk", c[:, :, 1], F[:, 0]) + np.einsum("tv,tk->tvk", c[:, :, 0], F[:, 1])).reshape(-1, 9)
        D = np.array([[2 * s.mu + s.lam, s.lam, 0], [s.lam, 2 * s.mu + s.lam, 0], [0, 0, 4 * s.mu]])
        H = np.einsum("tia,ij,tjb->tab", J, D, J)
        w, Q = np.linalg.eigh(S)
        Sp = np.einsum("tik,tk,tjk->tij", Q, np.maximum(w, 0), Q)
        K = np.einsum("tvi,tij,twj->tvw", c, Sp, c)
        H += np.einsum("tvw,kl->tvkwl", K, np.eye(3)).reshape(-1, 9, 9)
        H *= self.At[:, None, None]
        Hh = np.einsum("h,ha,hb->hab", kt, g, g)
        A = sp.coo_matrix((np.concatenate([H.ravel(), Hh.ravel()]),
                           (np.concatenate([self.ti[1], self.hi_[1]]), np.concatenate([self.ti[2], self.hi_[2]]))),
                          shape=(N, N)).tocsc()
        return W, G, A

    def stretch(self, X):
        E, _ = self.s.strain(X)
        m = 0.5 * (E[:, 0, 0] + E[:, 1, 1])
        r = np.sqrt((0.5 * (E[:, 0, 0] - E[:, 1, 1])) ** 2 + E[:, 0, 1] ** 2)
        return np.maximum(np.abs(np.sqrt(np.maximum(1 + 2 * (m + r), 0)) - 1), np.abs(np.sqrt(np.maximum(1 + 2 * (m - r), 0)) - 1))


def refined(sh, X, scad, defines=(), fine=None):
    """The same shape on the next finer mesh."""
    fine = fine or Sheet(scad, defines, refine=sh.refine + 1)
    mid = {}
    for (a, b) in sh.edges.tolist():
        mid[tuple(np.round((sh.V[a] + sh.V[b]) / 2, 6))] = (X[a] + X[b]) / 2
    Y = np.empty((fine.n, 3))
    Y[:sh.n] = X
    for v in range(sh.n, fine.n):
        Y[v] = mid[tuple(np.round(fine.V[v], 6))]
    return fine, Y


def solve(A, b):
    if _chol is not None:
        return np.asarray(_chol(A, b, order="amd")).ravel()
    return spla.splu(A, permc_spec="MMD_AT_PLUS_A", options=dict(SymmetricMode=True), diag_pivot_thresh=0.0).solve(b)


# ------------------------------------------------- the folded stack in 3D
class Order:
    """The layer order as conditions between points and layers near the flat-
    folded state, as penalties: see woven()."""

    def __init__(self, sh, gap=0.03, inset=0.15, slope=0.1):
        self.sh, self.gap, self.inset, self.slope = sh, gap, inset, slope
        flat, up, tris, owner = sh.flat, sh.up, sh.tris, sh.owner
        eps = 1e-6
        lo = {f: P.min(0) for f, P in sh.poly.items()}
        hi = {f: P.max(0) for f, P in sh.poly.items()}
        # which panels lie next to each point, in every direction round it
        ang = (np.arange(36) + 0.37) * math.pi / 18
        ring = 0.05 * np.column_stack([np.cos(ang), np.sin(ang)])
        cover = []
        for v in range(sh.n):
            c = {}
            for f in sh.poly:
                if (flat[v] >= lo[f] - 1e-4).all() and (flat[v] <= hi[f] + 1e-4).all():
                    q = layers.points_in_polygon(flat[v] + ring, sh.poly[f])
                    if q.any():
                        c[f] = q
            cover.append(c)
        # where each point lies in the stack round it (0: the middle)
        self.level = np.zeros(sh.n)
        for v, c in enumerate(cover):
            if c:
                ks = list(c)
                Q = np.array([c[f] for f in ks]).astype(float)
                U_ = np.array([[1.0 if up.get((f, h)) else -1.0 if (f, h) in up else 0.0 for h in ks] for f in ks])
                lev = 0.5 * (U_ @ Q) * Q
                m_ = np.array([f in sh.panels_of[v] for f in ks])
                if m_.any() and Q[m_].sum():
                    self.level[v] = lev[m_].sum() / Q[m_].sum()
        # z: point v against triangle t
        T = flat[tris]
        self.zv, self.zt, self.zs, self.zg = [], [], [], []
        area = lambda a, b, p: (b[:, 0] - a[:, 0]) * (p[1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (p[0] - a[:, 0])
        sgn = np.sign((T[:, 1, 0] - T[:, 0, 0]) * (T[:, 2, 1] - T[:, 0, 1]) - (T[:, 1, 1] - T[:, 0, 1]) * (T[:, 2, 0] - T[:, 0, 0]))
        self.tsgn = sgn
        self.pinched = set()
        # lateral: point v against crease edge (a, b), side n
        crease = [(tuple(e), k) for e, k in sh.kind.items() if k in (1, -1)]
        half = defaultdict(list)
        for t, tv in enumerate(tris.tolist()):
            for i in range(3):
                half[frozenset((tv[i], tv[(i + 1) % 3]))].append((t, tv[(i + 2) % 3]))
        ce, cn, cp = [], [], []
        for (a, b), k in crease:
            h = half[frozenset((a, b))]
            if len(h) != 2:
                continue
            d = flat[b] - flat[a]
            n = np.array([-d[1], d[0]]) / np.linalg.norm(d)
            if n @ (flat[h[0][1]] - flat[a]) < 0:
                n = -n                                    # towards the panels
            ce.append((a, b)); cn.append(n); cp.append((owner[h[0][0]], owner[h[1][0]]))
        ce, cn = np.array(ce), np.array(cn)
        self.lv, self.le, self.ls = [], [], []
        A, B = flat[ce[:, 0]], flat[ce[:, 1]]
        L = np.linalg.norm(B - A, axis=1)
        for v in range(sh.n):
            p = flat[v]
            along = ((p - A) * (B - A)).sum(1) / L
            off = ((p - A) * cn).sum(1)
            for e in np.nonzero((np.abs(off) < 1e-5) & (along > -1e-5) & (along < L + 1e-5))[0]:
                if v in ce[e]:
                    continue
                fa, fb = cp[e]
                side = 0
                qa, qb = cover[v].get(fa), cover[v].get(fb)
                for f in sh.panels_of[v]:
                    if f in (fa, fb) or f not in cover[v]:
                        continue
                    q = cover[v][f]
                    if qa is not None and (q & qa).any() and qb is not None and (q & qb).any() and up[(f, fa)] != up[(f, fb)]:
                        side = 1                          # this layer is inside the fold
                own = [f for f in sh.panels_of[v] if f in cover[v]]
                for i, f in enumerate(own):               # or the fold is inside a fold at v
                    for h in own[i + 1:]:
                        for x, qx in ((fa, qa), (fb, qb)):
                            if x in (f, h) or qx is None:
                                continue
                            if (cover[v][f] & qx).any() and (cover[v][h] & qx).any() and up[(x, f)] != up[(x, h)] \
                                    and {fa, fb}.isdisjoint(own):
                                side = side or -1
                if side:
                    self.lv.append(v); self.le.append(e); self.ls.append(side)
                    self.pinched.add(v)
        self.ce, self.cn = ce, cn
        # shared creases: how far a point is from its panel's neighbours' common edge
        shared = defaultdict(list)
        for e, (fa, fb) in enumerate(cp):
            shared[(fa, fb)].append(e); shared[(fb, fa)].append(e)
        pinch = np.array(sorted(self.pinched), int)
        for v in range(sh.n):
            p = flat[v]
            s0 = area(T[:, 0], T[:, 1], p) * sgn
            s1 = area(T[:, 1], T[:, 2], p) * sgn
            s2 = area(T[:, 2], T[:, 0], p) * sgn
            for t in np.nonzero((s0 > -eps) & (s1 > -eps) & (s2 > -eps))[0]:
                q = owner[t]
                if q in sh.panels_of[v] or q not in cover[v]:
                    continue
                s = {up[(f, q)] for f in sh.panels_of[v] if f in cover[v] and (cover[v][f] & cover[v][q]).any()}
                if len(s) != 1:
                    continue
                gp = gap
                for f in sh.panels_of[v]:
                    for e in shared.get((f, q), ()):
                        d = _segdist(p, A[e], B[e])
                        gp = min(gp, 0.5 * slope * d)
                if v in self.pinched:
                    gp = min(gp, 0.3 * slope * inset)
                self.zv.append(v); self.zt.append(t); self.zs.append(1 if s.pop() else -1); self.zg.append(gp)
        # irises: corners and creases through one point lying over each other in
        # a ring; each one steps back from the point, to its own side
        unit = np.column_stack([np.cos(ang), np.sin(ang)])
        lines = []                                        # creases and sheet edges: ends, panels, side
        for (u, v), k in ((tuple(e), k) for e, k in sh.kind.items()):
            h = half[frozenset((u, v))]
            d = flat[v] - flat[u]
            n = np.array([-d[1], d[0]]) / np.linalg.norm(d)
            if n @ (flat[h[0][1]] - flat[u]) < 0:
                n = -n
            lines.append((u, v, {owner[t] for t, _ in h}, n))
        at, spots = defaultdict(dict), defaultdict(list)

        def spot(x):                                      # one name for points within 0.01 mm
            i, j = int(round(x[0])), int(round(x[1]))
            for di in (-1, 0, 1):
                for dj in (-1, 0, 1):
                    for y in spots[(i + di, j + dj)]:
                        if abs(x[0] - y[0]) + abs(x[1] - y[1]) < 0.01:
                            return y
            y = (float(x[0]), float(x[1]))
            spots[(i, j)].append(y)
            return y
        for v in range(sh.n):
            c = {f: cover[v][f] for f in sh.panels_of[v] if f in cover[v]}
            q = np.any(list(c.values()), axis=0) if c else np.ones(36, bool)
            if not q.all():
                b = unit[q].sum(0)
                at[spot(flat[v])][(v, v, 0.0)] = (c, b / max(np.linalg.norm(b), 1e-9))
        U, W_ = flat[[l[0] for l in lines]], flat[[l[1] for l in lines]]
        R = W_ - U
        for i in range(len(lines)):
            den = R[i, 0] * R[:, 1] - R[i, 1] * R[:, 0]
            ok = np.abs(den) > 1e-6
            den = np.where(ok, den, 1)
            w = U - U[i]
            s = (w[:, 0] * R[:, 1] - w[:, 1] * R[:, 0]) / den
            t = (w[:, 0] * R[i, 1] - w[:, 1] * R[i, 0]) / den
            L = np.linalg.norm(R[i])
            for j in np.nonzero(ok & (s * L > 1e-3) & ((1 - s) * L > 1e-3) & (t > -1e-6) & (t < 1 + 1e-6))[0]:
                x = spot(U[i] + s[j] * R[i])
                u, v, pan, n = lines[i]
                if not any(key[:2] == (u, v) for key in at[x]):
                    at[x][(u, v, float(s[j]))] = ({f: unit @ n > 0 for f in pan}, n)
        self.iv, self.iw, self.iu, self.id = [], [], [], []
        # panels that only touch, edge to edge, have no order: they stay side by side
        for u, v, pan, n in lines:
            d = flat[v] - flat[u]
            L = np.linalg.norm(d)
            w = flat - flat[u]
            s_ = w @ d / L ** 2
            for q in np.nonzero((np.abs(w @ n) < 1e-5) & (s_ > -1e-6) & (s_ < 1 + 1e-6))[0]:
                if q in (u, v) or not cover[q]:
                    continue
                own = [f for f in sh.panels_of[q] if f in cover[q]]
                if any(f in pan or (f, h) in up for f in own for h in pan):
                    continue
                if any((cover[q][f] & (unit @ n > 0)).any() for f in own):
                    continue
                self.iv.append((u, v, q, q)); self.iw.append((1 - s_[q], s_[q], -1.0, 0.0)); self.iu.append(n)
                self.id.append(0.1 * inset)
        self.kick = defaultdict(list)
        for group in at.values():
            if len(group) < 3:
                continue
            keys = list(group)
            above = set()
            for i in keys:
                for j in keys:
                    if i == j:
                        continue
                    sg = {up[(f, h)] for f, qf in group[i][0].items() for h, qh in group[j][0].items()
                          if (f, h) in up and (qf & qh).any()}
                    if sg == {True}:
                        above.add((i, j))
            reach = {i: {j for j in keys if (i, j) in above} for i in keys}
            for _ in keys:
                for i in keys:
                    for j in list(reach[i]):
                        reach[i] |= reach[j]
            for i, j in above:
                if i in reach[j]:                         # i over j over ... over i
                    u = group[i][1] - group[j][1]
                    if np.linalg.norm(u) > 1e-6:
                        self.iv.append((i[0], i[1], j[0], j[1]))
                        self.iw.append((1 - i[2], i[2], j[2] - 1, -j[2]))
                        self.iu.append(u / np.linalg.norm(u))
                        self.id.append(inset)
                        for key in (i, j):
                            for v in key[:2]:
                                self.kick[v].append(group[key][1])
        # z: edges that cross each other, or may after small moves
        E = sh.edges
        epan = defaultdict(set)
        for e, lst in half.items():
            for t, _ in lst:
                epan[e].add(owner[t])
        ep = [epan[frozenset(e)] for e in E.tolist()]
        self.xe, self.xs, self.xg = [], [], []
        P0, P1 = flat[E[:, 0]], flat[E[:, 1]]
        lo_, hi_ = np.minimum(P0, P1) - inset, np.maximum(P0, P1) + inset
        for i in range(len(E)):
            j = np.nonzero((lo_[i + 1:] < hi_[i]).all(1) & (hi_[i + 1:] > lo_[i]).all(1))[0] + i + 1
            for h in j:
                pi, pj = ep[i], ep[h]
                if pi & pj or set(E[i].tolist()) & set(E[h].tolist()):
                    continue
                sg = {up[(x, y)] for x in pi for y in pj if (x, y) in up}
                if len(sg) != 1:
                    continue
                self.xe.append((*E[i], *E[h])); self.xs.append(1 if sg.pop() else -1)
                self.xg.append([e for f in pi for q in pj for e in shared.get((f, q), ())][:1] or [-1])
        self.xg = np.array(self.xg).ravel()
        for k in ("zv", "zt", "zs", "zg", "lv", "le", "ls", "xe", "xs", "iv", "iw", "iu", "id"):
            setattr(self, k, np.array(getattr(self, k)))

    def rows(self, X):
        """Every condition at the shape X as (value - wanted), its points (4)
        and its gradient; linear in X as long as the overlaps stay the same."""
        out = []
        cr = lambda u, v: u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]
        tv = self.sh.tris[self.zt]
        P, T = X[self.zv], X[tv]
        a, b, c = T[:, 0, :2], T[:, 1, :2], T[:, 2, :2]
        den = cr(b - a, c - a)
        w1 = cr(P[:, :2] - a, c - a) / den
        w2 = cr(b - a, P[:, :2] - a) / den
        w = np.stack([1 - w1 - w2, w1, w2], 1)
        m = (w > -1e-9).all(1)
        w, tv, zs = w[m], tv[m], self.zs[m]
        g = np.zeros((len(w), 4, 3))
        g[:, 0, 2] = zs
        g[:, 1:, 2] = -zs[:, None] * w
        out.append((np.column_stack([self.zv[m], tv]), g, self.zg[m]))
        # edges, where they cross now
        Q = X[self.xe]
        r, s = Q[:, 1, :2] - Q[:, 0, :2], Q[:, 3, :2] - Q[:, 2, :2]
        den, d = cr(r, s), Q[:, 2, :2] - Q[:, 0, :2]
        ok = np.abs(den) > 1e-3 * np.linalg.norm(r, axis=1) * np.linalg.norm(s, axis=1)
        den = np.where(ok, den, 1)
        a, b = cr(d, s) / den, cr(d, r) / den
        m = ok & (a > 0) & (a < 1) & (b > 0) & (b < 1)
        a, b, ids = a[m], b[m], self.xe[m]
        g = np.zeros((len(a), 4, 3))
        g[:, :, 2] = self.xs[m][:, None] * np.stack([1 - a, a, b - 1, -b], 1)
        gap = np.full(len(a), self.gap)
        e = self.xg[m]
        h = e >= 0
        if h.any():                                        # neighbours: closer near their crease
            x = Q[m][h, 0, :2] + a[h, None] * r[m][h]
            A, B = X[self.ce[e[h], 0], :2], X[self.ce[e[h], 1], :2]
            t = np.clip(((x - A) * (B - A)).sum(1) / ((B - A) ** 2).sum(1), 0, 1)
            gap[h] = np.minimum(self.gap, 0.5 * self.slope * np.linalg.norm(x - A - t[:, None] * (B - A), axis=1))
        out.append((ids, g, gap))
        if len(self.lv):
            e = self.ce[self.le]
            n = self.cn[self.le] * self.ls[:, None]
            d = X[e[:, 1], :2] - X[e[:, 0], :2]
            t = np.clip(((X[self.lv, :2] - X[e[:, 0], :2]) * d).sum(1) / (d * d).sum(1), 0, 1)
            g = np.zeros((len(e), 4, 3))
            g[:, 0, :2] = n
            g[:, 1, :2] = -(1 - t)[:, None] * n
            g[:, 2, :2] = -t[:, None] * n
            out.append((np.column_stack([self.lv, e, e[:, 0]]), g, np.full(len(e), self.inset)))
        if len(self.iv):
            g = np.zeros((len(self.iv), 4, 3))
            g[:, :, :2] = self.iw[:, :, None] * self.iu[:, None]
            out.append((self.iv, g, self.id))
        ids, g, want = (np.concatenate(z) for z in zip(*out))
        return (g * X[ids]).sum((1, 2)) - want, ids, g, want


def _segdist(p, a, b):
    d = b - a
    t = min(max((p - a) @ d / (d @ d), 0), 1)
    return float(np.linalg.norm(p - a - t * d))


def woven(sh, el, order, log=print, k0=1e-3, k1=3e4, hold=0.1):
    """The folded stack as a real 3D surface: least elastic energy with every
    layer condition met."""
    el.ref = sh.s.full.copy()
    el.target = sh.s.full * (1 - 2 * order.slope / math.pi)
    el.k = sh.s.kp.copy()
    X = np.column_stack([sh.flat, np.zeros(sh.n)])
    for v in range(sh.n):
        X[v, 2] = order.gap * order.level[v]
    N = 3 * sh.n
    k = k0
    X0 = np.column_stack([sh.flat, np.zeros(sh.n)])
    kz = hold * el.k.mean()                               # keeps the stack lying flat

    for v, b in order.kick.items():
        X[v, :2] += 0.6 * order.inset * np.mean(b, 0)

    def total(X, k, ids, g, want):                        # the overlaps kept as they are
        val = (g * X[ids]).sum((1, 2)) - want
        return el(X) + 0.5 * k * (np.minimum(val, 0) ** 2).sum() + 0.5 * kz * ((X - X0) ** 2).sum()
    while k <= k1:
        for it in range(40):
            W, G, A = el(X, 2)
            val, ids, g, want = order.rows(X)
            act = val < 0
            W += 0.5 * k * (val[act] ** 2).sum()
            dof = (3 * ids[act][:, :, None] + np.arange(3)).reshape(-1, 12)
            J = sp.csr_matrix((g[act].ravel(), (np.repeat(np.arange(act.sum()), 12), dof.ravel())), (int(act.sum()), N))
            W += 0.5 * kz * ((X - X0) ** 2).sum()
            G = G + k * (J.T @ val[act]) + kz * (X - X0).ravel()
            H = A + k * (J.T @ J) + kz * sp.eye(N)
            dx = solve(H.tocsc(), -G)
            dec = -G @ dx
            if dec < 1e-10:
                break
            t = min(1.0, 0.3 / max(np.abs(dx).max(), 1e-9))
            while total(X + t * dx.reshape(-1, 3), k, ids, g, want) > W - 1e-4 * t * dec and t > 1e-6:
                t *= 0.5
            if t <= 1e-6:
                break
            X = X + t * dx.reshape(-1, 3)
        val, _, _, want = order.rows(X)
        if log:
            log(f"  weave k={k:.0e}: {it + 1} steps, worst condition short by {max(0, -val.min()):.4f} mm, "
                f"stretch {100 * el.stretch(X).max():.2f} %, height {np.ptp(X[:, 2]):.2f} mm")
        if k > 50 and (val > -0.6 * want).all() and not fold3d.tri_intersections(X, sh.tris):
            break
        k *= 10
    return X


# --------------------------------------------------- twists, and their order
def twist_centres(sh, scad, defines=()):
    """Centres (x, y, corners) of the twists on and round the sheet, from the
    tiling in the pattern file's cell line (tools/gridtwist.py)."""
    import gridtwist as G
    text = open(scad).read()
    m = re.search(r"cell: begin \(tools/gridtwist\.py --chi (\d+),(\d+) --pick (\d+) --mv \d+ --\s*([^)]*)\)", text)
    pts = [G.parse_pt(p) for p in m.group(4).split()]
    gt = G.GridTwist(G.Tiling(pts[0], pts[1], pts[2:]), int(m.group(1)), int(m.group(2)))
    cell = gt.cell(gt.valid_solutions(5)[int(m.group(3))])
    A, B = np.array(G.cart(cell["A"])), np.array(G.cart(cell["B"]))
    P = np.array([G.cart(p) for p in cell["points"]])
    num = lambda k: re.search(rf"^{k}\s*=\s*\[?([^;\]]*)", text, re.M).group(1)
    grid = float(num("grid"))
    u, w = (float(x) for x in num("shift").split(","))
    size = sh.V.max(0)
    out, i = [], 0
    for kd, _ in gt.T.tiles:
        k = 6 if kd == "hex" else 3
        c = P[i:i + k].mean(0)
        r = grid * np.linalg.norm(P[i] - c)
        i += k
        for a in range(-60, 61):
            for b in range(-60, 61):
                p = grid * (c + a * A + b * B)
                yield_ = [p - s * grid * (u * A + w * B) for s in (1, -1)]
                out.append((yield_, r, k))
    # the sheet's corner sits at +/- the origin: whichever puts twists on the creases' corners
    V = {tuple(np.round(v, 2)) for v in sh.V}
    best = None
    for s in (0, 1):
        cs = np.array([(*o[0][s], o[1], o[2]) for o in out])
        keep = ((cs[:, :2] > -cs[:, 2:3]) & (cs[:, :2] < size + cs[:, 2:3])).all(1)
        cs = cs[keep]
        d = np.linalg.norm(sh.V[None] - cs[:, None, :2], axis=2)
        inside = ((cs[:, :2] > cs[:, 2:3]) & (cs[:, :2] < size - cs[:, 2:3])).all(1)
        hit = np.mean(np.abs(d[inside] - cs[inside, 2:3]).min(1) < 1e-2) if inside.any() else 0
        if best is None or hit > best[0]:
            best = (hit, cs)
    if best[0] < 0.99:
        raise SystemExit("can't place the twists on the sheet")
    return best[1]


# ----------------------------------------------------------------- the path
class Path:
    """Moves the sheet in steps none of which lets it touch itself: contact is
    a barrier (Li et al. 2020, IPC), and every step is cut short by continuous
    collision detection (Wang et al. 2021, conservative)."""

    def __init__(self, sh, el, dhat=0.03, kappa=300.0, drag=3e-6):
        import ipctk
        self.ip, self.sh, self.el = ipctk, sh, el
        ipctk.set_logger_level(ipctk.LoggerLevel.off)
        F = lambda a: np.asfortranarray(a)
        self.F = F
        rest = np.column_stack([sh.V, np.zeros(sh.n)])
        self.mesh = ipctk.CollisionMesh(F(rest), F(sh.edges), F(sh.tris.astype(np.int32)))
        self.dhat, self.B, self.drag = dhat, ipctk.BarrierPotential(dhat, kappa), drag
        self.newton, self.trail = 0, []           # trail: every shape passed through
        self.free = None                          # coordinates that may move (None: all)
        self.pull, self.goal = np.zeros((sh.n, 3)), np.zeros((sh.n, 3))   # the hands: springs to these points

    def contacts(self, X):
        c = self.ip.NormalCollisions()
        c.build(self.mesh, self.F(X), self.dhat)
        return c

    def step(self, X, iters=25, tol=0.01):
        ip, el, F = self.ip, self.el, self.F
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
            if self.free is None:
                dx = solve(sp.csc_matrix(H), -G)
            else:
                d = self.free
                dx = np.zeros(N)
                dx[d] = solve(sp.csc_matrix(sp.csr_matrix(H)[d][:, d]), -G[d])
            dec = -G @ dx
            D = dx.reshape(-1, 3)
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
            live.show(X)
        self.newton += it + 1
        return X


def clear(P, a, b, halvings=3):
    """Is the straight motion from shape a to shape b free of collisions?
    (continuous detection, conservative: a doubt counts as a collision).
    Backwards it is the same motion, and so are its two halves, and theirs, but
    the detector's doubts differ (it has most of them on a sheet still nearly
    flat): certificates that together cover it all are enough."""
    ok = lambda x, y: P.ip.is_step_collision_free(P.mesh, P.F(x), P.F(y))
    if ok(a, b) or ok(b, a):
        return True
    m = 0.5 * (a + b)
    return halvings > 0 and clear(P, a, m, halvings - 1) and clear(P, m, b, halvings - 1)


def thin(P, K, when, far=3.0):
    """Fewer shapes, each still a clear straight step (at most far mm) from the last."""
    keep, i = [0], 0
    while i < len(K) - 1:
        good, step = i + 1, 8
        while step:
            j = min(good + step, len(K) - 1)
            if j > good and np.linalg.norm(K[j] - K[i], axis=1).max() <= far and clear(P, K[i], K[j]):
                good = j
            else:
                step //= 2
        keep.append(good)
        i = good
    return K[keep], when[keep]


_job = {}


def _tight_one(k):
    """Relax shape k a little (in a worker process)."""
    j = _job
    P, el, K, refs = j["P"], j["el"], j["K"], j["refs"]
    near = [K[i] for i in (k - 1, k + 1) if 0 <= i < len(K)]
    el.ref, el.target = refs[k], j["goal"][k]
    P.goal, P.pull = np.mean(near, 0), np.full((el.n, 3), j["link"])
    X = P.step(K[k], iters=j["iters"], tol=2e-3)
    return k, X, el.phi(X)


def tighten(sh, K, membranes=(30.0, 100.0, 300.0), crease=0.3, panel=0.05, link=1e-3, iters=6, jobs=8, closed=True, log=print):
    """The same path with a sheet that hardly stretches: every shape relaxed
    without crossing itself, tied to its neighbours in time; even and odd
    shapes in turn."""
    import multiprocessing as mp
    live.stage = "smoothing the whole motion"
    cr = sh.s.crease
    K = [np.array(k) for k in K]
    el = Elastic(sh, 1.0)
    refs, r = [], sh.s.full.copy()
    for X in K:
        el.ref = r
        r = el.phi(X)
        refs.append(r)
    goal = [r * cr for r in refs]
    if closed:
        goal[0], goal[-1] = sh.s.full.copy(), 0 * sh.s.full
    t0 = time.time()
    for n, m in enumerate(membranes):
        el = Elastic(sh, m)
        el.k = np.where(cr, crease * sh.s.kp, panel * sh.s.kp)
        P = Path(sh, el, drag=0.0)
        for par in (1, 0):
            _job.update(P=P, el=el, K=K, refs=refs, goal=goal, link=link, iters=iters)
            with mp.get_context("fork").Pool(jobs, initializer=lambda: P.ip.set_num_threads(1)) as pool:
                for k, X, r in pool.imap_unordered(_tight_one, range(par, len(K), 2)):
                    K[k], refs[k] = X, r
        if log:
            st = np.array([el.stretch(X) for X in K])
            log(f"  tighten x{m:g}: stretch worst {100 * st.max():.2f} %, 99 % of the sheet under "
                f"{100 * np.percentile(st, 99, axis=1).max():.2f} %, {time.time() - t0:.0f} s")
    return K


def _bridge_one(k):
    """Shapes to put between k and k + 1 so that every step is clear (None: failed)."""
    j = _job
    P, el, K, refs = j["P"], j["el"], j["K"], j["refs"]
    a, b = K[k], K[k + 1]
    if clear(P, a, b):
        return k, []
    el.ref = refs[k]
    X, out = a, []
    for n in range(40):                                   # walk from a to b, contact on
        el.target = refs[k + 1] * el.s.crease
        P.goal, P.pull, P.trail = b, np.full((el.n, 3), j["link"] * 4 ** min(n, 8)), []
        P.step(X, iters=8, tol=1e-3)
        if not P.trail:
            continue
        for Y in P.trail:
            out.append(Y)
            if clear(P, Y, b):
                return k, out
        X = P.trail[-1]
        el.ref = el.phi(X)
    return k, None


def bridge(sh, K, membrane=300.0, link=1e-3, jobs=8, log=print):
    import multiprocessing as mp
    el = Elastic(sh, membrane)
    refs, r = [], sh.s.full.copy()
    for X in K:
        el.ref = r
        r = el.phi(X)
        refs.append(r)
    el.k = np.where(sh.s.crease, 0.3 * sh.s.kp, 0.05 * sh.s.kp)
    P = Path(sh, el, drag=0.0)
    _job.update(P=P, el=el, K=K, refs=refs, link=link)
    with mp.get_context("fork").Pool(jobs, initializer=lambda: P.ip.set_num_threads(1)) as pool:
        got = dict(pool.imap_unordered(_bridge_one, range(len(K) - 1)))
    out, src = [K[0]], [0.0]
    failed = []
    for k in range(len(K) - 1):
        if got[k] is None:
            failed.append(k)
        for i, Y in enumerate(got[k] or []):
            out.append(Y)
            src.append(k + (i + 1) / (len(got[k]) + 1))
        out.append(K[k + 1])
        src.append(k + 1.0)
    if log:
        log(f"  bridge: {sum(bool(v) for v in got.values())} of {len(K) - 1} steps needed shapes between, {len(failed)} failed; {len(out)} shapes")
    return np.array(out), np.array(src), failed


class Between:
    """Energy of a shape together with the points half way to its neighbours
    in time, so that the motion doesn't stretch the sheet either."""

    def __init__(self, el, near):
        import copy
        self.el, self.near = el, near
        self.half = copy.copy(el)                         # membrane only
        self.half.k, self.half.soft = 0 * el.k, 0.0

    def __call__(self, X, order=0):
        r = self.el(X, order)
        for Y in self.near:
            h = self.half(0.5 * (X + Y), order)
            if order == 0:
                r = r + h
            else:
                r = (r[0] + h[0], r[1] + 0.5 * h[1]) + ((r[2] + 0.25 * h[2],) if order == 2 else ())
        return r


def _worst(el, a, X, b):
    """Largest stretch at shape X and half way to its neighbours a and b."""
    return max(el.stretch(Y).max() for Y in (X, 0.5 * (a + X), 0.5 * (X + b)))


def patch(el, X, free):
    """The problem around the points free: (points it needs, a Path in which
    only those move). Other parts of the sheet near them stay as obstacles."""
    import copy
    from types import SimpleNamespace
    s = el.s
    tm, hm = free[s.tris].any(1), free[el.hv].any(1)
    lo, hi = X[free].min(0) - 0.5, X[free].max(0) + 0.5
    T = X[s.tris]
    box = tm | ((T.max(1) >= lo) & (T.min(1) <= hi)).all(1)
    L = np.unique(np.concatenate([s.tris[box].ravel(), el.hv[hm].ravel()]))
    new = np.full(el.n, -1)
    new[L] = np.arange(len(L))
    e = copy.copy(el)
    e.n, e.c, e.At, e.hv = len(L), el.c[tm], el.At[tm], new[el.hv[hm]]
    e.ref, e.k, e.target = el.ref[hm], el.k[hm], el.target[hm]
    e.s = SimpleNamespace(tris=new[s.tris[tm]], mu=s.mu, lam=s.lam, kp=s.kp[hm], crease=s.crease[hm], full=s.full[hm])
    e.ti, e.hi_ = el._idx(e.s.tris), el._idx(e.hv)
    tr = new[s.tris[box]].astype(np.int32)
    ed = np.unique(np.sort(np.concatenate([tr[:, [0, 1]], tr[:, [1, 2]], tr[:, [2, 0]]]), 1), axis=0).astype(np.int32)
    P = Path(SimpleNamespace(V=el.sh.V[L], n=len(L), edges=ed, tris=tr), e, drag=0.0)
    P.ip.set_num_threads(1)
    P.free = np.flatnonzero(np.repeat(free[L], 3))
    return L, P


def _relax(P, el, a, X, b, ref, limit, rings, link):
    """A shape between a and b that makes the motion through it stretch less,
    or None; both steps stay clear (checked on the whole sheet)."""
    live.show(X)
    st = np.max([el.stretch(Y) for Y in (X, 0.5 * (a + X), 0.5 * (X + b))], 0)
    if st.max() <= 0.8 * limit:
        return None
    free = np.zeros(el.n, bool)
    free[el.s.tris[st > 0.6 * limit]] = True
    for _ in range(rings):
        free[el.s.tris[free[el.s.tris].any(1)]] = True
    el.ref = el.target = ref
    At = el.At
    el.At = At * (1 + 10 * np.maximum(st / limit - 0.5, 0) ** 2)      # the worst triangles count more
    L, Q = patch(el, X, free)
    el.At = At
    Q.el = Between(Q.el, (a[L], b[L]))
    Q.goal, Q.pull = 0.5 * (a + b)[L], np.full((len(L), 3), link)
    Y = X.copy()
    Y[L] = Q.step(X[L], iters=12, tol=1e-3)
    for t in (1.0, 0.5, 0.25, 0.1):
        Z = X + t * (Y - X)
        if _worst(el, a, Z, b) < st.max() * 0.999 and clear(P, a, Z) and clear(P, Z, b):
            return Z
    return None


def _window(job):
    """Polish shapes lo..hi (both ends stay): the new list, its worst stretch."""
    lo, hi, rings, rounds = job
    j = _job
    P, el, limit, split = j["P"], j["el"], j["limit"], j["split"]
    K = list(j["K"][lo:hi + 1])
    best = None
    for n in range(rounds + 1):
        end = [el.stretch(X).max() for X in K]
        mid = [el.stretch(0.5 * (a + b)).max() for a, b in zip(K[:-1], K[1:])]
        worst = max(end[1:-1] + mid)
        if best is None or worst < best[0]:
            best = worst, list(K)
        if worst <= limit or n == rounds:
            break
        out = [K[0]]
        for k in range(len(K) - 1):                       # half way along a clear step is always allowed
            if max(mid[k], end[k], end[k + 1]) > limit and np.linalg.norm(K[k + 1] - K[k], axis=1).max() > split:
                M = 0.5 * (K[k] + K[k + 1])
                if clear(P, K[k], M) and clear(P, M, K[k + 1]):
                    out.append(M)
            out.append(K[k + 1])
        K = out
        refs, r = [], j["refs"][lo]
        for X in K:
            el.ref = r
            r = el.phi(X)
            refs.append(r)
        for sweep in range(3):
            for par in (1, 2):
                for k in range(par, len(K) - 1, 2):
                    Z = _relax(P, el, K[k - 1], K[k], K[k + 1], refs[k], limit, rings + n, j["link"])
                    if Z is not None:
                        K[k] = Z
    return lo, hi, best[1], best[0]


def even(P, el, K, most=0.0085, limit=0.012, link=1e-3):
    """Shapes where a wide area is stretched a little (99 % of the sheet not
    under most) relaxed between their neighbours. How many changed."""
    r, done = P.sh.s.full.copy(), 0
    for k in range(1, len(K) - 1):
        el.ref = r
        r = el.phi(K[k])
        for _ in range(3):
            if np.percentile(el.stretch(K[k]), 99) <= most:
                break
            Y = _relax(P, el, K[k - 1], K[k], K[k + 1], r, limit, 1, link)
            if Y is None:
                break
            K[k], done = Y, done + 1
    return done


def polish(sh, K, limit=0.025, rounds=4, membrane=1000.0, link=1e-3, split=0.05, jobs=4, log=print):
    """Shapes added and relaxed only where the motion stretches the sheet more
    than limit, keeping every step clear; separate stretches of the path at the
    same time."""
    import multiprocessing as mp
    live.stage = "repairing stretched spots"
    K = [np.array(X) for X in K]
    el = Elastic(sh, membrane)
    el.k = np.where(sh.s.crease, 0.1 * sh.s.kp, 0.02 * sh.s.kp)
    P = Path(sh, el, drag=0.0)
    t0 = time.time()
    for n in range(rounds + 1):
        end = np.array([el.stretch(X).max() for X in K])
        mid = np.array([el.stretch(0.5 * (a + b)).max() for a, b in zip(K[:-1], K[1:])])
        over = np.maximum(mid, np.maximum(end[:-1], end[1:]))
        bad = np.flatnonzero(over > limit)
        if log:
            log(f"  polish {n}: {len(K)} shapes, {len(bad)} steps over {100 * limit:g} %, worst {100 * over.max():.2f} %, "
                f"{time.time() - t0:.0f} s")
        if not len(bad) or n == rounds:
            break
        pad = 3 + 3 * n
        jobs_ = []
        for g in np.split(bad, np.flatnonzero(np.diff(bad) > 2 * pad + 1) + 1):
            jobs_.append((max(0, int(g[0]) - pad), min(len(K) - 1, int(g[-1]) + 1 + pad), 2 + 2 * n, 4 + n))
        refs, r = [], sh.s.full.copy()
        for X in K:
            el.ref = r
            r = el.phi(X)
            refs.append(r)
        _job.update(P=P, el=el, K=K, refs=refs, link=link, limit=limit, split=split)
        jobs_.sort(key=lambda w: w[0] - w[1])             # the longest first
        with mp.get_context("fork").Pool(jobs, initializer=lambda: P.ip.set_num_threads(1)) as pool:
            got = sorted(pool.imap_unordered(_window, jobs_), key=lambda w: w[0])
        out, at = [], 0
        for lo, hi, new, _ in got:
            out += K[at:lo] + new
            at = hi + 1
        K = out + K[at:]
    done = even(P, el, K, link=link)
    if log and done:
        log(f"  evened: {done} times, {time.time() - t0:.0f} s")
    return np.array(K)


def press(sh, X, membrane=300.0, log=print):
    """Close the folded stack: the creases pushed to the end, contact on.
    Every shape on the way (each step clear), the most closed one first."""
    el = Elastic(sh, membrane)
    el.ref = sh.s.full.copy()
    el.ref, el.target = el.phi(X), sh.s.full.copy()
    P = Path(sh, el, dhat=0.01, drag=1e-4)
    P.trail = [X]
    for push in (1.0, 5.0, 25.0, 100.0):
        el.k = np.where(sh.s.crease, push * sh.s.kp, 0.05 * sh.s.kp)
        X = P.step(X, iters=15, tol=1e-3)
    if log:
        e = np.degrees(el.phi(X) * np.sign(sh.s.full))[sh.s.crease]
        log(f"  press: creases at {e.min():.0f} degrees or more, {(e < 170).sum()} of {len(e)} under 170, stretch {100 * el.stretch(X).max():.2f} %")
    return P.trail[::-1]


def flatten(sh, X, ref, membrane=300.0, steps=15, log=print):
    """The last stretch: everything still folded in X opened gradually, down to
    the exact flat sheet. ref: the hinge angles of X. Every shape on the way."""
    el = Elastic(sh, membrane)
    el.ref = ref
    a0 = el.phi(X)
    el.ref = a0
    el.k = np.where(sh.s.crease, 1.0 * sh.s.kp, 0.3 * sh.s.kp)
    P = Path(sh, el, drag=1e-5)
    P.ip.set_num_threads(1)
    P.trail = [X]
    for n in range(1, 3 * steps + 1):
        el.target = a0 * max(0.0, 1 - n / steps)
        X = P.step(X, iters=10, tol=1e-3)
        el.ref = el.phi(X)
        if n >= steps and np.abs(el.ref).max() < 0.01:
            break
    flat = foldsim.kabsch(np.column_stack([sh.V, np.zeros(sh.n)]), X)
    ok = clear(P, X, flat)
    if log:
        log(f"  flatten: from {np.degrees(np.abs(a0).max()):.0f} degrees to {np.degrees(np.abs(el.ref).max()):.2f}, {len(P.trail)} shapes, "
            f"stretch {100 * max(el.stretch(Y).max() for Y in P.trail):.2f} %, last step to flat {'clear' if ok else 'NOT CLEAR'}")
    return P.trail + ([flat] if ok else [])


def angles(sh, K, start=None):
    """The hinge angles of the last shape of K, followed from the first."""
    el = Elastic(sh)
    el.ref = sh.s.full.copy() if start is None else start
    for X in K:
        el.ref = el.phi(X)
    return el.ref


def finish(sh0, K, when, scad, defines=(), jobs=8, far=3.0, log=print):
    """From a route (open order, soft sheet) to the proof path (fold order,
    fine mesh, a sheet that hardly stretches)."""
    P = Path(sh0, Elastic(sh0))
    K, when = thin(P, K, when, far)
    log(f"  {len(K)} shapes kept")
    if sh0.refine < 2:
        sh = Sheet(scad, defines, refine=2)
        K = [refined(sh0, X, scad, defines, sh)[1] for X in K]
    else:
        sh = sh0
    K = tighten(sh, K, jobs=jobs, log=log)
    K = press(sh, K[0], log=log) + list(K[1:-1]) + flatten(sh, K[-1], angles(sh, K), log=log)
    K, _, bad = bridge(sh, K, jobs=jobs, log=log)
    K = polish(sh, K, jobs=jobs, log=log)
    return sh, K[::-1]


def owners(sh, C):
    """The twist each point and each hinge belongs to (the nearest)."""
    near = lambda p: np.argmin(np.linalg.norm(p[:, None] - C[None, :, :2], axis=2) - C[None, :, 2], axis=1)
    return near(sh.V), near((sh.V[sh.s.hj] + sh.V[sh.s.hk]) / 2)


def order_of(sh, C, how="middle", seed=0):
    """When each twist folds, 0 (first) to 1 (last)."""
    mid = sh.V.max(0) / 2
    d = C[:, :2] - mid
    key = {"middle": np.linalg.norm(d, axis=1), "sides": -np.abs(d).max(1), "hexagons": -np.abs(d).max(1), "side": d[:, 0], "corner": d[:, 0] + d[:, 1], "along": d[:, 1]}[how]
    key = key + np.random.default_rng(seed).normal(0, 1e-3 + 2.0 * (seed > 0), len(key))
    if how == "hexagons":                                # the big twists turn most: while the others are loose
        key = key - 1e4 * (C[:, 3] == 6)
    r = np.empty(len(C))
    r[np.argsort(key)] = np.linspace(0, 1, len(C))
    return r


def route(sh, X, C, width=0.3, steps=90, membrane=10.0, crease=3.0, panel=0.05, pull=1e-4, how="middle", seed=0,
          limit=600, gather=0.0, lift=1.0, log=print):
    """Open the folded stack X to the flat sheet: a wave that opens the twists
    in the reverse of the folding order. With gather, the way it is done by
    hand: every fold is first shaped to that part of its angle, all together,
    and only then closed twist after twist (every fold depends on the others). A soft sheet, to find the way round;
    tighten() makes it a real one. Returns (every shape passed through, the
    wave's position at each, how much is still folded at the end)."""
    el = Elastic(sh, membrane)
    el.ref, el.soft, el.stiff = sh.s.full.copy(), 1.2, 1.0
    P = Path(sh, el, drag=1e-6)
    P.ip.set_num_threads(1)
    vown, own = owners(sh, C)
    rank = 1 - order_of(sh, C, how, seed)
    cr = sh.s.crease
    P.goal = foldsim.kabsch(np.column_stack([sh.V, np.zeros(sh.n)]), X)
    P.goal[:, 2] = X[:, 2].mean()
    el.k = np.where(cr, crease * sh.s.kp, panel * sh.s.kp)
    P.trail, when = [X], [1.0]
    t0 = time.time()
    last = 9.0
    for n in range(1, steps + 121):
        late = max(0, n - steps)
        u = min(n / steps, 1)
        tau = (1 + width) * min(u / (1 - gather), 1)
        prog = 1 - (1 - gather) * np.clip((tau - rank) / width, 0, 1)
        if gather and u > 1 - gather:
            prog = np.full(len(C), 1 - u)
        if late and late % 10 == 0:                       # stuck: let go a little, or shake
            left = (el.phi(X) * sh.s.inv_full)[cr].mean()
            if left > last - 0.01:
                el.At = el.At * 0.5
                P.pull = P.pull * 1.5
            last = left
        el.target = sh.s.full * 0.98 * prog[own]
        if not late:
            P.pull = pull * np.column_stack([1 - prog[vown], 1 - prog[vown], np.full(sh.n, lift)])
        X = P.step(X, iters=12)
        el.ref = el.phi(X)
        when += [1 - min(n / steps, 1)] * (len(P.trail) - len(when))
        left = (el.ref * sh.s.inv_full)[cr].mean()
        if log and (n % 10 == 0):
            log(f"  open {n}/{steps}: still folded {left:.3f} (wanted {prog[own][cr].mean():.3f}), stretch {100 * el.stretch(X).max():.1f} %, "
                f"{len(P.trail)} shapes, {time.time() - t0:.0f} s")
        if late and np.abs(el.ref).max() < 0.05 or time.time() - t0 > limit:
            break
    return np.array(P.trail, np.float64), np.array(when), float(np.abs(el.ref).max())


# ------------------------------------------------------------- the checking
def _check_one(k):
    j = _job
    live.show(j["K"][k])
    a, b = j["K"][k], j["K"][min(k + 1, len(j["K"]) - 1)]
    el = j["el"]
    hit = fold3d.tri_intersections(a, el.sh.tris)
    # too many layers over one another for that test (None): the one of ipctk
    hit = len(hit) if hit is not None else int(j["P"].ip.has_intersections(j["P"].mesh, j["P"].F(a)))
    ok = k == len(j["K"]) - 1 or clear(j["P"], a, b)
    w = el.s.area
    out = []
    for X in (a, 0.5 * (a + b)):                          # at the shape, and half way to the next
        st = el.stretch(X)
        o = np.argsort(st)
        out.append((st.max(), st[o][np.searchsorted(np.cumsum(w[o]), 0.99 * w.sum())], (st * w).sum() / w.sum()))
    return k, ok, hit, np.max(out, 0)


def turns(sh, C, X=None):
    """How far each twisted polygon has turned (degrees, seen from its face)
    against the paper around it, from the flat sheet to the shape X (None: to
    the flat-folded state). Only for twists that lie wholly on the sheet."""
    size, out = sh.V.max(0), {}
    for i, (x, y, r, _) in enumerate(C):
        if min(x, y) < r or x > size[0] - r or y > size[1] - r:
            continue
        d = np.hypot(*(sh.V - [x, y]).T)
        inn, ring = np.flatnonzero(d < 1.01 * r), np.flatnonzero((d > 1.01 * r) & (d < 2.6 * r))
        if X is None:
            P = sh.flat
        else:                                             # seen along the polygon's own axis
            A = np.column_stack([sh.V[inn] - sh.V[inn].mean(0), np.ones(len(inn))])
            G = np.linalg.lstsq(A, X[inn], rcond=None)[0]
            e1 = G[0] / np.linalg.norm(G[0])
            e2 = G[1] - (G[1] @ e1) * e1
            P = X @ np.column_stack([e1, e2 / np.linalg.norm(e2)])
        def spin(q):
            a, b = sh.V[q] - sh.V[inn].mean(0), P[q] - P[inn].mean(0)
            # the mean turning of the points about the centre
            return math.atan2((a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]).sum(), (a * b).sum())
        t = spin(inn) - spin(ring)
        out[i] = math.degrees((t + math.pi) % (2 * math.pi) - math.pi)
    return out


def lines(sh):
    """Which drawn crease each crease hinge of the mesh is a piece of: the
    pieces between the same two panels."""
    side = defaultdict(list)
    for t, tri in enumerate(sh.tris.tolist()):
        for i in range(3):
            side[tuple(sorted((tri[i], tri[(i + 1) % 3])))].append(int(sh.owner[t]))
    s, key = sh.s, {}
    return np.array([key.setdefault(tuple(sorted(side[tuple(sorted((int(a), int(b))))])), len(key))
                     for a, b in zip(s.hj[s.crease], s.hk[s.crease])])


def by_line(group, L, a):
    """The mean of a along each drawn crease."""
    return np.bincount(group, L * a) / np.bincount(group, L)


def verify(sh, K, jobs=8, C=None):
    """Check a path (flat sheet first) from scratch; uses only the shapes (and
    the places of the twists, C, for the way they turn)."""
    import multiprocessing as mp
    if C is not None and live.n != sh.n:
        live.begin(sh, C)
    live.stage, live.detail = "checking every step", f"{len(K)} shapes"
    el = Elastic(sh)
    P = Path(sh, el)
    _job.update(K=K, P=P, el=el)
    with mp.get_context("fork").Pool(jobs, initializer=lambda: P.ip.set_num_threads(1)) as pool:
        r = sorted(pool.imap_unordered(_check_one, range(len(K))))
    cr = sh.s.crease
    phi, el.ref = [], np.zeros(len(sh.s.full))
    for X in K:
        el.ref = el.phi(X)
        phi.append(el.ref[cr])
    phi = np.array(phi)
    end = np.degrees(phi[-1] * np.sign(sh.s.full[cr]))    # + : the way it was drawn
    L = sh.s.hlen[cr]
    o = np.argsort(end)
    pct = lambda q: float(end[o][np.searchsorted(np.cumsum(L[o]), q * L.sum())])
    flat = foldsim.kabsch(np.column_stack([sh.V, np.zeros(sh.n)]), K[0])
    st = np.array([x[3] for x in r])
    sgn = np.sign(sh.s.full[cr])
    spun = {}
    if C is not None:
        want, got = turns(sh, C), turns(sh, C, K[-1])
        share = {i: got[i] / want[i] for i in want}         # part of its whole turn, + : the right way
        spun = dict(twists=len(want), twists_wrong=[int(i) for i in want if share[i] < TURNED],
                    twist_least=float(min(share.values(), default=1)))
    return dict(**spun, end_mean=float(np.average(end, weights=L)), closed=bool(end.min() >= CLOSED), shapes=len(K), steps=len(K) - 1, blocked=[x[0] for x in r if not x[1]],
                crossing=[x[0] for x in r if x[2]], stretch_max=float(st[:, 0].max()), stretch_99=float(st[:, 1].max()),
                stretch_mean=float(st[:, 2].max()), start_error=float(np.linalg.norm(flat - K[0], axis=1).max()),
                end_median=pct(0.5), end_5=pct(0.05), end_min=float(by_line(lines(sh), L, end).min()), creases=int(lines(sh).max() + 1),
                end_piece=float(end.min()), wrong=int((end < 0).sum()),
                longest_step=float(max(np.linalg.norm(b - a, axis=1).max() for a, b in zip(K[:-1], K[1:]))),
                end_height=float(np.ptp(K[-1][:, 2])), stretch=st, folded=(phi * sgn / math.pi))


LIMITS = dict(start_error=1e-3, stretch_99=0.01, stretch_max=0.03, end_min=20.0)
TURNED = 0.25                               # every twist: at least this part of its turn, the right way
CLOSED = 170.0                              # every crease at least this far: folded flat


def failures(v):
    """Why this path is not a proof (empty list: it is one)."""
    out = []
    if v["blocked"]:
        out.append(f"{len(v['blocked'])} steps not certified free of collisions")
    if v["crossing"]:
        out.append(f"{len(v['crossing'])} shapes where the sheet crosses itself")
    if v["start_error"] > LIMITS["start_error"]:
        out.append(f"does not start from the flat sheet ({v['start_error']:.4f} mm off)")
    for k, t in (("stretch_99", "99 % of the sheet"), ("stretch_max", "worst triangle")):
        if v[k] > LIMITS[k]:
            out.append(f"stretch, {t}: {100 * v[k]:.2f} % (limit {100 * LIMITS[k]:g} %)")
    if v["end_min"] < LIMITS["end_min"]:
        out.append(f"a crease ends at {v['end_min']:.0f} degrees: not clearly folded the way it is drawn (at least {LIMITS['end_min']:g})")
    if v.get("twists_wrong"):
        out.append(f"{len(v['twists_wrong'])} twists not clearly turned the right way (a quarter of their turn)")
    return out


def passed(v):
    return not failures(v)


# ---------------------------------------------------------------- the video
PAPER, NOW, DONE = np.array([0.97, 0.95, 0.90]), np.array([1.0, 0.62, 0.20]), np.array([0.62, 0.80, 0.93])


def level(sh, K):
    """The shapes turned as a whole so that the sheet lies level throughout: a
    sheet folded without anything holding it tips over slowly, and the camera
    would end up looking at its edge. (For the picture only.)"""
    N = np.zeros((len(K), 3))
    n = np.array([0.0, 0.0, 1.0])
    for k, X in enumerate(K):
        m = np.linalg.eigh(np.cov((X - X.mean(0)).T))[1][:, 0]      # across the thinnest direction
        n = N[k] = m if m @ n > 0 else -m
    w = np.exp(-0.5 * (np.arange(-6, 7) / 2.5) ** 2)
    N = np.column_stack([np.convolve(np.pad(N[:, j], 6, mode="edge"), w, mode="valid") for j in range(3)])
    out = []
    for X, n in zip(K, N / np.linalg.norm(N, axis=1)[:, None]):
        c = X.mean(0)
        a = np.cross(n, (0, 0, 1.0))
        G = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
        out.append((X - c) @ (np.eye(3) + G + G @ G / max(1 + n[2], 1e-9)).T + c)
    return np.array(out)


def film(sh, K, C, v, path, title, seconds=16.0, fps=30, size=(1280, 720), forward=False):
    import subprocess
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.collections import LineCollection, PolyCollection
    import render3d
    if not passed(v):
        raise SystemExit("not a proof, no video: " + "; ".join(failures(v)))
    K = level(sh, K)
    vown, own = owners(sh, C)
    cr = sh.s.crease
    L = sh.s.hlen[cr]
    who = own[cr]
    used = np.array(sorted(set(who)))
    # how far each twist is folded, in every shape
    F = np.array([[np.average(np.clip(f[who == t], 0, 1), weights=L[who == t]) for t in used] for f in v["folded"]])
    done_at = F[-1] * 0.9
    tri_t = own_near(sh.V[sh.tris].mean(1), C[used])

    def blend(q):                                          # soft change of colour
        a, b = np.clip((q - 0.05) / 0.12, 0, 1)[:, None], np.clip((q - done_at + 0.08) / 0.08, 0, 1)[:, None]
        return (PAPER * (1 - a) + NOW * a) * (1 - b) + DONE * b
    # time: by how much the sheet moves, slower where twists fold
    move = np.array([np.linalg.norm(b - a, axis=1).mean() for a, b in zip(K[:-1], K[1:])])
    fold = np.abs(np.diff(F, axis=0)).sum(1)
    pace = move / move.sum() + 1.5 * fold / fold.sum() + 0.3 / len(move)
    clock = np.r_[0, np.cumsum(pace)] / pace.sum()
    n = int(seconds * fps)
    u = np.interp(np.linspace(0, 1, n), clock, np.arange(len(K)))
    W, H = size
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100)
    fig.text(0.015, 0.97, title + (": the whole fold, from the flat print" if v["closed"] else ": the fold, from the flat print"), fontsize=14, weight="bold", va="top")
    ax3 = fig.add_axes([0, 0.03, 0.64, 0.87])
    ax3.axis("off")
    rw, rh = int(0.64 * W), int(0.87 * H)
    im = ax3.imshow(np.full((rh, rw, 3), 255, np.uint8), interpolation="bilinear", animated=True)
    axf = fig.add_axes([0.655, 0.37, 0.33, 0.53])
    axf.set_aspect("equal")
    axf.axis("off")
    pc = PolyCollection(sh.V[sh.tris], facecolors=[PAPER] * len(sh.tris), edgecolors="face", linewidths=0.3, animated=True)
    axf.add_collection(pc)
    seg = lambda k_: [sh.V[list(e)] for e, k in sh.kind.items() if k == k_]
    lines = [LineCollection(seg(1), colors="#b03030", linewidths=0.9), LineCollection(seg(-1), colors="#2050a0", linewidths=0.9, linestyles=(0, (3, 2)))]
    for l in lines:
        l.set_animated(True)
        axf.add_collection(l)
    axf.set_xlim(sh.V[:, 0].max() + 1, -1)                # seen from the front: the smooth face, under the drawing
    fig.text(0.015, 0.012, "seen from the front: the smooth face printed on the glass   (red: mountain, blue dashed: valley)", fontsize=8.5)
    axf.set_ylim(-1, sh.V[:, 1].max() + 1)
    axf.set_title("which twist is being folded", fontsize=10, loc="left")
    for x, c, t in ((0.66, PAPER, "flat"), (0.745, NOW, "folding"), (0.845, DONE, "folded" if v["closed"] else "at its end angle")):
        fig.patches.append(plt.Rectangle((x, 0.338), 0.013, 0.02, transform=fig.transFigure, fc=c, ec="k", lw=0.6))
        fig.text(x + 0.018, 0.348, t, fontsize=9, va="center")
    live = fig.text(0.66, 0.315, "", fontsize=10.5, va="top", family="DejaVu Sans Mono", animated=True, linespacing=1.5)
    turned = f"every twist turned the right way" if "twists" in v and not v["twists_wrong"] else ""
    ends = (f"Ends folded flat: every crease at {v['end_min']:.0f}\N{DEGREE SIGN} or more." if v["closed"] else
            f"Ends partly closed: creases at {v['end_mean']:.0f}\N{DEGREE SIGN} on average, {v['end_min']:.0f}\N{DEGREE SIGN} at least.")
    fig.text(0.66, 0.175, f"checked: all {v['steps']} steps of this motion free of collisions\n"
             f"(continuous detection), the sheet never passes through itself.\n"
             f"Every crease folds the way it is drawn{', ' + turned if turned else ''}.\n"
             f"{ends}\n"
             f"Stretch: 99 % of the sheet under {100 * v['stretch_99']:.1f} %, worst triangle {100 * v['stretch_max']:.1f} %.\n"
             + ("Folded forwards from the flat sheet.\n" if forward else "Found by opening the folded stack; played back in reverse.\n") +
             "Panels bend as paper does (tools/foldproof.py).", fontsize=8.2, va="top", linespacing=1.45)
    fits = np.array([0.5 * (X.min(0) + X.max(0)) for X in K])
    rad = np.array([np.linalg.norm(X - c, axis=1).max() for X, c in zip(K, fits)])
    ker = np.exp(-0.5 * (np.arange(-30, 31) / 12.0) ** 2)
    ker /= ker.sum()
    sm = lambda y: np.convolve(np.pad(y, 30, mode="edge"), ker, mode="valid")
    cen = np.column_stack([sm(np.interp(u, np.arange(len(K)), fits[:, j])) for j in range(3)])
    r = sm(np.interp(u, np.arange(len(K)), rad))
    view = foldsim._View(sh.tris, sh.s.draw_edges)
    proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps),
                             "-i", "-", "-c:v", "libx264", "-threads", "2", "-preset", "slow", "-crf", "26", "-pix_fmt", "yuv420p",
                             "-movflags", "+faststart", path], stdin=subprocess.PIPE)
    fig.canvas.draw()
    background = fig.canvas.copy_from_bbox(fig.bbox)
    for f in range(n):
        k = min(int(u[f]), len(K) - 2)
        a = u[f] - k
        X = (1 - a) * K[k] + a * K[k + 1]
        q = (1 - a) * F[k] + a * F[k + 1]
        tc = blend(q)[tri_t]
        az = -75 + 40 * f / (n - 1)
        S2 = render3d.screen(X, X, az=az, el=52)
        T = S2[sh.tris]
        area = (T[:, 1, 0] - T[:, 0, 0]) * (T[:, 2, 1] - T[:, 0, 1]) - (T[:, 1, 1] - T[:, 0, 1]) * (T[:, 2, 0] - T[:, 0, 0])
        face = tc * np.where(area < 0, 1.0, 0.74)[:, None]
        im.set_data(render3d.render(X, view, az=az, el=52, size=(rw, rh), ss=2, fit=cen[f] + r[f] * foldsim.SPHERE, colors=face,
                                    crease_px=0.8, edge_px=1.3)[:, ::-1])
        pc.set_facecolors(tc)
        ph = (1 - a) * v["folded"][k] + a * v["folded"][k + 1]
        live.set_text(f"{'twists folded ' if v['closed'] else 'twists in place'} {int((q >= done_at).sum()):3d} of {len(used)}\n"
                      f"creases at     {180 * np.average(ph, weights=L):3.0f}\N{DEGREE SIGN} on average\n"
                      f"step           {k + 1:3d} of {v['steps']}")
        fig.canvas.restore_region(background)
        for art in (im, pc, *lines, live):
            art.axes.draw_artist(art) if art.axes else fig.draw_artist(art)
        frame = np.asarray(fig.canvas.buffer_rgba())[:, :, :3].tobytes()
        for _ in range(int(0.7 * fps) if f == 0 else 2 * fps if f == n - 1 else 1):
            proc.stdin.write(frame)
    proc.stdin.close()
    if proc.wait():
        raise SystemExit("ffmpeg failed")
    plt.close(fig)


def own_near(p, C):
    return np.argmin(np.linalg.norm(p[:, None] - C[None, :, :2], axis=2) - C[None, :, 2], axis=1)


# ------------------------------------------------------------ command line
# every fold depends on the others: first all of them nearly together, the sides
# a little ahead, with light hands; then all folds shaped first (gather) and
# closed from the sides; a stiff sheet first, softer ones if it gets stuck
STRATEGIES = (dict(width=3, membrane=100, how="sides", gather=0, pull=1e-5), dict(width=6, membrane=100, how="sides", gather=0, pull=3e-6),
              dict(width=3, membrane=30, how="sides", gather=0, pull=1e-5)) + tuple(
    dict(width=w, membrane=m, how=h, gather=g, lift=l) for w, m, h, g, l in (
    (.3, 100, "sides", .4, 1), (.3, 30, "sides", .4, 1), (.3, 30, "middle", .4, 1), (1, 30, "sides", .4, .1),
    (.5, 30, "side", .4, 1), (.3, 10, "sides", .4, 1), (.5, 10, "corner", .5, .1), (1, 10, "sides", .6, .1)))


def search(sh, X, C, limit=600, log=print):
    """Try one way of folding after the other until the sheet opens flat."""
    for how in STRATEGIES:
        K, when, left = route(sh, X, C, limit=limit, log=None, **how)
        ok = left < 0.05
        log(f"  {'opened' if ok else 'stuck '} {how}: largest angle left {math.degrees(left):.0f} degrees")
        if ok:
            return K, when, how
    return None


def shaped(sh, upto=0.4, steps=20, membrane=100.0, crease=3.0, panel=0.05, log=print):
    """Shape all the folds of the flat sheet together, gently, up to a part of
    their angle, contact on: the clean surfaces the hands aim for."""
    el = Elastic(sh, membrane)
    el.soft, el.stiff = 1.2, 1.0
    P = Path(sh, el, drag=1e-6)
    P.ip.set_num_threads(1)
    cr = sh.s.crease
    el.k = np.where(cr, crease * sh.s.kp, panel * sh.s.kp)
    X = np.column_stack([sh.V, np.random.default_rng(0).normal(0, 1e-3, sh.n)])     # not quite flat, or it can't start
    P.trail = [np.column_stack([sh.V, np.zeros(sh.n)]), X]
    for n in range(1, steps + 1):
        el.target = sh.s.full * cr * upto * n / steps
        for _ in range(3):
            X = P.step(X, iters=15, tol=3e-3)
            el.ref = el.phi(X)
        if log:
            f = (el.ref * sh.s.inv_full)[cr]
            log(f"  shaped {n}/{steps}: wanted {upto * n / steps:.2f} is {f.mean():.3f} (least {f.min():.2f}), stretch {100 * el.stretch(X).max():.2f} %")
    return np.array(P.trail)


def twist_edges(sh, C):
    """Which creases are the edges of the twisted polygons (the others: pleats)."""
    s = sh.s
    a, b = sh.V[s.hj], sh.V[s.hk]
    out = np.zeros(len(s.crease), bool)
    for x, y, r, _ in C:
        out |= (np.hypot(*(a - [x, y]).T) < 1.01 * r) & (np.hypot(*(b - [x, y]).T) < 1.01 * r)
    return out & s.crease


def twirl(sh, C, want, prog, X, P, grip, most=15.0):
    """Hands on the twists that lag: P.goal and P.pull turn each of those
    polygons about its own axis, and the paper around it the other way."""
    have = turns(sh, C, X)
    P.goal, P.pull = X.copy(), np.zeros((sh.n, 3))
    for i, full in want.items():
        short = 0.75 * prog[i] ** 1.7 - have[i] / full    # a share of the whole turn
        if short <= 0.02:
            continue
        x, y, r, _ = C[i]
        d = np.hypot(*(sh.V - [x, y]).T)
        inn, ring = np.flatnonzero(d < 1.01 * r), np.flatnonzero((d > 1.01 * r) & (d < 2.6 * r))
        A = np.column_stack([sh.V[inn] - sh.V[inn].mean(0), np.ones(len(inn))])
        G = np.linalg.lstsq(A, X[inn], rcond=None)[0]
        axis = np.cross(G[0], G[1])
        axis /= np.linalg.norm(axis)
        by = math.radians(min(short * abs(full), most)) * np.sign(full)
        for q, t in ((inn, 0.7 * by), (ring, -0.3 * by)):
            Y = X[q] - X[inn].mean(0)
            R = Y * math.cos(t) + np.cross(axis, Y) * math.sin(t) + np.outer(Y @ axis, axis) * (1 - math.cos(t))
            P.goal[q] += R - Y                            # a point between two twists is led by both
            P.pull[q] = grip * (1.0 if q is inn else 0.3)


def fold(sh, stack, C, gather=0.5, width=3.0, how="sides", seed=0, guide=0.0, boost=4.0, membrane=100.0,
         crease=3.0, panel=0.05, first=12, steps=30, extra=20, spread=20.0, early=0.3, lead=0.0, soft=1.2, right=30.0, hold=60, redo=12, grip=1e-2, table=1e-3,
         limit=600, log=print):
    """Fold the flat sheet, the way it is done by hand: shape every fold part of
    the way, all together (up to gather), then close them twist after twist
    (from the sides), the hands leading each point to its place in the folded
    stack and pushing the creases that lag. On the way the layers of the stack are held
    apart (spread times their height), so that each flap comes to lie on the
    right side of the others. lead: how far the pleats are ahead of the edges of
    the twists themselves (pinch the pleats, the middle standing up; then turn
    and flatten it). Before anything is
    closed, the folding waits (at most hold rounds) while the creases that lag
    are pushed until each one goes the right way; where
    pushing doesn't help, the folds around are opened a little, the crease is
    turned, and they are folded again (redo rounds). A twist that turns less than its
    creases call for is gripped and turned the right way (grip: how firmly),
    the paper around it the other way. The sheet is held
    near the table (table: how firmly), or it curls up and the twists pop up
    into domes instead of turning. Contact on all along.
    Returns (every shape passed through, the angles at the end)."""
    el = Elastic(sh, membrane)
    el.soft, el.stiff, el.right = soft, 1.0, right
    P = Path(sh, el, drag=1e-6)
    P.ip.set_num_threads(1)
    cr, sg = sh.s.crease, np.sign(sh.s.full)
    base = np.where(cr, crease * sh.s.kp, panel * sh.s.kp)
    vown, own = owners(sh, C)
    rank = order_of(sh, C, how, seed)
    ring = twist_edges(sh, C)
    flat = np.column_stack([sh.V, np.zeros(sh.n)])
    X = flat + np.column_stack([np.zeros((sh.n, 2)), np.random.default_rng(seed).normal(0, 1e-3, sh.n)])
    P.trail = [flat, X]
    push = np.ones(len(base))
    t0 = time.time()
    n, wait = 0, 0
    group, Lc = lines(sh), sh.s.hlen[cr]
    mid = (sh.V[sh.s.hj] + sh.V[sh.s.hk]) / 2
    live.begin(sh, C)
    want = turns(sh, C)
    ease, turn = np.zeros(len(cr)), np.zeros(len(cr), bool)
    while n < first + steps + extra:
        if n == first and wait < hold and by_line(group, Lc, (el.ref * sh.s.inv_full)[cr]).min() < 0.5 * gather:
            if wait % redo == redo // 2:                  # which ones don't come: open the paper around them
                bad = by_line(group, Lc, (el.ref * sh.s.inv_full)[cr]) < 0.5 * gather
                turn = np.zeros(len(cr), bool)
                turn[np.flatnonzero(cr)[bad[group]]] = True
                far = np.min(np.linalg.norm(mid[:, None] - mid[turn][None], axis=2), axis=1)
                ease = np.exp(-(far / 14.0) ** 2) * cr
            wait += 1
        else:
            n += 1
        if n <= first:
            prog = np.full(len(C), gather * n / first)
        else:
            tau = (1 + width) * min((n - first) / steps, 1)
            prog = gather + (1 - gather) * np.clip((tau - rank) / width, 0, 1)
        w = np.clip((prog - early) / (1 - early), 0, 1)   # how firmly the hands lead
        ph = prog[own] * (1 + abs(lead))                 # pleats and twist edges, one ahead of the other
        late = ring if lead > 0 else ~ring
        ph = np.clip(np.where(late, ph - abs(lead), ph), 0, 1)
        if turn.any():                                    # opened for the first half of the round, then back
            q = ((wait - redo // 2 - 1) % redo) / redo if n == first else 1.0
            back = min(1.0, max(0.0, 2 * q - 0.6)) if n == first else 1.0
            ph = np.where(turn & (n == first), np.maximum(ph, 0.6), ph * (1 - 0.8 * ease * (1 - back)))
        el.target = sh.s.full * cr * ph
        lift = 1 + (spread - 1) * (1 - min(1.0, max(0, n - first) / steps))
        layers3 = stack * [1, 1, lift]
        for _ in range(2):
            lag = np.where(cr, np.maximum(ph - el.ref * sh.s.inv_full, 0), 0)
            behind = lag > (0.15 if wait in (0, hold) or n > first else 0.3 * gather)
            push = np.where(cr, np.clip(push * np.where(behind, 1.5, 0.9), 1, 1 + boost * (5 if n < first or n > first else 100)), 1)
            el.k = base * np.where(turn & (n == first), 100.0, push)
            if guide:
                P.goal = foldsim.kabsch(layers3, X)
                P.pull = np.repeat((guide * w[vown])[:, None], 3, 1)
            P.goal, P.pull = (P.goal, P.pull) if guide else (X.copy(), np.zeros((sh.n, 3)))
            if grip:
                twirl(sh, C, want, prog, X, P, grip)
            if table:                                     # the height only, about the mean
                P.goal[:, 2] = (P.pull[:, 2] * P.goal[:, 2] + table * X[:, 2].mean()) / (P.pull[:, 2] + table)
                P.pull[:, 2] += table
            X = P.step(X, iters=10, tol=3e-3)
            el.ref = el.phi(X)
        a = np.degrees(el.ref * sg)[cr]
        live.stage = "folding" if n != first or not wait else "correcting lagging creases"
        live.detail = f"round {n + wait}, stretch {100 * el.stretch(X).max():.1f} %"
        if log and n % 6 == 0:
            log(f"  fold {n}: wanted {prog.mean():.2f} is {(el.ref * sh.s.inv_full)[cr].mean():.3f}, least {a.min():.0f}, "
                f"{(a < 150).sum()} creases under 150, stretch {100 * el.stretch(X).max():.2f} %, {time.time() - t0:.0f} s")
        if n >= first + steps and a.min() > 165 or time.time() - t0 > limit:
            break
    return np.array(P.trail), a


def oriented(sh, K, C, most=0.10):
    """How far along the fold K (flat sheet first) to go: the most folded shape
    with every crease and every twist clearly on its way, before the sheet is
    stretched more than most. None if there is none."""
    el, cr, sg = Elastic(sh), sh.s.crease, np.sign(sh.s.full)
    L, want, group = sh.s.hlen[cr], turns(sh, C), lines(sh)
    el.ref, best = np.zeros(len(cr)), None
    for k, X in enumerate(K):
        el.ref = el.phi(X)
        if el.stretch(X).max() > most:
            break
        a = np.degrees(el.ref * sg)[cr]
        m = np.average(a, weights=L)
        if by_line(group, L, a).min() > LIMITS["end_min"] + 2 and (best is None or m > best[1] + 0.5):
            got = turns(sh, C, X)
            if all(got[i] / want[i] > TURNED + 0.02 for i in want):
                best = k, m
    return best


def forward(sh, K, k, C, jobs=1, log=print):
    """The proof path from a forward fold K cut at shape k: closed further if it
    can be, and the motion cleaned (the flat sheet first)."""
    K = K[:k + 1]
    end = angles(sh, K, np.zeros(len(sh.s.full)))
    if np.degrees(end * np.sign(sh.s.full))[sh.s.crease].min() > 140:
        K = np.concatenate([K, np.array(press(sh, K[-1], log=log)[::-1][1:]).reshape(-1, sh.n, 3)])
    P = Path(sh, Elastic(sh))
    P.ip.set_num_threads(1)
    K, _ = thin(P, K, np.zeros(len(K)), 1.5)
    K, flat, el = K[::-1], K[0], Elastic(sh)
    if max(el.stretch(X).max() for X in K) > 0.018:
        K = tighten(sh, K, membranes=(100.0, 300.0, 1000.0), jobs=jobs, closed=False, log=log)
        K[-1] = flat
        K, _, _ = bridge(sh, K, membrane=1000.0, jobs=jobs, log=log)
    return polish(sh, K, limit=0.02, jobs=jobs, log=log)[::-1]


def meet(sh, stack, F, C, width=3.0, how="sides", seed=0, membrane=100.0, crease=3.0, panel=0.05, pull=1e-5,
         steps=50, extra=60, limit=600, log=print):
    """From the folded stack to the half-shaped sheet F[-1] (see shaped), twist
    after twist, the hands leading every point to its place there; then on to
    the flat sheet along F. Returns (shapes, stack first; None if it got stuck,
    how far from F[-1] it came at last)."""
    el = Elastic(sh, membrane)
    for X in F:
        el.ref = el.phi(X)
    half = el.ref
    el.ref, el.soft, el.stiff = sh.s.full.copy(), 1.2, 1.0
    P = Path(sh, el, drag=1e-6)
    P.ip.set_num_threads(1)
    cr = sh.s.crease
    el.k = np.where(cr, crease * sh.s.kp, panel * sh.s.kp)
    vown, own = owners(sh, C)
    rank = 1 - order_of(sh, C, how, seed)
    X = stack
    P.trail = [X]
    t0, k = time.time(), 1.0
    for n in range(1, steps + extra + 1):
        w = np.clip(((1 + width) * min(n / steps, 1) - rank) / width, 0, 1)
        if n > steps:
            k = min(k * 1.2, 3e4)                         # the hands press harder until it is there
        el.target = (1 - w[own]) * 0.98 * sh.s.full * cr + w[own] * half
        P.goal = foldsim.kabsch(F[-1], X)
        P.pull = np.repeat((pull * k * w[vown])[:, None], 3, 1)
        X = P.step(X, iters=12)
        el.ref = el.phi(X)
        off = np.linalg.norm(P.goal - X, axis=1).max()
        if log and n % 10 == 0:
            log(f"  meet {n}: {off:.2f} mm from the half-shaped sheet, stretch {100 * el.stretch(X).max():.1f} %, {len(P.trail)} shapes, {time.time() - t0:.0f} s")
        if n >= steps and off < 2 and np.abs(el.ref - half).max() < 1:
            G = foldsim.kabsch(F[-1], X)
            if clear(P, X, G):
                rest = [foldsim.kabsch(F[-1], X)]
                back = F[::-1]
                # the whole of F moved along with its last shape
                a, b = F[-1].mean(0), G.mean(0)
                U, _, Vt = np.linalg.svd((F[-1] - a).T @ (G - b))
                R = U @ np.diag([1, 1, np.sign(np.linalg.det(U @ Vt))]) @ Vt
                rest += [(Y - a) @ R + b for Y in back[1:]]
                return np.array(P.trail + rest), off
        if time.time() - t0 > limit:
            break
    return None, off


def main():
    import argparse
    import json
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("scad")
    ap.add_argument("-D", dest="defines", action="append", default=[], help="OpenSCAD override, e.g. sheetwidth=80")
    ap.add_argument("-o", "--out", help="video (default: NAME-proof.mp4 next to the .scad)")
    ap.add_argument("--path", help="also keep the checked path (.npz); large")
    ap.add_argument("--check", metavar="NPZ", help="only check a kept path again")
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--no-video", action="store_true")
    a = ap.parse_args()
    say = lambda s: print(s, flush=True)
    name = os.path.splitext(os.path.basename(a.scad))[0]
    out = a.out or os.path.join(os.path.dirname(a.scad), name + "-proof.mp4")
    if a.check:
        sh, K = Sheet(a.scad, a.defines, refine=2), np.load(a.check)["K"]
        how = None
    else:
        sh = Sheet(a.scad, a.defines)
        for refine, inset, hold in ((1, .08, .1), (1, .08, 1.0), (1, .05, .1), (2, .05, 1.0)):
            sh = Sheet(a.scad, a.defines, refine=refine)
            X = woven(sh, Elastic(sh), Order(sh, gap=inset / 20, inset=inset, slope=.1), hold=hold, log=None)
            if fold3d.tri_intersections(X, sh.tris) == []:
                break
        else:
            raise SystemExit("could not build the folded stack without crossings")
        X = press(sh, X, log=say)[0]
        got = search(sh, X, twist_centres(sh, a.scad), log=say)
        if got is None:
            raise SystemExit("no way to open this sheet found: nothing proved either way")
        K, when, how = got
        sh, K = finish(sh, K, when, a.scad, a.defines, jobs=a.jobs, log=say)
        if a.path:
            np.savez_compressed(a.path, K=K)
    v = verify(sh, K, a.jobs)
    report = {k: x for k, x in v.items() if k not in ("stretch", "folded")}
    report.update(passed=passed(v), failures=failures(v), limits=LIMITS, found_with=how)
    say(json.dumps(report, indent=1))
    if not passed(v):
        raise SystemExit("NOT PROVED: " + "; ".join(failures(v)))
    if not a.no_video:
        film(sh, K, twist_centres(sh, a.scad), v, out, name)
        json.dump(report, open(os.path.splitext(out)[0] + ".json", "w"), indent=1)


if __name__ == "__main__":
    main()
