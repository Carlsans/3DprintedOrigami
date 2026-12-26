#!/usr/bin/env python3
"""How rough may a hand be with two or three units before they come apart?

One unit is held in the middle. The other is pushed on a corner, any corner, any way, let go,
and pushed again, 6 times. No friction, so only the shape holds. The same pushes for every drawing
that goes by the same number (--seed). Each force is a run of its own: they can go side by side.

  modshake.py fold12 --have 1 --newton 2 --set bite=1.3
"""
import argparse, json, os, time

import numpy as np

import modproof as mp
import modshapes as sh


def shake(L, levels, seed=1, times=6, mu=0.0, log=print, start=None):
    s, M, rng = L.s, L.M, np.random.default_rng(seed)
    s.pull[:], s.mu = 0, mu
    X = s.rest(M.X if start is None else start, steps=6, tol=.01, iters=40)
    s.pull[L.others], s.goal[L.others] = 0.01, X[L.others]
    film, worst, t0 = [X], 0.0, time.time()
    for level in levels:
        for k in range(times):
            who = M.at[0] + mp.outermost(M.pieces[0].V, L.P[rng.integers(len(L.P))])
            d = rng.normal(size=3)
            d /= np.linalg.norm(d)
            for f in (0.5, 1):
                s.load[who] = f * level * d / len(who)
                X = s.step(X, iters=40, tol=1e-3)
            under = float(sh.seams(M, X, M.X).max())
            s.load[:] = 0
            X = s.rest(X, steps=3, tol=.05, iters=40)
            gap = float(sh.seams(M, X, M.X).max())
            film.append(X)
            worst = max(worst, gap)
            if gap > 4:                                                    # a hook is out of its slit: it stays open
                log(f"{time.time() - t0:5.0f}s comes apart at {level:g} N, push {k + 1}: {under:.1f} mm open, let go {gap:.1f} mm")
                return film, dict(apart=level, push=k + 1, gap=gap)
        log(f"{time.time() - t0:5.0f}s {level:g} N, {times} times: holds; at most {worst:.2f} mm open afterwards", flush=True)
    return film, dict(apart=None, gap=worst)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("solid")
    ap.add_argument("--have", type=int, default=1, help="how many units the shaken one is joined to")
    ap.add_argument("--set", nargs="*", default=[])
    ap.add_argument("--scad", default=mp.FOLD)
    ap.add_argument("--edge", type=float, default=60)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--newton", type=float, nargs="+", default=[2])
    ap.add_argument("--mu", type=float, default=0.0)
    ap.add_argument("--start", help="a result of modproof.py: the units as they really went together, not in their exact places")
    ap.add_argument("--out")
    a = ap.parse_args()
    name = " ".join([a.solid, str(a.have + 1), *a.set, f"push {a.seed}"])
    say = lambda *x, **k: print(f"[{name}]", *x, **k)
    L = mp.Last(a.solid, a.edge, a.scad, a.set, a.mu, have=a.have, spring=0, log=say)
    start = None
    if a.start:
        with open(a.start + ".json") as f:
            r = json.load(f)
        assert r["sizes"] == a.set and r["edge"] == a.edge and r["solid"] == a.solid, "that result is of another drawing"
        z = np.load(a.start + ".npz")
        assert np.array_equal(z["tris"], L.M.tris), "that result has other triangles"
        start = z["frames"][r["home_frame"]].astype(float)
        say(f"starts {sh.seams(L.M, start, L.M.X).max():.2f} mm open")
    film, r = shake(L, a.newton, a.seed, mu=a.mu, log=say, start=start)
    if a.out:
        json.dump(dict(solid=a.solid, edge=a.edge, scad=os.path.basename(a.scad), sizes=a.set, have=a.have, seed=a.seed, friction=a.mu, start=a.start and os.path.basename(a.start), shake=r), open(a.out + ".json", "w"), indent=1)
        np.savez_compressed(a.out + ".npz", frames=np.array(film, np.float32), X0=L.M.X, part=L.M.part, tris=L.M.tris)
