# Phase 3 | Can we recover a known flight?

Alex Boge • 26 December 2026 • Edition 0.5, forecasts updated in 0.9 • Exploratory, AI-assisted analysis

**A direction change in a reconstructed path can come from the assumed distance and ground line.** We generated a straight flight and reconstructed it twice. Both positions lie on the same horizontal bearing at every sample. The closer solution doubles back. This demonstrates an ambiguity in a horizontal reconstruction. It does not identify the Navy target or disprove reported radar observations.

![Known straight flight and reversing reconstruction](tracks.png)

## A reproducible counterexample

[Example](example.py) uses the observer track in [our archived reconstruction](../data/geometry.csv). We fitted a straight, constant-speed track to the 104 **modeled horizontal bearings**. The fitted speed reaches our 650-knot ground speed ceiling and starts at 41.106 NM horizontally. Its RMS angular difference from those modeled bearings is 0.01763° and its maximum difference is 0.04035°. The input is already a reconstruction, so these residuals do not measure agreement with raw pixels.

We then discarded the reference bearings and used those from the synthetic flight. At each step we searched slant ranges in increments of 0.0001 NM within about 0.05 NM of the preceding solution. We used an initial 8 NM, a ground line at −20° and the assumed elevation schedule from [Peings and von Rennenkampff’s code](https://github.com/ypeings/Gimbal-UAP/blob/0ed79b37dafc5f263ee24102ba7cc41310e5180f/Gimbal_LoS_main.py#L161). The grid implementation agrees with the archived reference ranges to within 0.001 NM before the substitution.

The inferred track advances at about 301 knots over the first three seconds and retreats at 139 knots over the final three. It peaks at model time 25.33 s. The endpoint is 6.938 NM. The input flight keeps going straight. The two **horizontal** directions agree by construction. Their depression angles differ by up to 0.133° in the flat example. We did not fit thermal signatures, range telemetry, the cloud panorama or witness descriptions. The near line was motivated by crew accounts. Independent confirmation of that line and distance would change the interpretation.

[104 positions](example.csv) • [Full-record fit](fit.csv) • [77 distance and heading choices](line_sensitivity.csv) • [Curvature check](curved.csv)

[Curved Earth replay](curved.py) moves the target along a great circle at fixed radius and projects the observer onto a sphere. We also tried an effective radius of 7/6 and a near-flat limit, with observer velocity errors of ±30 knots along two axes. All retained the sign change under the imposed line. Zero-offset rows repeat for both axes. These are sensitivity scenarios, not estimates of actual refraction or wind.

## How often did the imposed line reverse?

[Geometry experiment](geometry.py) generated 100,000 cases. The final 20,000 comprise four equally sized test groups. The estimator sees horizontal bearings, the nominal observer and a starting horizontal distance. It intersects each bearing with a fixed −20° ground line analytically. This simplified test omits the original video preprocessing, the slant grid and any radar constraints. The simulation frequencies apply only to this distribution.

| Generated path | Valid with 8 NM | Reversal flags | Also closes 10–16% | Flags with true start |
|---|---:|---:|---:|---:|
| Distant straight, level | 5,000 | 4,476 | 1,806 | 0 |
| Distant straight, descending | 5,000 | 4,508 | 1,807 | 0 |
| Near constant-rate turn | 4,692 | 241 | 49 | 201 |
| Near reversal | 4,997 | 4,647 | 2,672 | 4,748 |

Each row starts with 5,000 cases. Invalid cases are counted separately in [the full table](geometry_summary.csv) through the valid counts. With true starting distance, 4,920 level and 4,906 descending distant solutions were valid. **Imposing the wrong range is a deliberate stress test.** These are not false-alarm probabilities for the Navy event. A true reversal can also be missed. Of the 4,997 valid near reversals at 8 NM, 350 did not pass both speed thresholds.

We use a positive speed above 50 knots over the first three seconds and a negative speed below −50 over the last three, measured along the imposed line. No acceleration or 3D U-turn follows from this flag. Valid solutions keep range positive and under 100 NM with changes below 0.05 NM per step. The closure filter is illustrative. The angular subset requires 2–5° total horizontal span and under 0.5° elevation span. It still flags 1,846 of 2,144 distant level examples at 8 NM. It does not enforce the observed time series.

Starting directions range from −55° to −52°. Distant ranges are 20–50 NM, near ranges 6–10. Conventional ground speeds are 180–600 knots and headings −90° to −15°. Turns span ±0.9°/s. Descents lose 500–2,000 ft. Near reversals start at 250–450 knots and turn back on the specified line after 20–29 s. Observer scale varies by ±2%. A second pass adds 0.005° Gaussian bearing noise and up to ±0.05° drift. Horizontal geometry alone does not distinguish level from descending motion.

## Can a model predict later directions?

These scores replace the earlier comparison and the separate 84-row fit, which used bearings interpolated across the cutoff. The 104-row [synthetic example](example.py) and its generated flight are unchanged.

[Forecast](forecast.py) now uses the [same anchor-only method](../review/CONCLUSIONS.md#does-the-earlier-forecast-pick-a-winner) as the five-family review. Only the 20 populated sweep entries enter fitting and scoring. All three families use the first bearing, a 650-knot initial speed ceiling and three starting guesses. Straight flights fit horizontal distance, ground speed and heading. The restricted reversal fits distance, initial speed and stop time along −20° with constant acceleration. Entries are RMS errors on later modeled bearings given the observer track.

| Last fitted label | Anchors fitted / scored | Distant straight | Nearby straight | Restricted reversal |
|---:|---:|---:|---:|---:|
| 601 | 15 / 5 | 0.1454° | 2.6199° | 0.7317° |
| 671 | 16 / 4 | 0.1313° | 2.6517° | 0.6821° |
| 741 | 17 / 3 | 0.0932° | 2.6885° | 0.5991° |

The distant straight fit has the lowest error among these three families at each split. A more flexible reversal does better at the last split in the expanded comparison. The small, overlapping sets and prior knowledge of the recording limit interpretation. [All nine fits](forecast.csv) • [Separate cloud comparisons](../tests2026/README.md)

## Could the leveling procedure invent a pan?

[HeraldOTSS](https://github.com/HeraldOTSS/UAP-Reconstructions/tree/f3bc228c52103aa4e17ce07a46717b7fa42717eb/Gimbal/01-Kinematics) motivated this separate image challenge. We generated 1,000 synthetic sequences. The tracker receives pixels and the shared nominal attitude series. It outputs both candidate estimates without seeing which rule generated the pixels. The scorer uses the keys afterward. We wrote both sides, IDs encode the design, and the same two equations appear on both sides. This is an automated label-withheld check, not an independent blinded trial. The final 200 IDs are reported separately. No parameter tuning used those scores.

| Rule used for scoring | Correct up / level / down out of 200 | Missed true pans out of 80 |
|---|---:|---:|
| Supplied correct convention | 200 | 0 |
| Supplied opposite convention | 95 | 27 |
| Always bank plus pitch | 174 | 7 |
| Always projected up | 121 | 20 |
| Choose the flatter result after seeing both | 173 | 27 |

The first two rows require the answer key. In 60 level sequences generated with projected up, the additive rule falsely called 19 downward. In 60 level sequences generated with the additive rule, projected up falsely called 59 upward. Bias from motion relative to the cloud field makes these directions asymmetric. The flatter rule was a follow-up test. None establishes the hardware convention. Changing the classification cutoff from 0.175° to 0.10° or 0.25° changes the matched result to 191 or 197. Even with the correct convention the RMS error is 0.0625°.

[Renderer and tracker](render.py) project pinhole rays onto moving textured depth layers with blur and noise. The observer moves along the reference path with cloud drift. Pitch parameter varies from 2° to 5°, bank offset has 0.25° standard deviation, roll bias spans ±0.6°, drift ±0.45°, field width 0.34–0.36° and central depths 62–95 NM. Horizontal sweep is 2.6–3.8°. Injected vertical changes are 0 or ±0.35°. A central template tracks translation with subpixel interpolation. The study contains 900 sequences of 53 frames at 160×90 with two layers and 100 of 104 frames at 426×240 with eight layers. The higher-resolution cases are a subset. The sheets are a simplified depth model, without volumetric scattering, the sensor optics, HUD or a thermal target. The image and flight experiments are separate. Their percentages cannot be multiplied.

[Raw predictions](predictions.csv) • [Scores](image_summary.csv) • [Cases with keys](image_cases.csv) • [Scoring](score.py)

## Can we calibrate the camera?

No unique calibration emerged. [NAVAIR](https://www.navair.navy.mil/node/7701) identifies the pod family. [US9121758](https://patents.google.com/patent/US9121758B2/en) and [EP2525235](https://patents.google.com/patent/EP2525235B1/en) describe optical derotation designs. Neither supplies a time-tagged mapping from the aircraft attitude to the released display for this encounter. We found no independently calibrated same-mode reference with synchronized attitude and a known horizon. [Mick West’s bar calibration](https://github.com/MickWest/Gimbal-Analysis/blob/9ec6892/Claims/BarCalibration.md), [our Go Fast control](../tests2026/sea.csv) and [our cloud texture test](../leveling/README.md) show why a fitted display or a cloud streak is insufficient. Go Fast's fitted sea-motion basis performs well but its fit uses the same footage.

A new [rotation check](orientation.py) uses [West’s image axis measurements](../graphics/cloud/axis.csv). At frames 800–920 the apparent axis changes 74.79° modulo 180°. The two leveling corrections change by only 6.86° and 6.14°. Even allowing either sign, at least 67.93° remains. This rules out explaining the entire image change by these two frame rotations alone. A changing optical response, glare and physical target rotation remain distinct possibilities. Accumulating our cloud tracker’s fitted rotations gives −41.36°, +22.52° and +29.55° at two-, five- and ten-frame steps. That instability disqualifies it as a calibration reference. [Axis checks](axis_test.csv)

To choose between the rules, obtain a synchronized pod orientation record or same-mode imagery with known aircraft attitude and a verifiable horizon at large off-axis angles. To choose between flight paths, time-tagged range and altitude information would help independently. Our initial corrections differ by 9.19° and converge to within 0.16° at the end. Early reference frames would be particularly informative.

## Reproduce

Use a disposable checkout. From the repository root copy data/geometry.csv to geometry.csv and graphics/cloud/axis.csv to axis.csv. Obtain inputs/attitude.csv as described in [the leveling instructions](../leveling/README.md#reproduce), verifying the digest in leveling/inputs.sha256. Use Python 3.12 with NumPy 2.3.5, pandas 2.2.3, SciPy 1.17, Matplotlib 3.10 and OpenCV headless 5.1. Run from phase3 with assertions enabled. For a quick check only the geometry copy and saved tables are required.

~~~sh
python verify.py
python geometry.py
python example.py
python curved.py
python forecast.py
python orientation.py
python render.py
python score.py
python figure.py
python verify.py
~~~

The renderer uses six CPU processes and creates scratch files. CSVs and the chart are overwritten on replay. Small numerical differences are possible across builds. This work extends earlier contributions by Peings, von Rennenkampff, West and HeraldOTSS. No claim of priority or independent observational confirmation.
