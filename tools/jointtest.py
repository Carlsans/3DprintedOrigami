#!/usr/bin/env python3
"""Does a snap joint go in, and does it stay in? A barbed tongue is pushed
through a slit and then pulled back out, in every direction, with the printed
plastic's real stiffness and thickness.

    python3 tools/jointtest.py                       # the joint of the snap tiles
    python3 tools/jointtest.py --set head=15 --set slit=11.5 --error 0.2
    python3 tools/jointtest.py --cover               # a cover pressed onto its tile

Both parts are thin sheets (triangles that resist stretching, hinges that
resist bending: tools/foldsim.py) kept a full sheet thickness apart by contact
(ipctk, Li et al. 2020), so nothing passes through anything. There is NO
friction and no glue: whatever holds, holds by its shape, also when the plastic
is slippery. Real friction only helps.

Reported: the force to push the tongue in, the largest surface strain on the
way (PETG takes a permanent bend at about 2.5 %), and for each way of pulling
the largest force before the tongue comes out.

The slit is an arc. The tongue is wider than the slit: it has to bow to go
through, and once through it springs flat and is too wide to go back.
"""
import argparse
import json
import math
import os
import sys
from types import SimpleNamespace

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np
from scipy.spatial import Delaunay

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import warnings  # noqa: E402
warnings.filterwarnings("ignore", category=RuntimeWarning)
import foldproof as fp  # noqa: E402
import foldsim  # noqa: E402

# mm. The slit's two ends are slit apart, its middle is sag nearer to the edge
# (negative: further); rim: from the tile's edge to the slit's middle; gap: how
# wide it is cut; tongue: neck and head widths, neck and head lengths, tip width
JOINT = dict(slit=14.0, sag=2.0, rim=3.0, gap=1.4, neck=7.0, head=14.2, necklen=4.0, headlen=4.0, tip=6.3, shoulder=1.0)
# the same between a tile and its cover
COVER = dict(JOINT, slit=14.4, gap=1.8, rim=2.0, necklen=2.4)
E = foldsim.PETG["E"]
PLASTIC = 0.05                # surface strain where a bent sheet is mostly past its yield point


# ------------------------------------------------------------------- shapes
def arc(j, n=25):
    """The slit's middle line: x, y (tile's edge at y = 0, the tile above it)."""
    x = np.linspace(-j["slit"] / 2, j["slit"] / 2, n)
    s, c = j["sag"], j["slit"]
    if abs(s) < 1e-6:
        return np.column_stack([x, np.full(n, j["rim"])])
    R = (c * c / 4 + s * s) / (2 * abs(s))
    y = np.sign(s) * (R - np.sqrt(R * R - x * x))
    return np.column_stack([x, j["rim"] + y])


def slit_outline(j, grow=0.0):
    """The slit cut out of the tile (grow: wider by this all round)."""
    a = arc(j)
    d = np.gradient(a, axis=0)
    n = np.column_stack([-d[:, 1], d[:, 0]]) / np.linalg.norm(d, axis=1)[:, None]
    g = j["gap"] / 2 + grow
    a = a + np.linspace(-1, 1, len(a))[:, None] * (d / np.linalg.norm(d, axis=1)[:, None]) * grow
    return np.vstack([a + n * g, (a - n * g)[::-1]])


def tongue_outline(j, shrink=0.0):
    """The tongue: root at y = 0, tip at the far end."""
    k, h, t, l, m, s = j["neck"] / 2, j["head"] / 2, j["tip"] / 2, j["necklen"], j["headlen"], j["shoulder"]
    P = np.array([(k, 0), (k, l), (h, l + s), (h, l + s + 0.8), (t, l + m), (-t, l + m), (-h, l + s + 0.8), (-h, l + s), (-k, l), (-k, 0)], float)
    if not shrink:
        return P
    n = len(P)
    out = []
    for i in range(n):                                    # every side moved in by shrink
        a, b, c = P[i - 1], P[i], P[(i + 1) % n]
        n1, n2 = (np.array([-(q - p)[1], (q - p)[0]]) / np.linalg.norm(q - p) for p, q in ((a, b), (b, c)))
        out.append(b + shrink * (n1 + n2) / (1 + n1 @ n2))
    return np.array(out)


