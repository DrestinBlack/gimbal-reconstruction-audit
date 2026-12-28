"""Horizontal positions and a necessary sideways displacement at one sightline."""
import numpy as np
from style import Page, BG, GOLD, TEAL, INK, MUTED, numbers


def positions():
    data = numbers("data/geometry.csv")
    observer, ray = [np.column_stack([data[f"{prefix}_{k}"] for k in "xyz"])
                     for prefix in ("observer", "ray")]
    line, curve = [observer + ray * data[k][:, None] for k in ("line_nm", "curve_nm")]
    t = (data["frame"] - 1) / 30
    np.testing.assert_allclose(t, np.arange(104) / 3)
    np.testing.assert_allclose(line[[0, -1]], curve[[0, -1]], atol=1e-9, rtol=0)
    np.testing.assert_allclose(data["curve_nm"], np.linspace(8, data["line_nm"][-1], 104))
    e = (line[-1] - line[0])[:2]
    e /= np.linalg.norm(e)
    # Signed coordinates along the endpoint chord and to its right, in NM.
    basis = np.array([e, [e[1], -e[0]]]).T
    a, b = [(track[:, :2] - line[0, :2]) @ basis for track in (line, curve)]
    assert np.max(abs(a[:, 1])) < 1e-9 and np.all(np.diff(b[:, 0]) > 0)
    return data, t, a, b, ray[:, :2] @ basis


def dot(ax, x, y, color, size=7):
    ax.plot(x, y, "o", ms=size, mec=BG, mew=1.4, mfc=color, clip_on=False, zorder=6)


def one():
    data, t, a, b, _ = positions()
    turn = np.argmax(a[:, 0])
    assert turn == 77 and t[51] == 17 and np.all(np.diff(a[turn:, 0]) < 0)
    p = Page(1, "Ground tracks", "Do the sightlines require a reversal?",
             "Same 104 modeled sightlines, observer, wind and endpoints.",
             f"Both start at 8 NM and end at {data['line_nm'][-1]:.3f} NM from the observing aircraft.")
    p.text(50, 248, "Ground tracks from above", 17, INK, True)
    p.text(950, 248, "Equal scale   /   Colored dots every 5 s", 13, MUTED, align="right")
    ax = p.axis(85, 315, 824, 268)
    ax.set_xlim(0, 1.3)
    ax.set_ylim(268/824*1.3, 0)
    ax.set_axis_off()

    def caption(x, y, s, color, size=12, bold=True, align="center"):
        ax.text(x, y, s, color=color, fontsize=size, weight="bold" if bold else "normal",
                ha=align, va="center")

    def arrow(start, end, color):
        ax.annotate("", end, start, arrowprops=dict(arrowstyle="-|>", lw=2.4,
                    color=color, mutation_scale=18, shrinkA=0, shrinkB=0))

    ax.plot(*np.stack([a[51], b[51]]).T, "--", lw=1.7, color=MUTED)
    for track, c in [(a, GOLD), (b, TEAL)]:
        ax.plot(*track.T, color=c, lw=3.5, clip_on=False)
        dot(ax, *track[15:91:15].T, c)
        dot(ax, *track[51], INK, 8)
    dot(ax, 0, 0, INK, 11)
    dot(ax, *a[-1], INK, 11)
    dot(ax, *a[turn], GOLD, 9)
    caption(0, -.042, "START", INK, 11)
    caption(a[-1, 0], -.042, "END", INK, 11)
    caption(a[turn, 0], -.042, "TURN", GOLD, 11)
    arrow((.58, 0), (.665, 0), GOLD)
    arrow((1.235, 0), (1.125, 0), GOLD)
    arrow(b[26], b[29], TEAL)
    arrow(b[79], b[82], TEAL)
    caption(.395, .055, "Straight ground line", GOLD, 14)
    caption(.46, .218, "Curved track", TEAL, 14)
    caption(.46, .263, "Linear change in range", MUTED, 12, False)
    caption(1.009, .181, "17 s  /  Same sightline", INK, 11, True, "left")
    caption(1.009, .223, "Two positions", MUTED, 12, False, "left")
    ax.plot([1.09, 1.29], [.37, .37], color=MUTED, lw=2, marker="|", ms=8)
    caption(1.19, .407, "0.2 NM", MUTED, 11, False)
    p.line(611)
    p.text(50, 646, "Progress along the start-to-end line", 17, INK, True)
    p.text(950, 646, "Position along line (NM)", 13, MUTED, align="right")
    z = p.axis(106, 686, 817, 198)
    z.set_xlim(0, t[-1])
    z.set_ylim(0, 1.35)
    z.set_xticks([0, 5, 10, 15, 20, 25, 30, t[-1]], ["0","5","10","15","20","25","30","34.3"])
    z.set_yticks([0, .4, .8, 1.2])
    z.axhline(a[-1, 0], ls="--", color=MUTED, lw=1, alpha=.65)
    for track, c in [(a, GOLD), (b, TEAL)]:
        z.plot(t, track[:, 0], color=c, lw=3)
        dot(z, t[15:91:15], track[15:91:15, 0], c, 6)
    dot(z, t[turn], a[turn, 0], GOLD, 9)
    dot(z, t[-1], a[-1, 0], INK, 10)
    z.text(3, 1.15, f"Doubles back {a[turn,0]-a[-1,0]:.3f} NM", color=GOLD, weight="bold", size=13)
    z.text(18, .25, "Advances on all 103 intervals", color=TEAL, weight="bold", size=13)
    p.text(505, 951, "Elapsed model time in seconds", 13, MUTED, align="center")
    p.save("The straight track doubles back.",
           "The curved track fits the same directions without reversing.",
           f"The curve departs up to {max(b[:, 1]):.3f} NM from the line. Both paths are reconstructions.",
           "data/geometry.csv    /    verify.py")


