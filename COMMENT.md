# Two paths through the Gimbal sightlines

Alex Boge · Technical comment for private review · 23 December 2026

## Question and scope

Peings and von Rennenkampff, [version 2](https://arxiv.org/abs/2306.08773v2), present potential trajectories informed by video and aircrew reports. Their close example is conditional. They also discuss relaxing the straight-line assumption. We ask how much the directions and endpoints determine when that restriction is removed. The specific numerical counterexample, its verification files and the following two implementation checks are the contributions offered for review.

## 1. A constructive test

Take local coordinates right, forward and up, in nautical miles. The observer starts at the origin and remains at zero relative altitude. Let the observer position be O, unit sightline u, and slant range r. Each target position satisfies

$$P_i=O_i+r_i u_i.$$

We use the published bank, speed and cloud-derived azimuth inputs with an 8 NM start, 120 kt wind from −35° relative to initial heading, +15° offset, 0.35° field and the published elevation ramp. The historical algorithm supplies 104 directions on a 30 fps time base. Twenty cloud-sweep entries are populated. Interpolation links them. These are correlated reconstructed directions.

For the baseline ground line let n be a horizontal normal. Its bearing is 70°. The analytic line intersection gives

$$r_i=\frac{n\cdot(P_0-O_i)}{n\cdot u_i}.$$

This is the continuous intersection counterpart of the authors' discrete range search. For the counterexample use the analytic endpoints and replace only intermediate ranges by

$$r_i^*=8+\frac{i}{103}(r_{103}-8),\quad i=0,\ldots,103.$$

Thus the target endpoints coincide and each target lies on the same positive ray at the same time. Subtract the common wind from interval ground velocity to obtain velocity relative to the air. Define forward progress by projecting each horizontal velocity onto the unit vector from initial to final ground position.

| Quantity | Straight ground line | Curved track |
|---|---:|---:|
| Terminal slant range | 6.93339 NM | 6.93339 NM |
| Minimum signed forward progress | −166.94 kt | +53.17 kt |
| Minimum 3D interval airspeed | 33.54 kt | 226.18 kt |
| Maximum lateral distance from ground line | <0.001 NM | 0.400 NM |

Positive progress over every interval provides a no-reversal construction with piecewise linear interpolation between positions. Intermediate times are unconstrained by this test. Sharp speed changes reflect the interpolated bearings. No claim of aerodynamic feasibility follows. The curved path differs from the straight example in its range history, heading and agreement with reported radar behavior. It cannot disprove that a reversal took place.

## 2. What Figure A2 measures

The paper describes counting pixels in eleven images, then uses the reciprocal of a size ratio of 1.15 to obtain roughly 13% closure (pp. 9–10, 22). Under fixed projected shape and scale, area varies as inverse squared distance. The corresponding closure is

$$1-1/\sqrt{1.15}=0.0675.$$

We found a unique match for the illustrated 33 × 37 binary mask within the defined search. Frame 773, zero-based, gives 236 selected pixels at RGB-mean threshold 47. Mask recovery confirms the illustration. It cannot establish whether the authors converted the full series to a linear measure before applying the distance formula. A clarification of that intermediate step could resolve the discrepancy.

We applied the same threshold in recentered crops for all 31 possible eleven-sample sequences spaced 100 native frames apart. Each has seven black-hot samples. First-to-last growth within that segment ranges from 2.94% to 17.97%. The straight 8 NM example under fixed projected area predicts 36.57% to 40.45%. The smallest paired difference exceeds 22 percentage points. These are sensitivity tests, not independent trials. The illustrated frame itself falls outside those schedules. The original extraction cadence and polarity adjustment remain unknown.

The discrepancy tests the trajectory together with an imaging assumption. Apparent size can depend on aspect, optical blur, contrast and processing. Applying the same standard to a separate distant 30 NM example also gave poor agreement. Neither interpretation earns a reliable range estimate from this test alone.

## 3. Time labels on the speed plot

In the [public script](https://github.com/ypeings/Gimbal-UAP/blob/0ed79b37dafc5f263ee24102ba7cc41310e5180f/Gimbal_LoS_main.py#L304-L395), interval speed at frame f uses the preceding ten frames. The forward mean of ten such speeds therefore spans f−10 through f+90. The midpoint is f+40. Plotting the value at f advances a full-window midpoint by 40 frames. This applies to complete windows. The terminal truncated windows have different offsets.

| Horizontal minimum | Plotted label | Support | Midpoint |
|---|---:|---:|---:|
| Ground speed | 711 | 701–801 | 751 |
| Airspeed | 891 | 881–981 | 931 |

The correction weakens precise temporal alignment claims. A window center cannot time an instantaneous reversal. The interval around the airspeed minimum overlaps the paper's marked rotation at 861–920. The timing calculation uses the grid version of the reconstruction. Section 1 uses the analytic intersection.

## Conclusion

The reconstructed directions permit more than one speed history even when the endpoints are fixed. Independent range or track evidence could discriminate between those histories. The released infrared recording does not by itself establish which one occurred.
