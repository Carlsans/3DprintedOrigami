#!/usr/bin/env python3
"""Can a modular model be put together, last piece included, and does it hold?

The last piece is the hard one: every neighbour is already there and no finger
reaches inside. It is laid over its place, turned, pressed down and twisted, by
fingers on the outside of its middle only. Then the fingers let go.

Holding is measured without any friction, so what holds is the shape alone: one
other piece is held, this one is pulled straight out, and twisted back out.

  modproof.py tetrahedron --set petal=4
"""
import argparse, json, math, os, sys, time

import numpy as np

import foldlive
import modshapes as sh
import modsim as ms

LIMIT = 2.5                                                                # %: PETG bends for good above this
SOFT, SIDE = 5.0, 5.0                                                      # N/mm, N: how fingers on a flat face give way sideways
PRESS = 8.0                                                                # N: how hard they press at most
TIP = 5.0                                                                  # N: and each of four fingertips on a folded unit
HAND = 10.0                                                                # N: what fingers do without effort
EASE = 7.0                                                                 # N on each hook: where a careful hand stops twisting (--ease)
TWIST = "../modular/twist-tiles/twisttiles.scad"
FOLD = "../modular/fold-units/foldunit.scad"


def creased(s, X, spring=1.0):
    """The creases as they are after folding to X: 1: folded no further than that, so they want
    to spring open with all they have; 0: worked to and fro until they stay as they are."""
    s.el.set(X)
    on = s.m.s.crease
    s.el.target[on] = s.el.ref[on] + spring * (s.el.target[on] - s.el.ref[on])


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

    def __init__(self, solid, L, scad, defines, mu, keys=(0,), key=(), log=print, have=None, fine=1.0, spring=1.0, full=False, cup=False, grip=0.0, wing=False):
        self.t0, self.log = time.time(), log
        self.M = M = sh.crossing(solid, L, scad, defines, keys=keys, key=key, near=not full and (have or True), h=3.5 * fine, fine=fine)
        self.s = ms.Sim(M, mu=mu, drag=1e-7)
        live(self.s, M, "the last piece goes in")
        self.mu, at = mu, M.place
        if wing:
            at.by_wing()
        self.f, self.P = M.pieces[0], at.outline(0)
        self.N, self.C, self.at = at.N[0], at.C[0], at
        self.folded = sh.is_folded(solid)
        if self.folded:                                                    # a fingertip beside every petal; the crease was bent beforehand
            creased(self.s, M.X, spring)
            tips = [(self.P[i] + self.P[(i + 1) % 4]) / 2 * (1 - 10 / (L / 2)) + grip * sh.unit(self.P[i | 1] - self.P[(i + 1) // 2 * 2 % 4]) for i in range(4)]      # grip: moved towards the tips
            pads = [M.at[0] + np.flatnonzero(np.linalg.norm(self.f.V - p, axis=1) < 5) for p in tips]
            self.mid = np.concatenate(pads)
            self.pad = np.repeat(np.arange(4), [len(p) for p in pads])
        else:
            self.mid = M.at[0] + np.flatnonzero(np.linalg.norm(self.f.V, axis=1) < 11)
        far = max(range(1, len(at.F)), key=lambda k: np.linalg.norm(at.C[k] - at.C[0]))
        patch = lambda k: M.at[k] + np.flatnonzero(np.linalg.norm(M.pieces[k].V, axis=1) < 9)
        hold = range(1, len(at.F))
        if full:                                                           # the half-built model lies in the other hand: the third of it across from the gap
            hold = sorted(hold, key=lambda k: -np.linalg.norm(at.C[k] - at.C[0]))[:max(1, len(at.F) // 3)]
            if cup:                                                        # and thumb and fingers reach round to two units beside the gap, across from each other
                hold = list(dict.fromkeys([*hold, at.around(0)[0], at.around(0)[2]]))
        self.others = np.concatenate([patch(k) for k in hold])
        self.far = patch(far)
        self.full, self.cup = full, cup
        self.beside = np.concatenate([M.at[k] + np.flatnonzero(np.linalg.norm(M.X[M.of(k)] - self.C, axis=1) < 0.75 * L) for k in range(1, len(at.F)) if len(set(at.F[k]) & set(at.F[0])) > 1])
        self.frames, self.force, self.rested, self.knock, self.ease = [], False, False, 0, False
        self.pinch, self.open, self.press = False, 2 / 3, 0.3

    def say(self, *a):
        self.log(f"{time.time() - self.t0:5.0f}s", *a, flush=True)

    def pose(self, turn, lift, who=None, own=False):
        q = self.f.V if who is None else self.f.V[who - self.M.at[0]]
        if self.folded:                                                    # its wings swing out instead of the whole piece going up
            return self.at.held(0, q, self.P, turn, lift * self.open, max(lift, 0), own)
        c, k = np.cos(-np.radians(turn)), np.sin(-np.radians(turn))
        return self.at.lay(0, q @ np.array([[c, k], [-k, c]]), self.P) + lift * self.N

    def fold_in(self, X, turn, lift):
        """One step of the hand on a folded unit: four fingertips, one beside every petal. Each
        goes where it should, gives way sideways with the others, lets the sheet tilt under it
        as it likes and presses with TIP at most. Returns the shape and the hardest press."""
        s, plan = self.s, self.pose(turn, lift, self.mid, own=True)
        aside, give = np.zeros(3), np.zeros(4)
        for again in range(5):
            goal, n = plan.copy(), []
            for i in range(4):
                on = self.pad == i
                A, B = plan[on], X[self.mid][on]
                u, v = (np.linalg.svd(Q - Q.mean(0))[2][2] for Q in (A, B))
                u = u * np.sign(u @ self.N)
                v = v * np.sign(v @ u)
                w = np.cross(u, v)                                         # the shortest way from one tilt to the other
                K = np.array([[0, -w[2], w[1]], [w[2], 0, -w[0]], [-w[1], w[0], 0]])
                goal[on] = A.mean(0) + (A - A.mean(0)) @ (np.eye(3) + K + K @ K / (1 + u @ v)).T + aside + give[i] * u
                n.append(u)
            s.goal[self.mid] = goal
            X = s.step(X, iters=40, tol=1e-3, lag=1)
            F = s.pull[self.mid] * (goal - X[self.mid]) * ms.PETG["E"]
            f = np.array([F[self.pad == i].sum(0) for i in range(4)])
            press = np.array([f[i] @ n[i] for i in range(4)])
            off = X[self.mid] - plan
            stiff = [s.pull[self.mid][self.pad == i, 0].sum() * ms.PETG["E"] for i in range(4)]
            level = f.sum(0) - f.sum(0) @ self.N * self.N
            mean = off.mean(0)
            aside = (mean - mean @ self.N * self.N) * (1 - SOFT / sum(stiff))
            for i in range(4):
                give[i] = off[self.pad == i].mean(0) @ n[i] - aside @ n[i] + np.sign(press[i]) * TIP / stiff[i] if abs(press[i]) > TIP else 0.0
            if again and np.linalg.norm(level) < SIDE and np.abs(press).max() < 1.1 * TIP:
                break
        return X, float(np.abs(press).max())

    def fingers(self, X):
        """Force out of the face (N) and twist about it (N mm) of the fingers."""
        F = self.s.pull[self.mid] * (self.s.goal[self.mid] - X[self.mid]) * ms.PETG["E"]
        return float(F.sum(0) @ self.N), float(np.cross(X[self.mid] - self.C, F).sum(0) @ self.N), float(np.linalg.norm(F.sum(0)))

    def turned(self, X):
        """Degrees the middle of the piece still has to go home. A half-built model held only on
        its far side gives way and turns along: then home is where its neighbours are by now."""
        p, q, N = X[self.mid] - X[self.mid].mean(0), self.pose(0, 0, self.mid) - self.C, self.N
        if self.full:
            A, B = self.M.X[self.beside], X[self.beside]
            u, _, v = np.linalg.svd((A - A.mean(0)).T @ (B - B.mean(0)))
            R = u @ np.diag([1, 1, np.sign(np.linalg.det(u @ v))]) @ v
            q, N = q @ R, N @ R
        return float(self.back * np.degrees(np.arctan2(np.cross(q, p).sum(0) @ N, (q * p).sum())))

    def bend(self, X):
        return 100 * float(np.percentile(self.s.strain(X), 99.8))

    def path(self, way, past=3.0, press=0.3):
        """The hand's way: the one with the least in the way for stiff pieces, in steps of
        1 degree or 0.5 mm (half a degree near home, not to step over the top of a tooth),
        then a little past home, pressing lightly."""
        q = [(a, z) for a, z, _ in way]                                    # from high up to home
        out = [q[0]]
        for a, z in q:
            if abs(a - out[-1][0]) >= 1 or abs(z - out[-1][1]) >= 0.5:
                out.append((a, z))
        out = [(a, z if z > 0.5 else -press) for a, z in out]
        fine = out[:1]
        for (a, z), (b, y) in zip(out, out[1:]):
            if max(a, b) <= 9 and abs(b - a) > 0.6:
                fine.append(((a + b) / 2, (z + y) / 2))
            fine.append((b, y))
        out = fine
        if self.full:                                                      # until it clicks, however far the others turn along
            return out + [(-(k + 1) / 2, -press) for k in range(16)]
        return out + [(-past * (k + 1) / 3, -press) for k in range(3)]

    def met(self):
        """The sides of the last piece that have a neighbour: with only some of the others there, not all do."""
        f = self.at.F[0]
        return [i for i in range(len(f)) if (f[(i + 1) % len(f)], f[i]) in self.at.beside]

    def short(self, X, i):
        """How far side i of the last piece still has to slide along its neighbour, mm, and the
        points where finger and thumb push the two past each other, and which way."""
        f, V, M = self.at.F[0], self.at.V, self.M
        a, b = f[i], f[(i + 1) % len(f)]
        k = self.at.beside[(b, a)]
        q, e = (V[a] + V[b]) / 2, sh.unit(V[b] - V[a])
        near = lambda w: M.at[w] + np.flatnonzero(np.linalg.norm(M.X[M.of(w)] - q, axis=1) < 16)
        own = lambda w: near(w)[np.abs(M.X[near(w)] @ self.normal(w, a, b) - q @ self.normal(w, a, b)) < 0.05]      # only the wing at this side
        A, B = own(0), own(k)
        p, o, t = sh.carry(M.X[A], X[A], q), sh.carry(M.X[B], X[B], q), sh.carry(M.X[B], X[B], q + e)
        way = sh.unit(t - o)
        return -float((p - o) @ way), A, B, way

    def normal(self, w, a, b):
        """Of the sheet of piece w at its side a-b, in the exact model."""
        V, f = self.at.V, self.at.F[w]
        c = V[f].mean(0) if not self.folded else V[next(f[j] for j in (1, 3) if f[j] in (a, b))]
        o = c if not self.folded else V[f[0] if f[0] not in (a, b) else f[2]]
        return sh.unit(np.cross(V[b] - V[a], o - V[a]))

    def keep(self, X):
        """One more picture. If anything jumped on the way there, the way as well, in moves too small
        for one sheet to get through another: the checker sees where it really went."""
        s, last = self.s, self.frames[-1]
        if s.trail and np.linalg.norm(X - last, axis=1).max() > 1.0:
            for Y in s.trail:
                if np.linalg.norm(Y - last, axis=1).max() > 0.25:
                    self.between.append(len(self.frames))                  # not a shape at rest
                    self.frames.append(Y)
                    last = Y
        s.trail = []
        self.frames.append(X)

    def squeeze(self, X):
        """The sides that didn't click, one after the other: finger and thumb push the two pieces
        past each other, a newton more at a time. Returns the shape and [(side, N), ...]."""
        s, done = self.s, []
        s.pull[self.mid] = 0                                               # the hand has let go of the middle
        for again in range(3):
            todo = [i for i in self.met() if self.short(X, i)[0] > 0.3]
            if not todo:
                break
            for i in todo:
                for n in np.arange(1, HAND + 0.5):
                    _, A, B, way = self.short(X, i)
                    s.load[:] = 0
                    s.load[A], s.load[B] = n * way / len(A), -n * way / len(B)
                    X = s.step(X, iters=40, tol=1e-3)
                    self.keep(X)
                    if self.short(X, i)[0] < 0.1:
                        break
                s.load[:] = 0
                X = s.step(X, iters=40, tol=1e-3)
                self.keep(X)
                done.append((i, float(n)))
                self.say(f"side {i} squeezed with {n:.0f} N: {self.short(X, i)[0]:.2f} mm short; all sides: {' '.join('%.2f' % self.short(X, j)[0] for j in self.met())}")
        return X, done

    def put_in(self, way):
        s, M = self.s, self.M
        path = self.path(way, press=self.press)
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
        open_ = 0.0
        if self.rested:                                                    # the others first settle the way they would without the last piece
            on = M.part != 0                                               # held by nobody, the last piece far away
            X[~on] += 300 * self.N
            s.pull[:], s.mu = 0, 0.0
            if self.knock:                                                 # after a knock with 1 N on each, any way
                rng = np.random.default_rng(self.knock)
                for k in range(1, len(self.at.F)):
                    who, d = M.at[k] + outermost(M.pieces[k].V, self.P[rng.integers(len(self.P))]), rng.normal(size=3)
                    s.load[who] = d / np.linalg.norm(d) / len(who)
                s.load[on] -= s.load.sum(0) / on.sum()
                X = s.rest(X, steps=4, tol=.02, iters=40)
                s.load[:] = 0
            X = s.rest(X, steps=60, tol=.01, iters=40)
            s.mu = self.mu
            p, q = X[on], M.X[on]
            u, _, v = np.linalg.svd((p - p.mean(0)).T @ (q - q.mean(0)))
            X[on] = (p - p.mean(0)) @ (u @ np.diag([1, 1, np.sign(np.linalg.det(u @ v))]) @ v) + q.mean(0)
            X[~on] = self.pose(*path[0])
            open_ = float(np.linalg.norm(X[on] - q, axis=1).max())
            assert s.least(X) > M.t, "the last piece can't be laid over the settled ones"
            s.pull[self.others], s.goal[self.others], s.pull[self.mid] = 0.01, X[self.others], 0.01      # and now a hand holds them as they are
            self.say(f"the others settled first: up to {open_:.2f} mm from their places")
        self.frames, trace = [X], []
        s.trail, self.between = [], []
        arm = 2 * (np.linalg.norm(self.P[0] + self.P[1]) / 2 + 2)          # fingers can't twist a flat face; they push on two petals across from each other
        for i, (a, z) in enumerate(path[1:], 1):
            for again in range(5):                                         # fingers give way sideways, so the piece finds its own middle,
                if self.folded:
                    X, f = self.fold_in(X, a, z)
                    t = self.fingers(X)[1]
                    break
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
            trace.append([round(float(v), 2) for v in (a, z, f, abs(t), self.turned(X))])       # hand's turn and height, N, N mm, still to go
            self.keep(X)
            pairs = ((0, 2),) if self.full else ((0, 2), (1, 3))               # with all the others held it may be either two
            if self.cup and a < 6 and min(max(self.short(X, i)[0], self.short(X, j)[0]) for i, j in pairs if {i, j} <= set(self.met())) < 0.1:     # the two held sides have clicked: twisting on only pushes against the stop
                twist = max(twist, abs(t))
                self.say(f"the two held sides click at {a:.1f} degrees; at most {twist / arm:.1f} N on each hook so far")
                break
            if self.ease and i > 1 and path[i][0] < turn and abs(t) > EASE * arm:      # as far as goes without effort; the sides come one by one
                twist = max(twist, abs(t))
                self.say(f"stopped twisting at {abs(t) / arm:.1f} N on each hook, {self.turned(X):.1f} degrees from home")
                break
            if a < 0 and self.full:
                twist = max(twist, abs(t))
            if a >= 0 or self.cup:
                twist = max(twist, abs(t))
                if a == 0 and self.folded and not self.force and self.turned(X) < 0.05:   # home: twisting on would open the joints between the others
                    break
            elif a < 0 and self.turned(X) < 0.05:                          # it sits: nobody twists on against the stop
                break
        squeezed, twisted = [], len(self.frames)
        if self.full or self.pinch:
            self.say("twisted home; still short: " + " ".join("%.2f" % self.short(X, j)[0] for j in self.met()) + " mm")
            X, squeezed = self.squeeze(X)
            bend = max(bend, self.bend(X))
        s.pull[:] = 0
        s.mu = 0.0                                                         # nothing rubs from here on
        X = s.rest(X, steps=60 if self.full else 12, tol=.01, iters=40)
        self.keep(X)
        s.trail = None
        a = sh.seams(M, X, M.X)
        grip = max([twist / arm, *(n for _, n in squeezed)])
        r = dict(turn=turn, friction=self.mu, push=push, twist=twist, grip=grip, strain=bend, seams=float(a.max()), mean=float(a.mean()),
                 left=self.bend(X), trace=trace, twisted=twisted, between=self.between, settled=bool(s.settled), home=bool(a.max() < 0.5),
                 rested=bool(self.rested), full=len(self.at.F) - 1, knock=self.knock, squeezed=squeezed, others_off=open_, forced=bool(self.force), eased=bool(self.ease), cupped=bool(self.cup), pinched=bool(self.pinch), opened=self.open, pressed=self.press, by_hand=bool(push <= HAND and grip <= HAND and bend <= LIMIT))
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


def outermost(V, p, r=7.0):
    """The points within r of corner p of the drawing. If the corner is cut off further in, a
    patch round the outermost point that is left there. Never nothing: a force needs a place."""
    on = np.linalg.norm(V - p, axis=1) < r
    if on.sum() < 6:
        on = np.linalg.norm(V - V[np.argmin(np.linalg.norm(V - p, axis=1))], axis=1) < r
    assert on.any(), "nothing to push on"
    return np.flatnonzero(on)


def whole(solid, L, scad, defines, keys=(), key=(), shake=1.0, seed=1, push=5.0, mu=0.2, log=print, h=3.5, fine=1.0, save=None, rub=0.0, hows=None, spring=1.0):
    """The finished model. Every tile is knocked aside at random and must settle back with
    no friction at all (rub: with this much, as in the hand; no proof); then one tile is pulled, pushed, slid and twisted, and let go."""
    t0 = time.time()
    say = lambda *a: log(f"{time.time() - t0:5.0f}s", *a, flush=True)
    folded = "snap" in scad or "covered" in scad                           # the printed models, for comparison
    M = sh.snap(solid, L, scad, defines) if folded else sh.crossing(solid, L, scad, defines, keys=keys, key=key, h=h, fine=fine)
    s = ms.Sim(M, mu=rub, drag=1e-7)
    live(s, M, "finished model, knocked and let go")
    if sh.is_folded(solid):                                                # folded beforehand, no further than needed: it still wants to spring open
        creased(s, M.X, spring)
    at, X, rng = M.place, M.X, np.random.default_rng(seed)
    if folded:
        X = s.rest(s.inflate(X, M.t), steps=20, tol=5e-3)
    res = dict(tiles=len(at.F), points=M.n, shake=shake, push=push, rub=rub)
    frames = [X]
    for k in range(len(at.F)):                                             # a knock: some newtons on a corner patch, any way
        who = M.at[k] + outermost(M.pieces[k].V, at.outline(k)[rng.integers(len(at.F[k]))])
        d = rng.normal(size=3)
        s.load[who] = shake * d / np.linalg.norm(d) / len(who)
    s.load -= s.load.sum(0) / M.n
    X = s.rest(X, steps=4, tol=.02, iters=40)
    frames.append(X)
    a = sh.seams(M, X, M.X)
    res["knocked"] = float(a.max())
    s.load[:] = 0
    X = s.rest(X, steps=100, tol=.005, iters=40)
    frames.append(X)
    a, d = sh.seams(M, X, M.X), sh.drift(M, X, M.X)
    res.update(seams=float(a.max()), mean=float(a.mean()), drift=float(d.max()), settled=bool(s.settled), left=float(s.left),
               strain=100 * float(np.percentile(s.strain(X), 99.8)), sits=bool(a.max() < 0.5 and d.max() < 0.5))
    say(f"{len(at.F)} tiles knocked with {shake:g} N each: seams up to {res['knocked']:.2f} mm; let go {f'with friction {rub:g}' if rub else 'without friction'}: {a.max():.2f} mm (mean {a.mean():.2f}), "
        f"tiles out of place by {d.max():.2f} mm -> {'TRUE' if res['sits'] else 'not true'}")
    if save:
        save(M, frames, res)
    if not push:
        return M, frames, res
    s.mu, home, res["pushes"] = mu, X, {}
    far = max(range(1, len(at.F)), key=lambda k: np.linalg.norm(at.C[k] - at.C[0]))
    patch = lambda k, r: M.at[k] + np.flatnonzero(np.linalg.norm(M.pieces[k].V, axis=1) < r)
    corner = M.at[0] + outermost(M.pieces[0].V, at.outline(0)[0])
    N, side = at.N[0], sh.unit(at.V[at.F[0][0]] - at.C[0])
    s.pull[patch(far, 9)], s.goal[patch(far, 9)] = 0.01, X[patch(far, 9)]
    for how, who, d in (("pull", patch(0, 9), N), ("push", patch(0, 9), -N), ("slide", patch(0, 9), side), ("twist", corner, np.cross(N, side)),
                        ("twist back", corner, -np.cross(N, side)), ("lift a corner", corner, N)):
        if hows and how not in hows:
            continue
        s.el.set(home)
        X = home
        assert len(who), "nothing to push on"
        for k in range(3):
            s.load[who] = (k + 1) / 3 * push * d / len(who)
            X = s.step(X, iters=40, tol=1e-3)
        X = s.rest(X, steps=5, tol=.02, iters=40)
        under = sh.seams(M, X, M.X).max()
        frames.append(X)
        s.load[:] = 0
        X = s.rest(X, steps=200, tol=.01, iters=40)
        after = sh.seams(M, X, M.X).max()
        frames.append(X)
        res["pushes"][how] = dict(under=float(under), after=float(after), back=bool(after < 1.0), settled=bool(s.settled))
        say(f"{how} with {push:g} N: up to {under:.2f} mm; let go: {after:.2f} mm -> {'back' if after < 1.0 else 'NOT back'}{'' if s.settled else ', still moving'}")
    return M, frames, res


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("solid")
    ap.add_argument("--edge", type=float, default=60)
    ap.add_argument("--mu", type=float, default=0.2)
    ap.add_argument("--E", type=float, help="stiffness of the plastic, MPa")
    ap.add_argument("--scad", help="the drawing; without it the twist tile, or the folded unit")
    ap.add_argument("--set", nargs="*", default=[], help="sizes for the drawing, such as petal=4")
    ap.add_argument("--key", nargs="*", default=[], help="sizes of the key tiles, such as flap=8; the last piece is one")
    ap.add_argument("--keys", default="0", help="which pieces are keys")
    ap.add_argument("--wing", action="store_true", help="folded units: only one wing has neighbours, and the hand turns it in its own plane")
    ap.add_argument("--have", type=lambda x: [int(q) for q in x.split(",")] if "," in x else int(x), help="how many neighbours are already there, or on which sides (0,3); without it: all, the last piece")
    ap.add_argument("--whole", action="store_true", help="the finished model instead of the last piece")
    ap.add_argument("--push", type=float, default=5.0, help="N on one tile of the finished model; 0: none")
    ap.add_argument("--shake", type=float, default=1.0, help="N on every tile, any way")
    ap.add_argument("--how", type=lambda x: x.replace("_", " "), help="only these pushes, such as 'twist,twist back': each starts from the same rest, so they can run side by side")
    ap.add_argument("--rub", type=float, default=0.0, help="friction while the knocked model settles; the proof is without")
    ap.add_argument("--spring", type=float, default=1.0, help="how much the creases of folded units spring back: 1 all they can, 0 not at all")
    ap.add_argument("--rested", action="store_true", help="the half-built model settles without friction before the last piece comes; without it, it starts in its exact shape")
    ap.add_argument("--turn", type=float, help="a folded unit is turned this far to the left before it goes down, degrees; without it: as far as leaves most room")
    ap.add_argument("--full", action="store_true", help="the last piece meets all the others, held only on the far side; without it, just its neighbours, all held")
    ap.add_argument("--cup", action="store_true", help="with --full: the other hand also holds two units beside the gap, with thumb and fingers")
    ap.add_argument("--ease", action="store_true", help="with --full: stop twisting at EASE on each hook, wherever that is, and squeeze the sides in one by one")
    ap.add_argument("--pinch", action="store_true", help="squeeze the sides in one by one that didn't click, also without --full")
    ap.add_argument("--open", type=float, default=2 / 3, help="how far the wings of a folded unit are swung out while it comes down: mm for every mm it is still up")
    ap.add_argument("--press", type=float, default=0.3, help="how far under its place the hand aims while it twists, mm; a fingertip still presses with TIP at most")
    ap.add_argument("--grip", type=float, default=0.0, help="the four fingertips on a folded unit are this much nearer to its tips than the middle of the sides, mm")
    ap.add_argument("--knock", type=int, default=0, help="with --rested: the half-built model is knocked before it settles, any way that goes with this number")
    ap.add_argument("--force", action="store_true", help="a folded unit is twisted on past its stop, 1 degree or more; without it the hand stops when it is home")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--fine", type=float, default=1.0, help="size of the smallest triangles, mm")
    ap.add_argument("--tests", default="twist,pull", help="how it is taken out again, without friction or with it: twist,twist:0.2")
    ap.add_argument("--out", help="where to write the result (.json) and the shapes (.npz)")
    a = ap.parse_args()
    a.scad = a.scad or (FOLD if sh.is_folded(a.solid) else TWIST)
    if a.E:
        ms.PETG["E"] = a.E
    name = " ".join([a.solid, *a.set, *(["key", *a.key] if a.key else []), *([f"E={a.E:g}"] if a.E else []), *([f"mu={a.mu:g}"] if a.mu != 0.2 else [])])
    if a.whole:
        def save(M, film, r):
            if a.out:
                r["spring"], r["fine"] = a.spring, a.fine
                json.dump(dict(solid=a.solid, edge=a.edge, scad=os.path.basename(a.scad), sizes=a.set, key=a.key, whole=r), open(a.out + ".json", "w"), indent=1)
                np.savez_compressed(a.out + ".npz", frames=np.array(film, np.float32), X0=M.X, part=M.part, tris=M.tris)
        save(*whole(a.solid, a.edge, a.scad, a.set, [int(k) for k in a.keys.split(",")] if a.key else (), a.key, a.shake, a.seed, a.push,
                           log=lambda *x, **k: print(f"[{name}]", *x, **k), fine=a.fine, h=3.5 * a.fine, save=save, rub=a.rub, hows=a.how and a.how.split(","), spring=a.spring))
        return
    L = Last(a.solid, a.edge, a.scad, a.set, a.mu, [int(k) for k in a.keys.split(",")], a.key, log=lambda *x, **k: print(f"[{name}]", *x, **k), have=a.have, fine=a.fine, spring=a.spring, wing=a.wing, full=a.full, cup=a.cup, grip=a.grip)
    W = sh.WayIn(a.solid, a.edge, a.scad, a.set, key=a.key, turns=np.arange(-6, 61, 1.0))
    tooth, _ = W.best()
    W.way[:, W.lifts < 0.6] *= 0.01                                        # the teeth are meant to be in the way
    least, _ = W.best()
    _, way = W.roomy()
    L.say(f"stiff pieces: {least:.1f} mm in the way coming in, {tooth:.1f} at the teeth; turned by {a.turn or max(q[0] for q in way):.0f} degrees")
    if L.folded:                                                           # turned first, high enough for its corners to pass over the neighbours
        most = a.turn or max(q[0] for q in way)                            # then down, and only then twisted home
        way = [(most, z, 0.0) for z in np.arange(10.5, 0.4, -0.5)] + [(float(q), 0.0, 0.0) for q in np.arange(most, -0.5, -1)]
    L.force, L.rested, L.knock, L.ease, L.pinch, L.open, L.press = a.force, a.rested, a.knock, a.ease, a.pinch, a.open, a.press
    X, r = L.put_in(way)
    r.update(in_the_way=least, teeth=tooth)
    r["spring"], r["fine"] = a.spring, a.fine
    res = dict(solid=a.solid, edge=a.edge, scad=os.path.basename(a.scad), sizes=a.set, key=a.key, have=len(L.at.F) - 1, last=r)
    film = L.frames
    res["home_frame"] = len(film) - 1                                      # let go: what comes after is taking it out again
    save = lambda: (json.dump(res, open(a.out + ".json", "w"), indent=1), np.savez_compressed(a.out + ".npz", frames=np.array(film, np.float32), X0=L.M.X, part=L.M.part, tris=L.M.tris)) if a.out else None
    save()
    if r["home"] or r["seams"] < 1.5:                                      # a loose half-built model too: how easily does it come apart?
        for how in [t for t in a.tests.split(",") if t]:
            kind, _, rub = how.partition(":")
            out, res[how] = L.take_out(X, kind, float(rub or 0))
            film = film + out
            save()


if __name__ == "__main__":
    main()
