#!/usr/bin/env python3
"""Can a modular model be put together, last piece included, and does it hold?

The last piece is the hard one: every neighbour is already there and no finger
reaches inside. It is laid over its place, turned, pressed down and twisted, by
fingers on the outside of its middle only. Then the fingers let go.

Holding is measured without any friction, so what holds is the shape alone: one
other piece is held, this one is pulled straight out, and twisted back out.

  modproof.py tetrahedron --set petal=4
"""
import argparse, json, sys, time

import numpy as np

import foldlive
import modshapes as sh
import modsim as ms

LIMIT = 2.5                                                                # %: PETG bends for good above this
SOFT, SIDE = 5.0, 5.0                                                      # N/mm, N: how fingers on a flat face give way sideways
PRESS = 8.0                                                                # N: how hard they press at most
HAND = 10.0                                                                # N: what fingers do without effort
TWIST = "../modular/twist-tiles/twisttiles.scad"


def live(s, M, stage):
    """Every step also goes to the live window (tools/foldlive.py), if it is on."""
    foldlive.share.pieces(M.X, M.tris, M.part)
    step = s.step

    def shown(*a, **k):
        X = step(*a, **k)
        foldlive.share.show(X, stage)
        return X
    s.step = shown


class Last:
    """A model whose piece 0 comes last."""

    def __init__(self, solid, L, scad, defines, mu, keys=(0,), key=(), log=print, have=None):
        self.t0, self.log = time.time(), log
        self.M = M = sh.crossing(solid, L, scad, defines, keys=keys, key=key, near=have or True)
        self.s = ms.Sim(M, mu=mu, drag=1e-7)
        live(self.s, M, "the last piece goes in")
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

    def turned(self, X):
        """Degrees the middle of the piece still has to go home."""
        p, q = X[self.mid] - X[self.mid].mean(0), self.pose(0, 0, self.mid) - self.C
        return float(self.back * np.degrees(np.arctan2(np.cross(q, p).sum(0) @ self.N, (q * p).sum())))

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
        grip = s.pull[self.mid].sum() * ms.PETG["E"]                       # N/mm
        aside = np.zeros(3)
        self.frames = [X]
        for i, (a, z) in enumerate(path[1:], 1):
            for again in range(5):                                         # fingers give way sideways, so the piece finds its own middle,
                s.goal[self.mid] = self.pose(a, z, self.mid) + aside       # and never press harder than PRESS
                X = s.step(X, iters=40, tol=1e-3, lag=1)
                n, t, f = self.fingers(X)
                side = np.sqrt(max(f * f - n * n, 0))
                off = X[self.mid].mean(0) - self.pose(a, z, self.mid).mean(0)
                up = off @ self.N
                aside = (off - up * self.N) * (1 - SOFT / grip)
                if abs(n) > PRESS:
                    aside = aside + (up + np.sign(n) * PRESS / grip) * self.N
                if side < SIDE and abs(n) < 1.1 * PRESS:
                    break
            push, bend = max(push, f), max(bend, self.bend(X))
            self.frames.append(X)
            if a >= 0:
                twist = max(twist, abs(t))
            elif i > len(path) - 4 and self.turned(X) < 0.05:                                  # it sits: nobody twists on against the stop
                break
        s.pull[:] = 0
        s.mu = 0.0                                                         # nothing rubs from here on
        X = s.rest(X, steps=12, tol=.01, iters=40)
        self.frames.append(X)
        a = sh.seams(M, X, M.X)
        # fingers can't twist a flat face; they push on two petals across from each other
        grip = twist / (2 * (np.linalg.norm(self.P[0] + self.P[1]) / 2 + 2))
        r = dict(turn=turn, friction=self.mu, push=push, twist=twist, grip=grip, strain=bend, seams=float(a.max()), mean=float(a.mean()),
                 left=self.bend(X), settled=bool(s.settled), home=bool(a.max() < 0.5),
                 by_hand=bool(push <= HAND and grip <= HAND and bend <= LIMIT))
        self.say(f"in: push {push:.1f} N, twist {twist:.0f} N mm ({grip:.1f} N on each of two petals), bending {bend:.1f} %; let go without friction: seams up to {a.max():.2f} mm -> {'HOME' if r['home'] else 'not home'}, {'by hand' if r['by_hand'] else 'TOO HARD by hand'}")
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
            foldlive.share.detail = f"{how} out: {best:.0f}"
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


