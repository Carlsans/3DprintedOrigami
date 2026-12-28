#!/usr/bin/env python3
"""In what order to build a big model from folded units, and a picture of every step.

    python3 tools/modorder.py fold90 OUT            # OUT.json: the steps; OUT-01.png ...: the pictures

The model stands on the hollow opposite the first one, and turning it by a quarter (a fifth) about that axis
brings it back onto itself. Units that such turns bring onto each other go in together, as one step. Searched
for: an order of steps in which a steeply folded unit never catches with both its halves, no unit goes in
without a neighbour, few catch with three or four sides, and which works its way down from the top. The last
step is the ring round the last hollow."""
import json, math, sys
from types import SimpleNamespace

import numpy as np

import modshapes as sh

BEAM = 4000


class Order:
    def __init__(self, name, L=50.0):
        self.W = W = sh.Wings(name, L)
        n = len(W.F)
        self.fold = [round(180 - abs(W.fold(k)), 1) for k in range(n)]
        self.steep = [f < max(self.fold) - 1 for f in self.fold]
        self.near = [W.around(k) for k in range(n)]
        base = sorted({f[i] for f in W.F for i in (0, 2)})
        deg = {v: sum(v in (f[0], f[2]) for f in W.F) for v in base}
        o = W.V[base].mean(0)
        self.V, self.C = W.V - o, np.array(W.C) - o
        self.deg, self.base = deg, base
        # stand it on the hollow with the fewest units; no steep ones there
        flat = [v for v in base if not any(self.steep[k] for k, f in enumerate(W.F) if v in (f[0], f[2]))]
        self.top = min(flat, key=lambda v: deg[v])
        self.n = deg[self.top]
        z = sh.unit(self.V[self.top])
        x = sh.unit(np.cross(z, [0.31, 0.95, 0.05])); x = sh.unit(self.C[next(k for k, f in enumerate(W.F) if self.top in (f[0], f[2]))] @ np.outer(x, x) + self.C[next(k for k, f in enumerate(W.F) if self.top in (f[0], f[2]))] @ np.outer(np.cross(z, x), np.cross(z, x)))
        self.R = np.array([x, np.cross(z, x), z]).T
        self.V, self.C = self.V @ self.R, self.C @ self.R
        self.orbits, left = [], set(range(n))
        t = 2 * math.pi / self.n
        while left:
            k = min(left)
            o = []
            for i in range(self.n):
                c, s = math.cos(i * t), math.sin(i * t)
                p = self.C[k] @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]])
                o.append(int(np.argmin(np.linalg.norm(self.C - p, axis=1))))
                assert np.linalg.norm(self.C[o[-1]] - p) < 1e-6
            assert len(set(o)) == self.n
            self.orbits.append(o); left -= set(o)
        self.z = [float(self.C[o[0]][2]) for o in self.orbits]

    def sides(self, k, done):
        return [i for i in range(4) if self.near[k][i] in done]

    def put(self, o, done):
        """What the units of orbit o catch with, one after the other; None if it can't be done."""
        done, out = set(done), []
        for k in self.orbits[o]:
            s = self.sides(k, done)
            both = len({i // 2 for i in s}) > 1
            if (not s and done) or (self.steep[k] and both):
                return None
            out.append((len(s), both)); done.add(k)
        return out

    def search(self):
        m = len(self.orbits)
        first, last = max(range(m), key=lambda o: self.z[o]), min(range(m), key=lambda o: self.z[o])
        R = max(self.z)
        beam = {frozenset([first]): (0.0, [first])}
        for step in range(m - 1):
            new = {}
            for have, (cost, way) in beam.items():
                done = {k for o in have for k in self.orbits[o]}
                rest = [o for o in range(m) if o not in have and (o != last or step == m - 2)]
                high = max(self.z[o] for o in rest) if rest else 0
                for o in rest:
                    w = self.put(o, done)
                    if w is None:
                        continue
                    c = cost + sum({0: 0, 1: 1, 2: 0, 3: 1.5, 4: 6}[s] + 0.5 * b for s, b in w) / self.n + 14 * (high - self.z[o]) / R / self.n
                    key = have | {o}
                    if key not in new or c < new[key][0]:
                        new[key] = (c, way + [o])
            beam = dict(sorted(new.items(), key=lambda q: q[1][0])[:BEAM])
            if not beam:
                return None
        return min(beam.values())[1]


def plan(name):
    O = Order(name)
    way = O.search()
    assert way, "no order found"
    W, done, out = O.W, set(), []
    tri = {}
    for k, f in enumerate(W.F):
        for t in (f[1], f[3]):
            tri.setdefault(t, set()).add(k)
    turned = next((i for i, o in enumerate(way) if O.z[o] < -0.12 * max(O.z) and all(O.z[q] < 0.12 * max(O.z) for q in way[i:])), len(way))
    for i, o in enumerate(way):
        caught = O.put(o, done)
        before = sum(t <= done for t in tri.values())
        done |= set(O.orbits[o])
        out.append(dict(units=O.orbits[o], fold=O.fold[O.orbits[o][0]], steep=O.steep[O.orbits[o][0]], sides=[s for s, _ in caught], both=[bool(b) for _, b in caught], points=sum(t <= done for t in tri.values()), new=sum(t <= done for t in tri.values()) - before,
                        hollows=sum(all(k in done for k, f in enumerate(W.F) if v in (f[0], f[2])) for v in O.base), height=O.z[o]))
    return O, dict(name=name, n=O.n, units=len(W.F), folds={str(a): O.fold.count(a) for a in sorted(set(O.fold), reverse=True)}, across=float(2 * np.linalg.norm(O.V, axis=1).max()), turned=turned, steps=out,
                   hollows={str(v): O.V[v].round(3).tolist() for v in O.base}, degree={str(v): O.deg[v] for v in O.base}, lines=[[f[0], f[2]] for f in W.F])


def pictures(O, P, out, size=(640, 560)):
    from PIL import Image
    import fold3d, foldsim, modproof, render3d
    d = "fit=-0.08 neck=3.5 lead=1.2 deep=[2.5,4] spare=[.5,1] spread=11 turn=21 ends=12 shift=-0.5".split()
    M = sh.crossing(P["name"], 50.0, modproof.FOLD, d, h=7)
    o = M.place.V[O.base].mean(0)
    X = (M.X - o) @ O.R
    T = np.concatenate([p.T + M.at[k] for k, p in enumerate(M.pieces)])
    part = np.concatenate([[k] * len(p.T) for k, p in enumerate(M.pieces)])
    e = np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1)
    e, k = np.unique(e, axis=0, return_counts=True)
    e = e[k == 1]
    owner = np.zeros(len(X), int)
    owner[T.ravel()] = np.repeat(part, 3)
    r, steep, done = np.linalg.norm(X, axis=1).max(), np.array(O.steep), set()
    for i, s in enumerate(P["steps"]):
        new = set(s["units"]); done |= new
        Y = X * (1, -1, -1) if i >= P["turned"] else X
        show, isnew = np.isin(part, list(done)), np.isin(part, list(new))
        col = np.where(steep[part][:, None], (.47, .60, .75), (.68, .79, .90))
        col = np.where(isnew[:, None], (.86, .27, .20) if s["steep"] else (.96, .58, .20), col)[show]
        view = SimpleNamespace(tris=T[show], draw_edges=[(a, b, fold3d.BOUNDARY) for a, b in e.tolist() if owner[a] in done])
        up = s["height"] * (-1 if i >= P["turned"] else 1) / max(q["height"] for q in P["steps"])
        Image.fromarray(np.asarray(render3d.render(Y, view, az=-62, el=72 if up > 0.45 else 52, size=size, ss=2, fit=0.97 * r * foldsim.SPHERE, colors=col, crease_px=1, edge_px=1.3), np.uint8)).save(f"{out}-{i + 1:02d}.png", optimize=True)


if __name__ == "__main__":
    O, P = plan(sys.argv[1])
    json.dump(P, open(sys.argv[2] + ".json", "w"), default=lambda v: v.item())
    print(P["name"], P["units"], "units, turned over before step", P["turned"] + 1, "of", len(P["steps"]))
    for i, s in enumerate(P["steps"]):
        print(f"  {i + 1:2d}. {len(s['units'])} x {s['fold']}{' steep' if s['steep'] else ''}: sides {s['sides']}{' both halves' if any(s['both']) else ''}, {s['points']} points, {s['hollows']} hollows, height {s['height']:.0f}")
    if "--no-pictures" not in sys.argv:
        pictures(O, P, sys.argv[2])
