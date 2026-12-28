#!/usr/bin/env python3
"""The guides of the test prints: modular/twist-tiles/first-print.pdf, modular/next-print/next-print.pdf and star.pdf,
modular/icosahedron/icosahedron.pdf (and .png).

    python3 tools/make_twist_guide.py        # pictures: tools/modfilm.py --stills and --stages, in the proof folders
"""
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

MOD = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "modular")
DIR = os.path.join(MOD, "twist-tiles")
INK, SOFT = "#222", "#666"


def picture(fig, box, name, crop=0.0, of="twist-tiles"):
    ax = fig.add_axes(box); ax.axis("off")
    im = plt.imread(os.path.join(MOD, of, "proof", name))
    h, w = im.shape[:2]
    ax.imshow(im[int(crop * h):int((1 - crop) * h)])


def main():
    fig = plt.figure(figsize=(8.27, 11.69))
    say = lambda x, y, s, size=9.5, **k: fig.text(x, y, s, fontsize=size, color=k.pop("color", INK), va="top", linespacing=1.45, **k)
    say(.06, .972, "Twist tiles: first test print", 17, weight="bold")
    say(.06, .943, "twisttiles-first-print.stl: three tetrahedra of 4 flat tiles, no folds, no glue. It works in the simulator;\nthis print is to find out whether it works in your hands.", color=SOFT)
    say(.06, .902, "1.  Print", 12, weight="bold")
    say(.06, .880, "PETG, 0.6 mm thick (2 layers of 0.3 mm, or 3 of 0.2), 100 % infill, no brim. The face on the glass goes outside.\n"
                   "The joints are only 0.1 mm loose, so set elephant foot compensation as you normally do, and cut off strings.")
    say(.06, .838, "2.  Choose the row that fits", 12, weight="bold")
    say(.06, .816, "The rows are the same tile, a little smaller each time: one hole: as drawn. Two holes: every line\n"
                   "0.05 mm further in. Three holes: 0.1 mm. Try two tiles of each row together, and take the tightest row\nthat still clicks without forcing. Don't mix rows.")
    say(.06, .756, "3.  Put it together", 12, weight="bold")
    say(.06, .734, "Always the same move, smooth faces outside. Hold the new tile over its place, turn it about 30° to the left\n"
                   "and press it down flat. Then twist it to the right, like closing a jar, until it clicks. Push on the hooks.")
    w, h, y0 = .225, .137, .545
    for r, (tile, text) in enumerate((("tile2", "Second tile:\none side catches."), ("tile3", "Third tile:\ntwo sides at once."), ("tile4", "Last tile: all three\nsides at once, from\noutside only."))):
        y = y0 - r * (h - .006)
        say(.06, y + .095, text, 10)
        for i, what in enumerate(("over its place", "turned left, pressed flat", "twisted right: home")):
            picture(fig, [.27 + i * (w + .005), y, w, h], f"tetrahedron-{tile}-{i + 1}.png")
            if r == 0:
                fig.text(.27 + i * (w + .005) + w / 2, y0 + h + .006, what, fontsize=9, color=SOFT, ha="center")
    picture(fig, [.05, .165, .22, .115], "joint-2.png", .06); picture(fig, [.27, .165, .22, .115], "joint-3.png", .06)
    say(.51, .272, "One joint from close by. Each tile's neck stands in the\nother tile's slit. At the end of the twist the neck climbs\nover a low tooth: that is the click.\n\n"
                   "To open it again: twist to the left.")
    say(.06, .150, "4.  Tell me what happened", 12, weight="bold")
    say(.06, .128, "Which row fits:  1    2    3    none, too tight    none, too loose\n"
                   "Does the last tile go in from outside?  ______     Does it click?  ______\n"
                   "Widest gap along an edge:  ______ mm     Does it stay together when you shake it?  ______\n"
                   "Anything that bent for good (white marks) or broke?  __________________________________")
    say(.06, .036, "Simulated for this print: 5 to 7 N to press, 2 to 5 N on each hook to twist, and edges closed to about 0.5 mm if the slits come out as drawn.\n"
                   "With slits 0.05 mm looser the edges gape 0.6 mm, with 0.15 mm looser 1.5 mm. That is why there are three rows.", 8, color=SOFT)
    fig.savefig(os.path.join(DIR, "first-print.pdf")); fig.savefig(os.path.join(DIR, "first-print.png"), dpi=110)


