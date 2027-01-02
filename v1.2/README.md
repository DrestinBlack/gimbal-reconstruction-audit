# Gimbal in four comparisons

**The footage does not establish extraordinary performance, a physical reversal, or physical rotation of the source. Its identity and distance remain unresolved.**

[Main audit](../README.md) · [Six-page report](Gimbal-1.2-Closing-Report.pdf) · [Tests 1–10](APPENDIX.md) · [All 15 tests and code](REPRODUCE.md#map) · [Sources](../PROVENANCE.md#version-12)

The Navy video gives us 1,031 frames. We can measure how an infrared patch changes, calculate what a camera would see along different paths and compare those predictions with the frames. The most useful checks are the ones where a model gets one feature right and misses another.

## How much of the turn can the camera predict?

[![Five measured pixel masks show the long axis turning counterclockwise. The recorded and predicted turns broadly agree, but a fast late swing is missing from the camera model.](figures/turn.png)](figures/turn.png)

The five outlines use a common scale. Each one contains the pixels selected at 60% of local contrast. The thin line follows the long axis of those pixels. A change in that line tells us what happened to the image. It cannot by itself tell us how the source moved.

We used displayed bank and azimuth, an assumed pitch history and −2° elevation to predict the turn without feeding the measured target angles into the model. Using the first and last 30 frames, the long axis turned **111.88°** counterclockwise. The nominal prediction was **112.31°**. The mean absolute error in relative angle over the recording was 3.58°.

The strongest 15-frame swing measured **30.19°**. The model’s strongest swing was **14.96°** and arrived **1.80 seconds early**. Even its opening alignment is uncertain. The uncalibrated radial model missed absolute orientation by 34.04° on average. The result supports an optical contribution. It leaves the exact mechanism open.

[Test 11 · Camera geometry](t11/README.md) · [Angle comparisons](t11/orientation.csv) · [Outline coordinates](figures/pixels.csv) · [Earlier fitted optics](../limits/README.md)

## Can one flight explain both direction and clouds?

[![Five paths compared on minimum airspeed, bearing and cloud error. Of two examples starting at 24.7 nautical miles, one fits the clouds better and the other fits the bearing better.](figures/flights.png)](figures/flights.png)

**Look at the two flights beginning 24.7 nautical miles away.** The one fitted to the clouds misses the background motion by 9.05 pixels and the displayed bearing by 1.399°. The one fitted to the first 72 modeled directions misses by 34.68 pixels and 0.598°. Taking the best number from each would describe a flight we never tested.

All five rows use the same fixed cloud assumptions for that comparison. In a separate test, we tracked 855 central patches across 102 ten-frame intervals. With the pointing history fixed, fitting one layer gave 17.49 pixels of error on held-out intervals. Two layers gave 18.13. A control that removed translational parallax did better at 6.86. The original directions already incorporate background motion, so adding translation can count some of the sweep twice. A background fit alone cannot locate the source.

**The two close reversals also put a demand on lift.** Their nominal minimum modeled airspeeds were 33.5 and 15.2 knots. Both exceeded the lift limits of two illustrative aircraft models in all 15 wind and smoothing combinations. The three level examples passed those checks. This tests five specified paths and two sets of hypothetical aircraft properties. The video supplies no measured target airspeed or aircraft type.

[Test 12 · Clouds](t12/README.md) · [Test 13 · Flight mechanics](t13/Methods.md) · [Five paths](t15/comparison.csv) · [Wind and lift checks](t13/screen.csv)

## Which event is the reversal supposed to precede?

[![The 8 nautical mile reconstruction reverses near frame 770 between the first and second image turns. The sustained turn starts at frame 867.](figures/timing.png)](figures/timing.png)

The published 8 NM path changes horizontal ground direction **1.76 seconds after** the first measured image turn begins and **3.25 seconds before** the sustained turn begins. Minimum horizontal airspeed comes later, near frame 945. These are different events. The older [window analysis](../README.md#when-did-the-speed-minima-occur) locates the centers of complete averaging windows. It answers a different timing question.

Of 34,595 geometric variations, 10,472 began at 6–8 NM and closed by 10–20%. Every one of these reversed before the sustained turn. Only 1,768 reversed within two seconds before it. Allowing any of four turns raised that count to 9,554. The comparison shows how much the event definition matters. The cases share assumptions and cannot tell us the probability of a real reversal.

[Test 14 · Event definitions](t14/README.md) · [Reference paths](t14/anchors.csv) · [All event counts](t14/coverage.csv)

## What did every tested combination miss?

[![Twenty of 40 model combinations fall in the measured area span. All 40 fall outside the observed change in the long-to-short axis ratio.](figures/shape.png)](figures/shape.png)

We kept each trajectory fixed across the direction, cloud and optics calculations. For every flight, we ran eight published optical settings using the flight’s modeled pointing history. The settings were developed on the same footage. This is a conditional comparison, and the 40 combinations share inputs.

Compare frames **700–759** with **971–1030**. At the primary threshold, the area increased by only **0.63%**. The long axis shortened by 5.92% while the short axis grew by 6.90%. The patch became rounder. To measure that change we calculated the long-to-short ratio in each frame and then compared the medians of the two windows.

| Flight | Settings inside the area span | Settings inside the axis-ratio span |
|---|---:|---:|
| 8 NM reversal | 0 of 8 | 0 of 8 |
| 7.5 NM reversal | 0 of 8 | 0 of 8 |
| 24.7 NM cloud fit | 7 of 8 | 0 of 8 |
| 8 NM early fit | 7 of 8 | 0 of 8 |
| 24.7 NM early fit | 6 of 8 | 0 of 8 |
| **Total** | **20 of 40** | **0 of 40** |

Area alone cannot select a distance. Across nine ways of outlining the image, the axis ratio fell by **8.35% to 11.37%**. The largest simulated drop was **4.11%**. That gap limits these particular optical models. It does not identify the source or establish physical rotation.

[Test 15 · Joint comparison](t15/README.md) · [All 40 results](t15/settings.csv) · [Nine measured outlines](t15/measured.csv) · [Plot code](plots.py)

## Where the evidence ends

A distant level aircraft remains plausible. The clip does not uniquely determine a path. Same-mode optical calibration could test the predicted shape, while synchronized range and velocity measurements demonstrably tied to this source could distinguish flights that look similar in the recording.

[Read tests 1–10](APPENDIX.md) · [Verify the results offline](REPRODUCE.md#verify-the-supplied-results-offline) · [Earlier eleven-question guide](../visual/README.md) · [Credits](../ACKNOWLEDGMENTS.md)
