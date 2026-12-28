"""Three views of the archived leveling results, with no video reprocessing."""
import numpy as np

from style import Page, GOLD, TEAL, INK, MUTED, numbers


RULES = ("additive", "projection")
COLORS = (GOLD, TEAL)


def _paths():
    table = numbers("leveling/paths.csv")
    np.testing.assert_array_equal(table["frame"], np.arange(0, 1031, 10))
    return table


def _streak_errors():
    """Separate absolute errors for two image strips at each smoothing level."""
    table = numbers("leveling/texture.csv")
    settings = [(sigma, top) for sigma in (2, 4, 8) for top in (282, 335)]
    result = np.zeros((2, 6, 2))
    for i, (sigma, top) in enumerate(settings):
        subset = table[(table["sigma"] == sigma) & (table["top"] == top)]
        np.testing.assert_array_equal(subset["frame"], np.arange(0, 1031, 10))
        early = subset["frame"] < 500
        for j, period in enumerate((subset[early], subset[~early])):
            result[j, i] = [np.mean(period[rule]) for rule in RULES]
    assert np.all(result[0, :, 0] > result[0, :, 1])
    assert np.any(result[1, :, 0] < result[1, :, 1])
    assert np.any(result[1, :, 0] > result[1, :, 1])
    return result


def _drop_pairs():
    """Signed net drop from the first to last frame, in degrees (down positive)."""
    table = numbers("leveling/flow_summary.csv")
    rigid = table[table["method"] == "rigid"]
    patches = _paths()[-1]
    rows = []
    for lag in (10, 5, 2):
        data = rigid[rigid["lag"] == lag]
        rows.append([data["drop"][data["rule"] == rule].item() for rule in RULES])
    rows.append([patches[rule] for rule in RULES])
    np.testing.assert_allclose(rows[0], [0.35833, 0.02748], atol=0.00001)
    return np.asarray(rows)


def five():
    drops = _drop_pairs()
    p = Page(5, "Camera orientation", "How far does the view seem to dip?",
             "We track the same clouds, then change how we level the image.",
             "Each pair shows two ways to infer the horizontal from the aircraft’s attitude.")
    p.text(50, 253, "Net downward shift", 18, INK, True)
    p.text(950, 253, "Navy video frames 0 to 1,030", 13, MUTED, False, "right")
    p.text(251, 310, "Bank plus pitch", 15, GOLD, True)
    p.text(550, 310, "Projected up", 15, TEAL, True)

    ax = p.axis(252, 352, 684, 488)
    ax.set(xlim=(0, 0.44), ylim=(3.5, -0.5))
    ax.set_xticks([0, 0.1, 0.2, 0.3, 0.4], ["0°", "0.1°", "0.2°", "0.3°", "0.4°"])
    ax.set_yticks([])
    for i, step in enumerate((10, 5, 2, 10)):
        y = 352 + 122 * (i + 0.5)
        p.text(50, y - 16, "Optical flow" if i < 3 else "Patch tracking", 14, INK, True)
        p.text(50, y + 16, f"{step} frames apart", 13, MUTED)
        for j, color in enumerate(COLORS):
            value = drops[i, j]
            pos = i + (j - 0.5) * 0.30
            ax.barh(pos, value, height=0.22, color=color)
            ax.text(value + 0.008, pos, f"{value:.4f}°", va="center",
                    color=color, fontsize=13, weight="bold")
    p.text(50, 914, "The last pair uses HeraldOTSS’s cloud patches as a cross-check.", 14, MUTED)
    p.save("The leveling rule changes the apparent dip.",
           "Both trackers show a smaller drop with projected up.",
           "The trackers share a video and attitude data. The camera’s actual leveling rule is unknown.",
           "leveling/flow_summary.csv + paths.csv  /  HeraldOTSS")