def page(title, sub):
    fig = plt.figure(figsize=(8.27, 11.69))
    say = lambda x, y, s, size=9.5, **k: fig.text(x, y, s, fontsize=size, color=k.pop("color", INK), va="top", linespacing=1.45, **k)
    say(.06, .972, title, 17, weight="bold"); say(.06, .943, sub, 10, color=SOFT)
    return fig, say


def rows(fig, say, y0, w, h, steps, heads, of):
    for r, (name, text) in enumerate(steps):
        y = y0 - r * (h + .002)
        say(.06, y + .100, text, 10)
        for i, what in enumerate(heads):
            picture(fig, [.27 + i * (w + .005), y, w, h], f"{name}-{i + 1}.png", of=of)
            if r == 0:
                fig.text(.27 + i * (w + .005) + w / 2, y0 + h + .004, what, fontsize=9, color=SOFT, ha="center")


def following():
    from matplotlib.backends.backend_pdf import PdfPages
    out = os.path.join(MOD, "next-print", "next-print")
    with PdfPages(out + ".pdf") as pdf:
        fig, say = page("Next test: a cube", "next-print.stl, page 1: the 6 flat square tiles, in the fit you liked best (two holes)")
        say(.06, .912, "1.  Print the plate", 12, weight="bold")
        say(.06, .890, "PETG, 2 layers of 0.3 mm, no brim, 200 x 200 mm. The face on the glass goes outside.\n"
                       "The 6 plain tiles are the cube, the 3 with a dashed line across are for page 2.")
        say(.06, .846, "2.  Put the cube together", 12, weight="bold")
        say(.06, .824, "The same move as the tetrahedra, smooth faces outside: hold the new tile over its place, turn it\n"
                       "about 20° to the left and press it down flat. Then twist it right until it clicks. Push on the hooks.")
        rows(fig, say, .628, .225, .143, (("cube-tile2", "Second tile:\none side catches."), ("cube-tile3", "Third and fourth tile:\ntwo sides at once."),
                                          ("cube-tile4", "Fifth tile:\nthree sides at once."), ("cube-last", "Last tile: all four\nsides at once, from\noutside only.")),
             ("over its place", "turned left, pressed flat", "twisted right: home"), "twist-tiles")
        say(.06, .175, "To open it again: twist a tile to the left.")
        say(.06, .148, "3.  Tell me what happened", 12, weight="bold")
        say(.06, .126, "Does the last tile go in from outside?  ______     Is it harder than the tetrahedron?  ______\n"
                       "Widest gap along an edge:  ______ mm     Does it stay together when you shake it?  ______")
        say(.06, .046, CUBE, 8, color=SOFT)
        pdf.savefig(fig); fig.savefig(out + "-1.png", dpi=110)

        fig, say = page("Next test: the folded unit", "next-print.stl, page 2: 3 squares with a crease and the same twist lock. They make a double pyramid.")
        say(.06, .912, "1.  Fold", 12, weight="bold")
        say(.06, .890, "The crease is the dashed line. The smooth face stays outside and the\n"
                       "groove goes inside, so the crease is a ridge. Fold each unit well past\n"
                       "the angle on the right, let it spring back, and correct it until it\n"
                       "stays at that angle when nobody holds it.\n"
                       "This matters. Up to 3° too open is fine, too closed pulls the joints apart;\n"
                       "6° off either way, the last unit gets very stiff to turn.\n"
                       "To check: print this page at 100 %, stand the unit on the drawing with its\n"
                       "crease on the point, and look down along the crease.")
        gauge(fig, .80, .858)
        say(.06, .735, "2.  Put it together", 12, weight="bold")
        say(.06, .713, UNITS)
        rows(fig, say, .440, .225, .17, (("one-hook/fold3-unit2", "Second unit:\ntwo sides catch. The two\nstay loose: hold them."), ("one-hook/fold3-last", "Last unit: all four\nsides at once, from\noutside only.")),
             ("open, over its place", "turned left, pressed down", "twisted right: home"), "fold-units")
        say(.06, .262, "To open it again: twist a unit to the left.")
        say(.06, .235, "3.  Tell me what happened", 12, weight="bold")
        say(.06, .213, "Does the last unit go in from outside?  ______     Do all four sides click?  ______\n"
                       "Widest gap along an edge:  ______ mm     Does it stay together when you shake it?  ______\n"
                       "Did a crease break or go white?  ______     Did the creases keep their angle?  ______")
        say(.06, .062, FOLD, 8, color=SOFT)
        pdf.savefig(fig); fig.savefig(out + "-2.png", dpi=110)


