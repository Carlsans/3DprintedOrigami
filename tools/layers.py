#!/usr/bin/env python3
"""Find a stacking order of the layers of a flat-folded crease pattern, or
prove there is none (then the sheet would have to pass through itself).

    python3 tools/layers.py patterns/square-twist-tessellation/squaretwisttessellation.scad [--png out.png]

Kawasaki, Maekawa and the fold map (tools/verify_creases.py) say every vertex
folds flat and the panels land in consistent places; they don't say the
panels can be stacked without crossing. This does, with the constraints used
by Jason Ku's Flat-Folder (after Jacques Justin's):

  * every pair of panels that overlap in the folded state is one variable,
    "which one is above";
  * panels joined by a crease: fixed by mountain/valley;
  * taco-tortilla: a panel covering a crease can't sit between the two panels
    of that crease;
  * taco-taco: two creases folded onto the same line, on the same side, can't
    interleave;
  * transitivity: in every region of the folded state, the order is a stack
    (no cycles).

A small SAT solver (clause learning, as in modern SAT solvers) searches
for an assignment. Transitivity is added lazily: solve, look for cycles in each
region, add those triples, solve again, so deep stacks stay small.
"""
import argparse
import itertools
import math
import os
import sys
from collections import defaultdict

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import verify_creases as vc  # noqa: E402

BOUNDARY = vc.BOUNDARY


# ------------------------------------------------------------------- SAT
class SAT:
    """Small CDCL SAT solver: two watched literals, first-UIP clause learning,
    activity-based decisions with phase saving, restarts.
    Literals: +v / -v (v >= 1)."""

    def __init__(self, n):
        self.n = n
        self.clauses = []
        self.watch = defaultdict(list)
        self.units = []

    def add(self, lits):
        lits = list(dict.fromkeys(lits))
        if any(-l in lits for l in lits):
            return
        if len(lits) == 1:
            self.units.append(lits[0])
            return
        self._attach(lits)

    def _attach(self, lits):
        k = len(self.clauses)
        self.clauses.append(lits)
        self.watch[lits[0]].append(k)
        self.watch[lits[1]].append(k)
        return k

    def solve(self, budget=200_000):
        import heapq
        n = self.n
        val = [0] * (n + 1)
        level = [0] * (n + 1)
        reason = [None] * (n + 1)
        phase = [-1] * (n + 1)
        act = [0.0] * (n + 1)
        for c in self.clauses:
            for l in c:
                act[abs(l)] += 1.0
        heap = [(-act[v], v) for v in range(1, n + 1)]
        heapq.heapify(heap)
        inc = [1.0]
        trail, lim = [], []
        clauses, watch = self.clauses, self.watch

        def value(l):
            v = val[l if l > 0 else -l]
            return v if l > 0 else -v

        def assign(l, why):
            v = l if l > 0 else -l
            val[v] = 1 if l > 0 else -1
            level[v] = len(lim)
            reason[v] = why
            trail.append(l)

        qhead = [0]

        def propagate():
            while qhead[0] < len(trail):
                false_lit = -trail[qhead[0]]
                qhead[0] += 1
                ws = watch[false_lit]
                j = 0
                while j < len(ws):
                    k = ws[j]
                    c = clauses[k]
                    if c[0] == false_lit:
                        c[0], c[1] = c[1], c[0]
                    if value(c[0]) == 1:
                        j += 1
                        continue
                    for m in range(2, len(c)):
                        if value(c[m]) != -1:
                            c[1], c[m] = c[m], c[1]
                            watch[c[1]].append(k)
                            ws[j] = ws[-1]
                            ws.pop()
                            break
                    else:
                        if value(c[0]) == -1:
                            return k
                        assign(c[0], k)
                        j += 1
            return None

        def bump(v):
            act[v] += inc[0]
            if act[v] > 1e100:
                for u in range(1, n + 1):
                    act[u] *= 1e-100
                inc[0] *= 1e-100
            heapq.heappush(heap, (-act[v], v))

        def analyze(confl):
            learnt, seen = [None], set()
            counter, p, idx = 0, None, len(trail) - 1
            cur = len(lim)
            while True:
                for q in clauses[confl]:
                    if p is not None and q == p:
                        continue
                    v = abs(q)
                    if v not in seen and level[v] > 0:
                        seen.add(v)
                        bump(v)
                        if level[v] == cur:
                            counter += 1
                        else:
                            learnt.append(q)
                while abs(trail[idx]) not in seen:
                    idx -= 1
                p = trail[idx]
                idx -= 1
                counter -= 1
                if counter == 0:
                    break
                confl = reason[abs(p)]
            learnt[0] = -p
            if len(learnt) == 1:
                back = 0
            else:
                k = max(range(1, len(learnt)), key=lambda i: level[abs(learnt[i])])
                learnt[1], learnt[k] = learnt[k], learnt[1]
                back = level[abs(learnt[1])]
            inc[0] /= 0.95
            return learnt, back

        def cancel(lv):
            if len(lim) > lv:
                for l in trail[lim[lv]:]:
                    v = abs(l)
                    phase[v] = val[v]
                    val[v] = 0
                    reason[v] = None
                    heapq.heappush(heap, (-act[v], v))
                del trail[lim[lv]:]
                del lim[lv:]
                qhead[0] = min(qhead[0], len(trail))

        for u in self.units:
            if value(u) == -1:
                return None
            if value(u) == 0:
                assign(u, None)
        if propagate() is not None:
            return None
        conflicts, restart_at = 0, 100
        while True:
            confl = propagate()
            if confl is not None:
                conflicts += 1
                if conflicts > budget:
                    raise RuntimeError("layer search gave up (too many conflicts)")
                if not lim:
                    return None
                learnt, back = analyze(confl)
                cancel(back)
                if len(learnt) == 1:
                    assign(learnt[0], None)
                else:
                    assign(learnt[0], self._attach(learnt))
                continue
            if conflicts >= restart_at:
                restart_at = int(conflicts * 1.5) + 100
                cancel(0)
                continue
            v = 0
            while heap:
                _, u = heapq.heappop(heap)
                if val[u] == 0:
                    v = u
                    break
            if v == 0:
                return [None] + [x == 1 for x in val[1:]]
            lim.append(len(trail))
            assign(v if phase[v] == 1 else -v, None)


