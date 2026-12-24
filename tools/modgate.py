#!/usr/bin/env python3
"""Does the simulator agree with what was printed? Run this after any change to it.

    python3 tools/modgate.py snap      # printed: goes together well and stays
    python3 tools/modgate.py covered   # printed: the tiles don't line up
    python3 tools/modgate.py pocket    # the joint of the pyramid units: came apart

A whole tetrahedron of the real parts is put together, then one tile is pulled, pushed
and slid with 5 N while another is held, and let go. What counts is how far the ends of
the edges are from where they should be, at rest and after that. The good print must stay
under 1 mm on average pushes and at least twice as true as the bad one.
Each part takes some minutes; --quick only puts the model together.
"""
import argparse
import json
import sys
import time

import numpy as np

import modshapes as sh
import modsim as ms

PRINTS = {"snap": ("../modular/snap-tiles/snaptiles.scad", 50, "goes together and stays"),
          "covered": ("../modular/covered-tiles/coveredtiles.scad", 70, "does not line up")}


def together(kind, say):
    scad, L, _ = PRINTS[kind]
    M = sh.snap("tetrahedron", L, scad)
    s = ms.Sim(M, mu=0.0, drag=1e-7)
    X = s.inflate(M.X, M.t)
    X = s.rest(X, steps=30, tol=5e-3)
    a = sh.seams(M, X, M.X)
    say(f"at rest: edge ends out of place by {a.mean():.2f} mm, at worst {a.max():.2f}; full thickness {s.thick}, settled {s.settled}")
    return M, X, a


def pushed(M, X, how, force, say):
    s = ms.Sim(M, mu=ms.PETG["mu"], drag=1e-7)
    s.el.set(X)
    near = lambda k, c, r: M.at[k] + np.flatnonzero(np.linalg.norm(M.pieces[k].V - c, axis=1) < r)
    at = M.place
    e = sh.unit(at.V[at.F[1][0]] - at.C[1])
    way = {"pull": at.N[1], "push": -at.N[1], "slide": np.cross(at.N[1], e), "slide2": e}[how]
    hold, who = near(0, 0, 8 * M.L / 50), near(1, 0, 8 * M.L / 50)
    s.pull[hold], s.goal[hold] = 0.02, X[hold]
    Y = X
    for k in range(4):
        s.load[who] = (k + 1) / 4 * force * way / len(who)
        Y = s.step(Y, iters=40, tol=1e-3)
    Y = s.rest(Y, steps=6, tol=.02, iters=40)
    under = sh.seams(M, Y, M.X)
    s.load[:] = 0
    Y = s.rest(Y, steps=8, tol=.01, iters=40)
    after = sh.seams(M, Y, M.X)
    say(f"{how} with {force:g} N: up to {under.max():.2f} mm; let go: {after.mean():.2f} mm, at worst {after.max():.2f}")
    return [float(under.max()), float(after.max())]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("part", choices=[*PRINTS, "pocket"])
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--how", default="pull,push,slide,slide2")
    ap.add_argument("--out", help="write the figures here (.json)")
    a = ap.parse_args()
    t0 = time.time()
    say = lambda *x: print(f"[{a.part}] {time.time() - t0:4.0f}s", *x, flush=True)
    if a.part == "pocket":
        sys.exit(0 if ms.pocket(say) else 1)
    M, X, r = together(a.part, say)
    res = dict(part=a.part, printed=PRINTS[a.part][2], rest=float(r.max()), mean=float(r.mean()))
    if not a.quick:
        res["pushes"] = {how: pushed(M, X, how, 5.0, say) for how in a.how.split(",")}
    if a.out:
        json.dump(res, open(a.out, "w"), indent=1)


if __name__ == "__main__":
    main()
