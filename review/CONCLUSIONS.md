# Gimbal | What the released recording supports

Alex Boge · 27 December 2026 · 0.8 · AI-assisted technical review

**The released imagery does not uniquely establish a physical U-turn, rotation of the airframe or extraordinary flight performance.** A contribution from the imaging system is plausible. A distant aircraft remains a candidate. We cannot identify the source or determine its range from this work.

## Three separate questions

**Did the infrared image turn?** Yes. [Four apparent turns](../graphics/cloud/README.md) occur within four frames of four of the five largest separated cloud jolts after excluding the polarity transition. One jolt lacks a comparable turn. The comparison was exploratory with prior knowledge of the events. It makes camera behavior worth taking seriously, although camera corrections could accompany real target motion. In the [point-source control](../limits/README.md) fitted optical angles can create the large turn. Those angles already contain information from the event. The early mismatch matters. A locked display angle fails, and a calibrated prediction of the real pod's motion is still missing.

**Did the aircraft reverse?** The [two close paths](LIMITS.md) give different answers for the same modeled directions. A [simulated straight flight](../phase3/README.md) can yield a reversing reconstruction in horizontal geometry. The elevations differ. If a synchronized close radar track with a reversal were established as the infrared source, the distant interpretation and the continuously advancing example would have to give way. [Graves's account](https://ryangraves.substack.com/p/gimbal) is evidence for the close interpretation. The public materials used here do not provide the synchronized track.

**Which distance best fits?** Some [cloud-motion comparisons](../tests2026/README.md) favor distant tracks among the models tried. Camera corrections and forecast intervals matter. [Image growth](../early/README.md) challenges both of our 8 NM examples under constant projected area. The test does not cover every distance history or every way a bright infrared patch can form. No single conventional trajectory here passes every check. The analysis cannot certify an F-22 or any specific aircraft.

## Does the earlier forecast pick a winner?

We stress-tested a result that favored the distant explanation. We kept the [104 modeled horizontal bearings](../data/geometry.csv), the observing track, and the three original cutoffs. A fit sees only the first part of the bearing sequence. We score its predictions over the remainder. The observed recording already informed the modeled inputs and the choice of tests.

| Bearings used to fit | Last fitted time | Distant straight | Original restricted reversal | Free heading reversal | Free heading and speed profile |
|---|---:|---:|---:|---:|---:|
| 64 | 21.00 s | 0.122° | 0.637° | 0.358° | 0.281° |
| 74 | 24.33 s | 0.095° | 0.530° | 0.314° | 0.081° |
| 84 | 27.67 s | 0.065° | 0.417° | 0.255° | 0.020° |

Lower is better. Entries are RMS errors on later bearings at the original 650-knot initial ground-speed ceiling. All three distant fits reach that ceiling. The original restricted reversal was our own simplified comparator. The new profiles are also our tests, not reproductions of the full [Peings and von Rennenkampff analysis](https://arxiv.org/abs/2306.08773).

**Giving a nearby reversal more freedom changes the ranking.** At 74 and 84 samples the flexible solution starts at the 10 NM upper horizontal range bound and the 150-knot lower speed bound, with headings near +22° instead of −20°. At 84 samples the fitted stop at 25.00 s is already inside the fitting interval. That trial cannot demonstrate advance prediction of a reversal. At 74 samples the stop is only about one second beyond the fitting interval. At the earliest cutoff the distant straight model wins at all five speed ceilings.

### Method and scope

We varied the initial speed ceiling over 350, 450, 550, 650 and 800 knots. Five families use each ceiling and cutoff. The straight families fit initial horizontal range (6–10 or 20–50 NM), ground speed and heading. Close reversals use signed speed v(t) = s × [1 − (t/T)^p] on a line. T ranges from 17 to 32 seconds. The original comparator fixes the heading at −20° and p at 1. We then free heading from −130° to +30°, then also free p from 1 to 4. The latter has five adjustable parameters versus three for a straight flight. The speed ceiling bounds s only. No lift, altitude or energy constraint was imposed.

Local least squares selects by training error alone. Multiple starts reduce sensitivity to initialization, without guaranteeing a global optimum. Of 15 overlapping comparisons, the flexible reversal gives the lowest later error in nine and the distant straight flight in six. At 74 samples the 800-knot cap lets the distant fit narrowly regain the lead. These are related sensitivity settings on one model-derived series. Counts do not estimate probabilities. The test cannot decide whether the motion occurred.

Run `python review/forecast_check.py` from the repository root with Python 3.12, NumPy 2.3.5 and SciPy 1.17.0. [Code](forecast_check.py) · [All 75 fits](forecast_check.csv) · [Earlier forecast](../phase3/README.md#can-a-model-predict-later-directions)

## What would change the assessment?

A timestamped range and velocity history linked to the infrared target could decide between incompatible paths. Independent pod and derotator telemetry or a validated same-mode calibration could test whether the optics predict the angle history without using the target image as input. A reproducible error or a new model predicting multiple observables from independently constrained inputs would also justify revision. Simply increasing the number of simulations with the same assumptions would not resolve these questions.