def gauge(fig, x, y, long=32, angle=109.5, name="110°"):
    """The angle between the two wings, at true size on A4: sides of 32 mm, and 3 degrees either way in grey."""
    ax = fig.add_axes([x - 34 / 210, y - 12 / 297, 68 / 210, 36 / 297]); ax.set_xlim(-34, 34); ax.set_ylim(-24, 12); ax.axis("off")
    at = lambda half, r: (r * math.sin(math.radians(half)), -r * math.cos(math.radians(half)))
    for side in (-1, 1):
        x1, y1 = at((angle - 3) / 2, long); x2, y2 = at((angle + 3) / 2, long)
        ax.fill([0, side * x1, side * x2], [0, y1, y2], color="#c4c4c4", lw=0)
        x1, y1 = at(angle / 2, long); ax.plot([0, side * x1], [0, y1], color=INK, lw=1.0, solid_capstyle="round")
    ax.text(0, -11 if angle < 120 else -13, name, ha="center", fontsize=10); ax.text(0, 3, "crease", ha="center", fontsize=8, color=SOFT); ax.text(0, -22, "each line is 32 mm long", ha="center", fontsize=7, color=SOFT)


def star():
    from matplotlib.backends.backend_pdf import PdfPages
    out = os.path.join(MOD, "next-print", "star")
    with PdfPages(out + ".pdf") as pdf:
        fig, say = page("Star of 12 folded units, version 2", "One square with a crease, 12 times: a star with 8 points, about 14 cm across. Two hooks on every side.")
        say(.06, .912, "1.  Print 3 units first", 12, weight="bold")
        say(.06, .890, "star-v2-1-try-3.stl: PETG, 2 layers of 0.3 mm, no brim, 200 x 70 mm. They make one point of the star.\n"
                       "Their joint is the best one of the joint test (2 round, 3 square holes). Don't mix them with the earlier units.\n"
                       "If they click and hold, print star-v2-2-other-9.stl (200 x 200 mm) and build on.")
        say(.06, .820, "2.  Fold", 12, weight="bold")
        say(.06, .798, "The crease is the dashed line. The smooth face is the outside of the\n"
                       "star, and here the units fold towards it: hold the unit with the\n"
                       "smooth face up and lift the two halves: the crease is a valley.\n"
                       "It is a gentle fold. Fold well past the angle on the right, let it spring\n"
                       "back, and correct it until the unit stays at that angle by itself.\n"
                       "To check: print this page at 100 %, turn the unit over, hold its\n"
                       "end against the drawing with the crease on the point.")
        gauge(fig, .81, .762, angle=GAUGE, name="141°")
        say(.06, .655, "3.  One point: 3 units", 12, weight="bold")
        say(.06, .633, STAR)
        rows(fig, say, .372, .225, .17, (("fold12-have1", "Second unit: one side,\ntwo hooks. Hold the\npair, it still swings."), ("fold12-have2", "Third unit: two sides.\nThat closes one point.\nIts outer halves still\nswing on their creases.")),
             ("open, over its place", "turned left, pressed down", "twisted right: home"), "fold-units")
        say(.06, .180, "To open it again: twist a unit to the left.")
        say(.06, .150, "Tell me before you print the other 9:", 12, weight="bold")
        say(.06, .126, "Do both hooks of every side click?  ______     Widest gap along an edge:  ______ mm\n"
                       "Does the point stay together when you shake it?  ______     Did a crease break or go white?  ______")
        pdf.savefig(fig); fig.savefig(out + "-1.png", dpi=110)

        fig, say = page("Star of 12 folded units: building it", "The smooth faces stay outside. New units are orange.")
        for i, (head, text) in enumerate((("4 in a ring", "Side to side, their four\ncreases meet in one place.\n(You can also start from the\nfirst 3: it becomes the\nsame star.)"),
                                          ("4 round the middle", "One in each gap between two\nunits. Each closes a tip of\nthree wings. The half-built\nstar is loose: hold it."),
                                          ("Turn over, 4 more", "They meet in one place again.\nThe last one catches with all\nfour sides at once, from\noutside only."))):
            x = .055 + i * .305
            picture(fig, [x, .700, .29, .20], f"fold12-stage{i + 1}.png", of="fold-units")
            say(x + .01, .925, f"{i + 1}.  {head}", 11, weight="bold"); say(x + .01, .695, text, 9)
        say(.06, .590, "The last unit", 12, weight="bold")
        say(.06, .568, "Cup the star in one hand, thumb and fingers on two units across the gap from each other. The same move,\n"
                       "down until all eight hooks are through, then right until those two sides click. Stop there: more twisting\n"
                       "pulls the star apart. Squeeze in the other two, one at a time: push the units past each other along the side.")
        rows(fig, say, .312, .225, .17, (("fold12-have3", "With three sides."), ("fold12-last", "The last one:\nall four sides.")),
             ("open, over its place", "turned left, pressed down", "twisted right: home"), "fold-units")
        say(.06, .138, "Tell me what happened", 12, weight="bold")
        say(.06, .116, "Does the last unit go in from outside?  ______     Widest gap along an edge:  ______ mm\n"
                       "Does the star hold when you press on it?  ______     Did the creases keep their angle?  ______")
        say(.06, .062, STARRED, 8, color=SOFT)
        pdf.savefig(fig); fig.savefig(out + "-2.png", dpi=110)



