#!/usr/bin/env python3
"""Films and pictures of what tools/modproof.py worked out.

    python3 tools/modfilm.py OUT.mp4 RESULT [RESULT ...]     # assembly steps in order, then the finished model
    python3 tools/modfilm.py --stills OUT RESULT             # OUT-1.png ...: laid on, pressed down, home
    python3 tools/modfilm.py --stages OUT RESULT             # OUT-stage1.png ...: the star of 12 units, how it is built up

Left the whole model, right one joint from close by. The tile going in is orange.
Nothing is made up: every shape shown comes out of the simulation."""
import argparse, json, os, subprocess, sys
from types import SimpleNamespace

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fold3d, foldsim, render3d  # noqa: E402
import polyhedra as ph  # noqa: E402

COL = np.array([(.96, .58, .20), (.40, .64, .86), (.52, .78, .50), (.80, .55, .75), (.90, .82, .45), (.50, .78, .78), (.72, .66, .60), (.85, .50, .50),
                (.60, .60, .85), (.70, .80, .60), (.85, .70, .60), (.60, .75, .70)])
WORD = {"pull": "pulled", "push": "pushed in", "slide": "pushed sideways", "twist": "twisted by a corner", "twist back": "twisted the other way", "lift a corner": "one corner lifted"}

UNITS = {"fold3": 3, "fold6": 6, "fold12": 12, "fold30": 30}                # folded units in a model


class Shot:
    def __init__(self, name):
        self.r = json.load(open(name + ".json"))
        d = np.load(name + ".npz")
        self.X0, self.part, self.T = d["X0"].astype(float), d["part"], d["tris"]
        F = d["frames"].astype(float)
        self.last = "last" in self.r
        self.all = UNITS.get(self.r["solid"].split("-")[0]) or len(ph.solid(self.r["solid"], 1.0)[1])
        self.word = "unit" if self.r["solid"].split("-")[0] in UNITS else "tile"
        # a finished model floats free: every picture is turned back to how it started
        self.F = F[:self.r["home_frame"] + 1] if self.last else [foldsim.kabsch(X, self.X0) for X in F]
        me = self.part == 0
        c = self.X0[me].mean(0)
        N = np.linalg.svd(self.X0[me] - c)[2][2]
        N *= -np.sign(N @ (self.X0[~me].mean(0) - c))                      # out of the model
        e = np.sort(np.concatenate([self.T[:, [0, 1]], self.T[:, [1, 2]], self.T[:, [2, 0]]]), 1)
        e, k = np.unique(e, axis=0, return_counts=True)
        self.view = SimpleNamespace(tris=self.T, draw_edges=[(u, v, fold3d.BOUNDARY) for u, v in e[k == 1].tolist()])
        # the edge shared with tile 1 lies along x, tile 0 on top
        o = self.X0[self.part == 1].mean(0)
        y = c - o; y -= (y @ N) * N; y /= np.linalg.norm(y)
        self.R = np.array([np.cross(y, N), y, N]).T
        self.c = c
        self.F = [(X - c) @ self.R for X in self.F]
        self.X0 = (self.X0 - c) @ self.R
        q = self.X0[me]
        self.joint = np.array([0, q[:, 1].min() + 3.4, 0.0])

    def draw(self, X, size, close=False, ss=1, el=38, room=1.08):
        col = COL[self.part[self.T[:, 0]] % len(COL)]
        if close:
            return render3d.render(X, self.view, az=-62, el=24, size=size, ss=ss, fit=self.joint + 13 * foldsim.SPHERE, colors=col, crease_px=1, edge_px=1.6)
        c = 0.5 * (self.X0.min(0) + self.X0.max(0)) + (0, 0, 3)
        r = np.linalg.norm(self.X0 - c, axis=1).max()
        if self.word == "unit":
            fit = np.vstack([self.F[0], self.F[-1]])
            m = 0.5 * (fit.min(0) + fit.max(0))
            return render3d.render(X, self.view, az=-62, el=el, size=size, ss=ss, fit=m + room * (fit - m), colors=col, crease_px=1, edge_px=1.6)
        return render3d.render(X, self.view, az=-62, el=el, size=size, ss=ss, fit=c + room * r * foldsim.SPHERE, colors=col, crease_px=1, edge_px=1.6)


def page(shot, X, title, text, size=(1280, 720)):
    from PIL import Image, ImageDraw, ImageFont
    f = lambda s, b=False: ImageFont.truetype("/usr/share/fonts/TTF/DejaVuSans%s.ttf" % ("-Bold" if b else ""), s)
    W, H = size
    top, w = 92, int(0.56 * W)
    im = Image.new("RGB", size, (255, 255, 255))
    im.paste(Image.fromarray(np.asarray(shot.draw(X, (w, H - top)), np.uint8)), (0, top))
    im.paste(Image.fromarray(np.asarray(shot.draw(X, (W - w, H - top), True), np.uint8)), (w, top))
    D = ImageDraw.Draw(im)
    D.text((20, 14), title, font=f(26, True), fill=(20, 20, 20))
    D.text((20, 54), text, font=f(17), fill=(80, 80, 80))
    D.line((w, top + 10, w, H - 10), fill=(200, 200, 200))
    return im


