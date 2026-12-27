# How far can the cloud motion constrain range?

23 December 2026 · Updated 27 December 2026 · Exploratory follow-up by Alex Boge with analysis and software by ChatGPT. No independent referee has checked this extension. The outcomes of earlier tests were known. We used the same source footage and some of the same code as the analyses under review.

**The smallest full-recording cloud error occurs at 24 NM with adjustable observer speed and at 20 NM with nominal observer speed.** Several quite different turns also follow the cloud movement closely when allowed their own camera corrections. With the corrections from Mick West’s 24.33 NM solution held in common, the 24 NM case has a clearer advantage. Neither test measures range directly.

![Fit and forecast errors](comparison.svg)

## Does a good fit predict later frames?

We extended [West’s straight-track calculation](https://github.com/MickWest/Gimbal-Analysis/blob/9ec689208a734d434c8cc8e9e39e4c5a96fad058/Claims/Straight.md) to constant airspeed and constant heading rate. A zero rate gives the original straight motion. Each range gets the same optimizer, initial guesses, time limits in frames, airspeed bounds, observer scale and six roll parameters. We search for fits locally. Failure to find one cannot exclude a range.

| Initial NM | Airspeed kt | Heading change | RMS, fitted observer (px) | RMS, nominal observer (px) | After 700 | After 800 | Shared calibration |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 6 | 223.8 | -79.8° | 94.53 | 96.09 | 485.67 | 341.32 | 113.05 |
| 8 | 181.8 | -88.7° | 66.31 | 67.95 | 300.40 | 222.93 | 81.32 |
| 10 | 419.0 | -30.7° | 51.49 | 51.12 | 337.18 | 237.57 | 60.67 |
| 15 | 485.5 | -18.6° | 17.59 | 17.39 | 89.39 | 62.10 | 29.22 |
| 20 | 518.1 | -10.0° | 1.57 | 1.55 | 4.63 | 3.91 | 10.60 |
| 24 | 275.4 | -1.4° | 1.02 | 2.37 | 9.68 | 3.09 | 1.20 |
| 30 | 180.0 | +35.4° | 1.78 | 2.04 | 12.59 | 8.76 | 8.04 |
| 40 | 294.2 | +60.1° | 1.96 | 1.99 | 28.69 | 15.93 | 9.17 |
| 50 | 431.4 | +66.2° | 2.75 | 2.78 | 22.70 | 18.19 | 15.01 |

Combined RMS is the square root of the sum of the two coordinate mean squared errors. The two full-record columns allow separate roll corrections at every range. The first fits an observer speed multiplier (0.974275 at 24 NM). The second fixes it at 1. Airspeed and heading change describe the target in the first fit only. All error columns use pixels. For each cutoff we refit the track and all six roll knots on the prefix, freeze the final correction, then compare subsequent displacements relative to the cutoff. We discard links straddling the split. The observer history, HUD, tracked centers and feature extraction remain available. These are conditional forecasts with known outcomes. Other roll continuations are possible.

- **Strongest evidence for West’s example.** The nearly straight 24 NM case fits well without reaching the knot bounds. West’s published straight model at 24.326 NM already fits to about 0.82 and 0.59 px per axis at the same anchors. The small turn adds no compelling improvement over that example. Close 6–10 NM level turns perform much worse. In the shared column we hold West’s full-record observer scale and six roll knots fixed, a favorable test for the distance used to derive them.
- **Strongest limitation.** The 20–50 NM fits all agree with 144 of 207 sampled azimuth bins and all elevation bins when observer speed is fitted. Each misses 63 azimuth bins. Those 207 overlapping five-frame anchors differ from the 172 HUD update slots in the earlier audit. None fits all the readings. A fixed observer scale of one reduces azimuth agreement at 24 NM to about 24%, even with the roll adjustments. The 20 and 30 NM free fits reach a roll bound. The 30 NM fit also hits the 180 kt floor. The 50 NM fit loses about 18 vertical pixels RMS after frame 800.
- **The camera correction remains uncalibrated.** We independently matched 39 × 39 patches on a fresh grid in the Navy video. At a correlation floor of 0.55, 832 matches in 128 frame pairs survive a 2.5 px median-flow filter and a five-match minimum. After removing each pair’s average translation, RMS vector error is 1.19158 px for translation alone, 1.18831 with West’s smooth solution stripped of its six knots and 1.18826 with them. At 0.65 the last two are 1.11811 and 1.11853. The difference changes sign. Without the median filter, outliers raise error above 6 px. This local test removes much of the signal a roll correction can affect. It cannot validate or disprove the corrections. The patches share the same recording and are correlated.
- **Apparent size contributes little separation.** The six area measures give median log RMS errors for white-hot and black-hot of 4.25% and 4.55% at 24 NM, 3.67% and 4.53% at 30 NM and 3.44% and 8.34% at 8 NM. Constant size gives 4.13% and 4.75%. This assumes area varies as inverse range squared, with separate scales by polarity. Glare, resolution, aspect or processing can break that assumption for every distance.

[Full comparison](comparison.csv) · [Tests and reproduction](METHODS.md)

## Could the apparent tilt independently establish a close path?

![Altitude fits and ocean controls](controls.svg)

We reconstructed the [Peings and von Rennenkampff](https://arxiv.org/abs/2306.08773v2) horizontal line example and varied starting range. For this diagnostic we interpret the bank-plus-pitch panorama as literal depression change. That is a strong assumption. Clouds at finite distance also move relative to the camera. The authors’ imposed elevation history differs from both our fixed-height control and our fitted height curve.

At 8 NM the fixed-height prediction is about 0.013° upward by frame 600 while the additive panorama moves about 0.353° downward. Permitting a quadratic relative height change fits the entire series to 0.0061° RMS. The fitted target drops 317 ft relative to a level observer and recovers to 23.5 ft below its starting height. The vertical speed runs from approximately −2,173 to +2,091 ft/min.

**The good angular match survives a major change in range.** Recomputing the horizontal intersections at all nine ranges gives 0.0061–0.0076° RMS after fitting two coefficients each. Fitting only through frame 600 gives later errors of 0.011–0.041°. These [line examples](vertical.csv) do not all meet the same closure, speed or cloud constraints. More generally, multiplying both horizontal range and relative height by the same positive factor preserves every elevation angle exactly. Independent height or motion constraints can break that symmetry.

**The height adjustment alone does little for a conventional jet on the 8 NM line.** Minimum modeled airspeed remains around 35 kt. For 350 kg/m² mass per wing area, the implied conventional wing lift coefficient peaks near 46. Even the dynamic pressure alone at this speed and height implies a very large coefficient for level support. Extrapolating an ordinary drag polar that far has no predictive value. Thrust-borne lift and unusual configurations would need separate evidence. A different 8 NM path with linear 15% horizontal closure gives about 223 kt minimum and peak coefficient near 1.01 under the same smoothing, while giving up the line constraint. Neither example identifies an aircraft or passes all tests.

## What did Go Fast settle?

We measured the Navy ocean texture separately from [Zaine Michael’s comparison](https://x.com/ZaineMichael1/status/2071746605343285312). We then evaluated two different types of predictions.

1. A simplified [HUD-based prediction](hud.csv) depends on the wind and the assumed target motion. In the middle strip, using 370 kt, baseline pitch 3.6° and zero wind, bank, additive and projected corrections give about 18.1°, 20.9° and 17.1° RMS direction error. After subtracting a constant angular bias the errors fall to 4.0°, 4.2° and 2.1°. The best absolute method changes with wind. Treating a straight ocean trace as automatically impossible would require a stronger prediction.
2. We reprojected the sea under [West’s two fitted Go Fast scenes](https://github.com/MickWest/Gimbal-Analysis/blob/9ec689208a734d434c8cc8e9e39e4c5a96fad058/Claims/BarCalibration.md). Their own fitted camera axes produce roughly 0.28° RMS in the middle strip for both fields of view. Applying projected up to that same flow gives 17.35° and 17.85° for the 0.527° and 0.700° scenes, respectively. Those scenes incorporate the recording’s geometry and camera fits. Their excellent agreement is a consistency check. Substituting one correction without refitting an entire scene cannot eliminate that correction in general.

Five on-screen samples of Michael’s alternative at 124–141 seconds also differ from our implementation of West’s projected-up rule by roughly 0.9–2.8° using approximate matching. We lack the exact input spreadsheet and synchronization. We cannot treat the implementations as interchangeable or infer the installed pod mechanism from either. See [direction errors](sea.csv).

## Adversarial closeout

The most credible challenge to this comparison is its choice of models. It favors level constant-rate motion, one cloud layer, a particular observer history and an optical convention. A close reversing path has different degrees of freedom. The line-height test uses different assumptions and cannot be combined with a successful distant fit as if they were one aircraft. Neither the reported abrupt reversal nor an infrared signature has been explained by these turns. Earlier rotation certification failed. No inference about physical rotation follows.

We would reopen the range question for independent synchronized range or inertial records, independently calibrated sensor geometry or a genuinely predictive new model. Further tuning on the same pixels risks overstating what the clip supports.