def four():
    data, t, a, b, rays = positions()
    i, = np.flatnonzero(data["frame"] == 771)
    # Intersect the projected sightline with the perpendicular through the finish.
    beyond = (a[i, 0] - a[-1, 0]) * 1852
    ux, uy = rays[i]
    assert ux > 0 and uy < 0 and beyond > 0
    sideways = -beyond * uy / ux
    assert abs(sideways - 301.75) < 0.01
    assert b[i, 1] * 1852 > sideways and b[i, 0] < a[-1, 0]
    p = Page(4, "Straightness", "How straight could the track be?",
             "Keep the 8 NM example’s sightlines and both endpoints.",
             "A path that keeps advancing along the line cannot overshoot the finish.")
    p.text(50, 250, f"Overhead view at {t[i]:.2f} s", 17, INK, True)
    p.text(950, 250, "Model label 771   /   Equal scale", 13, MUTED, align="right")
    ax = p.axis(50, 285, 900, 540)
    ax.set_xlim(-210, 510)
    ax.set_ylim(352, -80)
    ax.set_axis_off()
    ax.fill([0,beyond,0], [0,0,sideways], color=TEAL, alpha=.06)
    ax.plot([-190, beyond], [0, 0], color=GOLD, lw=3)
    ax.annotate("", (-68, 0), (-120, 0), arrowprops=dict(arrowstyle="-|>", lw=2.3,
                mutation_scale=20, color=GOLD))
    ax.plot([0, 0], [0, sideways], color=TEAL, lw=3)
    ax.plot([0, 15, 15], [15, 15, 0], color=TEAL, lw=1.5)
    ax.plot([beyond, -60], [0, sideways*(1+60/beyond)], "--", lw=2.2, color=INK)
    dot(ax, 0, 0, INK, 12)
    dot(ax, beyond, 0, GOLD, 12)
    dot(ax, 0, sideways, TEAL, 12)
    def note(x, y, label, color, size=14, ha="center"):
        ax.text(x, y, label, color=color, fontsize=size, weight="bold", ha=ha, va="center")
    note(0, -34, "Finish", INK)
    note(beyond, -34, "Straight track", GOLD)
    note(beyond/2, 35, f"{beyond:.0f} m past", GOLD, 17)
    note(-20, 140, f"{sideways:.0f} m", TEAL, 23, "right")
    note(-20, 172, "sideways", TEAL, 14, "right")
    note(278, 150, "Same sightline", INK, 14, "left")
    note(278, 177, "in ground view", MUTED, 13, "left")
    note(25, sideways+5, "Limit for forward motion", TEAL, 14, "left")
    p.line(842)
    p.text(50, 881, "Choosing a closer point on this sightline shifts it sideways.", 16, INK, True, width=900)
    p.text(50, 931, "The teal point is abreast of the finish. Continued progress requires even more offset.",
           15, MUTED, width=900)
    p.save(f"The minimum sideways offset here is about {sideways:.0f} m.",
           "A smaller offset would require some backward motion.",
           "This lower bound applies at one sample. The reported straight line has no measured tolerance.",
           "data/geometry.csv    /    COMMENT.md    /    verify.py")
