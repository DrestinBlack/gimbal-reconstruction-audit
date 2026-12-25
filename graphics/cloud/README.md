# Gimbal cloud jolts | Alex Boge | 24 December 2026
Exploratory follow-up to GIMBAL_FINAL_REPORT.md O5b. @blessedlyunwoke supplied the five peaks and analysis recipe that prompted this check. The observational idea predates it (Mick West https://www.youtube.com/watch?v=qsEjV8DdSbs at 15:23 and Metabunk Gimbal thread 9333 page 9). This is a new implementation with prior knowledge of the proposed events. No blind prediction, preregistration or independent footage.

## Replay
Python 3.12, numpy 2.3.5, opencv-python-headless 5.1.0, scipy 1.17.0. In this folder obtain GIMBAL.wmv from https://raw.githubusercontent.com/MickWest/Gimbal-Analysis/9ec6892/Studies/Katana/source/GIMBAL.wmv (SHA256 78a347be1bd12e28b26ca435d7bd30f4c746e20b34586d3ff1bd074a62e386cd) and GOFAST.wmv from https://www.navair.navy.mil/foia/sites/g/files/jejdrs566/files/2020-04/3%20-%20GOFAST.wmv (c858b22d8370a26d58ec77ba35e95b9ba6f56fa7632258ca8f2bbf2621bcf5a8). axis.csv retains first four columns from Studies/Rotation/results/axis.csv at same West revision. Run python measure.py, python analyze.py, python detail.py, python centroid.py, python control.py. First generates motion.npz, second series.csv. Saved console results combine analyze and detail. Use centroid.txt for largest dark component, not the less selective all-dark baseline in results.txt. High thresholds admit background.

## What survived
One-based midpoint f uses f-1 to f+1. Track lower clouds x125:375 y275:380 via normalized cross-correlation, radius 14, subpixel quadratic refinement, Gaussian sigma 2. Each displacement component loses its 21-frame median. Rank vector lengths, suppress neighbors closer than 15 frames. Of 1029 centered pairs only 372 and 373 fail correlation 0.85, spanning polarity change. Ignore these for interpretation. The five highest remaining separated peaks in the entire clip match the late ranking. All five have correlation >0.97. Main result:
frame | residual dx,dy (right,down px) | 10% image-angle crossing | offset
720 | +0.14,+2.95 | 718 | +2
815 | +0.78,+2.80 | 813 | +2
865 | +1.21,+2.84 | 868 | -3
984 | +7.07,+5.94 | 980 | +4
1002 | -7.16,-1.02 | none nearby
The extra peak has a similar horizontal magnitude in reverse, consistent with recovery but no unique cause. Median-filtered patch angle changes just +0.32 degrees across ten frames centered there vs -28.91 at 984. Target centroid shifts left too at thresholds 25-45. Image centroid can change with shape. The 8-tile affine estimates are noisy, with 95th percentile absolute apparent rotation 1.52 deg over late two-frame steps. Do not interpret them as actual pod roll or a passed O5b test.

The same five neighborhoods appear for median widths 11-41 and a smaller region using 1,2,4 frame steps. Raw tracking loses two matches in top five. One smaller area loses one. Rotation references are from West median5 with published endpoints. Maximum angular speed and 10% crossing are different. Centered filters use future frames. Event times cannot resolve causal ordering.
For 600-1030, shifting the entire five-peak pattern circularly against fixed crossings recovers all four within 5 frames at 4/431 phases including actual alignment, 14/431 at 10. These are descriptive counts. Window, processing and late segment were informed by the observed clip. Nonstationarity, cadence, estimator choice and multiple testing prevent a calibrated significance claim.
Go Fast is an imperfect control. Same search radius hits limits on 717 pairs. Wider search with changed crop (radius 40) gives 413 late accepted pairs (correlation >=0.85 and interior). Two exceed 2.7 px, max 3.56. -1 means empty. Differing flow and no equivalent four turns preclude a matched false alarm rate.
Next discriminant would be synchronized independent pod/tracker telemetry or a controlled recording with known target orientation and tracking corrections.