# ------------------------------------------------------------- geometry
def interior_point(P):
    """A point strictly inside polygon P (CCW), from its best ear."""
    from fold3d import triangulate
    try:
        tris = triangulate(P)
    except ValueError:            # a region touching itself at a vertex: probe beside each edge
        best, bd = P.mean(0), -1.0
        for k in range(len(P)):
            a, b = P[k], P[(k + 1) % len(P)]
            d = b - a
            L = np.linalg.norm(d)
            if L < 1e-9:
                continue
            for frac in (0.5, 0.25, 0.75):
                for off in (1e-2, 1e-3, 1e-4):
                    c = a + frac * d + off * np.array([-d[1], d[0]]) / L
                    if points_in_polygon(c[None], P)[0]:
                        dist = min(seg_dist(c, P[m], P[(m + 1) % len(P)]) for m in range(len(P)))
                        if dist > bd:
                            best, bd = c, dist
        return best
    def area2(t):
        (ax, ay), (bx, by), (cx, cy) = P[t[0]], P[t[1]], P[t[2]]
        return abs((bx - ax) * (cy - ay) - (by - ay) * (cx - ax))
    best = max(tris, key=area2)
    return P[list(best)].mean(0)


def seg_dist(c, a, b):
    d = b - a
    t = np.clip((c - a) @ d / (d @ d + 1e-30), 0, 1)
    return float(np.linalg.norm(a + t * d - c))


def points_in_polygon(pts, poly):
    x, y = pts[:, 0], pts[:, 1]
    inside = np.zeros(len(pts), bool)
    n = len(poly)
    for k in range(n):
        (x1, y1), (x2, y2) = poly[k], poly[(k + 1) % n]
        cond = (y1 > y) != (y2 > y)
        with np.errstate(divide="ignore", invalid="ignore"):
            xc = x1 + (y - y1) * (x2 - x1) / (y2 - y1)
        inside ^= cond & (x < xc)
    return inside


def snap_lines(segs, atol=1e-7, ctol=2e-6):
    """Creases that fold onto the same line land there only up to rounding;
    put them exactly on one shared line, so the folded arrangement has no
    slivers (thin false regions between almost identical lines)."""
    P = np.array([s[0] for s in segs])
    Q = np.array([s[1] for s in segs])
    D = Q - P
    th = np.arctan2(D[:, 1], D[:, 0]) % math.pi
    th[th > math.pi - atol] -= math.pi
    order = np.argsort(th)
    groups, cur = [], [order[0]]
    for a, b in zip(order, order[1:]):
        if th[b] - th[a] < atol:
            cur.append(b)
        else:
            groups.append(cur)
            cur = [b]
    groups.append(cur)
    outP, outQ = P.copy(), Q.copy()
    for grp in groups:
        t = th[grp].mean()
        n = np.array([-math.sin(t), math.cos(t)])
        c = P[grp] @ n
        o = np.argsort(c)
        sub = [grp[o[0]]]
        for a, b in zip(o, o[1:]):
            if c[b] - c[a] < ctol:
                sub.append(grp[b])
            else:
                lines_snap(sub, n, P, Q, outP, outQ)
                sub = [grp[b]]
        lines_snap(sub, n, P, Q, outP, outQ)
    return list(zip(outP, outQ))