def within(Q, P):
    """Which points P lie inside the closed line Q (counting crossings to the right)."""
    a, b = np.asarray(Q, float), np.roll(Q, -1, axis=0)
    P = np.atleast_2d(P)
    y, x = P[:, 1:2], P[:, 0:1]
    over = (a[:, 1] > y) != (b[:, 1] > y)
    with np.errstate(divide="ignore", invalid="ignore"):
        at = a[:, 0] + (y - a[:, 1]) * (b[:, 0] - a[:, 0]) / (b[:, 1] - a[:, 1])
    return (over & (at > x)).sum(1) % 2 == 1


def fill(outline, holes=(), h=1.0, fine=None, near=(), extra=()):
    """Triangles of a flat part: points on its outlines every h (fine near the
    points near), a triangular grid inside. extra: points that must be there."""
    size = lambda p: h if fine is None else min(h, fine + 0.35 * np.linalg.norm(np.asarray(near) - p, axis=1).min())
    rim = []
    for Q in (outline, *holes):
        for a, b in zip(Q, np.roll(Q, -1, axis=0)):
            L = np.linalg.norm(b - a)
            k = max(1, int(math.ceil(L / size((a + b) / 2))))
            rim += [a + (b - a) * i / k for i in range(k)]
    far = lambda p, q: all(np.linalg.norm(p - r) > 0.45 * size(p) for r in q)
    rim = [p for p in rim if far(p, extra)] + [np.asarray(p) for p in extra]     # crease points take the place of those beside them
    rim = np.array(rim)
    lo, hi = outline.min(0), outline.max(0)
    inside = lambda P: within(outline, P) & ~np.any([within(q, P) for q in holes] or [np.zeros(len(P), bool)], axis=0)
    pts, step = [], (fine or h)
    G = np.array([(x + (r % 2) * step / 2, y) for r, y in enumerate(np.arange(lo[1], hi[1], step * 0.866)) for x in np.arange(lo[0], hi[0], step)])
    G = G[inside(G)]
    kept = rim.copy()
    G = G[np.argsort([size(p) for p in G], kind="stable")]
    pts = list(rim)
    for p in G:                                           # thinned out away from the fine places
        d = np.linalg.norm(kept - p, axis=1).min()
        if d > 0.8 * size(p):
            pts.append(p)
            kept = np.vstack([kept, p])
    V = np.array(pts)
    for _ in range(12):                                   # every piece of the outline must be an edge of a triangle:
        T = Delaunay(V).simplices                         # those that are not are cut in two
        there = {tuple(sorted((t[i], t[(i + 1) % 3]))) for t in T.tolist() for i in range(3)}
        split = []
        for Q in (outline, *holes):
            for a, b in zip(Q, np.roll(Q, -1, axis=0)):
                L = np.linalg.norm(b - a)
                u = (b - a) / L
                w = V - a
                on = np.flatnonzero((np.abs(w[:, 0] * u[1] - w[:, 1] * u[0]) < 1e-9) & (w @ u > -1e-9) & (w @ u < L + 1e-9))
                on = on[np.argsort(w[on] @ u)]
                split += [(V[i] + V[j]) / 2 for i, j in zip(on.tolist(), on[1:].tolist()) if tuple(sorted((i, j))) not in there]
        if not split or len(extra):                       # with crease points beside it the outline is not followed exactly
            break
        V = np.vstack([V, split])
    T = T[inside(V[T].mean(1))]
    a = V[T]
    ar = (a[:, 1, 0] - a[:, 0, 0]) * (a[:, 2, 1] - a[:, 0, 1]) - (a[:, 1, 1] - a[:, 0, 1]) * (a[:, 2, 0] - a[:, 0, 0])
    T[ar < 0] = T[ar < 0][:, ::-1]
    T = T[np.abs(ar) > 1e-3]
    area = lambda Q: 0.5 * abs(np.sum(Q[:, 0] * np.roll(Q[:, 1], -1) - Q[:, 1] * np.roll(Q[:, 0], -1)))
    want = area(np.asarray(outline)) - sum(area(np.asarray(q)) for q in holes)
    got = 0.5 * np.abs(ar).sum()
    if not len(extra) and abs(got - want) > 0.05:
        raise ValueError(f"the mesh covers {got:.2f} mm2, the part {want:.2f} mm2")
    use = np.unique(T)
    new = np.full(len(V), -1)
    new[use] = np.arange(len(use))
    return V[use], new[T]


