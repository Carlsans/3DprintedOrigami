#!/usr/bin/env python3
"""Several printed pieces that bend, touch, rub and hold each other.

    python3 tools/modsim.py --selftest        # textbook cases: is the simulator right?

Each piece is a thin sheet of triangles: it resists stretching and bending like the
printed plastic (tools/foldproof.py, Elastic), its folds spring back and take a
permanent set, and pieces stay a full sheet thickness apart (incremental potential
contact, ipctk) with friction between them. Sizes in mm, forces in N.

Forces come out of a computer model, so they are only as good as its numbers:
tools/petg.json holds what was measured on real prints (modular/calibration).
tools/modproof.py uses this to prove, or disprove, that a modular model works.
"""
import argparse
import json
import math
import os
import sys
import time
from types import SimpleNamespace

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np
import scipy.sparse as sp

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import foldproof as fp  # noqa: E402
import foldsim  # noqa: E402

F = np.asfortranarray
SET = os.environ.get('SET', 'IPC')
PETG = dict(E=2000.0, yield_=50.0, density=1.27e-6, mu=0.3, limit=0.025)      # MPa, MPa, kg/mm3, -, surface strain
GRAVITY = 9.81
try:
    with open(os.path.join(HERE, "petg.json")) as f:
        PETG.update({k: v for k, v in json.load(f).items() if k in PETG and v is not None})
except FileNotFoundError:
    pass


def ip():
    import ipctk
    ipctk.set_logger_level(ipctk.LoggerLevel.off)
    ipctk.set_num_threads(1)
    return ipctk


# ------------------------------------------------------------------ pieces
class Flat:
    """One kind of printed piece: V (n, 2) and T triangles, folds: [(i, j), ...]
    pairs of neighbouring vertices on a crease."""

    def __init__(self, V, T, folds=(), t=0.4, crease=0.2, groove=0.5):
        self.V, self.T, self.folds = np.asarray(V, float), np.asarray(T, np.int32), list(folds)
        self.t, self.crease, self.groove = t, crease, groove


class Model:
    """Pieces placed in space: one big mesh. pieces: [(Flat, X (n, 3)), ...]"""

    def __init__(self, pieces):
        V, T, X, part, draw, at, off = [], [], [], [], [], [0], 0.0
        for k, (f, x) in enumerate(pieces):
            n0 = at[-1]
            V.append(f.V - f.V.min(0) + (off, 0)); off += np.ptp(f.V[:, 0]) + 10
            T.append(f.T + n0); X.append(np.asarray(x, float)); part.append(np.full(len(f.V), k))
            draw += [(a + n0, b + n0, 1) for a, b in f.folds]
            at.append(n0 + len(f.V))
        self.at = at
        self.pieces = [p[0] for p in pieces]
        self.V, self.tris, self.part = np.vstack(V), np.vstack(T).astype(np.int32), np.concatenate(part)
        self.X = np.vstack(X)
        self.n = len(self.V)
        count = {}
        for a in self.tris.tolist():
            for i in range(3):
                e = tuple(sorted((a[i], a[(i + 1) % 3])))
                count[e] = count.get(e, 0) + 1
        self.edges = np.array(sorted(count), np.int32)
        draw += [(*e, foldsim.BOUNDARY) for e, c in count.items() if c == 1]
        f = self.pieces[0]
        self.t = f.t
        self.s = foldsim.Sheet(SimpleNamespace(flat2d=self.V, tris=self.tris, draw_edges=draw),
                               dict(sheetthickness=f.t, creasethickness=f.crease, creasewidth=f.groove), refine=0)
        self.mass = np.bincount(self.tris.ravel(), np.repeat(self.s.area / 3, 3), self.n) * f.t * PETG["density"]     # kg

    def of(self, k):
        return slice(self.at[k], self.at[k + 1])