def lines_snap(sub, n, P, Q, outP, outQ):
    c = np.concatenate([P[sub] @ n, Q[sub] @ n]).mean()
    outP[sub] = P[sub] - ((P[sub] @ n) - c)[:, None] * n
    outQ[sub] = Q[sub] - ((Q[sub] @ n) - c)[:, None] * n


# ---------------------------------------------------------------- solver
def solve_layers(g, faces, inner, T, max_rounds=60, budget=200_000):
    """Returns a dict: ok (bool or None if undecided), message, cells, etc."""
    inner = [f for f in inner if f in T]
    flip = {f: (1 if np.linalg.det(T[f][:2, :2]) > 0 else -1) for f in inner}
    poly = {}
    for f in inner:
        P = np.array([g.pts[v] for v in faces[f]])
        poly[f] = (T[f][:2, :2] @ P.T).T + T[f][:2, 2]

    # one folded segment per edge of the crease pattern
    face_of_edge = defaultdict(list)
    for f in inner:
        loop = faces[f]
        for a, b in zip(loop, loop[1:] + loop[:1]):
            face_of_edge[(min(a, b), max(a, b))].append(f)
    segs, info = [], []
    for e, fs in face_of_edge.items():
        f = fs[0]
        M = T[f]
        p = M[:2, :2] @ np.array(g.pts[e[0]]) + M[:2, 2]
        q = M[:2, :2] @ np.array(g.pts[e[1]]) + M[:2, 2]
        segs.append((p, q))
        mv = g.edges.get(e, BOUNDARY)
        info.append((e, mv, tuple(fs)))
    segs = snap_lines(segs)
    arr = vc.arrangement([(tuple(p), tuple(q), 0) for p, q in segs], track=True)
    # the panels' outlines, on the snapped arrangement's own vertices
    for f in inner:
        poly[f] = np.array([arr.pts[arr.vertex(tuple(q))] for q in poly[f]])
    loops, face_of, area = vc.faces_of(arr)
    cells = [k for k, a in enumerate(area) if a > 1e-7]
    cpts = np.array([interior_point(np.array([arr.pts[v] for v in loops[c]])) for c in cells])
    cell_index = {c: k for k, c in enumerate(cells)}
    members = [[] for _ in cells]
    for f in inner:
        P = poly[f]
        lo, hi = P.min(0) - 1e-9, P.max(0) + 1e-9
        cand = np.nonzero((cpts >= lo).all(1) & (cpts <= hi).all(1))[0]
        if len(cand):
            hit = cand[points_in_polygon(cpts[cand], P)]
            for k in hit:
                members[k].append(f)
    members = [sorted(m) for m in members]
    depth = max(len(m) for m in members)

    # variables: overlapping pairs
    var = {}
    for m in members:
        for a, b in itertools.combinations(m, 2):
            if (a, b) not in var:
                var[(a, b)] = len(var) + 1

    def above(a, b):
        """literal for 'a is above b'"""
        return var[(a, b)] if a < b else -var[(b, a)]

    sat = SAT(len(var))
    problems = []
    # creases: fixed order
    for e, mv, fs in info:
        if mv in (1, -1) and len(fs) == 2:
            f, h = fs
            if (min(f, h), max(f, h)) not in var:
                problems.append(f"panels {f} and {h} share a crease but don't overlap when folded")
                continue
            h_above = (mv == -1) == (flip[f] == 1)
            sat.add([above(h, f) if h_above else above(f, h)])
    # taco-tortilla and taco-taco, along every piece of the folded crease lines
    n_tt = n_taco = 0
    seen_taco = set()
    for key, srcs in arr.src.items():
        i, j = key
        c1, c2 = face_of.get((i, j)), face_of.get((j, i))
        S1 = set(members[cell_index[c1]]) if c1 in cell_index else set()
        S2 = set(members[cell_index[c2]]) if c2 in cell_index else set()
        tacos = []
        for s in srcs:
            e, mv, fs = info[s]
            if mv not in (1, -1) or len(fs) != 2:
                continue
            f, h = fs
            side = 1 if (f in S1 and h in S1) else 2 if (f in S2 and h in S2) else 0
            if side == 0:
                problems.append(f"a crease whose two panels are not on the same side when folded: panels {f}, {h} at {arr.pts[i]}-{arr.pts[j]}, regions {sorted(S1)} / {sorted(S2)}")
                continue
            tacos.append((f, h, side))
            for t in (S1 & S2) - {f, h}:
                sat.add([-above(t, f), above(t, h)])
                sat.add([above(t, f), -above(t, h)])
                n_tt += 1
        for (a, b, s1), (c, d, s2) in itertools.combinations(tacos, 2):
            if s1 != s2 or len({a, b, c, d}) < 4:
                continue
            k = tuple(sorted([tuple(sorted((a, b))), tuple(sorted((c, d)))]))
            if k in seen_taco:
                continue
            seen_taco.add(k)
            lits = [above(c, a), above(c, b), above(d, a), above(d, b)]
            # forbid odd parity (c or d between a and b, but not both)
            for signs in itertools.product((1, -1), repeat=4):
                if sum(1 for s in signs if s < 0) % 2 == 1:
                    sat.add([-s * l for s, l in zip(signs, lits)])
            n_taco += 1

    triples = set()

    def add_triple(t):
        if t in triples:
            return
        triples.add(t)
        a, b, c = t
        sat.add([-above(a, b), -above(b, c), -above(c, a)])
        sat.add([-above(b, a), -above(c, b), -above(a, c)])

    # transitivity: all triples up front when that's small, else lazily
    total = sum(len(m) * (len(m) - 1) * (len(m) - 2) // 6 for m in members)
    if total < 400_000:
        for m in members:
            for t in itertools.combinations(m, 3):
                add_triple(t)
    result = dict(cells=cells, loops=loops, arr=arr, face_of=face_of, members=members, poly=poly, flip=flip,
                  depth=depth, pairs=len(var), taco_tortilla=n_tt, taco_taco=n_taco)
    if problems:
        result.update(ok=None, message="undecided, folded geometry too degenerate: " + problems[0])
        return result
    for rnd in range(max_rounds):
        try:
            sol = sat.solve(budget)
        except RuntimeError as e:
            result.update(ok=None, message=str(e))
            return result
        if sol is None:
            result.update(ok=False, message="no stacking order exists: the folded sheet would pass through itself")
            return result

        def is_above(a, b):
            l = above(a, b)
            return sol[l] if l > 0 else not sol[-l]

        new = 0
        orders = []
        for m in members:
            # rank by number of panels below; a stack has ranks 0..n-1
            score = {a: sum(is_above(a, b) for b in m if b != a) for a in m}
            if sorted(score.values()) != list(range(len(m))):
                for t in itertools.combinations(m, 3):
                    a, b, c = t
                    if is_above(a, b) == is_above(b, c) == is_above(c, a):
                        if t not in triples:
                            add_triple(t)
                            new += 1
                orders.append(None)
            else:
                orders.append(sorted(m, key=lambda a: score[a]))     # bottom first
        if not new:
            result.update(ok=True, message="a stacking order exists", orders=orders,
                          triples=len(triples), rounds=rnd + 1)
            return result
    result.update(ok=None, message="layer search did not settle")
    return result


# ------------------------------------------------------------ 3D stack
class StackMesh:
    """Triangles and lines in the form tools/render3d.render expects."""


def stack_mesh(res, dz=0.4):
    """The folded sheet in 3D, from a solved layer order (res["ok"] True):
    every folded region is a stack, and each panel in it lies at its place in
    that stack, dz apart. (Panels can't each get one height: in twists the
    pleats overlap in a cycle, like the blades of a camera iris.) Panels keep
    their side: a panel folded over shows its back from above.
    Returns (X, mesh)."""
    from verify_creases import BOUNDARY
    arr, loops, cells, members, orders, flip = (res[k] for k in ("arr", "loops", "cells", "members", "orders", "flip"))
    X, tris, draw = [], [], []
    height = {}
    sides = defaultdict(list)
    for k, c in enumerate(cells):
        loop = list(loops[c])
        P = np.array([arr.pts[v] for v in loop])
        area = 0.5 * float(np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]))
        if area < 0:
            loop, P = loop[::-1], P[::-1]
        from fold3d import triangulate
        tri = triangulate(P)
        for i in range(len(loop)):
            u, v = loop[i], loop[(i + 1) % len(loop)]
            sides[(min(u, v), max(u, v))].append(k)
        for h, f in enumerate(orders[k]):
            height[(k, f)] = h
            base = len(X)
            X += [(p[0], p[1], h * dz) for p in P]
            for a, b, c3 in tri:
                tris.append((base + a, base + b, base + c3) if flip[f] == 1 else (base + a, base + c3, base + b))
    # lines: a panel's outline, at that panel's height, wherever the panel
    # stops (the region on the other side doesn't hold it)
    index = {}

    def vert(p, z):
        key = (round(p[0], 6), round(p[1], 6), round(z, 6))
        if key not in index:
            index[key] = len(X)
            X.append((p[0], p[1], z))
        return index[key]
    for (u, v), ks in sides.items():
        pu, pv = arr.pts[u], arr.pts[v]
        for k in ks:
            other = [o for o in ks if o != k]
            for f in orders[k]:
                if other and f in members[other[0]]:
                    continue
                z = height[(k, f)] * dz
                draw.append((vert(pu, z), vert(pv, z), BOUNDARY if not other else 1))
    m = StackMesh()
    m.tris = np.array(tris)
    m.draw_edges = draw
    m.n = len(X)
    return np.array(X, float), m