# --------------------------------------------------------------- the two parts
class Thick(fp.Path):
    """fold solver with contact between different parts only, a sheet thickness apart."""

    def __init__(self, sh, el, part, thick, **kw):
        super().__init__(sh, el, **kw)
        self.thick, self.part = thick, part
        self.ccd = self.ip.AdditiveCCD()                  # made for a minimum distance
        self.mesh.can_collide = self.ip.make_vertex_patches_filter(part.astype(np.int32))

    def contacts(self, X):
        c = self.ip.NormalCollisions()
        c.build(self.mesh, self.F(X), self.dhat, self.thick)
        return c

    def step(self, X, iters=25, tol=0.01):
        ip = SimpleNamespace(PSDProjectionMethod=self.ip.PSDProjectionMethod, NormalCollisions=self.ip.NormalCollisions,
                             compute_collision_free_stepsize=lambda m, a, b: self.real.compute_collision_free_stepsize(m, a, b, self.thick, None, self.ccd))
        self.real, self.ip = self.ip, ip
        try:
            return super().step(X, iters, tol)
        finally:
            self.ip = self.real


class Pair:
    """A piece of tile with its slit (flat, z = 0, the slit's rim towards -y)
    and a tongue."""

    def __init__(self, j, t=0.4, h=1.6, fine=0.7, width=26.0, depth=18.0):
        self.j, self.t = j, t
        q = t / 2                                         # the parts' edges are round (radius t / 2) in the model
        slit = slit_outline(j, q)
        W = width / 2
        body = np.array([(-W, q), (W, q), (W, depth), (-W, depth)], float)
        Va, Ta = fill(body, [slit], h, fine, arc(j))
        tg = tongue_outline(j, q)
        Vb, Tb = fill(tg, (), h, fine, tg[[1, 2, 3, 6, 7, 8]])
        off = np.array([60.0, 0.0])
        V = np.vstack([Va, Vb + off])
        T = np.vstack([Ta, Tb + len(Va)])
        self.na = len(Va)
        self.part = np.r_[np.zeros(len(Va), int), np.ones(len(Vb), int)]
        self.flat = np.vstack([Va, Vb])
        count = {}
        for a in T.tolist():
            for i in range(3):
                e = frozenset((a[i], a[(i + 1) % 3]))
                count[e] = count.get(e, 0) + 1
        edges = np.array(sorted(tuple(sorted(e)) for e in count), np.int32)
        draw = [(*tuple(e), foldsim.BOUNDARY) for e, k in count.items() if k == 1]
        s = foldsim.Sheet(SimpleNamespace(flat2d=V, tris=T, draw_edges=draw), dict(sheetthickness=t), refine=0)
        self.sh = SimpleNamespace(V=V, tris=T, n=len(V), edges=edges, s=s)
        self.el = fp.Elastic(self.sh)
        self.el.k = s.kh.copy()                           # the plastic's own stiffness
        self.P = Thick(self.sh, self.el, self.part, t, dhat=0.06, kappa=30.0, drag=2e-6)
        self.held = np.flatnonzero((self.part == 0) & ((V[:, 1] > depth - 1.8) | (np.abs(V[:, 0]) > W - 1.8)))      # the tile's other sides
        self.line = np.flatnonzero((self.part == 1) & (self.flat[:, 1] < 0.3))             # its hinge, free to turn
        self.fingers = np.flatnonzero((self.part == 1) & (self.flat[:, 1] < 1.8))
        self.root = self.fingers
        self.K = 0.05                                     # the grips, in E x mm

    def place(self, pose):
        """The tongue flat and stiff at a pose: (y, z of its root, angle down from the tile's plane, x, turn)."""
        X = np.column_stack([self.flat, np.zeros(len(self.flat))])
        X[self.na:] = self.at(self.flat[self.na:], pose)
        return X

    @staticmethod
    def at(P, pose):
        y, z, down, x, turn = pose
        c, s = math.cos(down), math.sin(down)
        Q = np.column_stack([P[:, 0], P[:, 1] * c, -P[:, 1] * s])
        ct, st = math.cos(turn), math.sin(turn)
        Q[:, :2] = Q[:, :2] @ np.array([[ct, st], [-st, ct]])
        return Q + (x, y, z)

    def grip(self, pose):
        P = self.P
        P.pull[:], P.goal[:] = 0, 0
        P.pull[self.held] = self.K
        P.goal[self.held] = np.column_stack([self.flat[self.held], np.zeros(len(self.held))])
        P.pull[self.root] = self.K
        P.goal[self.root] = self.at(self.flat[self.root], pose)

    def go(self, X, a, b, steps, stop=None, iters=40):
        """The root led from pose a to pose b; per step (part of the way, force
        and moment-free resultant on the root in N, largest surface strain, shape)."""
        out = []
        a, b = np.array(a, float), np.array(b, float)
        for k in range(1, steps + 1):
            pose = a + (b - a) * k / steps
            self.grip(pose)
            for _ in range(4):
                Y = self.P.step(X, iters=iters, tol=2e-3)
                done = np.abs(Y - X).max() < 0.02
                X = Y
                if done:
                    break
            f = (self.P.pull[self.root] * (self.P.goal[self.root] - X[self.root])).sum(0) * E
            self.el.ref = self.el.phi(X)
            fields = self.sh.s.fields(X)
            out.append((k / steps, f, float(fields["surface"].max()), X, pose))
            if stop and stop(X, f):
                break
        return X, out

    def through(self, X):
        """How much of the head is under the tile (z < 0), 0 to 1."""
        hd = np.flatnonzero((self.part == 1) & (self.flat[:, 1] > self.j["necklen"] + self.j["shoulder"]))
        return float((X[hd, 2] < 0).mean())


