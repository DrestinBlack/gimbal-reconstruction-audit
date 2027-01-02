# 13. Can an aircraft sustain the reconstructed motion?

The close paths slow so much that an ordinary wing would need unusually high lift relative to its area and airspeed. Three level-flight examples stay inside both illustrative flight envelopes, but they do not all track the displayed bearings equally well. No performance limit for a named aircraft is inferred.

| Model | Minimum airspeed, kt | Peak horizontal and vertical acceleration combined, g | Peak absolute bank | Aspect range | Display azimuth RMS | Nodes within ±0.5° |
|---|---:|---:|---:|---:|---:|---:|
| PRI3, published 8 NM replay | 33.5 | 1.27 | 47.0° | 13.7° to 113.3° | 0.531° | 63/104 |
| Adjusted 7.5 NM | 15.2 | 1.80 | 98.8° | 21.3° to 151.1° | 0.531° | 63/104 |
| jet24.7, published cloud fit | 250.0 | <0.001 | <0.01° | 12.6° to 17.5° | 1.399° | 16/104 |
| level8, early direction fit | 348.1 | <0.001 | <0.01° | 26.4° to 30.4° | 1.772° | 45/104 |
| level24.7, early direction fit | 360.7 | <0.001 | <0.01° | 4.7° to 7.2° | 0.598° | 63/104 |

Aspect means the angle between air-relative velocity and the observer-to-target line. Zero gives a tail-on view if the aircraft points along its velocity. This is only a geometric proxy for exhaust visibility. The velocity direction near a low-speed passage is especially sensitive to wind. The high bank value for the adjusted path represents a force-direction requirement at low speed, not an observed attitude.

## Geometry and comparison

Run `python t13/dynamics.py input` with Python 3, NumPy, pandas and SciPy. The input directory needs two archives from [HeraldOTSS Study 05](https://github.com/HeraldOTSS/UAP-Reconstructions/tree/dc201fff270bd99ccb66d310d6105e42d2216fd8/Gimbal/05-Apparent-Size/audit). Name Gimbal-Timing-Audit.zip `tim.zip` and Gimbal-Polarity-Audit.zip `pol.zip`. SHA-256 fingerprints are in `inputs.sha256`. No third-party code is executed. The observer and replay data trace back to [Peings and von Rennenkampff](https://arxiv.org/abs/2306.08773v2).

- Use 104 nodes from frame index 0 to 1030 inclusive at a nominal 30 frames per second, consistent with the original calculation. The displayed azimuth is the negative of the Az column of input.txt. Estimate observer heading by integrating the source's bank and airspeed convention. Do not adjust timing or offset to improve display agreement. Quantization, refresh timing and centroid offsets make the ±0.5° count a diagnostic only.
- All five cases use the observer horizontal positions in reference.csv. Axes point to the initial right, forward and up. Coordinates in metres are relative to the observer's initial position. PRI3 uses exact_nm rather than the discretized grid. The adjusted path is the 7.5 NM, 6.7495% closure row with line heading −31.6824°. Both retain the reference flat vertical convention and elevation −2° + 0.05° times the node index divided by 104. The [published level comparison](https://github.com/HeraldOTSS/UAP-Reconstructions/tree/dc201fff270bd99ccb66d310d6105e42d2216fd8/Gimbal/05-Apparent-Size) uses a 6,378,620 m observer radius, 25,000 ft initial altitude, 250 kt and heading −70.980385°. The script asserts all three saved ranges at every native node. Published camera scores may adjust for centroid offsets. Here azimuth and elevation refer directly to the target ray, with elevation relative to the initial horizontal.
- The two new examples fix initial direction at −53.6°, −2°, maintain a constant altitude on the same sphere and fit one constant horizontal air velocity with speed bounded to 250–500 kt. We minimize squared unit-vector differences from the original modeled viewing directions over nodes 0–71 (frames 0–710). A three-dimensional direction fit avoids optimizing on the patch size, orientation or cloud residuals. The azimuth and velocity limits are scenario choices. The best fits found were −25.632° and 348.11 kt at 8 NM and −49.208° and 360.68 kt at 24.7 NM. The RMS angular separation from those modeled rays over the 32 later nodes was 2.949° and 0.433° respectively. Those rays are derived and already informed by the full recording. This is retrospective. The original two tracks share the input rays by construction.
- `knots.csv` is authoritative. `tracks.csv` is a linear interpolation of each column for joining with pixel measurements. Do not differentiate those interpolated rows or interpret them as additional observations. `scores.csv` reports all nodes and the two time segments. `sensitivity.csv` and `screen.csv` cover all wind and smoothing cases. The label `heading_deg` refers to the observer and `air_heading_deg` to the target.

## Forces and checks

A cubic Savitzky-Golay local fit to position over 13 nodes spanning four seconds supplies velocity and acceleration, including one-sided edge fits. Also check spans of 7 and 21 nodes. Position smoothing changes direction by at most 0.017° here. Acceleration peaks on individual raw nodes are sensitive to rounding. Wind is 120 kt from −35° relative to the initial forward direction. For target-only wind sensitivity, change to 90 or 150 kt, or to −50° or −20°, holding ground positions and the observer fixed. This is a differential-wind check. Applying the same uniform wind change to both parties in the tangent plane would largely cancel in relative motion.

Subtract local horizontal wind from ground velocity. Resolve acceleration plus local upward gravity, 9.80665 m/s², into components along the flight direction and perpendicular to it. The axial component divided by g gives net thrust minus drag relative to weight. Its dot product with velocity gives net specific propulsive power in W/kg. The perpendicular magnitude divided by g gives required normal load. Its direction in the cross-flight plane determines bank under coordinated, zero-sideslip flight. These are simplified force balances without thrust vectoring, detailed control moments, Coriolis terms or transient engine limits.

For an explicit screen, use [dynamic pressure and lift](https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/lift-equation/), q = ρV²/2, required lift coefficient = load × wing loading / q. Adopt a hypothetical drag polar CD = 0.02 + 0.05 CL². Required thrust-to-weight is axial demand plus q CD divided by wing loading. Test every node.

| Assumed parameter | Example | Relaxed |
|---|---:|---:|
| Density, kg/m³ | 0.60 | 0.70 |
| Wing loading, N/m² | 2,000 | 1,000 |
| Maximum lift coefficient | 1.5 | 2.5 |
| Thrust-to-weight interval | 0–0.4 | 0–0.8 |
| Absolute bank ceiling | 60° | 75° |
| Load ceiling | 2.5 g | 4 g |

These are declared hypothetical values. Negative required thrust indicates additional drag or braking would be needed. Drag extrapolations past the lift limit have no physical weight. Even setting drag and thrust aside, the relaxed lift ceiling was exceeded at 15–21 nodes for PRI3 and 12–15 for adjusted, across 15 wind and derivative combinations. Both had zero full-record passes. Each of the three level paths passed every node across all 15 variants and both screens. No screen tests the full range of aircraft configurations or maneuvers. A failure belongs to the assumed track and force model. It cannot establish actual acceleration, target identity or exceptional flight.
