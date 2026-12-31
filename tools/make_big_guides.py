#!/usr/bin/env python3
"""The guides of the bigger models from folded units: modular/harder/*.pdf.

    python3 tools/modorder.py fold90 DIR/fold90      # for fold36, fold48, fold90 and fold120: order and pictures
    python3 tools/make_big_guides.py DIR"""
import json, math, os, sys
from textwrap import fill

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from make_twist_guide import INK, MOD, SOFT, inside, page

NAMES = {"fold36": ("cube-36", "Raised cube, 36 units", "A cube with a pyramid on every side"),
         "fold48": ("octahedron-48", "Big octahedron, 48 units", "An octahedron twice as large as the star of 12"),
         "fold90": ("dodecahedron-90", "Raised dodecahedron, 90 units", "A dodecahedron with a pyramid on every side"),
         "fold120": ("icosahedron-120", "Big icosahedron, 120 units", "An icosahedron twice as large as the ball of 30")}
COLS = ("#d9822b", "#3f7fb5", "#4f9d58", "#a0569b", "#b5473f", "#5b6770")
NEW, STEEP = "#d9822b", "#c8392b"
SEEN = 28                                                               # degrees: the pictures are taken from -62, so this lies to the right


def gauge(fig, x, top, angle, name):
    """The angle between the wings at true size on A4, 3 degrees either way in grey."""
    ax = fig.add_axes([x - 34 / 210, top - 44 / 297, 68 / 210, 44 / 297])
    ax.set_xlim(-34, 34); ax.set_ylim(-38, 6); ax.axis("off")
    at = lambda half: (32 * math.sin(math.radians(half)), -32 * math.cos(math.radians(half)))
    for side in (-1, 1):
        (a, b), (c, d), (e, f) = at((angle - 3) / 2), at((angle + 3) / 2), at(angle / 2)
        ax.fill([0, side * a, side * c], [0, b, d], color="#c4c4c4", lw=0)
        ax.plot([0, side * e], [0, f], color=INK, lw=1.0, solid_capstyle="round")
    ax.text(0, 2.5, "crease", ha="center", fontsize=8, color=SOFT)
    ax.text(0, -17 if angle > 100 else -36, name, ha="center", fontsize=11, weight="bold")


def flat(P, v, over):
    """A hollow on the map: its angle from the middle becomes the distance."""
    x, y, z = v
    if over:
        y, z = -y, -z
    r, a = math.degrees(math.acos(max(-1, min(1, z / math.hypot(x, y, z))))), math.atan2(y, x) - math.radians(SEEN)
    return np.array([r * math.cos(a), r * math.sin(a)])


def chart(ax, P, over):
    step = {k: i for i, s in enumerate(P["steps"]) for k in s["units"]}
    mine = [k for k in step if (step[k] >= P["turned"]) == over]
    at = {v: flat(P, q, over) for v, q in P["hollows"].items()}
    ends = lambda k: [str(v) for v in P["lines"][k]]
    rim = {v for k in mine for v in ends(k)}
    old = [k for k in step if k not in mine and over and any(v in rim for v in ends(k))]      # what the new ones catch
    far = max(np.linalg.norm(at[v]) for v in rim)
    edge = far * (1.24 if over else 1.06)
    small = 6.2 if P["units"] > 60 else 8
    for k in old + mine:
        a, b = (at[v] for v in ends(k))
        s = P["steps"][step[k]]
        c = "#c2c2c2" if k in old else COLS[step[k] % len(COLS)]
        ax.plot([a[0], b[0]], [a[1], b[1]], color=c, lw=4.4 if s["steep"] else 2.2, solid_capstyle="butt", zorder=1 + (k in mine))
        if s["steep"]:
            ax.plot([a[0], b[0]], [a[1], b[1]], color="white", lw=1.5, solid_capstyle="butt", zorder=1.5 + (k in mine))
        if np.abs((a + b) / 2).max() > 0.97 * edge:
            continue
        ax.text(*((a + b) / 2), str(step[k] + 1), ha="center", va="center", fontsize=small, weight="bold", color="#999" if k in old else c, bbox=dict(boxstyle="circle,pad=0.12", fc="white", ec=c, lw=.8), zorder=4)
    for v in rim:
        ax.add_patch(plt.Circle(at[v], far * .022, fc="white", ec=INK, lw=1, zorder=3))
    ax.set_xlim(-edge, edge); ax.set_ylim(-edge, edge); ax.set_aspect("equal"); ax.axis("off")


def caught(s):
    q = s["sides"]
    if q[0] == 0:
        return "A ring: side to side, all creases\nmeet in the first hollow."
    if len(set(q)) == 1:
        return f"Each catches {q[0]} side{'s' if q[0] > 1 else ''}" + (", all with\nthe same half." if s["steep"] and q[0] > 1 else ".")
    return "They catch " + ", ".join(str(x) for x in q[:-1]) + f" and {q[-1]} sides."


