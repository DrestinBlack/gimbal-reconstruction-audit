"""Compare the archived point-source replay and the corrected bearing forecasts."""
import numpy as np

from style import Page, GOLD, TEAL, INK, MUTED, BG, rows


FAMILIES = ("far", "near", "reverse", "free_line", "shaped")


def _angles():
    """Use the moving beam footprint and 50% contrast threshold in both models."""
    recording = rows("graphics/cloud/axis.csv")
    frames = np.array([int(row["frame_zero"]) for row in recording])
    measured = np.array([float(row["median5_deg"] or "nan") for row in recording])
    np.testing.assert_array_equal(frames, np.arange(1031))
    replay = rows("limits/replay.csv")
    models = []
    for variant in ("point", "point_axis_held"):
        records = [row for row in replay if row["test"] == variant and row["moving"] == "1"]
        samples = np.array([int(row["frame"]) for row in records])
        np.testing.assert_array_equal(samples, [70, 317, 417, 540, 655, 767, 845, 935, 1020])
        if variant == "point_axis_held":
            np.testing.assert_allclose([float(row["input_deg"]) for row in records], 43.55267)
        models.append(np.array([float(row["a50"]) for row in records]))
    columns = np.array([measured[samples], *models])
    changes = columns[:, [3, 7, 8]] - columns[:, [0, 5, 7]]
    np.testing.assert_allclose(changes, [[1.65, -81.54, -22.41],
                                         [5.41, -81.47, -26.52],
                                         [0.08, 0.50, 0.07]], atol=0.005)
    return frames, measured, samples, models, changes


def _scores():
    """Each column uses one cutoff and a 650 kt ceiling on initial ground speed."""
    forecasts = rows("review/forecast_check.csv")
    saved = {(int(r["cutoff_label"]), r["family"]): r for r in forecasts if r["cap"] == "650"}
    splits = (631, 731, 831)
    assert len(saved) == len(splits) * len(FAMILIES)
    for (_, family), fit in saved.items():
        lower, upper = (20, 50) if family == "far" else (6, 10)
        assert lower <= float(fit["initial_nm"]) <= upper
        assert float(fit["initial_ground_kt"]) <= 650
    scores = np.array([[float(saved[c, f]["future_deg"]) for c in splits] for f in FAMILIES])
    times = [(int(saved[c, "far"]["last_train_label"]) - 1) / 30 for c in splits]
    counts = [int(saved[c, "far"]["test_n"]) for c in splits]
    assert counts == [5, 4, 3]
    np.testing.assert_array_equal(scores.argmin(axis=0), [0, 0, 4])
    last = saved[splits[-1], "shaped"]
    stop = float(last["stop_s"])
    after = (int(last["first_test_label"]) - 1) / 30
    assert times[-1] < stop < after
    return times, counts, scores, stop, after


