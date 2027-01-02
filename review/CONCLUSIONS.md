# Gimbal | What the released recording supports

Alex Boge · 27 December 2026 · 0.9 · AI-assisted technical review

[See the version 1.2 conclusion, figures and tests](../v1.2/README.md). The review below preserves the earlier bearing forecasts and their limitations.

**The released imagery does not uniquely establish a physical U-turn, rotation of the airframe or extraordinary flight performance.** A contribution from the imaging system is plausible. A distant aircraft remains a candidate. We cannot identify the source or determine its range from this work.

## Three separate questions

**Did the infrared image turn?** Yes. When we mark each turn at 10% of its angle change, [all four turns](../graphics/cloud/README.md#timing-sensitivity) fall within four frames of a peak among the five largest separated cloud jolts outside the polarity transition. At 25% and 50%, three turns meet that tolerance. The peak at frame 1002 has no comparable turn. The comparison was exploratory with prior knowledge of the events. It makes camera behavior worth taking seriously, although camera corrections could accompany real target motion. In the [point-source control](../limits/README.md) fitted optical angles can create the large turn. Those angles already contain information from the event. The early mismatch matters. A locked display angle fails, and a calibrated prediction of the real pod's motion is still missing.

**Did the aircraft reverse?** The [two close paths](LIMITS.md) give different answers for the same modeled directions. Under that fixed geometry, an advancing path must depart [about 302 m or more](../COMMENT.md#how-straight-could-an-advancing-path-be) from the endpoint line at label 771. A [simulated straight flight](../phase3/README.md) can yield a reversing reconstruction in horizontal geometry. The elevations differ. If a synchronized close radar track with a reversal were established as the infrared source, the distant interpretation and the continuously advancing example would have to give way. [Graves's account](https://ryangraves.substack.com/p/gimbal) is evidence for the close interpretation. The public materials used here do not provide the synchronized track.

**Which distance best fits?** Some [cloud-motion comparisons](../tests2026/README.md) favor distant tracks among the models tried. Among the nine constant-rate turns, the smallest cloud error shifts from 24 NM to 20 NM when we hold observer speed at its nominal value. Camera corrections and forecast intervals also matter. [Image growth](../early/README.md) challenges both of our 8 NM examples under constant projected area. The test does not cover every distance history or every way a bright infrared patch can form. No single conventional trajectory here passes every check. The analysis cannot certify an F-22 or any specific aircraft.

## Does the earlier forecast pick a winner?

The ranking depends on the cutoff and the motion allowed. The following results supersede the earlier scores. In editions 0.5 and 0.8 we [interpolated](../rebuild.py) the [20 populated cloud-sweep entries](https://github.com/ypeings/Gimbal-UAP/blob/0ed79b37dafc5f263ee24102ba7cc41310e5180f/Data_Banking-Az-nFov) to 104 directions before splitting them. As a result, some early directions already used later information. For example, the value at label 731 gave six-sevenths of its weight to the observation at 741. All models had access to this information. Its effect on the ranking is unknown.

| Original cutoff, one-based | Training rows using later data | Last anchor used now | First anchor scored now | Anchors fitted / scored |
|---:|---:|---:|---:|---:|
| 631 | 3 | 601 | 671 | 15 / 5 |
| 731 | 6 | 671 | 741 | 16 / 4 |
| 831 | 9 | 741 | 851 | 17 / 3 |

Each original sweep entry is an anchor. We fit only anchors strictly before each cutoff and score only those strictly after it, with equal weight per anchor and no interpolated bearings. This changes the effective times and weights as well as removing the look-ahead. The [modeled observer positions](../data/geometry.csv) remain inputs at both fitting and scoring times. The table gives RMS error in later horizontal bearings at a 650-knot initial ground-speed ceiling. Smaller is better.

| Last fitted time | Distant straight | Nearby straight | Restricted reversal | Free heading reversal | Free heading and speed profile |
|---|---:|---:|---:|---:|---:|
| 20.00 s | 0.1454° | 2.6199° | 0.7317° | 0.4042° | 0.3390° |
| 22.33 s | 0.1313° | 2.6517° | 0.6821° | 0.3956° | 0.2195° |
| 24.67 s | 0.0932° | 2.6885° | 0.5991° | 0.3505° | 0.0383° |

The distant straight model has the smallest later error at the first two splits across all five speed ceilings. The flexible reversal leads at the last split. All five ceilings there give essentially the **same** reversal, starting at the 10 NM upper bound and the 150-knot lower bound with heading +22.29°. Its modeled stop at 25.10 s falls just 0.44 s after the last fit anchor, in a 3.67 s gap before the next observation. The three later bearings cannot verify a stop. The distant model also reaches its speed bound at the second and third splits at 650 knots.

### Method and scope

We keep the first direction fixed, using the mean of the first five azimuth readings and a 0.35° field width. Each straight track fits initial horizontal range (6–10 or 20–50 NM), ground speed and heading. Nearby reversals use signed speed v(t) = s × [1 − (t/T)^p] on a line. T ranges from 17 to 32 seconds. The restricted version fixes heading at −20° and p at 1. We then free heading from −130° to +30°, then also free p from 1 to 4. The most flexible model has five parameters. Initial speed s ranges from 150 knots to a ceiling of 350, 450, 550, 650 or 800 knots. Later speed, lift, altitude and energy are unconstrained.

Local least squares selects by training error alone. Multiple starts cannot guarantee a global optimum. The same recording informed these tests, and the three scoring sets overlap. Repeated fits across ceilings give no independent votes for a trajectory. These are our simplified models. They cannot validate the full [Peings and von Rennenkampff reconstruction](https://arxiv.org/abs/2306.08773) or identify the target.

To check all saved scores without refitting, run `python review/check_forecast.py` from the repository root. To regenerate them, run `python review/forecast_check.py` with Python 3.12, NumPy 2.3.5 and SciPy 1.17.0. To verify the 20 entries against the pinned original, run `python review/forecast_check.py ../input` using the [source guide](../REPRODUCE.md). [Code](forecast_check.py) · [All 75 fits](forecast_check.csv) · [Three-family comparison](../phase3/README.md#can-a-model-predict-later-directions)

## What would change the assessment?

A timestamped range and velocity history linked to the infrared target could decide between incompatible paths. Independent pod and derotator telemetry or a validated same-mode calibration could test whether the optics predict the angle history without using the target image as input. A reproducible error or a new model predicting multiple observables from independently constrained inputs would also justify revision. Simply increasing the number of simulations with the same assumptions would not resolve these questions.