class Elastic(fp.Elastic):
    """Folds that give way for good: a crease turns elastically by up to its yield
    moment, then stays where it is pushed."""

    def __init__(self, m):
        super().__init__(m)
        s = self.s
        self.k = s.kh.copy()                                  # the plastic's own stiffness
        self.most = np.where(s.crease, PETG["yield_"] / PETG["E"] * s.th ** 2 / 4 * s.hlen, np.inf)      # yield moment, in E x mm3

    def hinge(self, phi):
        d = phi - self.target
        m = self.k * d
        over = np.abs(m) > self.most
        lim = np.where(over, self.most, 0.0)
        e = np.where(over, lim * np.abs(d) - lim ** 2 / (2 * self.k), 0.5 * m * d)
        return e, np.where(over, lim * np.sign(d), m), np.where(over, 0.02 * self.k, self.k)

    def set(self, X):
        """Folds that went past their limit keep what they gave."""
        phi = self.phi(X)
        d = phi - self.target
        dy = self.most / self.k
        over = np.abs(d) > dy
        self.target = np.where(over, phi - np.sign(d) * np.where(over, dy, 0), self.target)
        self.ref = phi


# ------------------------------------------------- pieces from the printed file
def section(stl, z):
    """The outlines of a watertight text .stl at height z, corner by corner."""
    import re
    P = np.array(re.findall(r"vertex\s+(\S+)\s+(\S+)\s+(\S+)", open(stl).read()), float).reshape(-1, 3, 3)
    after = {}
    for t in P:
        up = t[:, 2] > z
        if up.all() or not up.any():
            continue
        cut = {}
        for i in range(3):
            a, b = t[i], t[(i + 1) % 3]
            if (a[2] > z) != (b[2] > z):
                lo, hi = sorted((tuple(a), tuple(b)), key=lambda q: q[2])
                s = (z - lo[2]) / (hi[2] - lo[2])
                cut[a[2] > z] = tuple(round(lo[k] + s * (hi[k] - lo[k]), 6) for k in (0, 1))
        after[cut[False]] = cut[True]                                # the solid stays on the same hand all along
    loops = []
    while after:
        q = [next(iter(after))]
        while (n := after.pop(q[-1], None)) is not None:
            q.append(n)
        assert q[0] == q[-1], "the outline is not closed"
        q = np.array(q[:-1])
        d, e = q - np.roll(q, 1, 0), np.roll(q, -1, 0) - q          # walls are cut in two along their diagonals
        keep = np.abs(d[:, 0] * e[:, 1] - d[:, 1] * e[:, 0]) > 1e-4 * np.linalg.norm(d, axis=1) * np.linalg.norm(e, axis=1)
        loops.append(q[keep])
    return loops


def outlines(scad, defines=(), at=0.1, inset=0.0):
    """The shape of a printed piece at a height, from the .scad (or .stl) that is printed:
    [(outline, [holes])], every line moved inwards by inset."""
    import re
    import subprocess
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        stl = scad
        if scad.endswith(".scad"):
            stl = os.path.join(d, "a.stl")
            subprocess.run(["openscad", "-o", stl, *[x for q in defines for x in ("-D", q)], scad], check=True, capture_output=True)
        with open(os.path.join(d, "b.scad"), "w") as f:
            f.write(f'offset(delta={-inset}) projection(cut=true) translate([0,0,{-at}]) import("{os.path.abspath(stl)}");')
        svg = os.path.join(d, "b.svg")
        if subprocess.run(["openscad", "-o", svg, f.name], capture_output=True).returncode:       # it can't read every file it wrote
            loops = section(stl, at)
            n = np.cumsum([0] + [len(q) for q in loops])
            with open(f.name, "w") as f:
                f.write(f"offset(delta={-inset}) polygon({np.vstack(loops).tolist()}, {[list(range(a, b)) for a, b in zip(n, n[1:])]});")
            subprocess.run(["openscad", "-o", svg, f.name], check=True, capture_output=True)
        paths = re.findall(r'\bd="([^"]*)"', open(svg).read())
    loops = []
    for ring in "".join(paths).replace("\n", " ").split("z"):
        P = np.array([[float(a), -float(b)] for a, b in re.findall(r"(-?[\d.e+-]+),(-?[\d.e+-]+)", ring)])
        if len(P) > 2:
            keep = np.linalg.norm(P - np.roll(P, 1, 0), axis=1) > 1e-6
            loops.append(P[keep])
    area = lambda P: 0.5 * np.sum(P[:, 0] * np.roll(P[:, 1], -1) - P[:, 1] * np.roll(P[:, 0], -1))
    from matplotlib.path import Path as Poly
    loops.sort(key=lambda P: -abs(area(P)))
    out = []
    for P in loops:
        home = next((o for o in out if Poly(o[0]).contains_point(P[0]) or Poly(o[0]).contains_point(P.mean(0))), None)
        if home is None:
            out.append((P if area(P) > 0 else P[::-1], []))
        else:
            home[1].append(P if area(P) < 0 else P[::-1])
    return out


