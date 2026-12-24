#!/usr/bin/env python3
"""Watch the folding searches while they run: one window, a live 3D picture of
every job side by side.

    python tools/foldlive.py [FOLDER]

A job shows up when it runs with FOLDLIVE=FOLDER (default /dev/shm/foldlive)
and, if several processes work on the same sheet, FOLDLIVE_NAME=a name for it.
tools/foldproof.py then shares the shape it is working on, at most twice a second,
and tools/modproof.py the modular model it is testing, one colour for each piece.

Colours: white flat, orange folding, blue folded, red: a crease there is going
the wrong way. Escape or Q closes the window; the jobs go on."""
import json
import os
import sys
import time

import numpy as np

FOLDER = "/dev/shm/foldlive"


class Share:
    """The job's side: writes the current shape for the window. Never in the
    way of the job: does nothing without FOLDLIVE, and errors are ignored."""

    def __init__(self):
        self.folder, self.pid = os.environ.get("FOLDLIVE"), os.getpid()
        self.name = os.environ.get("FOLDLIVE_NAME") or str(self.pid)
        self.stage, self.detail, self.C, self.n, self.last = "", "", None, None, 0.0

    def _write(self, kind, **data):
        path = f"{self.folder}/{self.name}.{kind}"
        tmp = f"{path}.{os.getpid()}.tmp"
        with open(tmp, "wb") as f:
            np.savez(f, **data)
        os.replace(tmp, path)

    def begin(self, sh, C):
        """A new sheet: what doesn't change while it folds."""
        if not self.folder:
            return
        try:
            os.makedirs(self.folder, exist_ok=True)
            s = sh.s
            self._write("mesh", V=sh.V, tris=sh.tris, edges=np.asarray(s.draw_edges), flat=sh.flat, C=C, full=s.full[s.crease],
                        hv=np.stack([s.hj, s.hk, s.hi, s.hl], 1)[s.crease])
            self.n = sh.n
        except (OSError, AttributeError) as e:
            print("live view off:", e, file=sys.stderr)
            self.folder = None

    def pieces(self, X, tris, part):
        """A model of several flat pieces (tools/modproof.py) instead of a sheet."""
        if not self.folder:
            return
        try:
            os.makedirs(self.folder, exist_ok=True)
            e = np.sort(np.concatenate([tris[:, [0, 1]], tris[:, [1, 2]], tris[:, [2, 0]]]), 1)
            e, times = np.unique(e, axis=0, return_counts=True)
            self._write("mesh", V=X, tris=tris, edges=e[times == 1], part=part)
            self.n = len(X)
        except OSError as err:
            print("live view off:", err, file=sys.stderr)
            self.folder = None

    def show(self, X, stage=None):
        if stage is not None:
            self.stage = stage
        now = time.time()
        if not self.folder or len(X) != self.n or now - self.last < 0.5:
            return
        self.last = now
        path = f"{self.folder}/{self.name}.shape"
        try:
            if os.path.exists(path) and now - os.path.getmtime(path) < 0.4:
                return                                    # another process of this job just did
            self._write("shape", X=X.astype(np.float32),
                        note=json.dumps(dict(pid=self.pid, stage=self.stage, detail=self.detail)))
        except OSError:
            pass


share = Share()


# ------------------------------------------------------------------ the window