def steps(pdf, P, D, out):
    n, S = len(P["steps"]), P["steps"]
    for first in range(0, n, 12):
        part = range(first, min(first + 12, n))
        fig, say = page(f"The steps, {first + 1} to {part[-1] + 1}", "New units: orange, steep ones red. In every step, put the units in one after the other, all the way round.")
        for q, i in enumerate(part):
            s = S[i]
            x, y = .05 + (q % 3) * .308, .758 - (q // 3) * .232
            ax = fig.add_axes([x, y, .29, .135]); ax.axis("off"); ax.imshow(plt.imread(os.path.join(D, f"{P['name']}-{i + 1:02d}.png")))
            say(x + .008, y + .156, f"{i + 1}.  {len(s['units'])} {'steep' if s['steep'] else 'flat'} units, {s['fold']:.0f}°", 10.5, weight="bold", color=STEEP if s["steep"] else NEW)
            t = caught(s)
            if min(s["sides"]) == 4:
                t = "HARD: all four sides at once, like\nthe last unit (see the last page)."
            t += f"\nCloses {s['new']} points, {s['points']} in all." if s["new"] else "\nNo point closes yet."
            if i == P["turned"]:
                t = "TURN THE MODEL OVER.  " + t.replace("Each catches", "Each\ncatches")
            say(x + .008, y - .003, t, 8.2)
        inside(fig); pdf.savefig(fig); plt.close(fig)


def guide(name, D):
    from matplotlib.backends.backend_pdf import PdfPages
    P = json.load(open(os.path.join(D, name + ".json")))
    file, title, what = NAMES[name]
    out = os.path.join(MOD, "harder", file)
    (flat_angle, flats), (steep_angle, steeps) = ((float(a), n) for a, n in P["folds"].items())
    N, S, points = P["units"], P["steps"], P["steps"][-1]["points"]
    plates, spare = math.ceil(N / 12), math.ceil(N / 12) * 12 - N
    from collections import Counter
    deg = Counter(P["degree"].values())
    with PdfPages(out + ".pdf") as pdf:
        fig, say = page(title, f"{what}: {points} points, about {P['across'] / 10:.0f} cm across. NOT PRINTED YET.")
        say(.06, .912, "1.  Print", 12, weight="bold")
        say(.06, .890, f"The units of the ball of 30: icosa-plate-12.stl, {plates} times" + (f" ({spare} spare)" if spare else "") + f", about {N * 1.62:.0f} g.\nPETG, 2 layers of 0.3 mm, solid infill at 0°.")
        say(.06, .835, "2.  Fold: two kinds", 12, weight="bold")
        say(.06, .813, f"{flats} units to {flat_angle:.0f}° (called flat) and {steeps} units to {steep_angle:.0f}° (called steep).\nKeep them in two piles. Both kinds fold towards the smooth\nface: smooth face up, lift the two halves.\n"
                       "Fold past the angle, let it spring back, and correct it until it\nstays there by itself. Fold the steep ones slowly: if a crease\ngoes white, stop and tell me.\n"
                       "To check: print this page at 100 %, turn the unit over and hold\nits end against the drawing, the crease on the point.\nThe lines are 32 mm long.")
        gauge(fig, .79, .905, flat_angle, f"{flat_angle:.0f}°, {flats} times"); gauge(fig, .79, .762, steep_angle, f"{steep_angle:.0f}°, {steeps} times")
        say(.06, .610, "3.  Join", 12, weight="bold")
        say(.06, .588, "As in the ball of 30. Hold the new unit beside its crease and open its wings a little. Over its place, turn it about\n20° to the left. Press it down until both hooks of a side are through. Keep pressing and twist to the right until\n"
                       "every side clicks. If it gets stiff, stop, and squeeze the sides in one at a time: finger and thumb push the two\nunits past each other along that side.")
        say(.06, .497, "4.  The new rule: steep units go in with one half", 12, weight="bold", color=STEEP)
        say(.06, .475, "A steep unit only goes in while one of its halves has neighbours. Look at that half alone, as if it were a flat tile:\nturn it left, press it down and twist it right in its own plane. The other half just comes along and stays free.\n"
                       "The order on the next pages takes care of this. If you change the order and both halves of a steep gap already\nhave neighbours, take one of those neighbours out again.")
        say(.06, .384, "5.  Check as you go", 12, weight="bold")
        say(.06, .362, "Three units meet at every point.\n" + "\n".join(f"{n} hollows have {d} creases." for d, n in sorted(deg.items())) + "\nThe smooth faces are always outside.")
        say(.50, .384, "6.  Try it small first", 12, weight="bold")
        a, b = S[0], S[1]
        say(.50, .362, f"Do steps 1 and 2 with {len(a['units'])} flat and {len(b['units'])} steep units.\nPress on it from the side. If it comes apart, or\nthe steep creases crack, tell me before you\nprint the rest.")
        say(.06, .245, "How the pages work", 12, weight="bold")
        say(.06, .223, fill(f"The model is built in {len(S)} steps of {P['n']} equal units: going round once is one step. The maps show where every step goes, the pictures what you "
                            f"should have after it. Turn the model over before step {P['turned'] + 1}. A half-built model is loose: keep it cupped in your hand or lay it in a bowl.", 100))
        say(.06, .120, fill(SIM[name], 122), 8, color=SOFT)
        inside(fig); pdf.savefig(fig); fig.savefig(out + "-1.png", dpi=90); plt.close(fig)

        fig, say = page("The two maps", "Turned the same way as the pictures of the steps.")
        chart(fig.add_axes([.27, .485, .70, .432]), P, False); chart(fig.add_axes([.27, .030, .70, .432]), P, True)
        say(.05, .880, f"Steps 1 to {P['turned']}", 12, weight="bold")
        say(.05, .855, "Every line is a unit (its\ncrease), with the number\nof its step.\n\nSingle line: flat unit\nDouble line: steep unit\n\nEvery circle is a hollow,\nevery triangle a point.\n\nThe first hollow is in\nthe middle.", 9)
        say(.05, .425, f"Steps {P['turned'] + 1} to {len(S)}", 12, weight="bold")
        say(.05, .400, "The model lies on its\nfinished side.\n\nGrey: units that are\nalready there; their\nother ends lie behind.\n\nThe last hollow is in\nthe middle.", 9)
        inside(fig); pdf.savefig(fig); fig.savefig(out + "-2.png", dpi=90); plt.close(fig)

        steps(pdf, P, D, out)

        fig, say = page("The hard ones", "Where all four sides have to go in at once, from outside.")
        hard = [i for i, s in enumerate(S[:-1]) if min(s["sides"]) == 4]
        say(.06, .905, ("In this model: every unit of step " + " and ".join(str(i + 1) for i in hard) + ", and the very last one." if hard else "In this model only the very last unit."), 11, weight="bold")
        for i, t in enumerate(HARD):
            say(.06, .860 - i * .052, f"{i + 1}.", 11, weight="bold"); say(.095, .859 - i * .052, t, 9.5)
        say(.06, .580, "If it won't go in", 12, weight="bold")
        say(.06, .558, "Try a looser unit there (the ones with one round hole). Don't force it: stop if a crease goes white.")
        ax = fig.add_axes([.25, .250, .5, .27]); ax.axis("off"); ax.imshow(plt.imread(os.path.join(D, f"{name}-{len(S):02d}.png")))
        say(.06, .215, "Tell me what happened", 12, weight="bold")
        say(.06, .191, "After step 2: does it hold when you press from the side?  ______     Did a steep crease crack?  ______\n"
                       "Which step was too hard?  ______     Which step fell apart?  ______\n"
                       "Did the last unit go in?  ______     Does the model hold when you press on it?  ______")
        inside(fig); pdf.savefig(fig); plt.close(fig)
    print(out + ".pdf", os.path.getsize(out + ".pdf") // 1024, "kB")


HARD = ("Cup the model in one hand, the gap up. Thumb and fingers hold two units that face each other\nacross the gap.",
        "Open the unit's wings a little, turn it about 20° to the left over the gap, and press it down.\nCheck that all eight hooks are through.",
        "Keep pressing and twist to the right, until two sides click (the two you hold) or until it gets stiff.\nThen stop, whichever comes first: more twisting pulls the model apart.",
        "Squeeze in a side that hasn't clicked: finger and thumb push the two units past each other along\nthat side, until it clicks.",
        "Then the next side the same way, until all four have clicked.")
ONE = "Simulated with lines 0.04 mm thinner than drawn. Single units go in within the limit of 10 N on a hook. "
SIM = {"fold36": ONE + "The whole model stays together when a unit is pushed with 5 N, but it is looser than the ball of 30: corners rest 1.1 mm out of place (ball: 0.8; my limit: 0.5). "
                       "The last unit clicks in on all four sides with 8 N, about as on the ball.",
       "fold48": ONE + "The whole model stays together when a unit is pushed with 5 N, but it is looser than the ball of 30: corners rest 1.4 mm out of place (ball: 0.8; my limit: 0.5). "
                       "The last unit clicks in on all four sides with 9 N.",
       "fold90": ONE + "The whole model stays together when a unit is pushed with 5 N, but it is looser than the ball of 30: corners rest 1.4 mm out of place (ball: 0.8; my limit: 0.5). "
                       "THE LAST UNIT FAILED: twisted until two sides clicked it took 42 N and pulled the model apart. Stopping earlier, as on the last page, hasn't been tested yet.",
       "fold120": ONE + "The whole model hasn't been tested. In the 90, which is much like it, the last unit failed when it was twisted too far."}


if __name__ == "__main__":
    for name in NAMES:
        guide(name, sys.argv[1])