def story(names):
    """[(shot, shape, title, text), ...], one for every picture of the film."""
    for q in names:
        s = Shot(q)
        n = int(s.part.max()) + 1
        if s.last:
            l = s.r["last"]
            faces, w = s.all, s.word
            if "last" in os.path.basename(q):
                title = f"The last {w}: all sides at once" + ("" if n == faces else f"   ({faces - n} {w}{'s' * (faces - n > 1)} it doesn't touch left out)")
            else:
                title = f"Next {w}: " + (f"{n - 1} side{'s' * (n > 2)}" if w == "tile" else f"joined to {n - 1}")
            text = f"laid on, pressed down with at most {l['push']:.0f} N{' a finger' if w == 'unit' else ''}, twisted with {l['grip']:.0f} N on each of two petals; friction {l['friction']:g}"
            for _ in range(20):
                yield s, s.F[0], title, text
            twist = max([l["twist"] / 64] + [0])                           # N on each of two hooks, 32 mm from the middle
            if l.get("squeezed"):
                text = text.replace(f"{l['grip']:.0f} N on each", f"{twist:.0f} N on each")
            for k, (A, B) in enumerate(zip(s.F[:-2], s.F[1:-1])):
                if l.get("squeezed") and k >= l.get("twisted", len(l["trace"])):             # after the twist: side by side
                    text = f"sides that didn't click: the two {w}s pushed past each other with finger and thumb, up to {max(n for _, n in l['squeezed']):.0f} N"
                for a in (0, .33, .67):
                    yield s, (1 - a) * A + a * B, title, text
            for a in np.r_[np.linspace(0, 1, 10), np.ones(35)]:
                yield s, (1 - a) * s.F[-2] + a * s.F[-1], title, f"let go, no friction any more: edges within {l['seams']:.2f} mm"
        else:
            w = s.r["whole"]
            title = f"All {n} {s.word}s"
            steps = [(1, f"every {s.word} knocked with {w['shake']:g} N, any way"), (2, f"let go, without any friction: edges within {w['seams']:.2f} mm, {s.word}s within {w['drift']:.2f} mm")]
            for k, (how, p) in enumerate(w.get("pushes", {}).items()):
                steps += [(3 + 2 * k, f"one {s.word} {WORD[how]} with {w['push']:g} N"), (4 + 2 * k, f"let go: edges within {p['after']:.2f} mm")]
            for _ in range(20):
                yield s, s.F[0], title, "the finished model"
            for k, text in steps:
                A, B = s.F[k - 1], s.F[k]
                if k > 3 and k % 2:                                        # every push starts from the model at rest
                    A = s.F[2]
                for a in np.r_[0.5 - 0.5 * np.cos(np.pi * np.linspace(0, 1, 18)), np.ones(24)]:
                    yield s, (1 - a) * A + a * B, title, text


def film(out, names, fps=30, size=(1280, 720)):
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{size[0]}x{size[1]}", "-r", str(fps), "-i", "-", "-c:v", "libx264",
                          "-threads", "2", "-preset", "slow", "-crf", "26", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    before = None
    for s, X, title, text in story(names):
        key = (id(X), title, text)
        if before is None or before[0] is not X or before[1] != text:
            data = page(s, X, title, text, size).tobytes()
            before = (X, text)
        p.stdin.write(data)
    p.stdin.close()
    if p.wait():
        raise SystemExit("ffmpeg failed")


def stills(out, name):
    s = Shot(name)
    low = next(k for k, X in enumerate(s.F) if X[s.part == 0][:, 2].mean() < 0.6)
    for i, k in enumerate((0, low, len(s.F) - 1)):
        from PIL import Image
        for tag, close in (("", False), ("-joint", True)):
            Image.fromarray(np.asarray(s.draw(s.F[k], (700, 600), close, ss=2, el=52, room=1.02), np.uint8)).save(f"{out}-{i + 1}{tag}.png")


def stages(out, name):
    """The finished star at rest, first only the units round one point (its top), then with the
    four round its middle, then turned over and closed. New units are orange."""
    from PIL import Image
    s = Shot(name)
    X = foldsim.kabsch(s.F[min(2, len(s.F) - 1)], s.X0)
    n = int(s.part.max()) + 1
    C = np.array([X[s.part == k].mean(0) for k in range(n)])
    o = C.mean(0)
    D = (C - o) / np.linalg.norm(C - o, axis=1)[:, None]                   # to the middles of the edges of an octahedron
    up = max((D[i] + D[j] for i in range(n) for j in range(i) if abs(D[i] @ D[j]) < 0.1), key=lambda v: v[2])      # opposite edges at one of its points
    up = up / np.linalg.norm(up)
    x = np.cross(up, D[np.argmin(np.abs(D @ up))])
    R = np.array([x / np.linalg.norm(x), np.cross(up, x / np.linalg.norm(x)), up]).T
    layer = np.where(D @ up > 0.3, 0, np.where(D @ up > -0.3, 1, 2))
    assert (np.bincount(layer) == n // 3).all(), "not a star of twelve"
    for k in range(3):
        Y = (X - o) @ R
        if k == 2:
            Y = Y * (1, -1, -1)                                            # turned over
        show = layer[s.part[s.T[:, 0]]] <= k
        col = np.where((layer[s.part[s.T[:, 0]]] == k)[:, None], COL[0], (.62, .74, .86))[show]
        on = np.isin(s.part, np.flatnonzero(layer <= k))
        view = SimpleNamespace(tris=s.T[show], draw_edges=[e for e in s.view.draw_edges if on[e[0]]])
        r = np.linalg.norm(Y, axis=1).max()
        Image.fromarray(np.asarray(render3d.render(Y, view, az=-62, el=40, size=(700, 600), ss=2, fit=0.98 * r * foldsim.SPHERE, colors=col, crease_px=1, edge_px=1.6), np.uint8)).save(f"{out}-stage{k + 1}.png")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out")
    ap.add_argument("result", nargs="+")
    ap.add_argument("--stills", action="store_true")
    ap.add_argument("--stages", action="store_true")
    a = ap.parse_args()
    stages(a.out, a.result[0]) if a.stages else stills(a.out, a.result[0]) if a.stills else film(a.out, a.result)