def test(j, t=0.4, log=print, steps=(24, 12, 36), h=1.6, fine=0.7):
    """Push in, lay flat, pull out in several directions."""
    p = Pair(j, t, h, fine)
    ym = j["rim"] + 0.35 * j["sag"]
    L = j["necklen"] + j["headlen"]
    start = (ym, L + 0.6, math.pi / 2, 0, 0)
    inn = (ym, j["necklen"] - 1.6, math.pi / 2, 0, 0)
    X = p.place(start)
    p.root = p.fingers
    X, a = p.go(X, start, inn, steps[0])
    down = max(0.0, max(-r[1][2] for r in a))
    ok = p.through(X) > 0.98
    log(f"  push in: {'through' if ok else 'NOT through (' + format(p.through(X), '.0%') + ')'}, {down:.1f} N, strain {100 * max(r[2] for r in a):.1f} %")
    rec = dict(inserted=ok, push=down, strain_in=max(r[2] for r in a), frames=[r[3] for r in a])
    if not ok:
        return p, rec
    lay = (-0.4, t + 0.15, math.radians(4), 0, 0)
    X, b = p.go(X, inn, lay, steps[1])
    ok = p.through(X) > 0.98
    log(f"  laid flat: {'still in' if ok else 'came out'}, strain {100 * b[-1][2]:.1f} %")
    rec.update(laid=ok, strain_flat=b[-1][2])
    rec["frames"] += [r[3] for r in b]
    if not ok:
        return p, rec
    away = lambda *d: tuple(np.array(lay) + np.array(d))
    pulls = {"straight out": away(-9, 0, 0, 0, 0), "up": away(0, 9, 0, 0, 0), "out and up": away(-6, 6, 0, 0, 0),
             "out, turning": away(-7, 0, 0, 0, 0.5), "sideways": away(0, 0, 0, 8, 0), "up, root first": away(0, 7, 1.2, 0, 0)}
    rec["pull"] = {}
    p.root = p.line
    for name, goal in pulls.items():
        p.el.ref = p.el.phi(X)
        part = tuple(np.array(lay) + 0.3 * (np.array(goal) - lay))        # small steps where it catches
        Y, c = p.go(X, lay, part, 2 * steps[2] // 3)
        Y, c2 = p.go(Y, part, goal, steps[2] // 3, stop=lambda Z, f: p.through(Z) < 0.4)
        c += c2
        F = [float(np.linalg.norm(r[1])) for r in c]
        out = p.through(Y) < 0.6
        rec["pull"][name] = dict(force=max(F), out=out, safe=max([f for f, r in zip(F, c) if r[2] <= PLASTIC] or [0.0]), at=c[int(np.argmax(F))][0], strain=max(r[2] for r in c), curve=F, frames=[r[3] for r in c])
        log(f"  pulled {name}: {rec['pull'][name]['safe']:.1f} N before it bends for good, {max(F):.1f} N at most (elastic), " + ("comes out" if out else "still in at the end") + f", strain {100 * max(r[2] for r in c):.1f} %")
    return p, rec


def cover(j, t=0.4, log=print, h=1.6, fine=0.7, steps=36):
    """A cover: its edge comes straight down onto the tile's edge, the tongue
    slanting in under it, until it lies on the tile and on a neck between them."""
    p = Pair(j, t, h, fine)
    L, ym = j["necklen"] + j["headlen"], j["rim"] + 0.35 * j["sag"]
    a0 = math.acos(ym / L)
    z0, z1 = L * math.sin(a0) + 0.6, 2 * t + 0.1
    a1 = math.atan2(z1 + 0.3, ym)
    pose = lambda s: (0.0, z0 + (z1 - z0) * s, a0 + (a1 - a0) * s ** 2, 0, 0)
    X, r = p.place(pose(0)), []
    for k in range(steps):
        X, c = p.go(X, pose(k / steps), pose((k + 1) / steps), 1)
        r += c
    ok = p.through(X) > 0.98
    push = max(0.0, max(-q[1][2] for q in r))
    log(f"  pressed on: {'through' if ok else 'NOT through (' + format(p.through(X), '.0%') + ')'}, {push:.1f} N, strain {100 * max(q[2] for q in r):.1f} %")
    rec = dict(inserted=ok, laid=ok, push=push, strain_in=max(q[2] for q in r), frames=[q[3] for q in r])
    if not ok:
        return p, rec
    rec["pull"], lay = {}, pose(1)
    p.root = p.line
    for name, d in {"up": (0, 9, 0, 0, 0), "sideways": (0, 0, 0, 8, 0), "straight out": (-9, 0, 0, 0, 0)}.items():
        p.el.ref = p.el.phi(X)
        Y, c = p.go(X, lay, tuple(np.array(lay) + d), 36, stop=lambda Z, f: p.through(Z) < 0.4)
        F = [float(np.linalg.norm(q[1])) for q in c]
        safe = max([f for f, q in zip(F, c) if q[2] <= PLASTIC] or [0.0])
        rec["pull"][name] = dict(force=max(F), out=p.through(Y) < 0.6, safe=safe, at=c[int(np.argmax(F))][0], strain=max(q[2] for q in c), curve=F, frames=[q[3] for q in c])
        log(f"  pulled {name}: {safe:.1f} N before it bends for good, {max(F):.1f} N at most (elastic)")
    F = rec["pull"]["up"]["curve"]
    rec["play"] = 9 / 36 * (1 + next((i for i, f in enumerate(F) if f >= 2.0), len(F)))
    log(f"  lifts {rec['play']:.2f} mm before a tongue holds 2 N")
    return p, rec


def picture(path, j, t=0.4):
    """How a cover goes on: a cut through the middle of the slit at three moments
    of the simulation. Under the tile, the far ends of the head as well."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    p, r = cover(j, t, log=lambda s: None)
    F = r["frames"]
    tongue = np.flatnonzero((p.part == 1) & (np.abs(p.flat[:, 0]) < 0.8))
    tongue = tongue[np.argsort(p.flat[tongue, 1])]
    ends = np.flatnonzero((p.part == 1) & (np.abs(p.flat[:, 0]) > j["head"] / 2 - 0.9))
    fig, ax = plt.subplots(1, 3, figsize=(11, 3.6))
    w = 11 / 3 * 72 / 19 * t                              # points: the sheet's thickness
    for x, k, title in zip(ax, (2, len(F) // 2, -1), ("1. tongues folded under, set in the slits", "2. press down", "3. on: only the smooth cover shows")):
        X = F[k]
        for a, b in ((0.3, j["rim"] - j["gap"] / 2), (j["rim"] + j["gap"] / 2, 14)):
            x.plot((a, b), (0, 0), color="#5b94c8", lw=w * 1.3, solid_capstyle="butt", zorder=2)
        s = np.polyfit(p.flat[tongue, 1], X[tongue], 4)   # smooth: the points zigzag a little across the cut
        y = np.linspace(0, p.flat[tongue, 1].max(), 40)
        Q = np.column_stack([np.polyval(s[:, c], y) for c in (1, 2)])
        z = max(Q[0, 1], t)
        x.plot(np.r_[14, 0, Q[:, 0]], np.r_[z + 0.1, z + 0.1, Q[:, 1]], color="#e08a28", lw=w * 1.3, solid_joinstyle="round", zorder=3)
        x.plot(X[ends, 1], X[ends, 2], "o", ms=3.5, color="#8a4b08", zorder=4)
        x.set_xlim(-3, 15); x.set_ylim(-7, 9); x.set_aspect("equal"); x.axis("off"); x.set_title(title, fontsize=12)
        x.text(14, -0.7, "tile", color="#2f6496", ha="right", va="top"); x.text(14, z + 0.8, "cover (smooth side up)", color="#a05a10", ha="right", va="bottom")
        x.text(-2.8, -6.6, "inside the model", fontsize=9, color="#777")
    fig.text(0.5, 0.02, "cut through the middle of a slit; brown dots: the wide ends of the tongue's head, which keep it from coming back", ha="center", fontsize=10)
    fig.tight_layout(rect=(0, 0.05, 1, 0.94))
    fig.savefig(path, dpi=100)


def one(job):
    j, t, e, fine, over = job
    j = dict(j, slit=j["slit"] - e, head=j["head"] + e, gap=j["gap"] - e / 2)
    lines = [f"printed {abs(e):g} mm " + ("tighter" if e > 0 else "looser") if e else "as drawn"]
    mesh = dict(h=1.0, fine=0.42) if fine else {}
    _, r = (cover if over else test)(j, t, log=lines.append, **mesh)
    return e, r, "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--set", action="append", default=[], help="a size of the joint, e.g. head=15")
    ap.add_argument("--thickness", type=float, default=0.4)
    ap.add_argument("--error", type=float, default=0.3, help="also tried with the slit this much shorter and the head this much wider, and the other way (mm)")
    ap.add_argument("--save", action="store_true", help="write the joint and its strength to tools/joint.json (joint-thick.json with --thickness 0.5), for tools/holds.py (finer triangles, about two minutes)")
    ap.add_argument("--cover", action="store_true", help="the tongue belongs to a cover lying on the tile: pressed straight down, its tongue folded under it, then pulled straight up")
    ap.add_argument("--picture", metavar="FILE", help="only draw how a cover goes on")
    a = ap.parse_args()
    j = dict(COVER if a.cover else JOINT)
    for s in a.set:
        k, v = s.split("=")
        if k not in j:
            ap.error(f"no size {k}: " + ", ".join(j))
        j[k] = float(v)
    print(", ".join(f"{k} {v:g}" for k, v in j.items()))
    if a.picture:
        return picture(a.picture, dict(COVER), a.thickness)
    from multiprocessing import Pool
    with Pool(3) as pool:
        R = pool.map(one, [(j, a.thickness, e, a.save, a.cover) for e in (-a.error, 0.0, a.error)])
    for _, _, text in R:
        print(text)
    good = all(r["inserted"] and r.get("laid") for _, r, _ in R)
    if not good:
        print("=> the tongue doesn't stay in: not a joint")
        return 1
    least = lambda *names: min(r["pull"][n]["safe"] for _, r, _ in R for n in names if n in r["pull"])
    hold = dict(up=least("up", "up, root first", "out and up"), out=least("straight out", "out, turning"), side=least("sideways"))
    push = [r["push"] for _, r, _ in R]
    print(f"=> goes in with {min(push):.1f} to {max(push):.1f} N; holds " + ", ".join(f"{k} {v:.1f} N" for k, v in hold.items()))
    if a.save:
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "joint" + ("-cover" if a.cover else "") + ("-thick" if a.thickness == 0.5 else "") + ".json"), "w") as f:
            json.dump(dict(joint=j, thickness=a.thickness, push=push, strain=[r["strain_in"] for _, r, _ in R], hold=hold, **(dict(play=max(r["play"] for _, r, _ in R)) if a.cover else {}),
                           most={n: min(r["pull"][n]["force"] for _, r, _ in R) for n in R[0][1]["pull"]}), f, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
