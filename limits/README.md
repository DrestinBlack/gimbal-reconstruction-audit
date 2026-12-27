# Can an infrared image turn when the source has no orientation?

Alex Boge · 27 December 2026 · Technical review 0.9 · Exploratory, AI-assisted

**Yes, in a fitted optical simulation.** We replaced the source in [Mick West's optical replay](https://github.com/MickWest/Gimbal-Analysis/tree/ed763c234c51dc748f75d0618f3646c1b5d9c87c/GlareShape) with one luminous point at the center of the input array. A point has no long axis. The resulting image does. We then changed one setting between paired runs, allowing the optical axis angle to follow West's fitted schedule or holding it at its first value.

## What the paired test shows

| Change in apparent axis | 70 to 540 | 767 to 935 | 935 to 1020 |
|---|---:|---:|---:|
| Recorded patch, raw single-frame measurements | +0.44° | −80.88° | −21.79° |
| Recorded patch, five-frame medians | +1.65° | −81.54° | −22.41° |
| Optical angle supplied to the model | +5.22° | −79.15° | −27.41° |
| Point, fitted angles | +5.41° | −81.47° | −26.52° |
| Point, angle held at 43.55° | +0.08° | +0.50° | +0.07° |

Frames start at zero. Negative angles indicate counterclockwise rotation. Each column compares two samples of an axis modulo 180°. For the simulated point we use the moving footprint and the connected region containing the center of a 52 × 52 crop at half local peak contrast. Its second moments give the long axis. The [recording angles](../graphics/cloud/axis.csv) use [West's separate segmentation](https://github.com/MickWest/Gimbal-Analysis/blob/ed763c234c51dc748f75d0618f3646c1b5d9c87c/Studies/Rotation/docs/Method.md#pixel-selection).

**Why the 0.07° agreement in change can mislead.** At frame 767 the simulated point measures 42.22° against a recorded five-frame median of 40.05°. At 935 the values are −39.25° and −41.49°. The offsets of +2.18° and +2.24° nearly cancel when differenced using unrounded values. Over the next available interval, 935 to 1020, the simulated turn exceeds the measured turn by 4.11° in magnitude. These descriptive comparisons share a sample at 935 and use different segmentation methods. They cannot establish sub-degree predictive accuracy.

- **Large turn.** Across thresholds of 35%, 50% and 65% and both moving and frozen beam footprints, the simulated point turns 79.37–81.47° in magnitude. Holding the supplied angle fixed limits the change to less than 0.63° across all six combinations.
- **Early drift.** The same fitted point model overshoots the early five-frame change. For these samples it gives 4.01–5.64° across the six combinations. The [first 20 seconds study](../early/README.md#what-turns-in-the-first-20-seconds) separately measures +3.46° using different endpoints and 30-frame medians. Do not compare the two intervals as if they had identical endpoints.

[West's renderer](https://github.com/MickWest/Gimbal-Analysis/blob/ed763c234c51dc748f75d0618f3646c1b5d9c87c/GlareShape/optics.py#L82-L130) uses the supplied angle in the optical kernel and explicitly rotates the optical response before detector integration. The angle history was fitted using this event. The paired result shows that an unoriented source can yield a turning image given those optics. It does not independently predict the angle history or determine how much of the recorded turn was optical. Across time the saved sky, gain, source flux, detector offset and polarity can vary. Within each pair those inputs are identical. Freezing footprint motion differs from freezing the optical angle. Neither control freezes the physical pod of the recording aircraft.

Marik von Rennenkampff's objection about early drift matters for a pattern assumed perfectly fixed on the delivered display. The observed drift is real at the level of image measurements. A pre-display optical effect can move relative to that display. The available frames alone do not determine how much came from optics, a changing view of the emitter, physical motion or a mixture. An independent optical prediction needs contemporaneous encoder and derotator angles with a validated transfer function, or a calibration from comparable known-source imagery. The file name supplies no such measurement.

## Reproduction and discrepancies

We ran West's renderer on all nine published sample scenes, each with the beam footprint moving and frozen. **14 of 18 reference images matched the published SHA-256 values exactly.** In each of the other four a diagnostic copy differing by one gray level at one pixel matched the expected hash. Those pixels were outside the measured region. The original locally rendered pixels were used in all calculations. We have not established the cause of the byte differences.

| Sample | Footprint | Row, column (zero-based) |
|---|---|---|
| 317 | frozen | 48, 237 |
| 417 | frozen | 361, 302 |
| 540 | moving | 48, 10 |
| 845 | moving | 239, 72 |

[All 54 measurements](replay.csv) include 18 references and 36 point controls. The point input is a unit-sum 11 × 11 array with the sole nonzero value at the center. This tests whether a rotating source shape is required for an apparent turn. We have not replicated the optical search, calibrated a Navy camera, identified an aircraft or matched every measured feature. The same source footage informed both studies.

## A separate flight-performance check

Does a plausible speed by itself establish that an F-22 could fly the exact modeled path? **No.** A turn can demand force sideways, and a rapid speed increase also demands thrust along the direction of travel.

We used the [Air Force fact sheet](https://www.af.mil/About-Us/Fact-Sheets/Display/Article/104506/f-22-raptor/) as an illustrative scale. Two 35,000-pound-class engines divided by the listed weight of 43,340 lb give a nominal thrust-to-weight ratio of 1.62. At a hypothetical 60,000 lb it would be 1.17. These are reference ratios only. The fact sheet does not provide thrust available at each altitude and speed, operational weight, drag or allowable flight envelope. Assuming all thrust points forward and zero drag favors acceleration. The class rating is not a certified upper bound.

For the [same 101 paths](../early/family.csv), subtract the constant wind used in the audit from each interval velocity. Difference adjacent velocities, divide by the time step, subtract gravity, then project onto the direction of the mean air velocity. This estimates specific force along the flight path in units of g. The perpendicular component is tabulated separately. This differs from scalar speed change in the previous review. Each row tests every available center at the stated spacing.

| Peak forward specific force / g | 1/3 s | 1 s | 2 s | 3 s |
|---|---:|---:|---:|---:|
| Straight ground line | 5.58 | 1.43 | 0.79 | 0.43 |
| Curved example | 2.78 | 0.91 | 0.45 | 0.23 |
| Paths exceeding the 1.62 reference | 101/101 | 0/101 | 0/101 | 0/101 |

The third-second peaks for both examples occur at geometry label 131. Short differences amplify bends in the sampled reconstruction. Long differences can hide real peaks. As a separate sensitivity check, we smoothed interior positions with weights 1/4, 1/2, 1/4, retaining endpoints. Three passes altered the curved example's modeled directions by up to 0.00585° and range by up to 0.40 m. Its peak forward demand at the original sampling interval fell from 2.78 to 0.85. The smoothed example no longer matches every original ray exactly. No claim is made that this perturbation falls within measured errors.

The result argues against asserting exact F-22 feasibility. It also prevents reading the unsmoothed peaks as measured anomalous acceleration. Neither comparison tests an independent distant straight flight. [Force results](flight.csv) · [Smoothing results](sensitivity.csv)

## Run the checks

From the repository root, `python limits/verify.py` checks the saved tables, including the endpoint offsets and final interval, using the Python standard library. To repeat the kinematic calculation first, use Python 3.12 with NumPy 2.3.5 and SciPy 1.17.0, with assertions enabled.

```sh
python limits/flight.py
python limits/verify.py
```

For optical replay, use a checkout of MickWest/Gimbal-Analysis at ed763c234c51dc748f75d0618f3646c1b5d9c87c. Pass its GlareShape folder to the script. It checks the hashes of optics.py, optics.json, samples.csv and samples.npz before importing West's renderer. Keep original bytes and line endings. No footage or external code is redistributed here.

```sh
OPENBLAS_NUM_THREADS=1 python limits/replay.py /path/to/Gimbal-Analysis/GlareShape
python limits/verify.py
```

The replay writes replay.csv. The verifier flags unresolved or in-crop reference discrepancies. West reports a different software environment in his [checks](https://github.com/MickWest/Gimbal-Analysis/blob/ed763c234c51dc748f75d0618f3646c1b5d9c87c/GlareShape/Checks.md). For background on the close interpretation see [Peings and von Rennenkampff](https://arxiv.org/abs/2306.08773). The earlier [stabilized edit analysis](../early/README.md) credits Zaine Michael.