def six():
    errors = _streak_errors()
    p = Page(6, "Cloud angles", "Which rule levels the cloud streaks?",
             "If the streaks run level, smaller angles mean a closer match.",
             "We measure the tilt in two strips of each image at three levels of blur.")
    p.text(50, 250, "Mean absolute tilt", 18, INK, True)
    p.text(645, 250, "Bank plus pitch", 14, GOLD, True, "center")
    p.text(950, 250, "Projected up", 14, TEAL, True, "right")
    p.text(50, 321, "Blur / strip", 13, MUTED)
    for i, x in enumerate((185, 600)):
        heading = ("Frames 0 to 490", "Frames 500 to 1,030")[i]
        p.text(x + 170, 321, heading, 15, INK, True, "center")
        ax = p.axis(x, 354, 340, 510)
        ax.set(xlim=(0, 10), ylim=(5.5, -0.5))
        ax.set_xticks(range(0, 11, 2), [f"{v}°" for v in range(0, 11, 2)])
        ax.set_yticks([])
        for j, (a, b) in enumerate(errors[i]):
            if i == 0:
                y = 354 + (j + 0.5) * 85
                p.text(50, y - 11, f"{(2, 4, 8)[j // 2]} px", 14, INK, True)
                p.text(50, y + 14, ("Upper", "Lower")[j % 2], 12, MUTED)
            ax.plot([a, b], [j - 0.09, j + 0.09], color=MUTED, lw=1.5)
            for value, direction, color in ((a, -1, GOLD), (b, 1, TEAL)):
                marker = "o" if direction == -1 else "s"
                ax.plot(value, j + direction * 0.09, marker, color=color, ms=8)
                ax.text(value, j + direction * 0.295, f"{value:.2f}°", color=color,
                        weight="bold", ha="center", va="center", fontsize=11)
    for y in (524, 694):
        p.line(y)
    p.text(50, 935, "Every tenth frame contributes equally. Blur is measured in pixels.", 14, MUTED)
    p.save("Projected up comes closer in all six early tests.",
           "Later, the result depends on how much we blur the image.",
           "Clouds can slope. Nearby frames also share texture, so these tests are related.",
           "leveling/texture.csv  /  Cloud streak test after Mick West")


def seven():
    table = _paths()
    t = table["frame"]
    k = np.flatnonzero(t == 600).item()
    p = Page(7, "Timing", "Does the dip fit a close approach?",
             "We test two height histories on the same 8 NM approach.",
             "For each comparison we rotate the panorama to match the first and last values.")
    p.text(50, 251, "Apparent drop minus predicted drop", 17, INK, True)
    p.text(950, 251, "Gap at frame 600", 13, MUTED, False, "right")
    p.text(712, 292, "Bank plus pitch", 13, GOLD, True, "center")
    p.text(948, 292, "Projected up", 13, TEAL, True, "right")
    panels = (("fixed", "Fixed height difference"), ("figure6", "Changing height difference"))
    for i, (key, title) in enumerate(panels):
        y = 336 + 305 * i
        p.text(50, y, title, 16, INK, True)
        ax = p.axis(132, y + 36, 793, 192)
        ax.set(xlim=(0, 1030), ylim=(-0.04, 0.36))
        ax.set_yticks([0, 0.15, 0.30], ["0°", "0.15°", "0.30°"])
        ax.set_xticks([0, 200, 400, 600, 800, 1030])
        ax.axhline(0, lw=1, color=MUTED)
        ax.axvline(600, ls="--", color=MUTED)
        for j, (rule, color) in enumerate(zip(RULES, COLORS)):
            error = table[f"{rule}_{key}"] - table[key]
            np.testing.assert_allclose(error[[0, -1]], 0, atol=1e-9)
            ax.plot(t, error, color=color, lw=3, ls="-" if j == 0 else "--")
            ax.plot(600, error[k], "o" if j == 0 else "s", color=color, ms=9)
            p.text((712, 887)[j], y, f"{error[k]:+.3f}°", 16, color, True, "center")
    p.text(50, 935, "Navy video frame   /   Dashed line at 600 (about 20 seconds)", 14, MUTED)
    p.save("Both rules miss the timing at a fixed height gap.",
           "Projected up tracks the changing-height replay closely.",
           "Each curve gets its own rotation. This tests shape only and cannot determine range.",
           "leveling/paths.csv  /  HeraldOTSS + West  /  Fig. 6 replay")