def thinned(P, d):
    """An outline with no two corners closer than d (rounded corners become a few points).
    Of two that are too close, the one that shapes the outline less goes."""
    P = [np.asarray(q) for q in P]

    def corner(i):
        a, b, c = P[i - 1], P[i], P[(i + 1) % len(P)]
        return abs((b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]))

    while len(P) > 3:
        gap = [np.linalg.norm(P[i] - P[i - 1]) for i in range(len(P))]
        i = int(np.argmin(gap))
        if gap[i] >= d:
            break
        P.pop(i if corner(i) < corner(i - 1) else i - 1)
    return np.array(P)


def meshed(outline, holes=(), folds=(), h=3.0, fine=0.9, t=0.4, crease=0.2, groove=0.5, busy=()):
    """A flat piece as triangles, small ones near the holes and the points busy. folds: [(p, q), ...] crease lines."""
    from jointtest import fill
    outline, holes = thinned(outline, 0.3), [thinned(q, 0.3) for q in holes]
    near = [*holes, *([busy] if len(busy) else [])]
    near = np.vstack(near) if near else None
    pts = []
    for p, q in folds:
        p, q = np.asarray(p, float), np.asarray(q, float)
        k = max(2, int(round(np.linalg.norm(q - p) / min(h, 1.2))))
        pts += [p + (q - p) * i / k for i in range(k + 1)]
    V, T = fill(outline, holes, h, fine if near is not None else None, near if near is not None else (), extra=pts)
    on = []
    for p, q in folds:
        p, q = np.asarray(p, float), np.asarray(q, float)
        u = (q - p) / np.linalg.norm(q - p)
        off, along = np.abs((V - p) @ np.array([-u[1], u[0]])), (V - p) @ u
        on.append(set(np.flatnonzero((off < 1e-3) & (along > -0.3) & (along < np.linalg.norm(q - p) + 0.3)).tolist()))
    edges = {tuple(sorted((a[i], a[(i + 1) % 3]))) for a in T.tolist() for i in range(3)}
    return Flat(V, T, [e for e in edges if any(e[0] in o and e[1] in o for o in on)], t, crease, groove)


# ------------------------------------------------------------------ solver
def solve(H, b):
    """H x = b. A model floating free has directions nothing resists: they get a trace of stiffness."""
    H, top = sp.csc_matrix(H), None
    for k in range(-1, 6):
        try:
            return fp.solve(H if k < 0 else H + sp.identity(H.shape[0], format="csc") * (top * 10.0 ** (k - 12)), b)
        except Exception as e:                                      # cholmod: not positive definite
            if "ositive" not in str(e) + type(e).__name__:
                raise
            top = abs(H.diagonal()).max() if top is None else top
    raise RuntimeError("the model cannot be balanced")


