# 11. Can camera geometry predict the turn?

A fully specified idealized roll and nod model recovers much of the **change** in the long-axis direction. It misses the strongest late swing and cannot supply the absolute optical alignment. The target could have many ranges along any one ray. This orientation test does not distinguish ranges.

## Reproduce

Use Python with NumPy and pandas. From this directory run `python forward.py` to generate the 1,031 prediction rows. For scoring, run `python score.py`. It also runs the forward model before opening the measurements. Use the included table at `../out/measurements.csv`. The predictor reads only two external display tables, never the angle measurements or any estimated opening angle of the patch. It verifies the SHA-256 of both tables from the sibling input folder or the pinned GitHub source. Frame numbers start at zero. All reported angles are degrees. Positive rotation is clockwise.

## Assumptions and construction

The input is [HeraldOTSS Study 04](https://github.com/HeraldOTSS/UAP-Reconstructions/tree/dc201fff270bd99ccb66d310d6105e42d2216fd8/Gimbal/04-Projected-Vertical/replay/gimbal) and its [source notes](https://github.com/HeraldOTSS/UAP-Reconstructions/blob/dc201fff270bd99ccb66d310d6105e42d2216fd8/Gimbal/04-Projected-Vertical/SOURCES.md). Interpolate bank and azimuth linearly every ten frames from attitude.csv. Assume elevation −2° and pitch 3.6° divided by cosine of bank. The model presumes a nose-aligned roll axis, an ideal continuous two-axis sight, no transverse steering, a fixed optical elongation in the plane of the nose and sightline, and a displayed vertical set by projected aircraft up. This is a target-angle-free **conditional reconstruction** using the known pointing history. No pod encoder sequence, optical reference offset or actual controller law is claimed. The prior work and the video were already known. This is not a blind experiment or an advance prediction of future pointing.

In a local right, forward, up coordinate system let L be the sightline, N the aircraft nose, and U aircraft up. Project N and U onto the tangent plane perpendicular to L. The signed angle of projected N relative to projected U is the orientation of the ideal nod plane on the display. The code cross-checks this against a second calculation with horizontal direction L × U and upright direction (L × U) × L. The unknown optical alignment adds a constant in this model. Subtracting the forward calculation's own first sample eliminates that constant for changes. Two explicit absolute alternatives are a long axis along projected N and an axis perpendicular to it. Neither uses a fitted offset. The reference axis is the image horizontal, modulo 180°. See [West's illustrative roll-demand geometry](https://github.com/MickWest/Gimbal-Analysis/blob/ed763c234c51dc748f75d0618f3646c1b5d9c87c/Claims/scripts/pod.py) and [discussion of optical uncertainty](https://github.com/MickWest/Gimbal-Analysis/blob/ed763c234c51dc748f75d0618f3646c1b5d9c87c/GlareShape/Geometry.md).

## What the forecast gets right and wrong

The primary measurement is the 60% contrast mask. Unwrap axes by doubling their angles before phase unwrapping, then halve the result. Interpolate frame 371 only to maintain a time index through the switch. Omit it from framewise errors. Compute separate medians in 0-29, 570-599 and 1001-1030. Median differences can differ slightly from the circular means in section 6. The forecast is frozen before scoring. Relative errors subtract each series' own opening median. Absolute errors use no alignment and account for the 180° axis equivalence.

| Quantity | Recorded | Forward |
|---|---:|---:|
| Early change | +3.06° | +8.04° |
| Full change | −111.88° | −112.31° |
| 10%, 50%, 90% first crossing frames | 816, 893, 982 | 809, 901, 978 |
| Largest negative 15-frame change | −30.19° | −14.96° |
| Center frame of that change | 981.5 | 927.5 |

Each timing calculation uses the series' own full change between opening and closing medians, then a five-frame centered median for locating crossings and peak changes. The 50% mark is 8 frames late (0.27 s). Peak timing is 54 frames early (1.80 s). Across all nine masks the peak center is 980.5-983.5, with 27.17-30.87° magnitude. In the 27-way sensitivity grid, pitch factors 2°, 3.6° or 5° combine with elevations −2.5°, −2° or −1.5° and azimuth boxcar half-widths of 0, 15 or 30 frames. Peak centers are 907.5-927.5 with magnitudes 9.30-22.71°. The predicted full turn spans approximately −128° to −103°. The small nominal endpoint discrepancy cannot be treated as precise confirmation.

Mean absolute relative-change error is 3.58° versus 16.55° for a screen-fixed axis and 25.86° for a level horizon. The radial absolute axis has 34.04° mean absolute error, the perpendicular axis 55.96°. The optical alignment could differ from either. Additional controls include reversing the rotation sign, using every-frame bank and azimuth from hud_pixels.json, and holding the ideal display orientation until an illustrative transverse-error trigger of 0.5°, 1°, 1.5° or 2° is exceeded, then resetting instantaneously. Those display-space resets illustrate non-uniqueness and do not represent a validated servo. No reset threshold improved overall relative error. For the raw every-frame HUD variant the full change is −114.37°, relative error 3.60°, and peak magnitude 16.10°. Quantized display angles and interpolation can alter peak times.

## Separate retrospective bound

Allow the optical axis one constant offset and a freely adjustable transverse steering angle each frame. If d is the axis error after the offset and T is an allowed image-angle tolerance, the smallest absolute out-of-plane deflection is arcsin[sin(off-axis) × sin(max(0, |d| − T))]. This follows by projecting the ray onto the normal to the hypothesized nod plane. Search constant offsets across 180° every 0.05° and minimize the largest required deflection. The grid can overstate the optimum by up to 0.025°. With raw measurements this gives 3.57° at T = 0°, 2.13° at 2°, and 1.48° at 5°. With a five-frame median the respective values are 2.78°, 1.87° and 1.28°. These are conditional pointwise angle requirements, with arbitrary rates allowed. They do not constrain the real system absent calibrated optical geometry, tolerances and steering limits. In particular, an image axis can move when the shape changes. No fitted offset or residual from this check enters the forward model.

## Output guide

- prediction.csv contains only forward inputs and predictions. The roll column is the projected display tilt, radial is the projected nose angle in a sky-level frame, and pred_change is the signed relative turn from frame 0.
- absolute.csv gives the two absolute error scores. orientation.csv compares every mask, forecast and control. Its step30 fields compare signed change over successive nonoverlapping 30-frame steps on the sampled grid.
- episodes.csv reuses four [published measurement windows](https://github.com/MickWest/Gimbal-Analysis/blob/ed763c234c51dc748f75d0618f3646c1b5d9c87c/Studies/Rotation/docs/Method.md), converted from one-based to zero-based. These are descriptive comparisons selected from the outcome. They are excluded from constructing the forecast.
- sensitivity.csv contains all geometry and smoothing variants. bound.csv records the separate retrospective search.
