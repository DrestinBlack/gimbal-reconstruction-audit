"""Compare the saved full-record cloud errors with two observer-speed choices."""
import numpy as np
from style import Page, GOLD, TEAL, INK, MUTED, numbers


def ten():
    table = numbers("tests2026/comparison.csv")
    ranges = table["nm"]
    np.testing.assert_array_equal(ranges, [6, 8, 10, 15, 20, 24, 30, 40, 50])
    errors = [np.hypot(table[key + "X"], table[key + "Y"]) for key in ("fit", "fixed")]
    best = [np.argmin(e) for e in errors]
    assert list(ranges[best]) == [24, 20]
    p = Page(10, "Cloud motion", "Which ranges fit the cloud motion?",
             "We compared nine starting ranges across the full recording.",
             "Each model flies a constant-rate turn and gets its own camera roll corrections.")
    p.text(50, 248, "Cloud displacement error", 17, INK, True)
    p.text(950, 248, "RMS pixels   /   Smaller is better", 13, MUTED, align="right")
    p.text(50, 299, "Starting range", 14, INK, True)
    p.text(280, 299, "Fitted observer speed", 14, TEAL, True)
    p.text(950, 299, "Nominal observer speed", 14, GOLD, True, "right")
    for side, (error, color, k) in enumerate(zip(errors, (TEAL, GOLD), best)):
        ax = p.axis(230 + side * 385, 338, 252, 495)
        ax.set(xlim=(0.8, 120), ylim=(8.5, -0.5), xscale="log")
        ax.minorticks_off()
        ax.set_xticks([1, 3, 10, 30, 100], ["1", "3", "10", "30", "100"])
        ax.set_yticks([])
        for i, (nm, value) in enumerate(zip(ranges, error)):
            y = 338 + (i + .5) * 55
            if side == 0:
                p.text(50, y, f"{nm:.0f} NM", 15, INK, True)
            ax.plot(value, i, "os"[side], ms=10, color=color)
            if i == k:
                ax.plot(value, i, "o", ms=18, mfc="none", mec=INK, mew=1.4)
            p.text(560 + side * 385, y, f"{value:.2f}", 15, color, i == k, "right")
    p.text(50, 896, "Log scale   /   Equal distances represent equal ratios. Rings mark the smallest errors.",
           14, MUTED, width=900)
    p.text(50, 943, "Several other ranges fit closely. Changing the forecast window also changes the ranking.",
           14, MUTED, width=900)
    p.save(f"At fitted speed, {ranges[best[0]]:.0f} NM fits best ({min(errors[0]):.2f} px).",
           f"At nominal speed, {ranges[best[1]]:.0f} NM fits best ({min(errors[1]):.2f} px).",
           "These are model comparisons. Cloud motion alone gives no unique distance.",
           "tests2026/comparison.csv   /   Based on Mick West’s cloud analysis")