class Sim:
    """Moves a model slowly: every step ends in balance, with friction from the
    step before to this one. mu 0: nothing rubs."""

    def __init__(self, m, mu=None, dhat=0.05, kappa=30.0, eps=2e-3, drag=1e-10, t=None):
        self.ip = i = ip()
        self.m, self.el, self.mu = m, Elastic(m), PETG["mu"] if mu is None else mu
        self.t = m.t if t is None else t
        rest = np.column_stack([m.V, np.zeros(m.n)])
        self.mesh = i.CollisionMesh(F(rest), F(m.edges), F(m.tris))
        self.mesh.can_collide = i.make_vertex_patches_filter(m.part.astype(np.int32))
        self.kappa, self.eps, self.drag = kappa, eps, drag
        self.set_dhat(dhat)
        self.ccd = i.AdditiveCCD()
        self.pull, self.goal = np.zeros((m.n, 3)), m.X.copy()         # hands: springs to these points (E x mm)
        self.load = np.zeros((m.n, 3))                                # and plain forces, N
        self.held = np.zeros(m.n, bool)                               # points that don't move
        self.newton = 0
        self.trail = None                                                  # a list here gets every shape on the way of a step

    def set_dhat(self, dhat):
        self.dhat, self.B, self.FR = dhat, self.ip.BarrierPotential(dhat, self.kappa), self.ip.FrictionPotential(self.eps)

    def contacts(self, X):
        c = self.ip.NormalCollisions()
        c.collision_set_type = getattr(self.ip.NormalCollisions.CollisionSetType, SET)
        c.build(self.mesh, F(X), self.dhat, self.t)
        return c

    def reach(self, X, Y):
        a = self.ip.compute_collision_free_stepsize(self.mesh, F(X), F(Y), self.t, None, self.ccd)
        return 1.0 if a >= 1 else 0.8 * a

    def rub(self, X, c):
        if not self.mu or not len(c):
            return None
        r = self.ip.TangentialCollisions()
        r.build(self.mesh, F(X), c, self.B, self.mu)
        return r

    def step(self, X0, iters=60, tol=1e-4, lag=2):
        """Balance, starting from X0. Friction resists moves away from X0."""
        X = X0
        load = self.load / PETG["E"]
        for turn in range(lag if self.mu else 1):
            r = self.rub(X, self.contacts(X))
            outside = lambda Y: (0.5 * (self.pull * (Y - self.goal) ** 2).sum() - (load * Y).sum() + 0.5 * self.drag * ((Y - X0) ** 2).sum()
                                 + (self.FR(r, self.mesh, F(Y - X0)) if r is not None else 0.0))
            total = lambda Y: self.el(Y) + self.B(self.contacts(Y), self.mesh, F(Y)) + outside(Y)
            moved = np.abs(X - X0).max()
            for it in range(iters):
                c = self.contacts(X)
                W, G, A = self.el(X, 2)
                W += self.B(c, self.mesh, F(X)) + outside(X)
                G = G + (self.pull * (X - self.goal) - load + self.drag * (X - X0)).ravel()
                H = A + sp.diags(self.pull.ravel() + self.drag)
                if len(c):
                    G = G + self.B.gradient(c, self.mesh, F(X))
                    H = H + self.B.hessian(c, self.mesh, F(X), self.ip.PSDProjectionMethod.CLAMP)
                if r is not None:
                    G = G + self.FR.gradient(r, self.mesh, F(X - X0))
                    H = H + self.FR.hessian(r, self.mesh, F(X - X0), self.ip.PSDProjectionMethod.CLAMP)
                free = np.flatnonzero(np.repeat(~self.held, 3))
                dx = np.zeros(X.size)
                dx[free] = solve(sp.csr_matrix(H)[free][:, free] if self.held.any() else H, -G[free])
                self.newton += 1
                D = dx.reshape(-1, 3)
                big = np.abs(D).max()
                if big < tol:
                    break
                D = D * min(1.0, 3.0 / big)
                a = self.reach(X, X + D)
                slope = float((G.reshape(-1, 3) * D).sum())
                for _ in range(25):
                    Y = X + a * D
                    if total(Y) <= W + 1e-4 * a * slope:
                        break
                    a *= 0.5
                else:
                    break
                X = Y
                if self.trail is not None:                                 # the way there: straight from one to the next, and nothing was in it
                    self.trail.append(X)
            if np.abs(X - X0).max() - moved < tol and turn:
                break
        self.left = float(np.abs(np.where(np.repeat(self.held, 3), 0, G)).max() * PETG["E"])      # N, unbalanced force at a point
        self.el.set(X)
        return X

    def least(self, X):
        """Smallest distance between two pieces, mm."""
        c = self.ip.NormalCollisions()
        c.build(self.mesh, F(X), 2.0)
        return float(np.sqrt(c.compute_minimum_distance(self.mesh, F(X)))) if len(c) else 9.0

    def inflate(self, X, t, dhat=0.15, steps=80, log=None):
        """From paper-thin to t thick, the pieces making room for each other. X must be
        free of crossings. Contact is far stiffer than the plastic meanwhile, because the
        start shape is only roughly bent; it comes down to its own value at the end."""
        keep, kappa = self.dhat, self.kappa
        self.set_dhat(dhat)
        self.t = min(0.6 * self.least(X), t)
        for k in range(steps):
            self.kappa = kappa * max(20, 1000 / 3 ** k)                    # the roughest bends are gone after a few rounds
            self.set_dhat(dhat)
            X = self.step(X, iters=15, tol=3e-3)
            d = self.least(X)
            if log:
                log(f"    thickness {self.t:.3f}, nearest {d:.3f}, {self.newton} rounds")
            if self.t >= t:
                break
            self.t = min(t, self.t + 0.5 * (d - self.t))
        self.thick = self.t >= t
        for f in (5, 1):
            self.kappa = f * kappa
            self.set_dhat(max(keep, 0.05 * (1 + math.log10(f))))
            X = self.step(X, iters=25, tol=1e-3)
        self.kappa = kappa
        self.set_dhat(keep)
        return X

    def rest(self, X, steps=20, tol=2e-3, **kw):
        """Steps until nothing moves any more."""
        for k in range(steps):
            Y = self.step(X, **kw)
            d = np.abs(Y - X).max()
            X = Y
            if d < tol:
                break
        self.settled = d < tol
        return X

    # hands
    def grip(self, who, to, stiff=0.05):
        self.pull[who] = stiff
        self.goal[who] = to

    def let_go(self, who=None):
        self.pull[slice(None) if who is None else who] = 0

    def hand(self, who, X):
        """Force of the hand on these points, N."""
        return (self.pull[who] * (self.goal[who] - X[who])).sum(0) * PETG["E"]

    def strain(self, X):
        """Largest surface strain of every triangle (bending and stretching)."""
        self.m.s.phi_ref = self.el.ref
        return self.m.s.fields(X)["surface"]