RINGS = ("#d9822b", "#3f7fb5", "#4f9d58", "#a0569b", "#444444")


def ball_map(ax):
    """The ball of 30 flattened out, seen from its first hollow: hollows are circles, units the lines
    between them (their creases), points the triangles. Numbers: the order in which every unit after the
    first has a neighbour to catch. The last hollow is the outer circle, all of it one place."""
    P = lambda r, d: np.array([r * math.sin(math.radians(d)), r * math.cos(math.radians(d))])
    top, ring, low = np.zeros(2), [P(1.25, 72 * k) for k in range(5)], [P(2.35, 72 * k + 36) for k in range(5)]
    end = [P(3.45, 72 * k + 36) for k in range(5)]
    L = [(top, ring[k], 0) for k in range(5)] + [(ring[k], ring[(k + 1) % 5], 1) for k in range(5)]
    for k in range(5):
        L += [(ring[k], low[(k + 4) % 5], 2), (ring[k], low[k], 2)]
    L += [(low[k], low[(k + 1) % 5], 3) for k in range(5)] + [(low[k], end[k], 4) for k in range(5)]
    ax.add_patch(plt.Circle((0, 0), 3.45, fill=False, color="#bbb", lw=7))
    for i, (a, b, s) in enumerate(L):
        ax.plot([a[0], b[0]], [a[1], b[1]], color=RINGS[s], lw=3, solid_capstyle="round", zorder=1)
        ax.text(*((a + b) / 2), str(i + 1), ha="center", va="center", fontsize=8.5, weight="bold", color=RINGS[s], bbox=dict(boxstyle="circle,pad=0.16", fc="white", ec=RINGS[s], lw=1), zorder=3)
    for q in [top] + ring + low:
        ax.add_patch(plt.Circle(q, .12, fc="white", ec=INK, lw=1.2, zorder=2))
    hub = lambda i: {("Z",) if np.hypot(*q) > 3 else tuple(q.round(3)) for q in L[i][:2]}
    line = {frozenset(hub(i)) for i in range(30)}
    beside = lambda a, b: a != b and len(hub(a) & hub(b)) == 1 and frozenset(hub(a) ^ hub(b)) in line
    caught = [sum(beside(i, j) for j in range(i)) for i in range(30)]
    assert caught[1:] == [1, 1, 1, 2] + [2] * 5 + [1] + [2] * 8 + [3] + [2] * 5 + [2, 3, 3, 3, 4] and all(sum(beside(i, j) for j in range(30)) == 4 for i in range(30)), caught
    ax.set_xlim(-3.7, 3.7); ax.set_ylim(-3.7, 3.7); ax.set_aspect("equal"); ax.axis("off")
    return L


