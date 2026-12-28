# Gimbal in ten figures

[Open the 1.1 visual guide](../visual/README.md) for the newer series. This original gallery includes the frame comparisons and jolt measurements.

Alex Boge (@alexboge) · Figures dated 24 December 2026 · Notes revised 27 December 2026 · [Back to the audit](../README.md)

Open any figure for the full resolution PNG. The first four explore an association in the recorded image. The remaining six examine what the geometry and timing can establish.

## Four turns, five cloud jolts

The graphic uses the first 10% of each angle change. [Comparing three timing markers](cloud/README.md#timing-sensitivity), four turns have a peak within four frames at 10%, and three do at 25% or 50%. For the largest turn the separation changes from 3 to 6 to 26 frames.

[![Four turns, five cloud jolts](Gimbal-01-Jolts.png)](Gimbal-01-Jolts.png)

## A jolt without a major turn

[![A jolt without a major turn](Gimbal-02-Frames.png)](Gimbal-02-Frames.png)

## Direction of the shifts

[![Direction of the shifts](Gimbal-03-Direction.png)](Gimbal-03-Direction.png)

## Sensitivity to spatial smoothing

[![Sensitivity to spatial smoothing](Gimbal-04-Robustness.png)](Gimbal-04-Robustness.png)

## Two paths through the same sightlines

[![Two paths through the same sightlines](Gimbal-05-Paths.png)](Gimbal-05-Paths.png)

For these endpoints and sightlines, a forward path must leave the ground line by [at least about 302 m](../COMMENT.md#how-straight-could-an-advancing-path-be). The [separate cloud-motion comparison](../tests2026/README.md) gives its smallest errors at 24 NM with adjustable observer speed and 20 NM at nominal speed.

## Two ways to level the camera

[![Two ways to level the camera](Gimbal-06-Tilt.png)](Gimbal-06-Tilt.png)

## Reversal timing in one model

This figure uses the 50% crossing. In [West's one-frame replay](https://github.com/MickWest/Gimbal-Analysis/blob/ed763c234c51dc748f75d0618f3646c1b5d9c87c/Claims/FrameTiming.md#frame-comparison), the modeled ground component reverses at 773. The largest image turn crosses 10%, 25% and 50% at 868, 871 and 891 respectively. These are one-based labels with a provisional alignment. The original ten-frame model places the reversal at 771.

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
- 7. [West's frame timing](https://github.com/MickWest/Gimbal-Analysis/blob/9ec6892/Claims/FrameTiming.md). A change of sign in a ground component does not establish zero airspeed. Other paths and alignments differ.
- 8. [Sensitivity study](../tests2026/README.md). Combined error is hypot(fitX, fitY). None fits all sampled azimuth bins.
- 10. [Figure A2 audit](../COMMENT.md). The illustrative range reductions are 1 minus the reciprocal of sqrt(1.15) or 1.15. Which measure was used remains open.
