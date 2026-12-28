"""Connect the geometry, optics and forecasts to a separate image-area test."""
import numpy as np
from style import Page, GOLD, TEAL, INK, MUTED, rows


def eleven():
    late = {r["path"]: r for r in rows("early/growth.csv")
            if r["mode"] == "black" and r["width"] == "30" and r["cutoff"] == "L50_area_px"}
    assert late["line_nm"]["observed"] == late["curve_nm"]["observed"]
    values = [float(late["line_nm"]["observed"]), float(late["line_nm"]["predicted"]),
              float(late["curve_nm"]["predicted"])]
    np.testing.assert_allclose(values, [4.02, 38.78, 19.53], atol=.005)
    p = Page(11, "Conclusions", "What does the recording establish?",
             "The infrared image turns. What caused the turn is still open.",
             "Different tests constrain different parts of the story.")
    findings = [
        ("Flight path", "Two paths fit the same 104 modeled directions.",
         "Only the straight one doubles back. The curve gives up the reported straight line."),
        ("Image rotation", "Fitted optics can make a point’s image turn.",
         "The model uses angles fitted to this event and overstates the early drift."),
        ("Forecasts", "The best forecast changes with the time window.",
         "A distant track leads twice. A close reversal leads on the last three bearings."),
    ]
    for i, (name, result, caveat) in enumerate(findings):
        top = 269 + 122*i
        p.text(50, top, name, 16, TEAL, True)
        p.text(258, top, result, 16, INK, True, width=692)
        p.text(50, top+45, caveat, 15, MUTED, width=900)
        p.line(top+81)
    p.text(50, 639, "One check both 8 NM examples miss", 18, INK, True)
    p.text(50, 683, "Late image area growth, assuming a fixed projected emitting area", 15, MUTED)
    ax = p.axis(302, 718, 627, 167)
    ax.set(xlim=(0, 47), ylim=(2.5, -0.5))
    ax.set_xticks([0, 10, 20, 30, 40], ["0%", "10%", "20%", "30%", "40%"])
    ax.set_yticks([])
    for i, (value, label, color) in enumerate(zip(values, ("Measured", "Straight track", "Curved track"),
                                                  (INK, GOLD, TEAL))):
        p.text(50, 718+(i+.5)*167/3, label, 15, color, True)
        ax.barh(i, value, height=.44, color=color)
        ax.text(value + .9, i, f"{value:.2f}%", va="center", color=color, weight="bold", size=14)
    p.text(50, 924, "Black-hot area at half contrast, first and last 30 valid frames.", 13, MUTED)
    p.text(50, 956, "A separate 30 NM straight path also fit image size poorly under the same assumption.",
           14, MUTED, width=900)
    p.save("The source and its distance remain unresolved.",
           "A radar track tied to the infrared source could test the paths.",
           "The public imagery alone does not establish extraordinary flight performance.",
           "review/LIMITS.md    /    early/growth.csv    /    M. West")