def eight():
    frames, measured, samples, models, changes = _angles()
    p = Page(8, "Optics", "Can a point make a rotating image?",
             "A single bright point has no orientation. Its image can have one.",
             "Mick West’s model lets us vary the optical angle or hold it fixed at 43.55°.")
    p.text(50, 247, "Orientation of the image’s long axis", 17, INK, True)
    p.text(950, 247, "Nine samples per simulation", 13, MUTED, align="right")
    ax = p.axis(113, 295, 822, 276)
    ax.set_xlim(0, 1030)
    ax.set_ylim(-80, 60)
    ax.set_yticks([-60, -30, 0, 30, 60], ["−60°", "−30°", "0°", "30°", "60°"])
    ax.set_xticks(range(0, 1001, 200))
    ax.axvspan(767, 935, color=TEAL, alpha=0.07, lw=0)
    ax.plot(frames, measured, color=INK, lw=1.9)
    ax.plot(samples, models[1], "s", ms=12, mfc="none", mec=GOLD, mew=1.8, clip_on=False)
    ax.plot(samples, models[0], "o", ms=7.5, mfc=TEAL, mec=BG, mew=1, clip_on=False)
    ax.text(851, -61, "Main turn", color=TEAL, fontsize=12, weight="bold", ha="center")
    labels = ["Recorded patch", "Point with fitted angle", "Point with fixed angle"]
    colors = [INK, TEAL, GOLD]
    for i, (label, color) in enumerate(zip(labels, colors)):
        y = -11 - 21 * i
        if i == 0:
            ax.plot([44, 82], [y, y], color=color, lw=2)
        else:
            ax.plot(63, y, "o" if i == 1 else "s", ms=8, mec=color,
                    mfc=color if i == 1 else "none", mew=1.6)
        ax.text(109, y, label, va="center", color=color, fontsize=13, weight="bold")
    p.text(516, 630, "Video frame, counting from zero", 13, MUTED, align="center")
    p.line(660)
    p.text(50, 695, "Change in angle", 17, INK, True)
    for x, interval in zip((480, 678, 871), ("70–540", "767–935", "935–1020")):
        p.text(x, 695, interval, 14, MUTED, True, "center")
    for i, (label, color) in enumerate(zip(labels, colors)):
        y = 753 + i * 54
        p.text(50, y, label, 15, color, True)
        for x, value in zip((480, 678, 871), changes[i]):
            p.text(x, y, f"{value:+.2f}°".replace("-", "−"), 16, color, True, "center")
    p.text(50, 920, "Recorded angles use five-frame medians. The simulation uses a 50% contrast threshold.",
           13, MUTED, width=896)
    p.text(50, 949, "Negative values mean counterclockwise rotation.", 13, MUTED)
    p.save("The fitted optics can rotate the image of a point.",
           "The same simulation overstates the early drift.",
           "The optical angles were fitted to this event. The cause of the recorded turn is open.",
           "limits/replay.csv   /   graphics/cloud/axis.csv   /   M. West")


def nine():
    times, counts, scores, stop, after = _scores()
    p = Page(9, "Forecasts", "Which path predicts later bearings?",
             "We fit each model to early directions and test it on the rest.",
             "The tests overlap. We capped the initial ground speed at 650 kt.")
    p.text(50, 247, "Error in later horizontal bearings", 17, INK, True)
    p.text(950, 247, "RMS in degrees, lower is better", 13, MUTED, align="right")
    p.text(50, 294, "Straight from 20–50 NM", 15, TEAL, True)
    p.text(471, 294, "Flexible reversal from 6–10 NM", 15, GOLD, True)
    ax = p.axis(237, 335, 700, 270)
    ax.set_xlim(0, 0.405)
    ax.set_ylim(2.5, -0.5)
    ax.set_xticks([0, 0.1, 0.2, 0.3, 0.4])
    ax.set_yticks([])
    for i, (t, n) in enumerate(zip(times, counts)):
        y = 380 + 90 * i
        p.text(50, y - 15, f"Fit to {t:.2f} s", 14, INK, True)
        p.text(50, y + 16, f"{n} later bearings", 13, MUTED)
        for group, offset, color in ((0, -0.16, TEAL), (-1, 0.16, GOLD)):
            value = scores[group, i]
            ax.barh(i + offset, value, height=0.23, color=color)
            ax.text(value + 0.007, i + offset, f"{value:.3f}°",
                    color=color, va="center", fontsize=13, weight="bold")
    p.line(660)
    p.text(50, 697, "All five models", 17, INK, True)
    positions = (538, 712, 885)
    for x, t in zip(positions, times):
        p.text(x, 697, f"{t:.2f} s", 14, MUTED, True, "center")
    labels = ("Distant straight", "Nearby straight", "Reversal, fixed heading",
              "Reversal, free heading", "Reversal, free heading and speed profile")
    for i, (label, values) in enumerate(zip(labels, scores)):
        color = (TEAL, INK, INK, INK, GOLD)[i]
        y = 749 + 46 * i
        p.text(50, y, label, 14, color, i in (0, 4), width=414)
        for x, value, best in zip(positions, values, scores.min(axis=0)):
            p.text(x, y, f"{value:.4f}°", 15, color, value == best, "center")
    p.save("A distant straight track leads in the first two tests.",
           "A nearby reversal leads on the last three bearings.",
           f"Its fitted stop at {stop:.2f} s falls in a gap from {times[-1]:.2f} to {after:.2f} s. The bearings cannot verify it.",
           "review/forecast_check.csv   /   Peings sweep data")