# ----------------------------------------------------------- flat rectangles
def grid(w, h, nx, ny):
    """A plain rectangle of triangles, alternating diagonals."""
    x, y = np.linspace(0, w, nx + 1), np.linspace(0, h, ny + 1)
    V = np.array([(a, b) for b in y for a in x])
    T = []
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i; b, c, d = a + 1, a + nx + 2, a + nx + 1
            T += [(a, b, c), (a, c, d)] if (i + j) % 2 else [(a, b, d), (b, c, d)]
    return Flat(V, T)


def flat3(V, z=0.0):
    return np.column_stack([V, np.full(len(V), z)])


# --------------------------------------------------------------- textbook cases
def sag(log=print):
    """A strip held at one end sags under its own weight by 1.5 rho g L^4 / (E t^2)."""
    f = grid(110, 12, 44, 5)
    m = Model([(f, flat3(f.V))])
    s = Sim(m, mu=0)
    s.held = m.V[:, 0] < 2.6
    s.load[:, 2] = -m.mass * GRAVITY
    X = s.rest(m.X, steps=30)
    L = 110 - 2.5
    want = 1.5 * PETG["density"] * GRAVITY * L ** 4 / (PETG["E"] * m.t ** 2)
    got = -X[m.V[:, 0] > 109.9, 2].mean()
    log(f"  sagging strip: {got:.2f} mm, textbook {want:.2f} mm")
    return abs(got / want - 1) < 0.2


def slope(log=print):
    """A square on a slope slides when tan(slope) passes the friction, not before."""
    ok = True
    for mu, tan in ((0.3, 0.27), (0.3, 0.33), (0.0, 0.05)):
        a, b = grid(80, 40, 10, 5), grid(20, 20, 7, 7)
        m = Model([(a, flat3(a.V)), (b, flat3(b.V + (13.1, 9.3), 0.43))])
        s = Sim(m, mu=mu)
        s.held[m.of(0)] = True
        g = 20 * np.array([tan, 0, -1]) / math.hypot(1, tan)              # as if a coin lay on it
        w = m.mass[m.of(1)] / m.mass[m.of(1)].sum()
        s.load[m.of(1)] = w[:, None] * g * 0.01
        X = s.rest(m.X, steps=8)
        Y = X
        for _ in range(12):
            Y = s.step(Y)
        d = (Y - X)[m.of(1), 0].mean()
        slides = d > 0.1
        log(f"  friction {mu}, slope {tan}: moves {d:.3f} mm in 12 steps, {'slides' if slides else 'stays'}")
        ok &= slides == (tan > mu)
    return ok


