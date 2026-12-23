# Does Gimbal have to stop?

**Alex Boge (@alexboge) · Independent technical comment · Private review draft 0.1 · 23 December 2026**

Take the 8 nautical mile example in [Peings and von Rennenkampff](https://arxiv.org/abs/2306.08773). Keep its reconstructed observer motion, wind, all 104 viewing directions, and both target endpoints. Allow the ground track to curve. **Can the target keep moving forward?**

Yes. In our reconstruction of the straight ground line, the minimum interval airspeed is **33.5 knots**. A curved path through those same sightlines stays above **226 knots**. It advances along the start-to-finish direction on every sampled interval.

![Ground tracks and airspeeds for two reconstructions sharing viewing directions and endpoints](figures/tracks.svg)

**What changed?** A camera tells us where to look. Each direction still leaves a choice of distance. The straight-line solution determines those distances by intersecting each ray with a fixed ground line. Our alternative changes the intermediate distances at a constant rate between the same endpoints.

**What does the alternative give up?** The reported stop and rapid reversal on the situational awareness display. The authors had a witness-based reason for considering a straight ground line. The curved example turns through about 79° of air heading. It makes a point about what follows from the reconstructed directions alone. No single trajectory tested here satisfies every constraint.

## Check the result in a minute

From the repository root, with Python 3.10 or newer:

```sh
python verify.py
```

The check uses two included numerical tables, requires no network or third-party packages, and calculates the speeds from positions. [Rebuild from source inputs](REPRODUCE.md) to check how those tables were made.

## Two further checks

- **Image area and range.** We recovered the illustrated ImageJ mask in Figure A2 down to all 1,221 binary decisions. A 15% increase in pixel area corresponds to 6.75% closure under fixed geometric projection. The paper's 13% calculation uses the linear-size relation. The original eleven measurements remain unavailable to us. The smaller closure still permits a close-range reversal.
- **Timing.** The ten-interval speed curve is labeled 40 frames before the midpoint of its full averaging window. Centering it changes the timing comparison by 1.33 seconds. The path is unchanged and broad overlap with apparent rotation remains.

## How this investigation developed

We began with an open question. Could the public Navy recording, by itself, rule out an ordinary aircraft? We set no requirement to identify the object or endorse anyone's explanation. We completed the initial assessment on 18 December 2026. We then examined arguments for both a nearby reversal and a distant aircraft, testing them against our earlier findings and revising our analysis where warranted.

The project was independently directed. The follow-up was exploratory. We knew published outcomes, used the authors' input table for this comparison and implemented separate checks. We make no claim of blindness or priority for the general principle that bearings leave range uncertain.

[Technical comment](COMMENT.md) · [Evidence and limitations](review/LIMITS.md) · [Reproduction guide](REPRODUCE.md) · [Questions for reviewers](review/QUESTIONS.md)
