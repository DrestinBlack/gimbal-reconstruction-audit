# Can one model explain both size and shape?

[Version 1.2](README.md) · Tests 1–10 · [Data and methods](REPRODUCE.md)

> **How we checked the split in test 6.** An early script labeled left and right as upper and lower. With a horizontal split, the upper and lower fits both turn clockwise over the first 600 frames. Section 6 gives the correction.

## Overview of tests 1–10

The distant path comes close on the late area change, but its simulated patch scarcely changes proportions. The recorded patch becomes rounder. All three tested paths miss the magnitude of that change across eight optical settings. Sections 7-10 test this result, compare forecasts with simple controls and ask how well the method can recover a known trajectory.

> **The patch changes shape.** An increase in area near 15% is reproducible. Inferring 13% closure from that count requires an unsupported conversion. The timing of growth gives different answers under different optical assumptions. The released images still leave the flight path open.

All frame numbers below start at zero. The Navy WMV archived by [Mick West](https://github.com/MickWest/Gimbal-Analysis/tree/ed763c23/Studies/Rotation/source) matched the expected file hash. FFmpeg decoded 1,031 frames. Frame 371 mixes video modes and was excluded from shape analysis. The accompanying archive separates fresh pixel measurements, published model reruns and exploratory tests.

[Jump to the new shape and forecast tests](#7-can-a-model-get-the-area-and-the-axes-right)

## 1. Can eleven frames yield 15%?

Yes. [Figure A2](https://arxiv.org/pdf/2306.08773v2) matched one placement at frame 773, with 236 selected pixels across the reconstructed 33 × 37 mask. No sequence spaced every 100 frames that contains frame 773 can fit eleven samples in this recording. The illustration cannot be a member of that exact sequence.

I tested every valid starting frame from 0 through 30. For one plausible reconstruction I averaged the RGB channels, counted the largest connected region above 110 in white-hot and at or below 47 in black-hot, then multiplied black-hot counts by the area ratio at frames 370 and 372. The black-hot cutoff matches A2. The white-hot cutoff and exact correction are assumptions. A simple inversion of 47 implies 208, above the target's observed white-hot peak of 175.

![Area change (%) by First frame, counting from zero](figures/sampling.png)

Starting at frame 6 gives 15.05% endpoint growth. Across all 31 starts the median was 14.52%, with a range of 6.24% to 26.65%. A straight-line fit through all eleven counts gave a median of 14.01%. These are sensitivity ranges, not confidence intervals. The paper already specified the cadence. [Peings clarified the switch correction](https://x.com/The_Cholla/status/2137997141825986581) but did not supply the original rows or exact formula.

For constant projected shape and geometric scaling, area varies as inverse range squared. A 15% area increase gives 1 − 1/√1.15 = **6.75%** closure. A 15% increase in a linear dimension gives 13.04%. Neither conversion establishes an actual distance for an uncalibrated infrared image.

## 2. When does the area grow?

An independent OpenCV implementation matched [Study 05](https://github.com/HeraldOTSS/UAP-Reconstructions/tree/dc201fff270bd99ccb66d310d6105e42d2216fd8/Gimbal/05-Apparent-Size/) on all 9,270 areas and both axes using the same grayscale convention. The separate RGB reconstruction above explains why the grayscale A2 proxy counts 233 rather than 236. The supplied verifier checked 1,624 files in ten archives. Published trajectories were reused.

| Frames 700-759 to 971-1030 | Area change |
|---|---|
| Measured, primary threshold | +0.63% |
| Published 8 NM path | +23.29% |
| Adjusted 7.5 NM path | +25.68% |
| Level 24.7 NM path | +2.54% |

The nine methods span −0.81% to +1.45%. The primary long axis shrinks 5.92% while the short axis grows 6.90%. This contradicts uniform magnification alone. A 30-frame polarity correction and 60-frame endpoint medians give 15.44% over the full recording. There is no conflict between overall growth and a nearly flat late interval.

## 3. Why do the models disagree?

The geometric model enlarges a fixed outline. The point-source model changes the light level with range, passes it through simulated optics and counts pixels after clipping, sharpening and thresholding. That count responds much less directly to distance. I reran eight published optical settings on three range histories using the new measurements. All 480 predicted block values matched within 10⁻¹⁰ pixel. The chart shows medians across settings.

![Area (pixels) by Start of scoring block (frame)](figures/optical-area.png)

| Median of mean absolute percentage errors | 8 NM | 24.7 NM | 8 NM wins |
|---|---|---|---|
| Blocks starting 432-1002 | 2.87% | 3.83% | 8/8 |
| Before 912 | 2.25% | 3.76% | 8/8 |
| Last four blocks | 5.36% | 4.00% | 3/8 |

Sixteen earlier blocks outweigh four late ones. Holding the optical angle fixed reduced the full series advantage to six settings. Holding gain fixed made the paths tie by construction because range enters this optical calculation through gain. The baseline uses measured image angles and first-window normalization. These are conditional comparisons using shared data, not eight independent detections or a calibrated sensor model.

## 4. Which way is up?

The [Study 04](https://github.com/HeraldOTSS/UAP-Reconstructions/tree/dc201fff270bd99ccb66d310d6105e42d2216fd8/Gimbal/04-Projected-Vertical/) replay passed 58 numeric checks. Across 8,120 cloud matches in 615 pairs, projected vertical and Horizon Angle scored 1.5433 and 1.5453 pixels. Bank plus pitch scored 1.5793. Their respective panorama drops were 0.0248°, 0.0477° and 0.3582°. A small error difference can accompany a large change in accumulated pan.

I reran [GoFast r6](https://github.com/HeraldOTSS/UAP-Reconstructions/tree/dc201fff270bd99ccb66d310d6105e42d2216fd8/GoFast/) from saved registrations. All 315 score rows and 1,395 sample rows matched. Projected vertical beat bank plus pitch in all 63 starting elevation and motion combinations. At −27°, Horizon Angle led without motion correction (0.558° RMS). With aircraft travel, uncorrected orientation led (2.158°), and all five finished too low. This is a replay of existing matches. No fresh sea or cloud tracking was assumed.

## 5. Does the simulated turn match the video?

[Marik’s split screen](https://x.com/MvonRen/status/2137575354495815763) shows Sitrec v1.0.5 and the near scenario. Its companion view lacks the infrared panel. I matched every fifth split-screen frame to the Navy recording using a normalized crop. The clip moves back and forth through roughly frames 840-936. Nearby, nearly identical frames limit precision. The first forward sweep below covers clip frames 30-120.

![Apparent turn (degrees) by Estimated Navy frame in first forward sweep](figures/screen-replay.png)

On that pass the apparent model axis moved about 37° and the displayed patch about 65°. Three model cutoffs gave 37-39°. Halfway through each change, the model led by roughly 10-16 matched Navy frames. Camera viewpoint and perspective differ, so this measures the screen presentation only. It cannot falsify a three-dimensional attitude.

The [contemporaneous source](https://github.com/MickWest/sitrec/blob/85062d0b497a8ff9b3244c74d5e73b00caf285f5/src/sitch/SitGimbal.js) sets 9 NM, a straight horizontal path at +10° relative heading, aircraft wind 120 kt from 280° and target wind 90 kt from 280°. Its [axialPull rule](https://github.com/MickWest/sitrec/blob/85062d0b497a8ff9b3244c74d5e73b00caf285f5/src/nodes/CNodeDisplayTargetModel.js) derives tilt from modeled ground-track acceleration and gravity. In that branch changing target wind alone leaves the straight ground path and tilt unchanged. Aircraft wind affects the observer path.

My numerical reconstruction using cloud-matched turn rate put the 9 NM horizontal reversal near frame 746. Changing aircraft wind direction by ±5° moved it to 716-777. The 8 NM, −20° paper-like case yielded 750. Those are conditional extrema along the chosen line, not times read from radar. The build and control values used in the post remain unverified. The clip alone cannot establish synchronization with the actual stop.

## 6. Do the halves lean in opposite directions?

The [Metabunk clips linked by Peings](https://www.metabunk.org/threads/gimbal-glare-rotation-clouds-and-angles.14625/page-2#post-360629) show separately cropped portions of the display. I inspected both. These are visual demonstrations and do not specify a numerical mask boundary. My tests use Navy pixels. Positive means clockwise in the recorded image.

![Axis change (degrees) by Start of 30-frame block](figures/partition.png)

Frames 0-29 versus 570-599, using a horizontal cut through the centroid and the 60% contrast mask, give +5.93° above, +9.77° below and +3.12° overall. These are principal axes of different pixel sets. The whole angle need not be their average. Both halves have positive changes for all nine methods with 15, 30 and 60-frame windows. The same signs hold within each video mode separately.

The earlier +8.49° and −7.01° actually describe the left and right sides. The corrected code uses image y for a horizontal boundary. A second implementation directly compares the coordinates to the centroid. Both implementations agree. The result depends on where you cut.

![Axis change (degrees) by Horizontal cut offset from centroid (pixels, positive down)](figures/cut-sensitivity.png)

For the first and last 30 frames, opposite signs occur in 55 of 63 left/right variations, 5 of 63 upper/lower variations and 7 of 81 fixed screen-row variations. These are related choices of threshold and cut. Moving the horizontal cut up by three pixels gives +7.63° and −2.30° at the primary threshold. Pixel membership changes with each cut. This prevents a unique interpretation of apparent motion in the two pieces.

## 7. Can a model get the area and the axes right?

I computed the two principal dimensions of each simulated mask for every frame in 700-759 and 971-1030, using HeraldOTSS’s eight published point-source parameter sets with each of three range histories. The first comparison uses the measured angle history, as in the published replay. I repeated the calculation holding the input angle fixed. No adjustment was made to match the axis changes.

| Late change | Area | Long axis | Short axis | Axis ratio |
|---|---|---|---|---|
| Navy image | +0.63% | −5.92% | +6.90% | −9.82% |
| 8 NM | +7.39% | +2.62% | +4.13% | −1.68% |
| 7.5 NM | +8.15% | +2.99% | +4.66% | −2.31% |
| 24.7 NM | +0.84% | +0.42% | +0.38% | +0.36% |

Model entries are medians across eight settings. Each metric compares window medians. The axis ratio is calculated frame by frame before aggregation. The ratio of a long axis to a short one approaches one as the patch becomes rounder. These measurements describe the same pixels and do not supply independent votes.

![Axis ratio change for eight optical settings per path](figures/axis-change.png)

All nine segmentation rules give reductions of 8.35% to 11.37%. The largest simulated reduction was 5.07% in replay and 5.72% with fixed angle. In replay, three distant settings get the two axis directions right. Neither close path does. Matching the area alone can conceal compensating errors. These comparisons test the published settings, not every possible optical response, airframe or flight path.

## 8. Could rotating the pixels explain it?

I took each of the 60 earlier grayscale crops and rotated it through the observed change in angle to the corresponding later frame, 271 frames ahead. I kept the scale at one and remeasured the image with the primary threshold. I used nearest, linear and cubic interpolation, with and without translation to the later centroid.

These six controls reduced the median axis ratio by 0.03% to 1.45%, versus 9.82% in the recording. This tests digital resampling of an already recorded image. Real optics, changing aspect, exposure, sharpening, signal strength and compression remain possible contributors. It does not establish physical deformation or physical rotation.

## 9. Can the area forecasts beat a constant?

Starting at frame 432, I formed 20, 30 and 40-frame blocks within black-hot, keeping a final block at least half as long. At three cutoffs (672, 792, 912), each geometric path received one multiplicative scale from the earlier blocks, the median of observed over predicted area. I then scored mean absolute percentage error on the remaining blocks. Two controls carried forward the earlier median or the last observed block. The 7.5, 8 and 24.7 NM predictions all used inverse range squared.

| First test frame, 30-frame blocks | 8 NM | 24.7 NM | Earlier median | Last block |
|---|---|---|---|---|
| 672 | 14.74% | 1.74% | 2.63% | 1.37% |
| 792 | 19.23% | 1.80% | 1.58% | 1.48% |
| 912 | 23.82% | 2.04% | 1.30% | 3.56% |

With nine thresholds this gives 81 related comparisons. The distant geometric path outperformed both close paths in all 81. The earlier median alone beat it in 43. The last block alone beat it in 45. At least one simple control beat it in 64. Picking the better control afterward would give an unfair advantage, so keep the separate counts. This is retrospective sensitivity analysis of one recording. The distant prediction often succeeds by predicting little change.

**Repeat range check.** Extending the published paired-window idea, I searched the saved paths for same-mode centers at least 90 frames apart and within 0.001 NM in modeled range. I used 31-frame medians and all nine thresholds. At frames 45 and 187 on the 24.7 NM trajectory, the model returns to within 0.00004 NM of the first range, yet the primary measured area grows 5.33%. At frames 387 and 552 on the 7.5 NM trajectory it grows 2.22%. Fifteen pairs qualified across five trajectories. None qualified on the published 8 NM replay under these rules. Center ranges are model outputs and the rest of each window can differ.

## 10. Can we recover a known path?

I treated each of eight simulated 8 NM and eight simulated 24.7 NM histories in turn as a synthetic target. The matching optical setting was removed from both candidate groups. For each path I chose the remaining setting with the lowest mean absolute percentage error in the first 8, 12 or 16 of 20 blocks. I compared the selected predictions over the later blocks without changing the choice. This tests whether the template families can be distinguished under their own assumptions.

With the published normalization and the input angle held fixed, the lower later error selected the generating family in 15/16, 15/16 and 16/16 cases. With the observed angle series supplied, all 16 were recovered at each cutoff. The same settings and shared inputs recur. The synthetic targets contain no independent sensor noise or unknown sources. These results cannot be turned into real-world identification probabilities.

On the actual recording, with angle held fixed and the first 12 blocks used to choose optics, the 8 NM candidate scored 3.21% later error and 24.7 NM scored 2.89%. The earlier median scored 1.58%. Allowing a new scale fitted on the first 12 blocks moved the distant error to 1.34%. The result depends on calibration. The underlying optical parameters and candidate trajectories already reflect study of this footage.

> **Closing comparison.** The accompanying [closing report](Gimbal-1.2-Closing-Report.pdf) covers tests 11–15. It extends the analysis to five trajectories, using modeled turning angles. Independent same-mode sensor calibration remains unavailable.

Reproduction files include the corrected mask split, interval definitions, generated comparisons and source hashes. This appendix covers tests 1–10 of the [Gimbal reconstruction audit, version 1.2](https://github.com/DrestinBlack/gimbal-reconstruction-audit/tree/main/v1.2).
