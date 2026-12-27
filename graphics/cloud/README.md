# Gimbal cloud jolts

Alex Boge · Original gallery 24 December 2026 · Review 0.9 · 27 December 2026

**Four of four turns have a cloud jolt within four frames of the 10% crossing. At 25% and 50% the count falls to three.** These markers describe how far the patch angle has changed. None measures the mechanical start of a turn.

HeraldOTSS (@blessedlyunwoke) supplied the five peaks and recipe that prompted this exploratory follow-up to O5b. Earlier discussion includes [Mick West's video at 15:23](https://www.youtube.com/watch?v=qsEjV8DdSbs&t=923s) and Metabunk Gimbal thread 9333, page 9. We knew the proposed events before implementing this check.

## Timing sensitivity

All labels here start at **one**. Each entry gives the first crossing label and, in parentheses, the nearest cloud peak minus that label in frames. Positive means the peak follows the crossing. The fifth peak at 1002 is outside the four-frame tolerance for every marker.

| Cloud peak | Residual right, down (px) | 10% | 25% | 50% |
|---:|---:|---:|---:|---:|
| 720 | +0.14, +2.95 | 718 (+2) | 718 (+2) | 722 (−2) |
| 815 | +0.78, +2.80 | 813 (+2) | 816 (−1) | 818 (−3) |
| 865 | +1.21, +2.84 | 868 (−3) | 871 (−6) | 891 (−26) |
| 984 | +7.07, +5.94 | 980 (+4) | 980 (+4) | 983 (+1) |
| 1002 | −7.16, −1.02 | No match | No match | No match |

The largest change spans +24.09° to −41.14°. Its jolt precedes the 10% crossing by three frames and the [50% marker used for reversal timing](../README.md#reversal-timing-in-one-model) by 26 frames, about 0.87 s. We used West's centered five-frame median, the original rounded endpoint angles and the original search starts in [timing.py](timing.py). Neither the angle midpoint nor the first crossing measures maximum angular speed. Centered filters use future pictures. This comparison cannot establish causal order.

## How the peaks were selected

For midpoint f we track the lower clouds from f−1 to f+1 using normalized cross-correlation (x 125:375, y 275:380, radius 14, subpixel quadratic refinement, Gaussian sigma 2). We subtract each displacement component's centered 21-frame median. Of 1,029 pairs, only 372 and 373 fall below 0.85 correlation, spanning the polarity change.

Earlier code printed the full ranking before applying the exclusions in interpretation. The revised check explicitly excludes those two pairs **before** ranking residual lengths and suppressing neighbors closer than 15 frames. It retains the original displacement medians. The five largest eligible separated peaks are 984, 1002, 865, 720 and 815 in descending order, identical to the ranking from frame 600 onward. Each correlation exceeds 0.97.

At 1002 the horizontal motion is similar in size and opposite in direction to 984. Recovery is one possibility. The median-filtered patch angle changes just +0.32° across ten frames centered there versus −28.91° at 984. The target centroid also shifts left at thresholds 25–45. Shape changes can move a centroid. The eight-tile affine estimate has a 95th percentile absolute apparent rotation of 1.52° across late two-frame steps. It cannot establish actual pod roll.

## Other sensitivity checks

- The same five neighborhoods appear for median widths 11, 21, 31 and 41 and a smaller region using 1, 2 and 4 frame steps. Raw tracking loses two of the original matches in the top five. One smaller area loses one.
- For 600–1030, shifting the entire five-peak pattern circularly against the 10% crossings recovers all four within **five** frames at 4/431 phases including actual alignment, and within ten at 14/431. These descriptive counts use different tolerances from the table. The observed clip informed the window, processing and late segment. Nonstationarity, cadence and multiple testing prevent a calibrated significance claim.
- Go Fast is an imperfect control. The same search radius hits limits on 717 pairs. A wider search with a changed crop (radius 40) gives 413 late accepted pairs (correlation ≥0.85 and interior). Two exceed 2.7 px, with a maximum of 3.56. Different flow and no equivalent four turns preclude a matched false alarm rate.

Synchronized independent pod and tracker telemetry or a controlled recording with known target orientation and tracking corrections could distinguish the causes.

## Replay

From the repository root, run `python graphics/cloud/timing.py` with assertions enabled. It checks the saved [motion table](series.csv) and [angles](axis.csv) with the Python standard library. It checks both rankings and all twelve crossings without decoding footage. The processing variants and Go Fast comparison require the original sources.

For source replay use Python 3.12, NumPy 2.3.5, opencv-python-headless 5.1.0 and SciPy 1.17.0. In this folder obtain the following files.

- [GIMBAL.wmv](https://raw.githubusercontent.com/MickWest/Gimbal-Analysis/9ec6892/Studies/Katana/source/GIMBAL.wmv) · SHA-256 `78a347be1bd12e28b26ca435d7bd30f4c746e20b34586d3ff1bd074a62e386cd`
- [GOFAST.wmv](https://www.navair.navy.mil/foia/sites/g/files/jejdrs566/files/2020-04/3%20-%20GOFAST.wmv) · SHA-256 `c858b22d8370a26d58ec77ba35e95b9ba6f56fa7632258ca8f2bbf2621bcf5a8`

The included axis.csv retains the first four columns from [West's table](https://github.com/MickWest/Gimbal-Analysis/blob/9ec6892/Studies/Rotation/results/axis.csv). Run the commands below in this folder. The first creates motion.npz and the second replaces series.csv. For the largest dark component use the output of centroid.py. The all-dark baseline printed by detail.py also admits background at high thresholds.

```sh
python measure.py
python analyze.py
python timing.py
python detail.py
python centroid.py
python control.py
```
