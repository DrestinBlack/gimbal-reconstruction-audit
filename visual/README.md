# Gimbal in eleven questions

**Expanded visual edition 1.1 · Alex Boge (@alexboge) · 27 December 2026**  
[Version 1.2 · Four new comparisons](../v1.2/README.md) · [Main audit](../README.md) · [Technical conclusions](../review/CONCLUSIONS.md) · [Rebuild the plots](../REPRODUCE.md#visual-edition) · [Original gallery](../graphics/README.md)

The camera shows a direction. How far along that direction should we put the source? The first four figures show why this matters. The next three ask how to level the view. The last four compare optical effects, bearing forecasts, cloud motion and image growth.

| Flight and range | Camera and clouds | Tests and conclusions |
|---|---|---|
| [01 Two ground tracks](#01-two-ground-tracks) | [05 Camera orientation](#05-camera-orientation) | [08 Image rotation](#08-image-rotation) |
| [02 Simulated flight](#02-simulated-flight) | [06 Angled clouds](#06-angled-clouds) | [09 Bearing forecasts](#09-bearing-forecasts) |
| [03 Reported range](#03-reported-range) | [07 Timing of the dip](#07-timing-of-the-dip) | [10 Cloud motion](#10-cloud-motion) |
| [04 How straight](#04-how-straight) | | [11 What remains open](#11-what-remains-open) |

Select a figure to open its full-size PNG. NM means nautical miles and kt means knots. Slant range is the direct distance from the observing aircraft to the source. Horizontal range is the distance in a top-down view. A bearing is a horizontal direction.

## 01 Two ground tracks

[![Two paths share 104 viewing directions. One doubles back by 0.221 NM. The other advances on all 103 intervals.](01-tracks.png)](01-tracks.png)

The two white dots on the dashed line share the same direction at 17 seconds. One sits farther from the camera. The orange path follows a straight ground line motivated by the crew account. The authors also discuss relaxing this assumption. The teal path lets slant range change at a constant rate between the same endpoints. It gives up the reported straight line and reversal.

We reconstructed the 104 directions using interpolation from 20 populated sweep entries. The lower plot measures position along the start-to-finish line. A downward slope means the track is heading back along that line. Airspeed is a separate calculation.

[Positions and rays](../data/geometry.csv) · [Equations](../COMMENT.md) · [Airspeeds](../figures/tracks.svg) · [Plot code](geometry.py) · [Prior work](../PROVENANCE.md)

## 02 Simulated flight

[![A simulated straight flight produces opposite signs of inferred ground velocity at an assumed 8 NM, and two negative signs at 30 NM.](02-range-test.png)](02-range-test.png)

Here we know what flew. A simulated aircraft starts 41.106 NM away horizontally and flies straight at 650 kt. We keep its horizontal bearings and reconstruct along a different line at eleven assumed starting distances. Positive velocity points along the imposed −20° direction. Negative velocity points the other way.

Opposite signs in the first and last three seconds establish a change of direction along the line. Matching signs alone cannot exclude a change in between. The elevation histories differ. This test does not supply a distance threshold for Gimbal.

[Simulated example](../phase3/README.md#a-reproducible-counterexample) · [Input flight](../phase3/fit.csv) · [All 77 combinations](../phase3/line_sensitivity.csv) · [Plot code](range_test.py)

## 03 Reported range

[![At 17 seconds the straight path predicts a range of 8.154 NM and the curved path predicts 7.472 NM.](03-range-evidence.png)](03-range-evidence.png)

[Ryan Graves relays a 6–8 NM approach](https://x.com/uncertainvector/status/1508144005871153155). His [2021 slide](https://www.youtube.com/watch?v=8R34a9_sRKQ&t=1129s) also places an infrared still beside a description of an encounter within 10 NM. [Mick West’s analysis](https://github.com/MickWest/Gimbal-Analysis/blob/e0084541d2ebc7010793b36352cefc4ea58e89b7/Claims/Graves.md) connects that still to the released sequence. These accounts give a reason to test nearby paths. They leave the exact range at the first frame open.

The 8 NM start is an input to this example from the [Peings and von Rennenkampff reconstruction](https://arxiv.org/abs/2306.08773v2). The straight solution supplies the final range. A synchronized range measurement with enough precision could separate the two predictions in the middle.

[Range histories](../data/geometry.csv) · [What radar could distinguish](../early/README.md#what-radar-could-distinguish) · [Limits](../review/LIMITS.md) · [Plot code](range_test.py)

## 04 How straight

[![At 25.67 seconds the straight solution has passed the finish by 409 metres. Staying short of the finish requires a sideways offset of at least about 302 metres.](04-straightness.png)](04-straightness.png)

Follow the dashed sightline from the orange dot toward the lower left. The teal dot is the first point that has not passed the finish along the ground line. That point is already 301.75 m sideways. A path still advancing strictly toward the finish along that axis needs a larger offset.

This is a necessary condition at one sample, with these directions, observer and endpoints. The teal dot marks a mathematical limit. The particular curve in Figure 01 departs by as much as 0.400 NM, about 740 m. We have no measured tolerance for the reported straight track.

[Derivation](../COMMENT.md#how-straight-could-an-advancing-path-be) · [Geometry](../data/geometry.csv) · [Offline calculation](../verify.py) · [Plot code](geometry.py)

## 05 Camera orientation

[![Tracking clouds ten frames apart gives 0.3583 degrees of downward shift with bank plus pitch and 0.0275 degrees with projected up.](05-leveling.png)](05-leveling.png)

Bank plus pitch combines aircraft angles to estimate the horizontal. Projected up uses the local vertical projected into the camera view. Applying these rules to the same cloud displacements changes the apparent dip. HeraldOTSS’s patch measurements give a similar comparison. Both trackers use the same video and attitude inputs. Shorter tracking steps change the estimated horizontal sweep.

[Tracker and credits](../leveling/README.md#a-second-tracker-on-the-navy-recording) · [Optical flow](../leveling/flow_summary.csv) · [Patch paths](../leveling/paths.csv) · [Plot code](level.py)

## 06 Angled clouds

[![Projected up gives smaller early cloud angle errors in all six settings. Later the result depends on blur.](06-clouds.png)](06-clouds.png)

For this test we measure the direction of visible streaks without tracking their motion. We compare each estimated horizontal with the streaks in two strips of the frame. Each point averages absolute differences over 50 early or 54 late samples. The rows reuse frames, and real cloud layers can slope.

[Streak method following Mick West](../leveling/README.md#which-rule-better-follows-visible-cloud-streaks) · [Strip measurements](../leveling/texture.csv) · [Plot code](level.py)

## 07 Timing of the dip

[![At frame 600 the fixed-height errors exceed 0.25 degrees. With changing height the projected-up error is about 0.006 degrees after endpoint matching.](07-timing.png)](07-timing.png)

A positive value means the reconstructed view has dipped farther than the model predicts. We give **each comparison its own constant rotation** to make the endpoints agree. Only the interior shape is being tested. The lower panel uses the changing height in West’s replay of Figure 6 from Peings and von Rennenkampff. Frame 0 is provisionally paired with model label 1.

The adjustment matters. At frame 600 the unadjusted projected-up path is closer to the fixed-height prediction. After matching endpoints separately, it is closer to the changing-height prediction. Neither comparison calibrates the camera.

[HeraldOTSS patches, West replay and offsets](../leveling/README.md#archived-match-experiment) · [Paths](../leveling/paths.csv) · [Plot code](level.py)

## 08 Image rotation

[![From frames 767 to 935 the measured axis changes by minus 81.54 degrees. A simulated point gives minus 81.47 with fitted optics and plus 0.50 with the angle held fixed.](08-rotation.png)](08-rotation.png)

The white line traces the recorded patch. The dots and squares show nine samples from each optical replay. The fitted optical angles use information from this event. They show a mechanism that can produce a turn, while leaving the actual cause open.

The close agreement in angle change across the main turn hides offsets of about 2° at both ends. Early drift and the final change differ too. The simulation and the recording use different methods to select pixels.

[Mick West’s optics and paired controls](../limits/README.md) · [Replay](../limits/replay.csv) · [Recorded axis](../graphics/cloud/axis.csv) · [Plot code](compare.py)

## 09 Bearing forecasts

[![The distant straight model has the lowest error on five and four later bearings. A nearby flexible reversal leads on the last three.](09-forecasts.png)](09-forecasts.png)

Each test fits part of the 20 original sweep entries and scores the remaining bearings. Smaller root mean square error means a closer prediction. The bars compare two candidates and the table includes all five. The starting ranges here are horizontal.

At the final cutoff the winning reversal starts at the 10 NM upper range limit and the 150 kt lower speed limit. Its stop falls between observations. The distant straight model reaches the 650 kt speed ceiling on the last two splits. These tests overlap and cannot be counted as independent votes.

[All five speed ceilings](../review/CONCLUSIONS.md#does-the-earlier-forecast-pick-a-winner) · [Scores](../review/forecast_check.csv) · [Check without refitting](../review/check_forecast.py) · [Plot code](compare.py)

## 10 Cloud motion

[![Among nine constant-rate turns, the smallest full-record cloud error occurs at 24 NM with fitted observer speed and 20 NM at nominal speed.](10-cloud-motion.png)](10-cloud-motion.png)

We compare how well each path reproduces the movement of the cloud background. The left column allows the observing aircraft’s speed to vary by a fitted multiplier. The right fixes that multiplier at one. Each dot combines the horizontal and vertical root mean square errors in pixels using the square root of their squared sum.

The 6–10 NM turns give larger errors in both columns. Several farther ranges fit closely when each model gets separate camera corrections. No tested turn matches every sampled azimuth bin. The two minima do not define a 20–24 NM confidence interval. These full-record fits answer a different question from the bearing forecasts in Figure 09.

[Cloud study and attribution](../tests2026/README.md) · [Methods](../tests2026/METHODS.md) · [Nine fits](../tests2026/comparison.csv) · [Plot code](cloud_motion.py)

## 11 What remains open

[![The black-hot patch grows by 4.02 percent, compared with 38.78 and 19.53 percent for the straight and curved close examples under a fixed-area assumption. Range and identity remain unresolved.](11-conclusions.png)](11-conclusions.png)

We compare median image areas in the first and last 30 valid black-hot frames at half peak contrast, using West’s measurements. A fixed projected emitting area and stable camera response would make apparent area scale with inverse range squared. Both 8 NM examples predict too much growth under those assumptions. A [separate straight path starting at 30 NM](../review/LIMITS.md) also fit the image size history poorly under the same assumption. Aspect, optics and processing may change the effective area.

A synchronized radar track tied to the infrared source could test the competing paths. Independent pod telemetry or a calibrated replay could test whether the optics predict the observed turn. The available imagery alone does not establish extraordinary flight performance.

[Image measurements and predictions](../early/growth.csv) · [Image-size assumptions](../early/README.md) · [Plot code](conclusions.py) · [Conclusions](../review/CONCLUSIONS.md) · [What each example leaves open](../review/LIMITS.md)

---

[Back to the main audit](../README.md) · [Credits](../ACKNOWLEDGMENTS.md) · [Provenance](../PROVENANCE.md) · [AI assistance and responsibilities](../review/LIMITS.md#history-and-responsibilities) · [Reuse](../LICENSE)
