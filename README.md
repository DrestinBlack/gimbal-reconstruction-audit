# Gimbal reconstruction audit

**Alex Boge (@alexboge) · Expanded visual edition 1.1 · 27 December 2026**

**[Start here · Gimbal in eleven questions](visual/README.md)**  ·  [Technical review](review/CONCLUSIONS.md)  ·  [Reproduce the figures](REPRODUCE.md#visual-edition)  ·  [Changes](CHANGELOG.md)

## What the recording supports

The imagery alone does not require a physical U-turn or establish extraordinary flight performance. Camera effects could contribute to the apparent rotation. The source and its range remain unresolved. In the [bearing forecasts](review/CONCLUSIONS.md#does-the-earlier-forecast-pick-a-winner), a distant straight path gives the smallest later errors at the first two cutoffs. A nearby reversal with adjustable heading and speed profile gives the smallest error at the last cutoff, where only three observations remain.

## What changes if we allow a curved ground track?

Follow the two white dots on the dashed line. The camera points in the same direction at 17 seconds in both examples. The orange path follows the reported straight ground line. The teal path allows a curve while keeping the same 104 modeled directions and both endpoints. Only the orange path doubles back.

[![The straight track doubles back 0.221 NM. The curved track advances in all 103 intervals and departs up to 0.400 NM sideways.](visual/01-tracks.png)](visual/01-tracks.png)

The white dots are **8.154 and 7.472 nautical miles** from the observer. A timed range measurement could distinguish them. Neither path identifies the actual flight. [Plotting code](visual/geometry.py) · [Data](data/geometry.csv) · [Airspeeds and limitations](#do-the-same-viewing-directions-require-a-stop) · [Original comparison](figures/Gimbal-Two-Ground-Tracks.png)

### Explore the visual guide

| [How straight could it be?](visual/README.md#04-how-straight) | [Can optics cause a turn?](visual/README.md#08-image-rotation) | [Which path predicts better?](visual/README.md#09-bearing-forecasts) |
|:---:|:---:|:---:|
| [![The 302 m lower bound](visual/04-straightness.png)](visual/README.md#04-how-straight) | [![Point-source replay and fixed-angle control](visual/08-rotation.png)](visual/README.md#08-image-rotation) | [![Forecast errors on later bearings](visual/09-forecasts.png)](visual/README.md#09-bearing-forecasts) |

[All eleven figures with data and code](visual/README.md) · [Where 8 NM comes from](visual/README.md#03-reported-range) · [Cloud angles](visual/README.md#06-angled-clouds) · [Cloud motion](visual/README.md#10-cloud-motion) · [What remains open](visual/README.md#11-what-remains-open)

## [Can a single point produce an image that turns?](limits/README.md)

In a replay of Mick West’s fitted optics a point produces an 81.47° turn between frames 767 and 935. Holding the optical angle fixed gives 0.50°. The model receives a fitted angle history and overstates the early drift in the sample comparison. The physical cause remains open. [Aircraft force estimates](limits/README.md#a-separate-flight-performance-check) also depend strongly on sampling.

## [Can the change in image size pick a flight path?](early/README.md)

**The closest early match predicts 20.09% growth later. The measured change is 4.02%.** We varied distance between two existing 8 NM examples. Even allowing arbitrary movement between their range curves, a fixed projected emitting area requires at least 18.28% late growth in the 30-frame comparison. This also challenges our own curved example. Other paths and variable image formation remain possible.

[![Area changes across 101 close paths](early/comparison.png)](early/README.md)

The [first 20 seconds](early/README.md#what-turns-in-the-first-20-seconds) show measurable drift relative to the video frame. The cause remains open. The [radar and performance checks](early/README.md#what-radar-could-distinguish) separate an assumed distance from a verified reversal and explain why the reconstructed speeds alone cannot establish F-22 feasibility.

## [Can a straight flight look like a reversal?](phase3/README.md)

**Yes, in a controlled example.** We generated a straight flight. Applying a short starting range and a fixed ground line to its horizontal bearings produced a path that doubled back. Both solutions match those simulated bearings. Their elevations differ. This does not establish the actual range or motion in the Navy recording.

[![Generated and inferred motion](phase3/tracks.png)](phase3/README.md)

[Phase 3](phase3/README.md) includes 100,000 geometric trials, 1,000 synthetic image sequences, forecast tests and calibration limits. Even picking the flatter panorama missed 27 of 80 simulated pans in the reserved set.

## [Does the panorama require a downward pan?](leveling/README.md)

Using the same Navy frames, our ten-frame optical flow gives **0.358° down with bank plus pitch and 0.027° with projected up**. This closely reproduces [HeraldOTSS’s comparison](https://github.com/HeraldOTSS/UAP-Reconstructions/tree/f3bc228c52103aa4e17ce07a46717b7fa42717eb/Gimbal/03-Range-Argument) with a second tracker. Shorter steps change the sweep. Cloud texture favors projected up early if the streaks are horizontal. The actual camera orientation remains unresolved.

[Endpoint and timing tests](leveling/README.md#archived-match-experiment) extend [Mick West’s timing analysis](https://github.com/MickWest/Gimbal-Analysis/blob/9ec6892/Claims/Tilt.md). Closing at fixed relative height misses the middle of the curve even when the endpoints agree. After a separate endpoint adjustment for each track, the published changing-height example follows the projected-up curve more closely. Neither comparison establishes range.

## [Gimbal in ten figures](graphics/README.md)

The original gallery covers cloud jolts, Navy frames and the first reconstruction checks. The [1.1 guide](visual/README.md) covers the updated comparisons.

[![Measured cloud jolts and apparent rotation](graphics/Gimbal-01-Jolts.png)](graphics/README.md)

[Open the original gallery](graphics/README.md) · [Check the timing markers](graphics/cloud/README.md#timing-sensitivity)

## Which frame produced Figure A2?

We matched the black-and-white outline in [Peings and von Rennenkampff’s Figure A2](https://arxiv.org/abs/2306.08773v2) to **frame 773** of the Navy recording, counting from zero. The reconstructed 33 × 37 mask matches at all **1,221** positions. We sampled 440 cells directly from the illustration, including the 236 selected pixels, and restored 781 white margin cells. Only one placement matched within the region and frames searched.

This gives reviewers a concrete way to check what was counted. The illustration alone cannot tell us how the authors processed their eleven measurements or whether they converted area to a linear dimension. That distinction matters. With fixed projected shape, 15% growth implies **6.75% closure for area** or **13.04% for width**. Reversals still occur in the close scenarios we sampled near the smaller closure.

[Replay the pixel search](REPRODUCE.md#source-level-replay) · [Read the technical comment](COMMENT.md) · [Check prior work and credit](PROVENANCE.md)

## Do the same viewing directions require a stop?

Keep the modeled observer, wind, 104 sightlines and both endpoints of the 8 nautical mile example. Interpolate slant range between the endpoints. The resulting track advances on all 103 intervals, with minimum 3D airspeed **226.18 knots** versus **33.54 knots** on the straight ground line.

![Ground tracks and airspeeds for two reconstructions sharing viewing directions and endpoints](figures/tracks.svg)

The curved alternative turns about 79° in air heading, peaks at **3.11 g** in sampled net acceleration near a change in the slope of the interpolated bearings and gives up the reported stop and abrupt reversal. With this observer, these sightlines and both endpoints fixed, continuous forward progress requires a [sideways departure of at least about 302 m](COMMENT.md#how-straight-could-an-advancing-path-be) from the ground line at model label 771. The authors had witness-based reasons to consider a straight line. The comparison isolates what the reconstructed directions require. No single aircraft path tested here satisfies every constraint.

### One-minute offline check

Run `python verify.py` with Python 3.10 or newer. It checks the two supplied tables, including speeds, progress, acceleration, area changes and timing. Rebuilding the tables and matching the illustration require [external inputs](REPRODUCE.md).

## What does the cloud motion constrain?

In a separate [sensitivity study](tests2026/README.md), the smallest full-recording cloud error among nine constant-rate turns occurs at 24 NM with adjustable observer speed and at 20 NM with nominal speed. Several other ranges fit closely after refitting camera corrections. Changing the forecast interval changes the ranking. No tested turn matches every sampled azimuth bin. The study includes [two visual comparisons](tests2026/README.md), a [Go Fast control](tests2026/README.md#what-did-go-fast-settle) and [source-level replay instructions](tests2026/METHODS.md).

## When did the speed minima occur?

[Mick West identified the timing issue](https://github.com/ypeings/Gimbal-UAP/issues/1). Centering complete averaging windows shifts the example’s labels by 40 frames. The path stays the same. As [Yannick Peings explains](https://x.com/The_Cholla/status/2135476107541438935), scenario choices also move the minima. Broad overlap with apparent rotation remains.

West also published closely related path, area, parameter-grid and image-size checks. We compare implementations in [Provenance](PROVENANCE.md). We claim no priority.

[Limits and adverse results](review/LIMITS.md) · [Reviewer questions](review/QUESTIONS.md) · [Acknowledgments](ACKNOWLEDGMENTS.md) · [Reuse](LICENSE)
