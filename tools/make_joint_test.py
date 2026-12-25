#!/usr/bin/env python3
"""The guide of the 3 x 3 joint test, modular/joint-test/joint-test.pdf (and .png), drawn from the .stl that is printed.

    python3 tools/make_joint_test.py
"""
import os
import re
from types import SimpleNamespace

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import PolyCollection

import fold3d
import render3d
from make_twist_guide import INK, MOD, SOFT, page

DIR = os.path.join(MOD, "joint-test")
W, H, LONG = 66, 33.2, 25                                                  # as in joint-test.scad
TEETH, PLAYS = ("1.0", "1.3", "1.6"), ("0.6", "0.7", "0.8")                # mm; the slits are drawn this wide


def plate():
    """The triangles of the printed faces, flat."""
    P = np.array(re.findall(r"vertex\s+(\S+)\s+(\S+)\s+(\S+)", open(os.path.join(DIR, "joint-test.stl")).read()), float).reshape(-1, 3, 3)
    return P[(P[:, :, 2] > 0.5).all(1)][:, :, :2]


def piece(top, i, j, k=0):
    o = np.array([(j - 1) * W, (2.5 - 2 * i - k) * H + LONG / 2 - 2])      # its joint, y = 0
    c = top.mean(1) - o
    return top[(abs(c[:, 0]) < W / 2) & (c[:, 1] > -LONG - 1) & (c[:, 1] < 7)] - o


def pose(top, turn, lift):
    """One piece upright, its hooks up; the other over it, smooth side up, turned to the left."""
    A, B = piece(top, 1, 1, 0).reshape(-1, 2), piece(top, 1, 1, 1).reshape(-1, 2) * [-1, 1]
    c, s = np.cos(np.radians(turn)), np.sin(np.radians(turn))
    B = (B + [0, 30]) @ np.array([[c, s], [-s, c]]) - [0, 30]
    X = np.vstack([np.column_stack([A[:, 0], 0 * A[:, 0], A[:, 1]]), np.column_stack([B, np.full(len(B), float(lift))])])
    key, T = np.unique(np.round(np.column_stack([X, np.arange(len(X)) >= len(A)]), 4), axis=0, return_inverse=True)
    T = T.reshape(-1, 3)
    e, n = np.unique(np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1), axis=0, return_counts=True)
    col = np.where((T[:, :1] >= 0) & (key[T[:, 0], 3] > 0)[:, None], (.96, .58, .20), (.40, .64, .86))
    return key[:, :3], SimpleNamespace(tris=T, draw_edges=[(u, v, fold3d.BOUNDARY) for u, v in e[n == 1].tolist()]), col




def main():
    top = plate()
    fig, say = page("Joint test: 3 x 3 pairs", "Two folded units came apart again. This plate finds the joint that stays together.")
    say(.06, .912, "1.  Print", 12, weight="bold")
    say(.06, .890, "joint-test.stl: PETG, 2 layers of 0.3 mm, no brim, 191 x 196 mm, 17 g. Use the settings you used for the units.\n"
                   "Cut off strings in the slits.")
    say(.06, .842, "2.  Sort the pairs", 12, weight="bold")
    say(.06, .820, "Nine pairs, each of two pieces with the same holes.\n\n"
                   "Round holes: the tooth that clicks.\n"
                   "More holes: higher, so it holds better and\n"
                   "clicks in harder. Your units had 0.7 mm.\n\n"
                   "Square holes: the slit.\n"
                   "More holes: wider, so looser. Your units had 0.7 mm,\n"
                   "the same as 2 square holes.")
    ax = fig.add_axes([.545, .610, .41, .235]); ax.set_aspect("equal"); ax.axis("off")
    ax.add_collection(PolyCollection(top, facecolor="#8fb3d9", edgecolor="#8fb3d9", lw=.2)); ax.set_xlim(-132, 100); ax.set_ylim(-100, 118)
    for j in range(3):
        ax.text((j - 1) * W, 103, f"slit {PLAYS[j]}", ha="center", fontsize=8, color=INK)
    for i in range(3):
        ax.text(-118, (2 - 2 * i) * H - 2, f"tooth\n{TEETH[i]}", ha="center", va="center", fontsize=8, color=INK)
    say(.06, .590, "3.  Try every pair", 12, weight="bold")
    say(.06, .568, "Hold one piece upright, hooks up. Lay the other over it, smooth face up, turned about 20° to the left, and\n"
                   "press it down beside the hooks. Then twist it to the right until it clicks. To open it: twist to the left.")
    shots = [pose(top, 20, 14), pose(top, 20, 0), pose(top, 0, 0)]
    fit = np.vstack([X for X, _, _ in shots]) * 1.02
    for i, ((X, view, col), what) in enumerate(zip(shots, ("turned left, over it", "pressed down", "twisted right: home"))):
        im = render3d.render(X, view, az=62, el=34, size=(640, 520), ss=2, fit=fit, colors=col, crease_px=1, edge_px=1.6)
        ax = fig.add_axes([.06 + i * .30, .330, .28, .175]); ax.axis("off"); ax.imshow(np.asarray(im, np.uint8))
        fig.text(.20 + i * .30, .508, what, fontsize=9, color=SOFT, ha="center")
    say(.06, .312, "4.  Tell me what happened", 12, weight="bold")
    say(.06, .290, "Goes in: easy, hard or no. Stays, when you shake it and push on a corner: yes or no.")
    ax = fig.add_axes([.06, .085, .88, .180]); ax.axis("off"); ax.set_xlim(0, 4.02); ax.set_ylim(-.02, 3.45)
    for i in range(3):
        ax.text(.02, 2.5 - i, f"{i + 1} round hole{'s' * (i > 0)}\ntooth {TEETH[i]} mm", va="center", fontsize=9, color=INK)
        ax.text(1.5 + i, 3.12, f"{i + 1} square: slit {PLAYS[i]} mm", ha="center", fontsize=9, color=INK)
        for j in range(3):
            ax.add_patch(plt.Rectangle((1 + j, 2 - i), 1, 1, fill=False, ec="#888", lw=.8))
            ax.text(1.06 + j, 2.72 - i, "goes in:", va="center", fontsize=8, color=SOFT); ax.text(1.06 + j, 2.28 - i, "stays:", va="center", fontsize=8, color=SOFT)
    say(.06, .066, NOTE, 8, color=SOFT)
    fig.savefig(os.path.join(DIR, "joint-test.pdf")); fig.savefig(os.path.join(DIR, "joint-test.png"), dpi=110)


NOTE = ("Simulated on two folded units with the same joints. Tooth of 0.7 mm: apart when a corner is pushed with 4 to 8 N, or with 2 N if\n"
        "the slits come out 0.2 mm wider than drawn. These nine: all hold 8 N, and need 2 to 5 N on a hook. The highest tooth may leave white marks.")

if __name__ == "__main__":
    main()