def slitslide(log=print):
    """A strip pressed sideways against the edge of a slit, pulled along it, without
    friction: the pull must be nothing. What is left is the model's own false grip."""
    from jointtest import fill
    out = np.array([(0, 0), (40, 0), (40, 24), (0, 24)], float)
    q = 0.2
    hole = np.array([(8 - q, 12 - 0.5 - q), (32 + q, 12 - 0.5 - q), (32 + q, 12 + 0.5 + q), (8 - q, 12 + 0.5 + q)], float)
    V, T = fill(out, [hole], 2.0)
    a, b = Flat(V, T), grid(10, 24, 7, 17)
    Xb = np.column_stack([b.V[:, 0] + 10, np.full(len(b.V), 12.0), b.V[:, 1] - 11.93])
    m = Model([(a, flat3(a.V)), (b, Xb)])
    s = Sim(m, mu=0)
    s.held[m.of(0)] = True
    who = np.arange(*m.of(1).indices(m.n)[:2])
    s.load[who, 1] = 2.0 / len(who)                                       # 2 N against the slit's edge
    s.pull[who, 0] = s.pull[who, 2] = 1e-4                                # led along x, kept at its height
    X, worst = s.rest(m.X), 0.0
    for k in range(40):
        s.goal[who] = Xb + ((k + 1) * 0.2, 0, 0)
        X = s.step(X)
        if k > 4:
            worst = max(worst, abs((s.pull[who, 0] * (s.goal[who, 0] - X[who, 0])).sum() * PETG["E"]))
    log(f"  sliding along a slit, pressed with 2 N, no friction: {worst:.3f} N needed (should be 0)")
    return worst < 0.05


def pocket(log=print):
    """The joint of the printed pyramid units, which came apart: a tab between a sheet and
    the flap folded back over it. Pressed shut by hand, let go, then the tab is pulled."""
    w, d, n = 30.0, 20.0, 8
    f = grid(w, 2 * d, 12, 2 * n)
    row = np.flatnonzero(np.abs(f.V[:, 1] - d) < 1e-9)
    f.folds = [(int(a), int(b)) for a, b in zip(row, row[1:])]
    a = np.radians(168)                                                   # folded back this far to begin with
    y = f.V[:, 1] - d
    X = np.column_stack([f.V[:, 0], np.where(y > 0, y * np.cos(a), y), np.where(y > 0, y * np.sin(a), 0)])
    tab = grid(24, 11, 9, 5)
    Y = np.column_stack([tab.V[:, 0] + 12.2, tab.V[:, 1] - 16, np.full(len(tab.V), 0.47)])
    m = Model([(f, X), (tab, Y)])
    s = Sim(m, mu=0.3, drag=1e-7)
    base = np.flatnonzero(m.V[:, 1] < d + 1e-9)[: (n + 1) * 13]
    s.held[base] = True
    flap = np.setdiff1d(np.arange(m.at[1]), base)
    s.load[flap, 2] = -8.0 / len(flap)                                    # pressed shut with 8 N
    X = s.rest(m.X, steps=6)
    angle = lambda X: float(np.degrees(np.arctan2(X[flap, 2].max(), d)))
    shut = angle(X)
    s.load[:] = 0
    X = s.rest(X, steps=10)
    who = np.arange(m.at[1], m.n)
    end = who[m.pieces[1].V[:, 0] > 21]
    s.pull[end, 0] = 1e-3
    worst, X0 = 0.0, X
    for k in range(12):
        s.goal[end] = X0[end] + ((k + 1) * 0.5, 0, 0)
        X = s.step(X)
        worst = max(worst, abs(s.hand(end, X)[0]))
    log(f"  tab in a pocket: pressed shut the flap stands open {shut:.0f} deg, let go {angle(X):.0f} deg; the tab comes out with {worst:.2f} N")
    return worst < 0.5


def selftest():
    good = True
    for f in (sag, slope, slitslide, pocket):
        t = time.time()
        ok = f()
        print(f"{'ok  ' if ok else 'FAIL'} {f.__name__} ({time.time() - t:.0f} s)", flush=True)
        good &= ok
    return good


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--only", help="one of the cases: sag, slope, slitslide, pocket")
    a = ap.parse_args()
    if a.only:
        sys.exit(0 if globals()[a.only]() else 1)
    if a.selftest:
        sys.exit(0 if selftest() else 1)
    ap.print_help()


if __name__ == "__main__":
    main()
