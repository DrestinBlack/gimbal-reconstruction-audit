# Gimbal in ten figures

Alex Boge (@alexboge) · 24 December 2026 · [Back to the audit](../README.md)

Open any figure for the full resolution PNG. The first four explore an association in the recorded image. The remaining six examine what the geometry and timing can establish.

## Four turns, five cloud jolts

[![Four turns, five cloud jolts](Gimbal-01-Jolts.png)](Gimbal-01-Jolts.png)

## A jolt without a major turn

[![A jolt without a major turn](Gimbal-02-Frames.png)](Gimbal-02-Frames.png)

## Direction of the shifts

[![Direction of the shifts](Gimbal-03-Direction.png)](Gimbal-03-Direction.png)

## Sensitivity to spatial smoothing

[![Sensitivity to spatial smoothing](Gimbal-04-Robustness.png)](Gimbal-04-Robustness.png)

## Two paths through the same sightlines

[![Two paths through the same sightlines](Gimbal-05-Paths.png)](Gimbal-05-Paths.png)

## Two ways to level the camera

[![Two ways to level the camera](Gimbal-06-Tilt.png)](Gimbal-06-Tilt.png)

## Reversal timing in one model

[![Reversal timing in one model](Gimbal-07-Reversal.png)](Gimbal-07-Reversal.png)

## Nine starting ranges

[![Nine starting ranges](Gimbal-08-Range.png)](Gimbal-08-Range.png)

## Timing of the apparent drop

[![Timing of the apparent drop](Gimbal-09-Approach.png)](Gimbal-09-Approach.png)

## Area and width

[![Area and width](Gimbal-10-Size.png)](Gimbal-10-Size.png)

## Sources and limits

- 1–4. [Cloud measurements and replay](cloud/README.md). Thanks to @blessedlyunwoke for prompting the five-peak check. This exploratory analysis uses the [Navy recording](https://github.com/MickWest/Gimbal-Analysis/blob/9ec6892/Studies/Katana/source/GIMBAL.wmv) and [West's patch angles](https://github.com/MickWest/Gimbal-Analysis/blob/9ec6892/Studies/Rotation/results/axis.csv). The timing cannot establish causality. Four matches depend on processing. Frames in the second figure are enlarged Navy crops.
- 5. [Geometry](../data/geometry.csv) and [verification](../verify.py). The curved example drops a witness-based constraint. Neither track is a measured trajectory.
- 6 and 9. [West's tilt data](https://github.com/MickWest/Gimbal-Analysis/blob/9ec6892/Claims/data/tilt.csv). The fixed-height check does not exclude changing altitude.
- 7. [West's frame timing](https://github.com/MickWest/Gimbal-Analysis/blob/9ec6892/Claims/FrameTiming.md). Frame 773 to 891 compares a ground component sign change with the 50% image-angle crossing. Other paths and alignments differ.
- 8. [Sensitivity study](../tests2026/README.md). Combined error is hypot(fitX, fitY). None fits all sampled azimuth bins.
- 10. [Figure A2 audit](../COMMENT.md). The illustrative range reductions are 1 minus the reciprocal of sqrt(1.15) or 1.15. Which measure was used remains open.
