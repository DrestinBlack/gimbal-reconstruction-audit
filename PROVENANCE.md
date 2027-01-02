# Provenance and overlapping work

The investigation was independently directed. The follow-up used published inputs, earlier public discussion and known outcomes. We wrote separate checks. We cannot establish independent conception of every idea, reconstruct every prior exposure or claim priority. Commit dates alone do not establish public availability.

**Correction to 0.1.** Mick West [raised the timing issue](https://github.com/ypeings/Gimbal-UAP/issues/1) on 21 December 2026 at 05:03 UTC. Our 22 December archive contained the issue and our review discussed it. We omitted his credit when preparing the first repository version. That was our error. Our contribution here is a replay of the window calculation. [Peings’s response](https://x.com/The_Cholla/status/2135476107541438935) is material to its interpretation.

## Version 1.2

The [closing tests](v1.2/README.md) reuse one recording and several previously fitted inputs. We distinguish checks of published results from comparisons based on our own measurements. The underlying work is credited below.

- [Peings and von Rennenkampff](https://arxiv.org/abs/2306.08773v2) provide the reconstruction, range argument, sightlines and Figure A2. The horizontal reversal is a calculated property of a candidate path. Its modeled time does not supply an independent radar timestamp.
- [Mick West’s rotation study](https://github.com/MickWest/Gimbal-Analysis/tree/ed763c234c51dc748f75d0618f3646c1b5d9c87c/Studies/Rotation) provides the reference video mirror and event windows. Our separate mask measurements use that same video. Test 5 also checks the [Sitrec configuration and display data](https://github.com/MickWest/sitrec/tree/85062d0b497a8ff9b3244c74d5e73b00caf285f5) against [Marik von Rennenkampff’s posted example](https://x.com/MvonRen/status/2137575354495815763). The original saved controls were unavailable, so that comparison is illustrative.
- HeraldOTSS’s [Study 04](https://github.com/HeraldOTSS/UAP-Reconstructions/tree/dc201fff270bd99ccb66d310d6105e42d2216fd8/Gimbal/04-Projected-Vertical) provides the projected vertical replay, attitude data and archived matches. [Study 05](https://github.com/HeraldOTSS/UAP-Reconstructions/tree/dc201fff270bd99ccb66d310d6105e42d2216fd8/Gimbal/05-Apparent-Size) provides the polarity and timing archives, optical kernels and trajectory examples. Test 12 uses a second tracker. Test 15 drives the archived optics with modeled pointing. The optical settings already reflect study of this footage. We also replayed the [GoFast control](https://github.com/HeraldOTSS/UAP-Reconstructions/tree/dc201fff270bd99ccb66d310d6105e42d2216fd8/GoFast).
- [Test 6](v1.2/APPENDIX.md#6-do-the-halves-lean-in-opposite-directions) compares explicit splits of the recorded patch in response to the [examples discussed by Peings](https://www.metabunk.org/threads/gimbal-glare-rotation-clouds-and-angles.14625/page-2#post-360629). The observation depends on the partition.

The [source manifest](v1.2/out/sources.sha256), [pinned revisions](v1.2/pinned.sha256) and [download and replay script](v1.2/reproduce.sh) identify inputs. The new outline figure displays threshold-selected coordinates, with no interpolation between video frames. The test scripts and tables are supplied for inspection. Third-party footage, papers and software remain with their respective authors.

## Comparison by question

| Question | West’s record | What we checked |
|---|---|---|
| Can a second path share the rays and endpoints? | [Methods, line 55](https://github.com/MickWest/Gimbal-Analysis/blob/f85c0d8c50b23296adef509cd5e144338e5b0096/Claims/Methods.md#L55) interpolates horizontal depth and reports 126.87 kt minimum horizontal ground speed. | We interpolate slant range, include the initial point and get 129.14 kt minimum horizontal ground speed. The offline check additionally measures 3D airspeed, progress along the endpoint chord on all 103 intervals and sampled acceleration. |
| What does 15% growth imply? | [Methods, line 71](https://github.com/MickWest/Gimbal-Analysis/blob/f85c0d8c50b23296adef509cd5e144338e5b0096/Claims/Methods.md#L71) gives the same 6.75% versus 13.04% distinction. | Our 18 December 2026 report already gives the 6.75% figure. The illustrated mask provides evidence about one count. Whether the authors converted the series remains unknown. |
| Where are the speed windows centered? | [Issue 1](https://github.com/ypeings/Gimbal-UAP/issues/1) and [FrameTiming](https://github.com/MickWest/Gimbal-Analysis/blob/f85c0d8c50b23296adef509cd5e144338e5b0096/Claims/FrameTiming.md) identify the offset. | We verify the full supports and the same midpoint shifts, 711 to 751 and 891 to 931. |
| How does the Figure 5 band change? | [Crosschecks](https://github.com/MickWest/Gimbal-Analysis/blob/f85c0d8c50b23296adef509cd5e144338e5b0096/Claims/Crosschecks.md) uses the 261-case grid and converts 10–20% closure to 5.13–10.56% under area scaling. | Our wider audit used the same grid and conversion. Counts depend on filters, including our range-step and heading restrictions. The offline package does not replay the grid. |
| How does size change within each polarity? | [Range](https://github.com/MickWest/Gimbal-Analysis/blob/e0084541d2ebc7010793b36352cefc4ea58e89b7/Claims/Range.md) compares first and last 30-frame medians. See also [mask sensitivity](https://github.com/MickWest/Gimbal-Analysis/blob/e0084541d2ebc7010793b36352cefc4ea58e89b7/Claims/scripts/masks.py). | Our wider analysis also compared 30-frame groups. Here we replay the Figure A2 binary pattern using rounded RGB means and test 31 sampling schedules. We did not locate this exact pixel match in the West revision reviewed. |

## Project record

Dates below are Eastern time. The archival notes identify internal records so reviewers can distinguish chronology from reproducible numerical evidence.

- **18 December 2026.** The initial question was whether the public recording alone could exclude an ordinary aircraft. The area issue appears in the original ChatGPT writeup (line 164) and final report (line 203). The original files are retained separately. Their SHA-256 values are listed below.
- **22 December.** The research collection includes West_issue_1.json. Phase_Two_Review.md (line 31) and CLAUDE_PHASE2_ASSESSMENT.md (line 47) discuss timing. We also had [West’s post about forthcoming work](https://x.com/MickWest/status/2135474591783071791). West’s first Git commit carries a 14:53 timestamp that day.
- **23 December.** Our reconstruction audit was recorded at 02:06, curved path and grid work at 02:15, size history at 02:25 and mask work at 02:32. The first repository edition followed at 02:59. The documented direct comparison with West’s repository followed that edition. The available record cannot exclude earlier indirect exposure.

```text
9f5929d1c15c3131e6d6fc272a7a237858581fbcc13cd30ec61a4c2bcc207930  CHATGPT_FULL_WRITEUP.md
30c2e04a4ec0e13537d388d6de43906b387dce2aba67a027d613569f173790b2  GIMBAL_FINAL_REPORT.md
```

## Inputs and derived work

[Peings and von Rennenkampff](https://arxiv.org/abs/2306.08773v2) supplied the published example and Figure A2. The [Peings reconstruction and table](https://github.com/ypeings/Gimbal-UAP/tree/0ed79b37dafc5f263ee24102ba7cc41310e5180f) supply the algorithm, conventions and observations reimplemented in rebuild.py. The geometry table and chart derive from that model. The count table uses project crop centers and the US Navy recording. See [reproduction instructions](REPRODUCE.md) for exact inputs, conversions and dependencies. No original video or paper is bundled.
