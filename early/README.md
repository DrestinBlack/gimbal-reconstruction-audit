# Can the change in image size pick a flight path?

Alex Boge · 27 December 2026 · Technical review 0.9 · Exploratory, AI-assisted analysis

**A path that nearly matches the early growth misses the later measurement under a fixed projected area assumption.** All 101 paths here start at 8 nautical miles (NM), use the same 104 modeled viewing directions and end at 6.933 NM. We changed only the intervening distances. The smallest predicted black-hot increase across the 101 paths is 19.53%. The measured increase depends on where we draw the edge.

![Measured area versus predictions for 101 paths](comparison.png)

## A test that includes our own alternative

We repeated [Mick West's within-polarity comparison](https://github.com/MickWest/Gimbal-Analysis/blob/ed763c234c51dc748f75d0618f3646c1b5d9c87c/Claims/Growth.md) with the [geometry already in this repository](../data/geometry.csv). West supplied the image measurements. We computed the range predictions again, including the curved alternative and intermediate paths. The straight ground line is our archived analytic implementation of the close scenario. Small differences from West's gridded replay are expected.

| Change in image area | White-hot | Black-hot |
|---|---:|---:|
| Observed at half peak contrast | +8.85% | +4.02% |
| Observed at one tenth of peak contrast | +6.79% | +0.95% |
| Straight ground line | −5.05% | +38.78% |
| Curved path with linear range | +9.41% | +19.53% |
| Closest early match among the 101 | +8.93% | +20.09% |

Every range history is (1 − w) times the straight-line range plus w times the curved-path range at each sample. We swept w from 0 to 1 by 0.01. The closest white-hot fit at half contrast used w = 0.97. The black-hot interval did not select that weight. We had already seen both segments, so this is a retrospective check. The white-hot agreement by itself would be misleading.

For a small resolved source with fixed projected emitting area and a stable imaging response, apparent area scales as 1/r². We compared the ratio of median areas in the last and first 30 valid frames of each polarity separately. Zero-based frames 2–31 and 341–370, then 375–404 and 1001–1030. Geometry labels equal frame plus one. Interpolate slant range linearly between geometry samples. The threshold change across polarities is excluded. [Growth table](growth.csv) includes 15 and 50 frames, two contrast cutoffs and the extra multiplicative change needed in effective area, computed as 100 × (observed ratio / predicted ratio − 1).

In the same black-hot windows, matching the half-contrast result would require an effective area reduction of **25.05%** for the straight ground line or **12.98%** for the curved path. At one tenth contrast the reductions would be 27.26% and 15.54%. These are the adjustments needed to reconcile window ratios. They do not measure a physical change in the source or establish whether that change is plausible.

[West's white-hot dimension measurements](https://github.com/MickWest/Gimbal-Analysis/blob/ed763c234c51dc748f75d0618f3646c1b5d9c87c/Claims/Growth.md#does-magnification-alone-explain-the-change) give +7.08% along the long axis and −0.34% across it at half contrast. Pure magnification of a fixed resolved shape would scale both dimensions equally. This is a reason to question the imaging assumption even where the area ratio agrees.

### A bound without a constant mixing weight

Let the object move anywhere between the two range curves at each frame. To minimize growth, put it as close as allowed throughout the first window and as far away as allowed throughout the last. This maximizes the starting median area and minimizes the ending median area. Even allowing physically impossible jumps cannot reduce the ratio further within those bounds.

| Black-hot frames per window | Minimum predicted increase | Larger measured increase across two cutoffs |
|---:|---:|---:|
| 15 | 19.43% | 2.35% |
| 30 | 18.28% | 4.02% |
| 50 | 16.77% | 2.13% |

The 18.28% floor applies only inside this envelope. Other close trajectories can leave it. A changing aspect, infrared emission, blur, clipping or contrast adjustment could also change the thresholded area. These comparisons challenge a simple size-to-range inference. They cannot exclude all close paths or establish a distant jet. West's four distant examples also underpredict early growth under his rear-disk assumptions.

## What radar could distinguish

[Ryan Graves's account](https://ryangraves.substack.com/p/gimbal) reports a close contact, a formation and a reversal on the situational awareness display. [Peings and von Rennenkampff](https://arxiv.org/abs/2306.08773) use witness information in their reconstruction. We separate three questions.

1. **Range alone.** All samples in all 101 examples fall within 6–10 NM. Twenty-five histories advance along the endpoint chord in every interval. The other 76 have negative progress in at least one interval. This deliberately chosen grid gives no probabilities. Both examples already share the same modeled sightlines.
2. **Range plus reported reversal.** If the reversal is imposed as a real ground-track feature of the same target, the always-advancing paths fail that requirement. A negative interval alone does not reproduce the reported formation, abruptness or timing. No simulation here reconstructs the other contacts.
3. **Synchronized target identification.** If the infrared source was continuously associated with a verified close radar track, a simultaneous 30 NM source would be inconsistent with that association. The source tables here contain no such synchronized record. For our two close paths, the largest sampled range difference occurs at label 511, about 17 model seconds in. The predictions are 8.154 and 7.472 NM, a 0.682 NM gap. A range history with timing, uncertainty and track identifiers could discriminate where the common endpoints cannot. These are model predictions, not radar readings.

### Can we claim an F-22 could fly these paths?

We cannot certify that from this analysis. [Family table](family.csv) uses the existing local geometry, constant wind and 1/3-second intervals from [verify.py](../verify.py). Airspeed on the curved example spans 226–258 knots. The peak magnitude of the change in airspeed divided by elapsed time is 2.76 g at that sampling interval, 0.89 g with adjacent one-second average velocity vectors and 0.43 g at two seconds. The straight-line values are 5.59, 1.83 and 1.26 g. Longer intervals can hide real peaks as well as suppress sampling noise.

Scalar speed change differs from acceleration during a turn. At full sampling the curved path peaks at 3.11 g net acceleration and 3.27 g specific force after subtracting gravity in local coordinates. A peak g number alone does not test available thrust, drag, lift, attitude, stall margin or control authority. The curves are geometric alternatives. No aircraft type is identified or flight envelope validated.

## What turns in the first 20 seconds?

[West's axis measurements](../graphics/cloud/axis.csv) give **3.46° clockwise** drift of the patch relative to the delivered frame. His cloud streaks turn **18.62° clockwise**. Subtracting gives **−15.16°**. These numbers reuse his tables. His [within-polarity checks](https://github.com/MickWest/Gimbal-Analysis/blob/ed763c234c51dc748f75d0618f3646c1b5d9c87c/Studies/Rotation/docs/Method.md#time-and-reference-angles) also show positive changes, +2.27° in white-hot and +1.25° in early black-hot. Those checks use different windows and should not be added to estimate the full drift.

We split frames 0–599 into twenty 30-frame bins, using 30 patch angles (one missing at frame 371) and six streak readings per bin. Each rule starts at the first median. Predicting a fixed patch angle in the display gives 2.32° RMS error over the remaining 19 bins. Predicting a patch that turns one-for-one with cloud streaks gives 9.36°. [Bin data](drift.csv). Different cloud formations pass through the field. Their local slopes need not track camera roll. The errors are descriptive, with no significance threshold.

### Independent measurements of the edited clip

The supplied 818 × 512, 30 fps edit credits @ZaineMichael1 and was shared by Marik von Rennenkampff. We measured the small central patch, excluding the enlarged insets. Positive angles are clockwise. The red overlay moves by about −0.02° between windows. A fixed overlay gives a screen reference. Its relationship to the Earth horizon remains uncalibrated.

We compared decoded frames 14–43 and 583–612 inclusive, approximately the first and last second of the first 20 source seconds. The embedded counter differs from the decoded index. Spot checks include 14 → 0, 43 → 29, 583 → 569 and 613 → 600. This is a window comparison, not synchronized frame-by-frame registration.

- In the edit, the patch turns 6.32–7.23° counterclockwise and the lower image boundary turns 9.09–9.60° counterclockwise.
- Taking the patch angle minus the boundary angle **per frame**, then differencing window medians, gives **1.25–3.52° clockwise** across 12 settings. The edge cutoff of 6 retains every frame and gives 1.96–3.37°. The two more restrictive cutoffs lose 6 and 15 boundary fits over the full clip. Missing values are excluded per series.
- With 15, 30, 45 and 60 frame windows, all 48 combinations retain the sign but span 0.25–3.52°. These are sensitivity ranges, not confidence intervals. The two tracking brackets turn by different measured amounts (10.73° and 8.73° counterclockwise). Our preliminary bracket result of 2.10–3.39° used decoded frames 584–612 at the end. The longer border offers a separate reference.

[Frame measurements](clip.csv) · [Sensitivity table](windows.csv) · [Extraction code](clip.py)

We used the principal axis of the central connected component at 35, 45, 55 and 65 percent of crop peak contrast above a polarity-adjusted median. We fitted the lower boundary across 137 columns, rejecting large residuals. Re-encoding, pixel selection and the polarity change limit precision. This edit derives from the same event. Agreement in sign offers a cross-check, not independent evidence of target motion.

### Which optical claim survives?

A perfectly fixed measured angle misses the early drift. A single shared rotation acting on two fixed patterns preserves their relative angle. The cloud streaks can sample different patterns, and the patch outline can change with contrast. The observed difference alone cannot decide whether the source or optics rotated. An independent prediction would require information beyond the measured patch angles.

[HeraldOTSS's optical study](https://github.com/HeraldOTSS/UAP-Reconstructions/tree/f3bc228c52103aa4e17ce07a46717b7fa42717eb/Gimbal/02-Optical-Rotation) addresses the outline given orientation. In [West's two-disk study](https://github.com/MickWest/Gimbal-Analysis/blob/ed763c234c51dc748f75d0618f3646c1b5d9c87c/GlareShape/README.md#what-happens-to-the-clouds), one combined fit retains **94%** of the earlier fine cloud contrast through the turn. The late contrast is **82%** of that in a round optical control. Both ratios concern reconstructed skies at 10–20 pixel scales. The model misses early tip growth, some rounding and core shape. Our [point-source replay](../limits/README.md) separately tested orientation and did not measure cloud contrast. A calibrated pod and derotator history or a known-source recording under the same operating conditions would allow a stronger test. Glare, physical rotation and a mixture remain open.

## Reproduce

From the repository root run `python verify.py`. Then run the following from a shell with Python 3.12, NumPy 2.3.5, pandas 2.2.3 and Matplotlib 3.10.8. Use normal Python with assertions enabled.

```sh
cd early
python inputs.py
python check.py
python chart.py
```

[inputs.py](inputs.py) fetches only West's two pinned CSVs and verifies their hashes, or checks local copies named gimbal_blob.csv and streaks.csv. [check.py](check.py) regenerates the four derived tables and prints the numerical checks and bounds. [chart.py](chart.py) redraws the figure. Input angle data are already in this repository.

Optional independent pixel extraction requires the identical MP4, SciPy 1.17.0 and FFmpeg 7.1.6. Run `python clip.py /path/to/edit.mp4` before check.py. The video is not redistributed. SHA-256 is `8e8537487cddf9c960de9145765abfec50f22c6f1bf3aabcb7d018fe255f82e7`. All tabular calculations can run without the video using the published measurements. Other decoders may shift pixel values. No conclusions here depend on assuming that any witness was dishonest.