# ---------------------------------------------------------------- drawing
def draw_folded(res, ax, view="front", light=False, lw=0.5):
    """Draw the folded sheet: front (from the top of the folded stack), back,
    or light=True for a backlit view (darker = more layers)."""
    from matplotlib.patches import Polygon
    arr, loops, cells, members, orders, flip = (res[k] for k in ("arr", "loops", "cells", "members", "orders", "flip"))
    depth = res["depth"]
    for k, c in enumerate(cells):
        P = np.array([arr.pts[v] for v in loops[c]])
        if light:
            grey = 1 - 0.78 * len(members[k]) / depth
        else:
            stack = orders[k]
            top = stack[-1] if view == "front" else stack[0]
            printed = (flip[top] == 1) == (view == "front")
            grey = 0.97 if printed else 0.62
        ax.add_patch(Polygon(P if view == "front" or light else P * [-1, 1], closed=True,
                             facecolor=str(grey), edgecolor=str(grey), linewidth=0.3))
    # lines: where the visible panel changes (or, backlit, every edge)
    from matplotlib.collections import LineCollection
    segs = []
    vis = {}
    if not light:
        for k, c in enumerate(cells):
            stack = orders[k]
            vis[c] = stack[-1] if view == "front" else stack[0]
    face_of = res["face_of"]
    for (i, j) in arr.edges:
        a, b = np.array(arr.pts[i]), np.array(arr.pts[j])
        if light:
            segs.append([a, b])
            continue
        if vis.get(face_of.get((i, j))) != vis.get(face_of.get((j, i))):
            segs.append([a, b])
    segs = np.array(segs)
    if not (view == "front" or light) and len(segs):
        segs = segs * [-1, 1]
    ax.add_collection(LineCollection(segs, colors="black", linewidths=lw if not light else lw * 0.5))
    ax.set_aspect("equal")
    ax.autoscale_view()
    ax.axis("off")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("scad")
    ap.add_argument("-D", dest="defines", action="append", default=[])
    ap.add_argument("--png")
    ap.add_argument("--budget", type=int, default=200_000, help="give up after this many conflicts")
    args = ap.parse_args()
    sheet, creases, holes = vc.run_openscad(args.scad, args.defines)
    g = vc.build_graph(sheet, creases)
    faces, inner, T, worst, unreached = vc.fold(g, sheet.get("cutouts", []))
    import time
    t = time.time()
    res = solve_layers(g, faces, inner, T, budget=args.budget)
    print(f"{args.scad}: {len(inner)} panels, {len(res['cells'])} folded regions, up to {res['depth']} layers,"
          f" {res['pairs']} overlapping pairs, {res['taco_tortilla']} taco-tortilla, {res['taco_taco']} taco-taco")
    print(f"  {res['message']}  ({time.time() - t:.1f} s"
          + (f", {res['triples']} transitivity triples, {res['rounds']} rounds)" if res.get("ok") else ")"))
    if args.png and res.get("ok"):
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, axs = plt.subplots(1, 3, figsize=(15, 5.4))
        draw_folded(res, axs[0], "front")
        draw_folded(res, axs[1], "back")
        draw_folded(res, axs[2], light=True)
        for a, t in zip(axs, ("front", "back", "against the light")):
            a.set_title(t)
        fig.tight_layout()
        fig.savefig(args.png, dpi=110)
    sys.exit(0 if res.get("ok") else 1)


if __name__ == "__main__":
    main()
