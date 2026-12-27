# Can a constant leveling correction rescue the timing?
Gimbal reconstruction audit | Edition 0.4 | 26 December 2026

The two leveling rules give different path shapes even after removing any constant rotation. For the 8 NM replay, matching the endpoints still leaves both paths far from the fixed-height prediction at frame 600. The changing-height replay gives a substantially different comparison.

![Endpoint test](comparison.png)

## Provenance

Credit [HeraldOTSS](https://github.com/HeraldOTSS/UAP-Reconstructions/tree/f3bc228c52103aa4e17ce07a46717b7fa42717eb/Gimbal/03-Range-Argument/audit) for the patch archive, orientation comparison, verification procedure and range audit. [Mick West](https://github.com/MickWest/Gimbal-Analysis/blob/9ec6892/Claims/Tilt.md) documented the leveling and timing issue and supplied the underlying replay. [Peings and von Rennenkampff](https://arxiv.org/abs/2306.08773v2) proposed the close scenario. These analyses share evidence. This extension adds a sensitivity grid, perpendicular distance to the endpoint line and an endpoint-conditioned comparison of both elevation predictions. AI-assisted analysis for Alex Boge. The archived-match tests below use existing measurements. The separate video checks use a fresh extraction. No new radar observations or flight simulations.

## A second tracker on the Navy recording

We decoded the [WMV archived by Mick West](https://github.com/MickWest/Gimbal-Analysis/blob/9ec6892/Studies/Katana/source/GIMBAL.wmv) and checked its SHA-256. The ten-frame estimate agrees closely with HeraldOTSS despite a different tracker. Both use the same video, attitude samples, orientation rules and angular scale. This checks the measurement method. It cannot identify the sensor's stabilization convention.

| Source | Bank plus pitch drop | Projected up drop | Horizontal sweep, same order |
|---|---:|---:|---:|
| HeraldOTSS patches, 10 frames | 0.3582° | 0.0248° | 3.487°, 3.512° |
| Optical flow, 10 frames | 0.3583° | 0.0275° | 3.458°, 3.483° |
| Optical flow, 5 frames | 0.3638° | 0.0350° | 3.398°, 3.424° |
| Optical flow, 2 frames | 0.3366° | 0.0355° | 2.836°, 2.862° |

[Optical flow](flow.py) normalizes a lower crop, reversing polarity from zero-based frame 372. One template seeds pyramidal Lucas-Kanade flow on a grid. We reject poor round trips, fit translation and small in-plane rotation about (317,240) with residual trimming, and rotate the center displacement using the mean of interpolated endpoint angles. [All 824 intervals](flow.csv) and [results including a median-only variant](flow_summary.csv) are available. Overlapping windows share texture. The two-frame sweep falls about 18% below the ten-frame sweep. The cause is unresolved. Avoid interpreting the absolute values as calibrated motion.

Our [earlier tracker](../graphics/cloud/README.md) also gives a smaller sweep. [Two-frame replay](crosscheck.csv) uses disjoint steps starting at frame 0 or 1 within each run. The two low-correlation matches spanning the switch are interpolated, zeroed or retained as a stress test. With interpolation the frame 0 run gives 0.3569° versus 0.0541°.

## Which rule better follows visible cloud streaks?

Following [West's single-frame idea](https://github.com/MickWest/Gimbal-Analysis/blob/9ec6892/Studies/Katana/docs/CloudStreaks.md), we measured the main texture axis from the image gradient structure tensor without using any tracked displacement. For each tenth frame, compare the axis with each predicted horizontal, modulo 180°. Use columns 146–429 and two strips starting at y=282 and 335, each 52 pixels high. Mean absolute errors below average all frames equally within each strip. Ranges cover the two strips.

| Gaussian sigma | Frames 0–490, additive | Projected | Frames 500–1030, additive | Projected |
|---|---:|---:|---:|---:|
| 2 px | 6.23–6.86° | 2.74–3.50° | 1.81–2.78° | 2.23–3.06° |
| 4 px | 7.25–7.70° | 3.00–3.18° | 2.12–2.65° | 2.12–2.64° |
| 8 px | 8.75–8.99° | 3.24–3.93° | 2.46–3.06° | 2.03–2.56° |

Projected up is closer in all six early comparisons. Later the preference depends on smoothing. [Measurements](texture.csv) include coherence for inspection. The axis is sensitive to texture, blur and actual cloud slope. Frames are correlated and the split follows prior work. This is a conditional check, not a calibrated horizon.

## Archived-match experiment



Recompute translations from Herald's ten-frame patches, using his centering, filtering and leveling equations at 0.35 degrees per 426 pixels. Both baseline paths match all 104 archived positions within 1e-10 degrees. Use horizontal ranges from the Figure 6 replay to calculate fixed-height depression starting at 2 degrees. Separately use the replay's own modeled elevation changes. Pair frame 0 with model label 1 as in the upstream audit. Timing is provisional. Down is positive.

1. Rotate each panorama so its endpoint chord is horizontal. Maximum absolute perpendicular departure is 0.09728 degrees for additive and 0.01619 for projection. This is invariant to a constant rotation. Herald uses vertical departure, explaining the small difference.
2. For each target history, rotate the original panorama by asin(final target drop / chord length) minus chord angle. This selects the forward-facing solution. The first and last vertical values now agree by construction. No intermediate values enter this adjustment. The offset is diagnostic only and has no calibration prior.
3. Compare the 102 interior samples. RMS is descriptive. Samples share frames and errors. The following values are degrees.

| Prediction | Rule | Offset | Frame 600 residual | Interior RMS |
|---|---|---:|---:|---:|
| Fixed | Additive | -0.8325 | +0.32584 | 0.24378 |
| Fixed | Projection | +4.6175 | +0.26019 | 0.18964 |
| Figure 6 | Additive | -6.6740 | +0.07140 | 0.05884 |
| Figure 6 | Projection | -1.2126 | +0.00573 | 0.00360 |

The offsets above differ for each prediction, so these are comparisons of shape. Before fitting offsets, the [archived projected-up path](paths.csv) at frame 600 is +0.03327°. It lies closer to fixed height (−0.01255°, gap 0.04582°) than to Figure 6 (−0.02885°, gap 0.06212°). At the last frame the unadjusted path ends at +0.02481°, compared with +0.30746° for fixed height and −0.04952° for Figure 6. Matching each endpoint separately changes the frame 600 ranking.

## Sensitivity and limits

Cross correlation cutoffs 0.65, 0.72, 0.80, 0.85 with all rows or omission of one row (303, 338 or 373 pixels), translation alone or translation with small rotation, and pitch parameters 2, 3.6 and 5 degrees scaled by secant of bank. Of 96 paired settings, 24 lack three initial inliers in at least one interval. No interpolation. See tests.csv for exclusions (omit 0 keeps all rows). These are exploratory perturbations of already archived matches. They supply no confidence intervals.

Across 72 complete pairs, additive bow spans 0.08363 to 0.11449 degrees, projected bow 0.00598 to 0.03038. Fixed-height frame 600 residuals span +0.314 to +0.339 and +0.250 to +0.272 degrees respectively. Figure 6 interior RMS spans 0.0500 to 0.0694 and 0.0027 to 0.0124. The latter comparison is conditional on a fitted offset and a nearly linear assumed elevation history. Many ranges could share that angular history. The test grants a direct comparison between cloud-relative motion and sightline change. Parallax, target centering, time-varying roll, unknown image stabilization and shared inputs limit physical inference. No distance or target identity follows.

## Reproduce

Use Python with NumPy, pandas and Matplotlib (tested with 2.3.5, 2.2.3 and 3.10.8 respectively). Run from this directory with assertions enabled. The upstream CSVs are referenced by commit and SHA-256, outside this package. Use original bytes without line-ending conversion.

~~~sh
mkdir -p inputs
for name in patches attitude navy_levels figure6-height tilt
do
  curl -fsSL "https://raw.githubusercontent.com/HeraldOTSS/UAP-Reconstructions/f3bc228c52103aa4e17ce07a46717b7fa42717eb/Gimbal/03-Range-Argument/audit/data/$name.csv" -o "inputs/$name.csv"
done
python check.py inputs
python plot.py
~~~

In paths.csv the bare rule names are raw drops. The chord suffix gives signed perpendicular departure. The fixed and figure6 suffixes give endpoint-adjusted paths against the corresponding reference columns. The tests.csv residuals are adjusted panorama minus prediction.

For the video checks install opencv-python-headless (tested with 5.1.0). From this directory in a checkout, after obtaining the five tables above, run the following. Video decoding and floating point results may vary by build.

~~~sh
curl -fsSL https://raw.githubusercontent.com/MickWest/Gimbal-Analysis/9ec6892/Studies/Katana/source/GIMBAL.wmv -o GIMBAL.wmv
python flow.py GIMBAL.wmv inputs/attitude.csv
python texture.py GIMBAL.wmv inputs/attitude.csv
python crosscheck.py ../graphics/cloud/series.csv inputs/attitude.csv
~~~
