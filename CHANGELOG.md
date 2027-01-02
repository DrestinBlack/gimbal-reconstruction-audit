# Changes

## 1.2 · Camera geometry, flight and image shape · 2 January 2027

[Four visual comparisons](v1.2/README.md) connect the measured turn with camera geometry, cloud motion, flight demands and event timing. A [six-page report](v1.2/Gimbal-1.2-Closing-Report.pdf) summarizes the results. The [illustrated appendix](v1.2/APPENDIX.md) covers the first ten tests. All [15 tests](v1.2/REPRODUCE.md#map) include data and instructions.

- An ideal camera model predicted the net image turn within 0.43° under the nominal assumptions. It missed the strongest 15-frame swing.
- We compared five trajectories with eight optical settings each. Twenty of the 40 combinations fell inside the measured area-change span. None matched the change in axis ratio.
- The flight calculations check two close reversals against two hypothetical aircraft models. The timing comparison distinguishes a reversal from minimum airspeed and tests four definitions of image-turn onset.
- A horizontal cut through the image centroid gives clockwise changes for both portions over the first 600 frames. [Test 6](v1.2/APPENDIX.md#6-do-the-halves-lean-in-opposite-directions) documents how a left/right split can give opposite signs.

The 1.1 figures and earlier numerical results remain available. The new checks use the same released recording. No new radar or calibrated optical measurements are implied.

## 1.1 · Expanded visual edition · 27 December 2026

[Figure 02](visual/02-range-test.png) now gives the simulated horizontal starting distance and explains the scope of the zero crossing. [Figure 10](visual/10-cloud-motion.png) compares cloud motion across nine starting ranges. The [conclusions](visual/11-conclusions.png) now include the separate 30 NM image-size result. The underlying tables and technical findings are unchanged.

## 1.0 · Visual edition · 27 December 2026

Added a [ten-question visual guide](visual/README.md) with reproducible figures and links to the underlying tables. The first plate updates the presentation of the paired ground tracks. The remaining nine cover range, the straight-line constraint, camera orientation, cloud streaks, dip timing, optics, forecasts and the limits of the evidence. This edition uses the 0.9 results throughout. The technical studies retain their original version labels and the [earlier gallery](graphics/README.md) remains available.

## 0.9 · 27 December 2026

Updated the [forecasts](review/CONCLUSIONS.md) to split the original sweep measurements before fitting. Corrected the elevation sign in the [Go Fast control](tests2026/README.md#what-did-go-fast-settle) and updated the tables and figures. Added a [lateral bound](COMMENT.md#how-straight-could-an-advancing-path-be) for advancing paths and expanded the timing and optical checks.

## 0.8 · 27 December 2026

Added [conclusions and forecast sensitivity](review/CONCLUSIONS.md). Allowing a variable speed profile and line heading improves the nearby reversal on later splits and qualifies the earlier forecast result.

## 0.7 · 27 December 2026

Added [point-source controls and a flight-performance sensitivity check](limits/README.md), including byte-level replay differences, the early mismatch and the limits of aircraft comparisons.

## 0.6 · 27 December 2026

Added [image growth and early rotation](early/README.md), a bound across two range curves, a 101-path comparison, an independent extraction from the credited Zaine Michael edit, and checks on radar and aircraft-performance claims. Includes the mismatch for our own alternative.

## 0.5 · 26 December 2026

Added [Phase 3](phase3/README.md) with a synthetic straight-flight counterexample, range and heading sensitivity, calibration checks, three forecast windows and synthetic image recovery tests.

## 0.4 · 26 December 2026

Added [leveling tests](leveling/README.md) with attribution to HeraldOTSS and Mick West, a fresh Navy video extraction, a texture check and both fixed and changing relative height comparisons. Updated the root README checksum, which had fallen behind the gallery addition.

## 0.3 · 23 December 2026

Added a separate exploratory comparison of constant-rate tracks, roll calibration, later-frame prediction, relative altitude and Go Fast. The original Figure A2 and trajectory checks remain unchanged. See [methods and attribution](tests2026/METHODS.md).

## 0.2 · 23 December 2026

Corrects the missing timing credit to Mick West. Documents five overlaps and Peings’s reply. Leads with Figure A2, checks sampled acceleration, explains the earlier cloud correction and specifies reuse terms. The two numerical tables and chart are unchanged.

## 0.1 · 23 December 2026

First private technical comment. Includes an auditable two-path demonstration, Fig. A2 mask replay, within-mode area check and window timing audit. The supporting notes distinguish the failed independent observer fits from the constructive example. Earlier working files and corrections remain preserved separately.
