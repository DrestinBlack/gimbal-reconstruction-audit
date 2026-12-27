# Gimbal reconstruction audit

Alex Boge · Technical comment · updated for 0.9 · 27 December 2026

## Question and scope

Peings and von Rennenkampff, [version 2](https://arxiv.org/abs/2306.08773v2), present potential trajectories informed by video and aircrew reports. Their close example is conditional. They also discuss relaxing the straight-line assumption. We examine what can be recovered from one published illustration, whether the reconstructed directions require a stop, and how speed averages map to video frames. [Prior work and attribution](PROVENANCE.md) distinguish our implementation from Mick West’s closely related checks.

## 1. What Figure A2 measures

[West’s area calculation](PROVENANCE.md) gives the same conversion. The paper describes counting pixels in eleven images, then uses the reciprocal of a size ratio of 1.15 to obtain roughly 13% closure (pp. 9–10, 22). Under fixed projected shape and scale, area varies as inverse squared distance. The corresponding closure is

$$1-1/\sqrt{1.15}=0.0675.$$

We found a unique match for the illustrated 33 × 37 binary mask within the defined search. Frame 773, zero-based, gives 236 selected pixels at top left (301, 221) using rounded RGB mean ≤47. The [extraction](pixels.py) samples 20 × 22 cells directly from the PDF. Restoring 781 white margin cells gives the 1,221-cell template. Only 440 cells are sampled individually from the illustration. We tested every integer placement fitting inside the 100 × 100 window starting at (270, 190) in frames 372–1030. Uniqueness applies only to that search at this threshold. [Replay details](REPRODUCE.md). Mask recovery confirms the illustration. It cannot establish whether the authors converted the full series to a linear measure before applying the distance formula. A clarification of that intermediate step could resolve the discrepancy.

We applied the same threshold in recentered crops for all 31 possible eleven-sample sequences spaced 100 native frames apart. Each has seven black-hot samples. First-to-last growth within that segment ranges from 2.94% to 17.97%. The straight 8 NM example under fixed projected area predicts 36.57% to 40.45%. The smallest paired difference exceeds 22 percentage points. These are sensitivity tests, not independent trials. The illustrated frame itself falls outside those schedules. The original extraction cadence and polarity adjustment remain unknown.

The discrepancy tests the trajectory together with an imaging assumption. Apparent size can depend on aspect, optical blur, contrast and processing. Applying the same standard to a separate distant 30 NM example also gave poor agreement. Neither interpretation earns a reliable range estimate from this test alone.

All six cases sampled near the area-based closure in our wider scan still reversed. The conversion alone does not overturn the reconstruction. West also compares early and late frames within each polarity. Our schedule test instead asks how sensitive the result is to every possible starting frame at a specified cadence.

## 2. A constructive test

[Mick West’s construction](PROVENANCE.md) interpolates horizontal depth. We interpolate slant range and check three-dimensional airspeed and signed ground progress.

Take local coordinates right, forward and up, in nautical miles. The observer starts at the origin and remains at zero relative altitude. Let the observer position be O, unit sightline u, and slant range r. Each target position satisfies

$$P_i=O_i+r_i u_i.$$

Subtracting two positions gives

$$P_2-P_1=(O_2-O_1)+(r_2-r_1)u_1+r_2(u_2-u_1).$$

Parallel rays and constant range give a translated copy of the observer track. With nearly parallel rays, small range reduces the angular term. A changing range can still alter the track along the sightline. A top view of the observer with and without wind alone cannot determine the target path.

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

### How straight could an advancing path be?

At model label 771 the ground-line solution is already 0.220613 NM beyond the final point along the endpoint chord. A track with nonnegative progress on every interval cannot be past its endpoint at that time. Moving it back along the same sightline also moves it sideways.

Let $e$ be the horizontal unit vector from start to finish, $u$ the horizontal part of the three-dimensional unit sightline at 771, $L$ the ground-line position there, and $F$ the final position. Write $s=(L-F)\cdot e$ and $a=u\cdot e$. Both are positive. Reducing slant range by $q$ leaves along-track excess $s-qa$. Thus $q\ge s/a$. Since $L$ is on the line, the perpendicular distance must satisfy

$$d_\perp \ge \frac{s}{a}|e_x u_y-e_y u_x| = 0.162933\ \mathrm{NM} \approx 302\ \mathrm{m}.$$

The limiting slant range is **7.44946 NM** at that label. Strictly positive progress requires a smaller range. The [archived table](data/geometry.csv) gives 7.724 NM for the line and 7.203 NM for the curved example. [verify.py](verify.py) checks the bound and the limiting point directly. This is a necessary condition at a single sample. Equality need not be attainable over the full track.

A synchronized track with a maximum lateral departure below this bound would exclude continuous forward progress under these fixed endpoints, observer and rays. We have no measured corridor or display precision for the encounter. Different endpoints or directions change the bound. Negative progress would still leave the duration, speed, altitude and shape of a maneuver to be determined.

### How demanding is the turn?

Air heading changes by about 79°. With positions in nautical miles and samples one third of a second apart, the peak norm of the second difference times 1852 × 9 / 9.80665 is **3.11 g**. This finite difference includes spikes near changes of slope in the piecewise linear bearing input. It cannot resolve instantaneous acceleration at a corner. Uniform wind cancels in the difference. Net acceleration differs from aircraft load factor.

Both [one-third-second forward force peaks](limits/README.md#a-separate-flight-performance-check) occur at label 131. The [sweep entries](https://github.com/ypeings/Gimbal-UAP/blob/0ed79b37dafc5f263ee24102ba7cc41310e5180f/Data_Banking-Az-nFov#L12-L19) advance half a field over 30 frames, then half a field over 40. Linear interpolation changes the sweep rate from 0.175°/s to 0.13125°/s at the join. At the curved example’s 7.865 NM, the angular-rate change alone contributes about 11.1 m/s of transverse velocity change, equivalent to about 3.4 g over one sample interval. This scale estimate isolates one term. Observer motion, range changes and vector projection affect the complete force estimate. The recording does not independently measure that abrupt rate change.

A separate sensitivity run with a natural cubic through the 20 sweep anchors and 40 subdivisions per interval gave about **1.35 g** peak net acceleration. It changed intermediate bearings by up to about 0.0121°. That run is context from the wider project. Only the piecewise result is verified here.

## 3. Time labels on the speed plot

[Mick West raised this issue](https://github.com/ypeings/Gimbal-UAP/issues/1) before our audit. [Peings replied](https://x.com/The_Cholla/status/2135476107541438935) that the published path is one example and small heading or wind-offset changes can shift the minima by a comparable amount. Parameter sensitivity and label placement are separate effects. Centering changes no position or speed.

In the [public script](https://github.com/ypeings/Gimbal-UAP/blob/0ed79b37dafc5f263ee24102ba7cc41310e5180f/Gimbal_LoS_main.py#L304-L395), interval speed at frame f uses the preceding ten frames. The forward mean of ten such speeds therefore spans f−10 through f+90. The midpoint is f+40. Plotting the value at f advances a full-window midpoint by 40 frames. This applies to complete windows. The terminal truncated windows have different offsets.

| Horizontal minimum | Plotted label | Support | Midpoint |
|---|---:|---:|---:|
| Ground speed | 711 | 701–801 | 751 |
| Airspeed | 891 | 881–981 | 931 |

The correction weakens precise temporal alignment claims. A window center cannot time an instantaneous reversal. The interval around the airspeed minimum overlaps the paper's marked rotation at 861–920. The timing calculation uses the grid version of the reconstruction. Section 2 uses the analytic intersection.

## Conclusion

The reconstructed directions permit more than one speed history even when the endpoints are fixed. Independent range or track evidence could discriminate between those histories. The released infrared recording does not by itself establish which one occurred.
