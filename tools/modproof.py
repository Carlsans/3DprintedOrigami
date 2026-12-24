#!/usr/bin/env python3
"""Can a modular model be put together, last piece included, and does it hold?

The last piece is the hard one: every neighbour is already there and no finger
reaches inside. It is laid over its place, turned, pressed down and twisted, by
fingers on the outside of its middle only. Then the fingers let go.

Holding is measured without any friction, so what holds is the shape alone: one
other piece is held, this one is pulled straight out, and twisted back out.

  modproof.py tetrahedron --set tooth=1
"""
import argparse, json, sys, time

import numpy as np

import modshapes as sh
import modsim as ms

LIMIT = 2.5                                                                # %: PETG bends for good above this
TWIST = "../modular/twist-tiles/twisttiles.scad"


class Last:
    """A model whose piece 0 comes last."""

    def __init__(self, solid, L, scad, defines, mu, log=print):
        self.t0, self.log = time.time(), log
        self.M = M = sh.crossing(solid, L, scad, defines)
        self.s = ms.Sim(M, mu=mu, drag=1e-7)
        self.mu, at = mu, M.place
        self.f, self.P = M.pieces[0], sh.polygon(len(at.F[0]), L)
        self.N, self.C, self.at = at.N[0], at.C[0], at
        self.mid = M.at[0] + np.flatnonzero(np.linalg.norm(self.f.V, axis=1) < 11)
        far = max(range(1, len(at.F)), key=lambda k: np.linalg.norm(at.C[k] - at.C[0]))
        patch = lambda k: M.at[k] + np.flatnonzero(np.linalg.norm(M.pieces[k].V, axis=1) < 9)
        self.others = np.concatenate([patch(k) for k in range(1, len(at.F))])
        self.far = patch(far)
        self.frames = []

    def say(self, *a):
        self.log(f"{time.time() - self.t0:5.0f}s", *a, flush=True)

    def pose(self, turn, lift, who=None):
        c, k = np.cos(-np.radians(turn)), np.sin(-np.radians(turn))
        q = self.f.V if who is None else self.f.V[who - self.M.at[0]]
        return self.at.lay(0, q @ np.array([[c, k], [-k, c]]), self.P) + lift * self.N

    def fingers(self, X):
        """Force out of the face (N) and twist about it (N mm) of the fingers."""
        F = self.s.pull[self.mid] * (self.s.goal[self.mid] - X[self.mid]) * ms.PETG["E"]
        return float(F.sum(0) @ self.N), float(np.cross(X[self.mid] - self.C, F).sum(0) @ self.N), float(np.linalg.norm(F.sum(0)))

    def bend(self, X):
        return 100 * float(np.percentile(self.s.strain(X), 99.8))

    def path(self, way, past=3.0, press=0.3):
        """The hand's way: the one with the least in the way for stiff pieces, in steps of
        1 degree or 0.5 mm, then a little past home, pressing lightly."""
        q = [(a, z) for a, z, _ in way]                                    # from high up to home
        out = [q[0]]
        for a, z in q:
            if abs(a - out[-1][0]) >= 1 or abs(z - out[-1][1]) >= 0.5:
                out.append((a, z))
        out = [(a, z if z > 0.5 else -press) for a, z in out]
        return out + [(-past * (k + 1) / 3, -press) for k in range(3)]

    def put_in(self, way):
        s, M = self.s, self.M
        path = self.path(way)
        turn = max(a for a, z in path)
        X = M.X.copy()
        X[M.of(0)] = self.pose(*path[0])
        s.t = M.t
        assert s.least(X) > M.t, "the last piece can't even be laid over its place"
        s.pull[:] = 0
        s.pull[self.others], s.goal[self.others] = 0.01, X[self.others]
        s.pull[self.mid] = 0.01
        push = twist = bend = 0.0
        self.frames = [X]
        for a, z in path[1:]:
            s.goal[self.mid] = self.pose(a, z, self.mid)
            X = s.step(X, iters=40, tol=1e-3, lag=1)
            _, t, f = self.fingers(X)
            push, bend = max(push, f), max(bend, self.bend(X))
            if a >= 0:                                                     # past home the hand only leans on the stop
                twist = max(twist, abs(t))
            self.frames.append(X)
        s.pull[:] = 0
        s.mu = 0.0                                                         # nothing rubs from here on
        X = s.rest(X, steps=12, tol=.01, iters=40)
        self.frames.append(X)
        a = sh.seams(M, X, M.X)
        r = dict(turn=turn, friction=self.mu, push=push, twist=twist, strain=bend, seams=float(a.max()), mean=float(a.mean()),
                 left=self.bend(X), settled=bool(s.settled), home=bool(a.max() < 0.5))
        self.say(f"in: push {push:.1f} N, twist {twist:.0f} N mm, bending {bend:.1f} %; let go without friction: seams up to {a.max():.2f} mm -> {'HOME' if r['home'] else 'not home'}")
        return X, r

    def take_out(self, X, how, mu=0.0, most=None):
        """Largest force (N) or twist (N mm) before the piece gives way."""
        s, M = self.s, self.M
        s.mu = mu
        s.pull[:] = 0
        s.pull[self.far], s.goal[self.far] = 0.01, X[self.far]
        s.pull[self.mid] = 0.01
        start, best, where, bend, film, curve = X[self.mid], 0.0, 0.0, 0.0, [X], []
        safe = 0.0
        c = start.mean(0)
        n = most or 30
        for k in range(n):
            q = (k + 1) * (0.3 if how == "pull" else 0.75)
            if how == "pull":
                goal = start + q * self.N
            else:
                w = np.radians(q)                                          # back the way it came
                d = start - c
                goal = c + d * np.cos(w) + np.cross(self.N, d) * np.sin(w) * self.back + np.outer(d @ self.N, self.N) * (1 - np.cos(w))
            s.goal[self.mid] = goal
            X = s.step(X, iters=40, tol=1e-3, lag=1)
            F = abs(self.fingers(X)[0 if how == "pull" else 1])
            film.append(X)
            curve.append(round(float(F), 2))
            bend = max(bend, self.bend(X))
            if bend < LIMIT:
                safe = max(safe, F)
            if F > best:
                best, where = F, q
            elif F < 0.3 * best and k > 6:
                break
        s.pull[:] = 0
        self.say(f"{how} out, friction {mu:g}: {best:.1f} {'N' if how == 'pull' else 'N mm'} ({safe:.1f} before it bends for good) at {where:.1f} {'mm' if how == 'pull' else 'deg'}, bending {bend:.1f} %")
        return film, {"most": best, "at": where, "strain": bend, "safe": safe, "curve": curve}

    @property
    def back(self):
        """Sense in space of a growing turn."""
        a, b = self.pose(0, 0, self.mid), self.pose(5, 0, self.mid)
        return float(np.sign((np.cross(a - self.C, b - self.C) @ self.N).sum()))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("solid")
    ap.add_argument("--edge", type=float, default=60)
    ap.add_argument("--mu", type=float, default=0.2)
    ap.add_argument("--scad", default=TWIST)
    ap.add_argument("--set", nargs="*", default=[], help="sizes for the drawing, such as tooth=1")
    ap.add_argument("--out", help="where to write the result (.json) and the shapes (.npz)")
    a = ap.parse_args()
    name = " ".join([a.solid, *a.set])
    L = Last(a.solid, a.edge, a.scad, a.set, a.mu, log=lambda *x, **k: print(f"[{name}]", *x, **k))
    W = sh.WayIn(a.solid, a.edge, a.scad, a.set, turns=np.arange(-6, 61, 1.0))
    least, _ = W.best()
    W.way[:, W.lifts < 0.6] *= 0.01                                        # the tooth is meant to be in the way
    above, way = W.best()
    L.say(f"stiff pieces: {above:.1f} mm in the way coming in, {least:.1f} mm at the tooth")
    X, r = L.put_in(way)
    r.update(in_the_way=above, tooth=least)
    res = dict(solid=a.solid, edge=a.edge, sizes=a.set, last=r)
    film = L.frames
    save = lambda: (json.dump(res, open(a.out + ".json", "w"), indent=1), np.savez_compressed(a.out + ".npz", frames=np.array(film, np.float32), X0=L.M.X, part=L.M.part, tris=L.M.tris)) if a.out else None
    save()
    if r["home"]:
        for how in ("twist", "pull"):
            out, res[how] = L.take_out(X, how)
            film = film + out
            save()


if __name__ == "__main__":
    main()
