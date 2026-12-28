"""Illustrate the synthetic range sweep and the separate close-path comparison."""

import numpy as np

from style import Page, GOLD, TEAL, INK, MUTED, numbers, rows


def signed(value):
    return f"{value:+.0f}".replace("-", "−")


def two():
    """Hold the synthetic horizontal bearings and ground-line angle fixed."""
    fit = rows("phase3/fit.csv")[0]
    sweep = numbers("phase3/line_sensitivity.csv")
    sweep = sweep[sweep["heading"] == -20]
    distance, first, last = (sweep[k] for k in ("initial", "first_kt", "last_kt"))
    assert np.array_equal(distance, [6, 8, 10, 15, 20, 25, 30, 35, 40, 45, 50])
    assert first[1] > 0 > last[1] and max(first[6], last[6]) < 0
    speed = float(fit["speed_kt"])
    p = Page(
        2, "Range sensitivity", "Does the assumed range matter?",
        f"Simulated straight flight at {speed:.0f} kt, starting {float(fit['horizontal_nm']):.3f} NM away horizontally.",
        "We fixed the ground line at −20° and used the same bearings at 11 ranges.",
    )
    p.text(50, 251, "Mean ground velocity along the line", 17, INK, True)
    p.text(950, 251, "Knots  /  Positive toward −20°", 13, MUTED, align="right")
    ax = p.axis(120, 299, 804, 366)
    ax.set_xlim(5, 51)
    ax.set_ylim(-475, 400)
    ax.set_xticks(distance)
    ax.set_yticks([-400, -200, 0, 200, 400])
    ax.axhline(0, color=MUTED, lw=1.4)
    ax.plot(distance, first, color=GOLD, lw=3, marker="o", ms=7)
    ax.plot(distance, last, color=TEAL, lw=3, marker="s", ms=6, ls="--")
    ax.text(16, 285, "First 3 seconds", color=GOLD, weight="bold", fontsize=14)
    ax.text(7, -307, "Final 3 seconds", color=TEAL, weight="bold", fontsize=14)
    p.text(522, 729, "Assumed starting slant range in nautical miles", 14, MUTED,
           align="center")
    p.line(766)
    for x, field, color in [(50, "Start", INK), (247, "First 3 s", GOLD),
                            (438, "Final 3 s", TEAL), (632, "Direction", INK)]:
        p.text(x, 803, field, 14, color, True)
    for y, i, description in [(863, 1, "Opposite at the ends"),
                              (924, 6, "Same at the ends")]:
        p.text(50, y, f"{distance[i]} NM", 16, INK, True)
        p.text(247, y, signed(first[i]) + " kt", 16, GOLD, True)
        p.text(438, y, signed(last[i]) + " kt", 16, TEAL, True)
        p.text(632, y, description, 15, INK)
    p.save(
        "The simulated aircraft never reversed.",
        "The 8 NM reconstruction changes direction.",
        "Only horizontal bearings match. The zero crossing is specific to this simulation, not a general cutoff.",
        "phase3/line_sensitivity.csv  /  phase3/fit.csv",
    )


def three():
    """Separate the report, assumed start, and predicted ranges."""
    data = numbers("data/geometry.csv")
    t = (data["frame"] - 1) / 30
    straight, curve = data["line_nm"], data["curve_nm"]
    assert straight[0] == curve[0] == 8 and straight[-1] == curve[-1]
    gap = straight - curve
    j = np.argmax(np.abs(gap))
    assert t[j] == 17 and gap[j] > 0
    p = Page(
        3, "Range evidence", "Where does 8 NM come from?",
        "Ryan Graves says the crew reported coming within 6–8 NM.",
        "The account does not place that distance at the first frame of the video.",
    )
    p.text(50, 251, "The starting assumption", 17, INK, True)
    p.text(50, 298, "Peings and von Rennenkampff use 8 NM in their close example.", 16)
    p.text(50, 339, "These two reconstructions share endpoints and modeled viewing directions.",
           15, MUTED)
    p.line(383)
    p.text(50, 427, "Predicted slant range", 17, INK, True)
    p.text(950, 427, "NM  /  Nautical miles", 14, MUTED, align="right")
    ax = p.axis(106, 480, 814, 382)
    ax.set_xlim(0, t[-1])
    ax.set_ylim(6.8, 8.4)
    ax.set_xticks([0, 5, 10, 15, 20, 25, 30, t[-1]],
                  ["0", "5", "10", "15", "20", "25", "30", f"{t[-1]:.1f}"])
    ax.set_yticks([6.8, 7.2, 7.6, 8.0, 8.4])
    ax.plot(t, straight, color=GOLD, lw=3)
    ax.plot(t, curve, color=TEAL, lw=3, ls="--")
    ax.plot(t[[0, -1]], straight[[0, -1]], "o", color=INK, ms=8, clip_on=False)
    ax.plot([t[j]] * 2, [curve[j], straight[j]], color=INK, lw=1.6, ls=":",
            marker="o", ms=7)
    for x, y, s, color in [
        (2, 8.335, "Straight ground line", GOLD),
        (1.4, 7.29, "Curved ground track", TEAL),
        (t[j]+0.8, straight[j]+0.1, f"{straight[j]:.3f} NM", GOLD),
        (t[j]+0.8, curve[j]+0.1, f"{curve[j]:.3f} NM", TEAL),
        (t[j]-0.8, (straight[j]+curve[j])/2, f"{t[j]:.0f} s", INK),
        (t[-1]-1.9, 6.91, f"Both end at {straight[-1]:.3f} NM", INK),
    ]:
        ax.text(x, y, s, color=color, fontsize=14, weight="bold", va="center",
                ha="right" if color == INK else "left")
    p.text(513, 930, "Elapsed model time in seconds", 14, MUTED, align="center")
    p.save(
        f"The two predictions differ by {gap[j]:.3f} NM at {t[j]:.0f} s.",
        "A timed range record could tell them apart.",
        "The audit has no synchronized radar track tied to the infrared source.",
        "review/LIMITS.md  /  data/geometry.csv  /  early/README.md",
    )