def inside(fig):
    fig.canvas.draw()
    out = [t.get_text() for t in fig.texts if t.get_window_extent().x1 > 0.97 * fig.bbox.width]
    assert not out, out


def ball():
    from matplotlib.backends.backend_pdf import PdfPages
    out = os.path.join(MOD, "icosahedron", "icosahedron")
    heads = ("open, over its place", "turned left, pressed down", "twisted right: home")
    with PdfPages(out + ".pdf") as pdf:
        fig, say = page("Icosahedron of 30 units", "A ball with 20 points and 12 hollows, about 16.5 cm across. Next page: the order. Then: the last unit.")
        say(.06, .912, "1.  Fold all the units", 12, weight="bold")
        say(.06, .890, "The crease is the dashed line. The smooth face is the outside of the\n"
                       "ball, and the units fold towards it: hold the unit with the smooth\n"
                       "face up and lift the two halves: the crease is a valley.\n"
                       "Fold well past the angle on the right, let it spring back, and correct\n"
                       "it until the unit stays at that angle by itself.\n"
                       "To check: print this page at 100 %, turn the unit over, hold its\n"
                       "end against the drawing with the crease on the point.")
        gauge(fig, .81, .855, angle=112.3, name="112°")
        say(.06, .742, "2.  Join two units, then a third", 12, weight="bold")
        say(.06, .720, "Hold the new unit beside its crease, a little towards the two tips, and open its wings a little.\n"
                       "Over its place, turn it about 20° to the left. Press it down until the hooks are through the slits.\n"
                       "Keep pressing, and twist it to the right until every side clicks. Both hooks of a side must be through:\n"
                       "look before you twist. If a hook lies on top of the other unit, lift, turn a little further left and press again.")
        rows(fig, say, .440, .225, .17, (("icosa-have1", "Second unit: one side,\ntwo hooks. Hold the\npair, it still swings."), ("icosa-have2", "Third unit: two sides.\nThree wings now make\none point of the ball.")), heads, "icosahedron")
        say(.06, .250, "3.  Two rules build the whole ball", 12, weight="bold")
        say(.06, .228, "Three units meet at every point.  Five creases meet at every hollow.", 11)
        say(.06, .200, "If you lose the way, look at the hollows: one with fewer than five creases still needs units. Never put six\n"
                       "round one. The smooth faces are always outside.")
        say(.06, .140, "A side that won't click: squeeze it. With finger and thumb, push the two units past each other along that\n"
                       "side, the way they were twisting.   To open a joint: twist the unit to the left.")
        inside(fig); pdf.savefig(fig); fig.savefig(out + "-1.png", dpi=110)

        fig, say = page("The order", "New units are orange in the pictures. The numbers are on the map below.")
        for i, (head, text) in enumerate((("1 to 5: a ring", "Side to side, their five creases meet in\none hollow. The fifth catches with two\nsides and closes the ring."),
                                          ("6 to 10: round the ring", "One in each gap between two units, two\nsides each. Every one closes a point.\nNow test it: press from the side."),
                                          ("11 to 20: down the sides", "Two at every hollow on the rim, so that\neach has its five creases. You have a\nbowl with 10 points. Hold it: it's loose."),
                                          ("21 to 25: turn it over", "The open side is up now. One in each\ngap round the rim, two sides each.\nThat makes 15 points."),
                                          ("26 to 30: the last hollow", "Their creases meet in one place again.\nThe first catches with two sides, the next\nthree with three, the last with all four.\nIf it gets stiff, squeeze the sides in."))):
            x, y = .055 + (i % 3) * .305, .728 - (i // 3) * .268
            picture(fig, [x, y, .29, .165], f"icosa-stage{i + 1}.png", of="icosahedron")
            say(x + .01, y + .185, head, 11, weight="bold", color=RINGS[i]); say(x + .01, y - .004, text, 8.6)
        say(.675, .645, "The map", 11, weight="bold")
        say(.675, .623, "The ball flattened out, seen from\nthe first hollow. Every line is a unit\n(its crease), every circle a hollow,\nevery triangle a point.\n\n"
                        "The grey ring outside is one single\nplace: the last hollow, where\n26 to 30 meet.\n\nAnother order can work too, as\nlong as you keep to the two rules.", 9)
        ball_map(fig.add_axes([.19, .010, .62, .375]))
        inside(fig); pdf.savefig(fig); fig.savefig(out + "-2.png", dpi=110)

        fig, say = page("The last unit", "This is the hard one: all four sides have to go in at once, from outside.")
        rows(fig, say, .700, .225, .19, (("icosa-last", "Number 30,\nall four sides."),), heads, "icosahedron")
        for i, t in enumerate(BALL):
            say(.06, .672 - i * .052, f"{i + 1}.", 11, weight="bold"); say(.095, .671 - i * .052, t, 10)
        say(.06, .372, "If it won't go in", 12, weight="bold")
        say(.06, .350, "Try one of the 3 looser units (one round hole) as the last one. In the simulator it needs less force,\n"
                       "but the ball doesn't sit any straighter, so use a normal unit if you can. Don't force it: stop if a\n"
                       "crease goes white.")
        say(.06, .270, "Tell me what happened", 12, weight="bold")
        say(.06, .246, "After 10 units: does it hold when you press from the side?  ______     Do the edges sit straight?  ______\n"
                       "Did the last unit go in?  ______     With a looser one?  ______     Widest gap along an edge:  ______ mm\n"
                       "Does the ball hold when you press on it?  ______     Did a hook or a crease break?  ______")
        say(.06, .100, BALLED, 8, color=SOFT)
        inside(fig); pdf.savefig(fig); fig.savefig(out + "-3.png", dpi=110)


BALL = ("Cup the ball in one hand, the gap up. Thumb and fingers hold two units that face each other\nacross the gap.",
        "Open the unit's wings a little, turn it about 20° to the left over the gap, and press it down.\nCheck that all eight hooks are through.",
        "Keep pressing and twist to the right, only until two sides click. They are the two you hold. Then stop:\nmore twisting pulls the ball apart.",
        "Squeeze in the third side: finger and thumb push the two units past each other along that side.",
        "Then the fourth side the same way.")
BALLED = ("Simulated, with lines from exactly as drawn down to 0.08 mm thinner: 7 to 8.5 N to press a unit down. On a hook, 2 to 6 N for the\n"
          "second and third unit, 6 to 10 N for the last one, which closes to 0.35 to 0.61 mm. After a push of 5 N the ball comes back to\n"
          "1.1 mm open or less. The order was worked out from the shape; only the second, third and last unit, and one with three\n"
          "neighbours, were simulated going in.")


GAUGE = 141.1
STAR = ("Open the new unit's wings a little, turn it about 20° to the left over its place and let it down until the hooks\n"
        "are through. Press with fingertips beside the hooks, not on the crease. Then twist right until it clicks.")
STARRED = ("Simulated only: 6 to 7 N to press the last unit down, 8 to 10 N on each hook until it clicks, 7 to 10 N to squeeze a side in. That is stiff.\n"
           "Edges close to 0.35 mm if the slits print 0.1 mm tighter than drawn, 0.44 mm as drawn. The finished star comes back after 5 N, any way.")
UNITS = ("Hold the new unit over the gap with its two wings opened out a little, turn it about 20° to the left\n"
         "and let it down until the hooks are through. Press with fingertips beside the hooks, not on the crease.\n"
         "Then twist it to the right until it clicks, and stop there. For the last unit, your other hand keeps\n"
         "the two others at their angle.")
CUBE = ("Simulated for this plate: about 6 N to press and 8 N on each hook to twist (the tetrahedron: 5 N); 11 N if the plastic is rougher\n"
        "than I think. Edges closed to 0.5 mm without any friction, and it comes back after 5 N on a tile, any way.")
FOLD = ("Simulated for this plate, creases at the right angle: about 6 N to press and 7 N on each hook to twist, 10 N if the plastic is rougher\n"
        "than I think. Edges closed to 0.2 mm without any friction, and it comes back after 5 N on a unit, any way.")


if __name__ == "__main__":
    main()
    following()
    star()
    ball()
