# 12. Can a second cloud layer rescue the fixed camera history?

One shell gave lower held-out endpoint errors than two on the central field. The better shell still fit poorly. The strongest conclusion is about the **combined camera and cloud assumptions**. Any two target paths sharing exactly the same observer and camera have identical predicted cloud motion in this test.

| Test, RMS pixels per ten frames | Single shell | Two distinct shells | Infinite-distance control |
|---|---:|---:|---:|
| Fresh central matches, fixed pointing | 17.49 | 18.13 | 6.86 |
| Study 04 matches, fixed pointing | 17.74 | 18.17 | 6.69 |
| Fresh central, offset from other columns | 3.40 | 3.60 | 3.44 |
| Study 04, offset from other columns | 1.51 | 1.81 | 1.58 |

The primary fixed specification at 2,400 m depth and 120 kt gives 29.87 px RMS and 27.89 px median error. Each of five absolute fits to the central field preferred the deepest allowed shell (3,300 m) and zero wind. The same single shell won against alternatives that allowed a second shell and up to 30 kt of wind shear. The control suppressing all translational parallax performed better still. This suggests a mismatch in the model assumptions. The grid edge is a poor basis for assigning a physical cloud height. In particular, the control does not imply clouds at infinity.

## What was measured

The original Navy WMV decodes to 1,031 FFmpeg grayscale frames. The decoded-byte hash is enforced in track.py. For each ten-frame interval from zero through 1,030, skip the 370-380 switch interval. Search 37 by 37 pixel templates with normalized cross-correlation and parabolic subpixel refinement, retaining both directions above 0.74 and round trips within 2.5 px. Search forward within roughly −16 to +77 horizontal pixels and −16 to +39 vertical, clipped to avoid borders. The search can miss large motions or tracks that leave view. Peak selection, tracking, and filtering use no proposed target trajectory.

Of 1,011 retained tracks on 102 intervals, 855 start at x ≤ 301 in the central analysis. I added this mask after checking suspicious matches along the right edge, where valid forward motion can exceed the search region. Shared frame endpoints, cloud texture and tracking artifacts mean these counts are correlated. Including the right edge changes absolute scores to 18.28 versus 18.84. For the relative test the full sample modestly favors two in RMS, 9.04 versus 9.26, but worsens the median from 2.03 to 2.61. The relative result is sensitive to unreliable matches. The separate survey replay uses 1,402 archived matches on the same 102 intervals, with its own acceptance rules.

## Projection and validation

Positions and pointing come from reference.csv in the [Study 05 Timing audit](https://github.com/HeraldOTSS/UAP-Reconstructions/tree/dc201fff270bd99ccb66d310d6105e42d2216fd8/Gimbal/05-Apparent-Size/audit), interpolated at zero-based frames after subtracting one from the source labels. Roll is the projected-vertical formula with the azimuth and bank series of [Study 04](https://github.com/HeraldOTSS/UAP-Reconstructions/tree/dc201fff270bd99ccb66d310d6105e42d2216fd8/Gimbal/04-Projected-Vertical/replay/gimbal), 3.6° divided by cosine of bank for pitch, and −2° for the roll calculation. A positive roll tips the displayed level line clockwise. Pointing elevation for reprojection comes from the reference trajectory. The camera uses square pixels, center (317.5, 241.5), and a horizontal field of 0.35° over 428 pixels.

Intersect a start ray with a spherical cloud shell, Earth radius 6,371 km and nominal aircraft altitude 7,620 m. The aircraft moves in a local tangent plane over this short clip. Advect the intersection horizontally by ten frames at 30000/1001 fps and project it into the later image. Cloud depths below the aircraft are 1,500 to 3,300 m in 300 m steps. Test 0 to 120 kt in 30 kt steps from 35° left of initial heading. Two distinct heights are assigned to opposite sides of a boundary at 100, 120 or 140 level-adjusted pixels below center. Either order is allowed. Test common wind or a difference up to 30 kt. This constrained model does not exhaust arbitrary cloud distributions, evolving texture, or unknown wind fields.

Use contiguous blocks bounded at 0, 200, 400, 600, 800 and 1,030. Hold out one block and remove training pairs sharing even a boundary frame. Minimize training squared endpoint distance, then pool squared errors on untouched blocks before taking the square root. Only cloud parameters are cross-validated. Camera inputs were previously developed on this recording. The secondary relative test also estimates a translation per pair from all columns except the one being scored. That diagnostic isolates spatial variation by discarding absolute pointing error. It cannot independently forecast a later frame.

Run python t12/track.py, python t12/cloud.py, then python t12/test_layers.py from a project root with input/master.wmv, input/tim.zip and the Study 04 archive tree in input/Gimbal/04-Projected-Vertical. An existing raw.npy with the correct decoded hash or expanded pvwork/gimbal inputs can be reused. The included camera.csv and observations.csv preserve the exact input arrays used for comparison. The file folds.csv records all train/test counts and selected settings. The survey is a second tracker on the same recording, not new sensor data.