def whole(solid, L, scad, defines, keys=(), key=(), shake=1.0, seed=1, push=5.0, mu=0.2, log=print, h=3.5, fine=1.0, save=None):
    """The finished model. Every tile is knocked aside at random and must settle back with
    no friction at all; then one tile is pulled, pushed, slid and twisted, and let go."""
    t0 = time.time()
    say = lambda *a: log(f"{time.time() - t0:5.0f}s", *a, flush=True)
    folded = "snap" in scad or "covered" in scad                           # the printed models, for comparison
    M = sh.snap(solid, L, scad, defines) if folded else sh.crossing(solid, L, scad, defines, keys=keys, key=key, h=h, fine=fine)
    s = ms.Sim(M, mu=0.0, drag=1e-7)
    live(s, M, "finished model, knocked and let go")
    at, X, rng = M.place, M.X, np.random.default_rng(seed)
    if folded:
        X = s.rest(s.inflate(X, M.t), steps=20, tol=5e-3)
    res = dict(tiles=len(at.F), points=M.n, shake=shake, push=push)
    frames = [X]
    for k in range(len(at.F)):                                             # a knock: some newtons on a corner patch, any way
        who = M.at[k] + np.flatnonzero(np.linalg.norm(M.pieces[k].V - sh.polygon(len(at.F[k]), L)[rng.integers(len(at.F[k]))], axis=1) < 7)
        d = rng.normal(size=3)
        s.load[who] = shake * d / np.linalg.norm(d) / len(who)
    s.load -= s.load.sum(0) / M.n
    X = s.rest(X, steps=4, tol=.02, iters=40)
    frames.append(X)
    a = sh.seams(M, X, M.X)
    res["knocked"] = float(a.max())
    s.load[:] = 0
    X = s.rest(X, steps=25, tol=.005, iters=40)
    frames.append(X)
    a, d = sh.seams(M, X, M.X), sh.drift(M, X, M.X)
    res.update(seams=float(a.max()), mean=float(a.mean()), drift=float(d.max()), settled=bool(s.settled), left=float(s.left),
               strain=100 * float(np.percentile(s.strain(X), 99.8)), sits=bool(a.max() < 0.5 and d.max() < 0.5))
    say(f"{len(at.F)} tiles knocked with {shake:g} N each: seams up to {res['knocked']:.2f} mm; let go without friction: {a.max():.2f} mm (mean {a.mean():.2f}), "
        f"tiles out of place by {d.max():.2f} mm -> {'TRUE' if res['sits'] else 'not true'}")
    if save:
        save(M, frames, res)
    if not push:
        return M, frames, res
    s.mu, home, res["pushes"] = mu, X, {}
    far = max(range(1, len(at.F)), key=lambda k: np.linalg.norm(at.C[k] - at.C[0]))
    patch = lambda k, r, c=0: M.at[k] + np.flatnonzero(np.linalg.norm(M.pieces[k].V - c, axis=1) < r)
    corner = sh.polygon(len(at.F[0]), L)[0]
    N, side = at.N[0], sh.unit(at.V[at.F[0][0]] - at.C[0])
    s.pull[patch(far, 9)], s.goal[patch(far, 9)] = 0.01, X[patch(far, 9)]
    for how, who, d in (("pull", patch(0, 9), N), ("push", patch(0, 9), -N), ("slide", patch(0, 9), side), ("twist", patch(0, 7, corner), np.cross(N, side)),
                        ("twist back", patch(0, 7, corner), -np.cross(N, side)), ("lift a corner", patch(0, 7, corner), N)):
        s.el.set(home)
        X = home
        for k in range(3):
            s.load[who] = (k + 1) / 3 * push * d / len(who)
            X = s.step(X, iters=40, tol=1e-3)
        X = s.rest(X, steps=5, tol=.02, iters=40)
        under = sh.seams(M, X, M.X).max()
        frames.append(X)
        s.load[:] = 0
        X = s.rest(X, steps=8, tol=.01, iters=40)
        after = sh.seams(M, X, M.X).max()
        frames.append(X)
        res["pushes"][how] = dict(under=float(under), after=float(after), back=bool(after < 1.0))
        say(f"{how} with {push:g} N: up to {under:.2f} mm; let go: {after:.2f} mm -> {'back' if after < 1.0 else 'NOT back'}")
    return M, frames, res


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("solid")
    ap.add_argument("--edge", type=float, default=60)
    ap.add_argument("--mu", type=float, default=0.2)
    ap.add_argument("--E", type=float, help="stiffness of the plastic, MPa")
    ap.add_argument("--scad", default=TWIST)
    ap.add_argument("--set", nargs="*", default=[], help="sizes for the drawing, such as petal=4")
    ap.add_argument("--key", nargs="*", default=[], help="sizes of the key tiles, such as flap=8; the last piece is one")
    ap.add_argument("--keys", default="0", help="which pieces are keys")
    ap.add_argument("--have", type=int, help="how many neighbours are already there; without it: all, the last piece")
    ap.add_argument("--whole", action="store_true", help="the finished model instead of the last piece")
    ap.add_argument("--push", type=float, default=5.0, help="N on one tile of the finished model; 0: none")
    ap.add_argument("--shake", type=float, default=1.0, help="N on every tile, any way")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--fine", type=float, default=1.0, help="size of the smallest triangles, mm")
    ap.add_argument("--tests", default="twist,pull", help="how it is taken out again")
    ap.add_argument("--out", help="where to write the result (.json) and the shapes (.npz)")
    a = ap.parse_args()
    if a.E:
        ms.PETG["E"] = a.E
    name = " ".join([a.solid, *a.set, *(["key", *a.key] if a.key else []), *([f"E={a.E:g}"] if a.E else []), *([f"mu={a.mu:g}"] if a.mu != 0.2 else [])])
    if a.whole:
        def save(M, film, r):
            if a.out:
                json.dump(dict(solid=a.solid, edge=a.edge, sizes=a.set, key=a.key, whole=r), open(a.out + ".json", "w"), indent=1)
                np.savez_compressed(a.out + ".npz", frames=np.array(film, np.float32), X0=M.X, part=M.part, tris=M.tris)
        save(*whole(a.solid, a.edge, a.scad, a.set, [int(k) for k in a.keys.split(",")] if a.key else (), a.key, a.shake, a.seed, a.push,
                           log=lambda *x, **k: print(f"[{name}]", *x, **k), fine=a.fine, h=3.5 * a.fine, save=save))
        return
    L = Last(a.solid, a.edge, a.scad, a.set, a.mu, [int(k) for k in a.keys.split(",")], a.key, log=lambda *x, **k: print(f"[{name}]", *x, **k), have=a.have)
    W = sh.WayIn(a.solid, a.edge, a.scad, a.set, key=a.key, turns=np.arange(-6, 61, 1.0))
    tooth, _ = W.best()
    W.way[:, W.lifts < 0.6] *= 0.01                                        # the teeth are meant to be in the way
    least, _ = W.best()
    _, way = W.roomy()
    L.say(f"stiff pieces: {least:.1f} mm in the way coming in, {tooth:.1f} at the teeth; turned by {max(q[0] for q in way):.0f} degrees")
    X, r = L.put_in(way)
    r.update(in_the_way=least, teeth=tooth)
    res = dict(solid=a.solid, edge=a.edge, sizes=a.set, key=a.key, have=len(L.at.F) - 1, last=r)
    film = L.frames
    res["home_frame"] = len(film) - 1                                      # let go: what comes after is taking it out again
    save = lambda: (json.dump(res, open(a.out + ".json", "w"), indent=1), np.savez_compressed(a.out + ".npz", frames=np.array(film, np.float32), X0=L.M.X, part=L.M.part, tris=L.M.tris)) if a.out else None
    save()
    if r["home"]:
        for how in [t for t in a.tests.split(",") if t]:
            out, res[how] = L.take_out(X, how)
            film = film + out
            save()


if __name__ == "__main__":
    main()