def window(folder):
    import tkinter as tk
    from types import SimpleNamespace

    from PIL import Image, ImageDraw, ImageFont, ImageTk

    import fold3d
    import foldproof as fp
    import foldsim
    import render3d

    BACK, TEXT, SOFT, BAD = (24, 26, 30), (236, 236, 232), (150, 154, 160), (255, 110, 95)
    RED = np.array([0.90, 0.16, 0.12])
    TILES = np.array([(.95, .60, .25), (.35, .62, .85), (.45, .75, .45), (.85, .45, .50), (.68, .55, .82), (.88, .80, .40), (.45, .78, .76), (.70, .62, .55)])

    def font(size, bold=False):
        for p in ("/usr/share/fonts/TTF/DejaVuSans%s.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf"):
            try:
                return ImageFont.truetype(p % ("-Bold" if bold else ""), size)
            except OSError:
                pass
        return ImageFont.load_default(size)

    class Tile:
        """One job: its sheet, the latest shape and its picture."""

        def __init__(self, name):
            self.name, self.seen, self.meshed, self.size, self.X, self.image, self.note = name, 0, 0, None, None, None, {}
            self.centre = self.radius = None

        def load(self):
            """Is there something new to draw?"""
            m, s = f"{folder}/{self.name}.mesh", f"{folder}/{self.name}.shape"
            t = os.path.getmtime(m)
            if t != self.meshed:
                d = np.load(m)
                self.part = d["part"][d["tris"][:, 0]] if "part" in d else None
                if self.part is not None:
                    self.sh, self.view = SimpleNamespace(n=len(d["V"])), foldsim._View(d["tris"], [(u, v, fold3d.BOUNDARY) for u, v in d["edges"].tolist()])
                    self.meshed, self.X, self.centre = t, None, None
                    return self.shape(s)
                self.sh = SimpleNamespace(V=d["V"], tris=d["tris"], flat=d["flat"], n=len(d["V"]))
                self.C, self.hv, self.full, self.view = d["C"], d["hv"], d["full"], foldsim._View(d["tris"], d["edges"])
                self.want = fp.turns(self.sh, self.C)
                mid = d["V"][self.hv].mean(1)
                c = d["V"][d["tris"]].mean(1)
                far = np.linalg.norm(c[:, None] - mid[None], axis=2)
                self.near = np.argsort(far, 1)[:, :3]     # the creases that colour a triangle
                self.meshed, self.X, self.centre, self.ref = t, None, None, None
            return self.shape(s)

        def shape(self, s):
            t = os.path.getmtime(s)
            if t == self.seen:
                return False
            d = np.load(s)
            if len(d["X"]) != self.sh.n:
                return False
            self.X, self.note, self.seen = d["X"].astype(float), json.loads(str(d["note"])), t
            return True

        def alive(self):
            return os.path.exists(f"/proc/{self.note.get('pid', 0)}")

        def draw(self, w, h):
            X = self.X
            if self.part is not None:
                return self.draw_pieces(w, h)
            a = fold3d.dihedral_and_grad(X, *self.hv.T)[0] * np.sign(self.full)
            # near 180 degrees an angle can come out as -180: folded, not the wrong way
            a = np.where(a < -2.4, a + 2 * np.pi, a)
            f = a / np.abs(self.full)
            q = np.clip(f, 0, 1)[self.near].mean(1)
            one, two = np.clip((q - 0.04) / 0.2, 0, 1)[:, None], np.clip((q - 0.75) / 0.2, 0, 1)[:, None]
            col = (fp.PAPER * (1 - one) + fp.NOW * one) * (1 - two) + fp.DONE * two
            wrong = a < -0.12
            col[wrong[self.near[:, 0]]] = RED
            c = 0.5 * (X.min(0) + X.max(0))
            r = np.linalg.norm(X - c, axis=1).max()
            k = 1.0 if self.centre is None else 0.3       # the camera follows softly
            self.centre = c if self.centre is None else self.centre + k * (c - self.centre)
            self.radius = r if self.radius is None else self.radius + k * (r - self.radius)
            top = 64
            pic = render3d.render(X, self.view, az=-65, el=52, size=(w, h - top), ss=1,
                                  fit=self.centre + 1.02 * self.radius * foldsim.SPHERE, colors=col, crease_px=0.8, edge_px=1.2)
            im = Image.new("RGB", (w, h), (255, 255, 255))
            im.paste(Image.fromarray(np.asarray(pic, np.uint8)), (0, top))
            D = ImageDraw.Draw(im)
            D.rectangle((0, 0, w, top), fill=(40, 43, 49))
            D.text((8, 5), self.name.replace("grid-", "").replace("hexagon-", "").replace("_", "  "), font=font(15, True), fill=TEXT)
            D.text((8, 25), f"{self.note.get('stage', '')}  {self.note.get('detail', '')}"[:int(w / 6.3)], font=font(11), fill=SOFT)
            g = fp.turns(self.sh, self.C, X)
            good = sum(g[i] / self.want[i] > fp.TURNED for i in self.want)
            D.text((8, 42), f"creases {np.degrees(a).mean():.0f}\N{DEGREE SIGN}   twists turned {good}/{len(self.want)}", font=font(12), fill=TEXT)
            if wrong.any():
                t = f"{int(wrong.sum())} wrong way"
                D.text((w - 8 - D.textlength(t, font=font(12)), 42), t, font=font(12), fill=BAD)
            self.size, self.image = (w, h), im

        def draw_pieces(self, w, h):
            X, top = self.X, 46
            c = 0.5 * (X.min(0) + X.max(0))
            r = np.linalg.norm(X - c, axis=1).max()
            k = 1.0 if self.centre is None else 0.3
            self.centre = c if self.centre is None else self.centre + k * (c - self.centre)
            self.radius = r if self.radius is None else self.radius + k * (r - self.radius)
            pic = render3d.render(X, self.view, az=-65, el=35, size=(w, h - top), ss=1, fit=self.centre + 1.02 * self.radius * foldsim.SPHERE,
                                  colors=TILES[self.part % len(TILES)], crease_px=0.8, edge_px=1.2)
            im = Image.new("RGB", (w, h), (255, 255, 255))
            im.paste(Image.fromarray(np.asarray(pic, np.uint8)), (0, top))
            D = ImageDraw.Draw(im)
            D.rectangle((0, 0, w, top), fill=(40, 43, 49))
            D.text((8, 5), self.name.replace("_", "  "), font=font(15, True), fill=TEXT)
            D.text((8, 25), f"{self.note.get('stage', '')}  {self.note.get('detail', '')}"[:int(w / 6.3)], font=font(11), fill=SOFT)
            self.size, self.image = (w, h), im

    root = tk.Tk(className="foldlive")
    root.title("Folding, live")
    root.geometry("1500x950")
    root.configure(bg="#%02x%02x%02x" % BACK)
    head = tk.Label(root, bg="#%02x%02x%02x" % BACK, fg="#ececE8", font=("DejaVu Sans", 12), anchor="w", padx=10, pady=6)
    head.pack(fill="x")
    canvas = tk.Canvas(root, bg="#%02x%02x%02x" % BACK, highlightthickness=0)
    canvas.pack(fill="both", expand=True)
    for key in ("<Escape>", "q"):
        root.bind(key, lambda e: root.destroy())
    tiles, shown, state = {}, {}, dict(turn=0)

    def summary():
        try:
            return open(f"{folder}/summary").read().strip()
        except OSError:
            return ""

    def tick():
        t0 = time.time()
        names = sorted(f[:-6] for f in os.listdir(folder) if f.endswith(".shape")) if os.path.isdir(folder) else []
        for n in names:
            tiles.setdefault(n, Tile(n))
        fresh = []
        for n, t in list(tiles.items()):
            try:
                if t.load():
                    fresh.append(n)
                gone = not t.alive()
            except (OSError, ValueError, KeyError, EOFError):
                gone = n not in names
            if gone:                                      # finished: make room
                for kind in ("mesh", "shape"):
                    try:
                        os.remove(f"{folder}/{n}.{kind}")
                    except OSError:
                        pass
                del tiles[n]
        live = [n for n in sorted(tiles) if tiles[n].X is not None]
        W, H = max(canvas.winfo_width(), 300), max(canvas.winfo_height(), 200)
        cols = max(range(1, len(live) + 1), default=1,
                   key=lambda c: min(W / c, 1.15 * H / -(-len(live) // c)))
        rows = max(1, -(-len(live) // cols))
        w, h, gap = W // cols - 6, H // rows - 6, 3
        canvas.delete("all")
        for i, n in enumerate(live):
            t = tiles[n]
            if (n in fresh or t.size != (w, h)) and w > 60 and h > 100:
                try:
                    t.draw(w, h)
                    shown[n] = ImageTk.PhotoImage(t.image)
                except Exception as e:                    # one bad picture doesn't close the window
                    print(n, "not drawn:", repr(e), file=sys.stderr)
            if n in shown:
                canvas.create_image((i % cols) * (w + 6) + gap, (i // cols) * (h + 6) + gap, image=shown[n], anchor="nw")
        for n in set(shown) - set(live):
            del shown[n]
        if not live:
            canvas.create_text(W // 2, H // 2, text="No job is folding right now", fill="#969aa0", font=("DejaVu Sans", 16))
        head.config(text=f"{len(live)} jobs folding   {summary()}   {time.strftime('%H:%M:%S')}")
        state["took"] = time.time() - t0
        root.after(max(100, int(600 - 1000 * state["took"])), tick)

    def snapshot():                                       # what the window shows, for a look from elsewhere
        if state.get("took") is not None and os.environ.get("FOLDLIVE_SNAP"):
            live = [tiles[n].image for n in sorted(tiles) if tiles[n].image]
            if live:
                w, h = live[0].size
                k = max(1, round(len(live) ** 0.5))
                im = Image.new("RGB", (k * w, -(-len(live) // k) * h), BACK)
                for i, p in enumerate(live):
                    im.paste(p, ((i % k) * w, (i // k) * h))
                im.save(os.environ["FOLDLIVE_SNAP"])
                print("%d tiles, drawn in %.2f s" % (len(live), state["took"]), flush=True)
        root.after(5000, snapshot)

    root.after(50, tick)
    root.after(4000, snapshot)
    root.mainloop()


if __name__ == "__main__":
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    if len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help"):
        print(__doc__)
    else:
        window(sys.argv[1] if len(sys.argv) > 1 else os.environ.get("FOLDLIVE", FOLDER))
