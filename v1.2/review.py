import io,base64
import pandas as pd,numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
blue='#17628a';red='#ba502d';green='#087565'
def plot(lines,xlab,ylab):
 fig,ax=plt.subplots(figsize=(8,3.2),layout='constrained')
 for (name,x,y),c in zip(lines,[blue,red,green]):
  ax.plot(x,y,label=name,color=c,lw=2,marker='o' if len(x)<40 else None,ms=3)
 ax.set(xlabel=xlab,ylabel=ylab)
 ax.spines[['top','right']].set_visible(False)
 ax.grid(axis='y',alpha=.2)
 ax.legend(frameon=False,loc='lower center',bbox_to_anchor=(.5,1),ncol=3,fontsize=9)
 buf=io.BytesIO();fig.savefig(buf,format='png',dpi=155);plt.close(fig)
 return '<img alt="'+ylab+' by '+xlab+'" src="data:image/png;base64,'+base64.b64encode(buf.getvalue()).decode()+'">'
c=pd.read_csv('out/cadence.csv').query("method=='rgb110' and correction=='ratio'")
a=plot([('Endpoints',c['first'],c.endpoints),('Fit to all 11',c['first'],c.trend)],'First frame, counting from zero','Area change (%)')
o=pd.read_csv('out/optics.csv').query("mode=='replay'").groupby(['path','index0']).median(numeric_only=True).reset_index()
p=o[o.path=='PRI3'];q=o[o.path=='jet24.7']
b=plot([('Observed',p.index0,p.observed),('8 NM',p.index0,p.predicted),('24.7 NM',q.index0,q.predicted)],'Start of scoring block (frame)','Area (pixels)')
v=pd.read_csv('out/overlay.csv').query('cut==45 and clip<=120')
m=plot([('Rendered model',v.navy,v.model.iloc[0]-v.model),('Infrared patch',v.navy,v.image.iloc[0]-v.image)],'Estimated Navy frame in first forward sweep','Apparent turn (degrees)')
d=pd.read_csv('out/measurements.csv').query("method=='60' and index0<600").set_index('index0')
l=[]
for k,n in [('horizontalTopAngle','Upper half'),('horizontalBottomAngle','Lower half'),('angle','Whole')]:
 y=d[k].groupby(d.index//30).apply(lambda x:np.degrees(np.angle(np.mean(np.exp(2j*np.radians(x)))))/2)
 l.append((n,30*y.index,y-y.iloc[0]))
e=plot(l,'Start of 30-frame block','Axis change (degrees)')
repo='https://github.com/HeraldOTSS/UAP-Reconstructions/tree/dc201fff270bd99ccb66d310d6105e42d2216fd8/'
v=pd.read_csv('out/cuts.csv').query("method=='60' and split=='y' and start==0 and end==599")
cuts_plot=plot([('Above',v.cut,v.firstChange),('Below',v.cut,v.secondChange)],'Horizontal cut offset from centroid (pixels, positive down)','Axis change (degrees)')
v=pd.read_csv('out/joint.csv').query("mode=='replay'")
fig,ax=plt.subplots(figsize=(8,3.2),layout='constrained')
for i,(k,label) in enumerate([('PRI3','8 NM'),('adjusted','7.5 NM'),('jet24.7','24.7 NM')]):
 vals=v[v.path==k].aspect
 ax.scatter(vals,np.full(8,i),color=blue,s=32,alpha=.7)
ax.axvspan(-11.37,-8.35,color=green,alpha=.15)
ax.axvline(-9.824,color=green)
ax.text(-9.8,2.55,'Observed range',ha='center',color=green)
ax.set(yticks=[0,1,2],yticklabels=['8 NM','7.5 NM','24.7 NM'],ylim=(-.6,3),xlabel='Change in long-to-short axis ratio (%)',xlim=(-13,3))
ax.spines[['top','right']].set_visible(False)
buf=io.BytesIO();fig.savefig(buf,format='png',dpi=155);plt.close(fig)
shape_plot='<img alt="Axis ratio change for eight optical settings per path" src="data:image/png;base64,'+base64.b64encode(buf.getvalue()).decode()+'">'
Path('Gimbal-1.2-Review.html').write_text(f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Gimbal | 1.2 review</title>
<style>body{{font:17px/1.55 system-ui;color:#193348;background:white;margin:0 auto;padding:5%;max-width:820px}}h1,h2{{line-height:1.16}}h1{{font-size:2.3em}}h2{{margin-top:1.7em;border-top:1px solid #b6d0d4;padding-top:1em}}small,a{{color:#126961}}aside{{background:#edf5f4;border-left:4px solid #087565;padding:15px}}img,table{{width:100%}}table{{overflow-wrap:anywhere}}img{{margin-top:15px}}table{{border-collapse:collapse;font-size:.91em}}td,th{{padding:8px 4px;border-bottom:1px solid #d3dee2;text-align:right}}td:first-child,th:first-child{{text-align:left}}@media print{{img,table,h2{{break-inside:avoid}}h2{{break-after:avoid}}}}</style>
<small>GIMBAL &nbsp; / &nbsp; 1.2 TECHNICAL APPENDIX &nbsp; / &nbsp; 2 JANUARY 2027</small>
<h1>Can one model explain both size and shape?</h1>
<aside><b>How we checked the split in test 6.</b> An early script labeled left and right as upper and lower. With a horizontal split, the upper and lower fits both turn clockwise over the first 600 frames. Section 6 gives the correction.</aside>
<h2>Overview of tests 1–10</h2>
<p>The distant path comes close on the late area change, but its simulated patch scarcely changes proportions. The recorded patch becomes rounder. All three tested paths miss the magnitude of that change across eight optical settings. Sections 7-10 test this result, compare forecasts with simple controls and ask how well the method can recover a known trajectory.</p>
<aside><b>The patch changes shape.</b> An increase in area near 15% is reproducible. Inferring 13% closure from that count requires an unsupported conversion. The timing of growth gives different answers under different optical assumptions. The released images still leave the flight path open.</aside>
<p>All frame numbers below start at zero. The Navy WMV archived by <a href="https://github.com/MickWest/Gimbal-Analysis/tree/ed763c23/Studies/Rotation/source">Mick West</a> matched the expected file hash. FFmpeg decoded 1,031 frames. Frame 371 mixes video modes and was excluded from shape analysis. The accompanying archive separates fresh pixel measurements, published model reruns and exploratory tests.</p>
<p><a href="#new">Jump to the new shape and forecast tests</a></p><h2>1. Can eleven frames yield 15%?</h2>
<p>Yes. <a href="https://arxiv.org/pdf/2306.08773v2">Figure A2</a> matched one placement at frame 773, with 236 selected pixels across the reconstructed 33 × 37 mask. No sequence spaced every 100 frames that contains frame 773 can fit eleven samples in this recording. The illustration cannot be a member of that exact sequence.</p>
<p>I tested every valid starting frame from 0 through 30. For one plausible reconstruction I averaged the RGB channels, counted the largest connected region above 110 in white-hot and at or below 47 in black-hot, then multiplied black-hot counts by the area ratio at frames 370 and 372. The black-hot cutoff matches A2. The white-hot cutoff and exact correction are assumptions. A simple inversion of 47 implies 208, above the target's observed white-hot peak of 175.</p>
{a}
<p>Starting at frame 6 gives 15.05% endpoint growth. Across all 31 starts the median was 14.52%, with a range of 6.24% to 26.65%. A straight-line fit through all eleven counts gave a median of 14.01%. These are sensitivity ranges, not confidence intervals. The paper already specified the cadence. <a href="https://x.com/The_Cholla/status/2137997141825986581">Peings clarified the switch correction</a> but did not supply the original rows or exact formula.</p>
<p>For constant projected shape and geometric scaling, area varies as inverse range squared. A 15% area increase gives 1 − 1/√1.15 = <b>6.75%</b> closure. A 15% increase in a linear dimension gives 13.04%. Neither conversion establishes an actual distance for an uncalibrated infrared image.</p>
<h2>2. When does the area grow?</h2>
<p>An independent OpenCV implementation matched <a href="{repo}Gimbal/05-Apparent-Size/">Study 05</a> on all 9,270 areas and both axes using the same grayscale convention. The separate RGB reconstruction above explains why the grayscale A2 proxy counts 233 rather than 236. The supplied verifier checked 1,624 files in ten archives. Published trajectories were reused.</p>
<table><tr><th>Frames 700-759 to 971-1030</th><th>Area change</th></tr><tr><td>Measured, primary threshold</td><td>+0.63%</td></tr><tr><td>Published 8 NM path</td><td>+23.29%</td></tr><tr><td>Adjusted 7.5 NM path</td><td>+25.68%</td></tr><tr><td>Level 24.7 NM path</td><td>+2.54%</td></tr></table>
<p>The nine methods span −0.81% to +1.45%. The primary long axis shrinks 5.92% while the short axis grows 6.90%. This contradicts uniform magnification alone. A 30-frame polarity correction and 60-frame endpoint medians give 15.44% over the full recording. There is no conflict between overall growth and a nearly flat late interval.</p>
<h2>3. Why do the models disagree?</h2>
<p>The geometric model enlarges a fixed outline. The point-source model changes the light level with range, passes it through simulated optics and counts pixels after clipping, sharpening and thresholding. That count responds much less directly to distance. I reran eight published optical settings on three range histories using the new measurements. All 480 predicted block values matched within 10⁻¹⁰ pixel. The chart shows medians across settings.</p>
{b}
<table><tr><th>Median of mean absolute percentage errors</th><th>8 NM</th><th>24.7 NM</th><th>8 NM wins</th></tr><tr><td>Blocks starting 432-1002</td><td>2.87%</td><td>3.83%</td><td>8/8</td></tr><tr><td>Before 912</td><td>2.25%</td><td>3.76%</td><td>8/8</td></tr><tr><td>Last four blocks</td><td>5.36%</td><td>4.00%</td><td>3/8</td></tr></table>
<p>Sixteen earlier blocks outweigh four late ones. Holding the optical angle fixed reduced the full series advantage to six settings. Holding gain fixed made the paths tie by construction because range enters this optical calculation through gain. The baseline uses measured image angles and first-window normalization. These are conditional comparisons using shared data, not eight independent detections or a calibrated sensor model.</p>
<h2>4. Which way is up?</h2>
<p>The <a href="{repo}Gimbal/04-Projected-Vertical/">Study 04</a> replay passed 58 numeric checks. Across 8,120 cloud matches in 615 pairs, projected vertical and Horizon Angle scored 1.5433 and 1.5453 pixels. Bank plus pitch scored 1.5793. Their respective panorama drops were 0.0248°, 0.0477° and 0.3582°. A small error difference can accompany a large change in accumulated pan.</p>
<p>I reran <a href="{repo}GoFast/">GoFast r6</a> from saved registrations. All 315 score rows and 1,395 sample rows matched. Projected vertical beat bank plus pitch in all 63 starting elevation and motion combinations. At −27°, Horizon Angle led without motion correction (0.558° RMS). With aircraft travel, uncorrected orientation led (2.158°), and all five finished too low. This is a replay of existing matches. No fresh sea or cloud tracking was assumed.</p>
<h2>5. Does the simulated turn match the video?</h2>
<p><a href="https://x.com/MvonRen/status/2137575354495815763">Marik’s split screen</a> shows Sitrec v1.0.5 and the near scenario. Its companion view lacks the infrared panel. I matched every fifth split-screen frame to the Navy recording using a normalized crop. The clip moves back and forth through roughly frames 840-936. Nearby, nearly identical frames limit precision. The first forward sweep below covers clip frames 30-120.</p>
{m}
<p>On that pass the apparent model axis moved about 37° and the displayed patch about 65°. Three model cutoffs gave 37-39°. Halfway through each change, the model led by roughly 10-16 matched Navy frames. Camera viewpoint and perspective differ, so this measures the screen presentation only. It cannot falsify a three-dimensional attitude.</p>
<p>The <a href="https://github.com/MickWest/sitrec/blob/85062d0b497a8ff9b3244c74d5e73b00caf285f5/src/sitch/SitGimbal.js">contemporaneous source</a> sets 9 NM, a straight horizontal path at +10° relative heading, aircraft wind 120 kt from 280° and target wind 90 kt from 280°. Its <a href="https://github.com/MickWest/sitrec/blob/85062d0b497a8ff9b3244c74d5e73b00caf285f5/src/nodes/CNodeDisplayTargetModel.js">axialPull rule</a> derives tilt from modeled ground-track acceleration and gravity. In that branch changing target wind alone leaves the straight ground path and tilt unchanged. Aircraft wind affects the observer path.</p>
<p>My numerical reconstruction using cloud-matched turn rate put the 9 NM horizontal reversal near frame 746. Changing aircraft wind direction by ±5° moved it to 716-777. The 8 NM, −20° paper-like case yielded 750. Those are conditional extrema along the chosen line, not times read from radar. The build and control values used in the post remain unverified. The clip alone cannot establish synchronization with the actual stop.</p>
<h2>6. Do the halves lean in opposite directions?</h2>
<p>The <a href="https://www.metabunk.org/threads/gimbal-glare-rotation-clouds-and-angles.14625/page-2#post-360629">Metabunk clips linked by Peings</a> show separately cropped portions of the display. I inspected both. These are visual demonstrations and do not specify a numerical mask boundary. My tests use Navy pixels. Positive means clockwise in the recorded image.</p>
{e}
<p>Frames 0-29 versus 570-599, using a horizontal cut through the centroid and the 60% contrast mask, give +5.93° above, +9.77° below and +3.12° overall. These are principal axes of different pixel sets. The whole angle need not be their average. Both halves have positive changes for all nine methods with 15, 30 and 60-frame windows. The same signs hold within each video mode separately.</p>
<p>The earlier +8.49° and −7.01° actually describe the left and right sides. The corrected code uses image y for a horizontal boundary. A second implementation directly compares the coordinates to the centroid. Both implementations agree. The result depends on where you cut.</p>
{cuts_plot}
<p>For the first and last 30 frames, opposite signs occur in 55 of 63 left/right variations, 5 of 63 upper/lower variations and 7 of 81 fixed screen-row variations. These are related choices of threshold and cut. Moving the horizontal cut up by three pixels gives +7.63° and −2.30° at the primary threshold. Pixel membership changes with each cut. This prevents a unique interpretation of apparent motion in the two pieces.</p>
<h2 id="new">7. Can a model get the area and the axes right?</h2>
<p>I computed the two principal dimensions of each simulated mask for every frame in 700-759 and 971-1030, using HeraldOTSS’s eight published point-source parameter sets with each of three range histories. The first comparison uses the measured angle history, as in the published replay. I repeated the calculation holding the input angle fixed. No adjustment was made to match the axis changes.</p>
<table><tr><th>Late change</th><th>Area</th><th>Long axis</th><th>Short axis</th><th>Axis ratio</th></tr>
<tr><td>Navy image</td><td>+0.63%</td><td>−5.92%</td><td>+6.90%</td><td>−9.82%</td></tr>
<tr><td>8 NM</td><td>+7.39%</td><td>+2.62%</td><td>+4.13%</td><td>−1.68%</td></tr>
<tr><td>7.5 NM</td><td>+8.15%</td><td>+2.99%</td><td>+4.66%</td><td>−2.31%</td></tr>
<tr><td>24.7 NM</td><td>+0.84%</td><td>+0.42%</td><td>+0.38%</td><td>+0.36%</td></tr></table>
<p>Model entries are medians across eight settings. Each metric compares window medians. The axis ratio is calculated frame by frame before aggregation. The ratio of a long axis to a short one approaches one as the patch becomes rounder. These measurements describe the same pixels and do not supply independent votes.</p>
{shape_plot}
<p>All nine segmentation rules give reductions of 8.35% to 11.37%. The largest simulated reduction was 5.07% in replay and 5.72% with fixed angle. In replay, three distant settings get the two axis directions right. Neither close path does. Matching the area alone can conceal compensating errors. These comparisons test the published settings, not every possible optical response, airframe or flight path.</p>
<h2>8. Could rotating the pixels explain it?</h2>
<p>I took each of the 60 earlier grayscale crops and rotated it through the observed change in angle to the corresponding later frame, 271 frames ahead. I kept the scale at one and remeasured the image with the primary threshold. I used nearest, linear and cubic interpolation, with and without translation to the later centroid.</p>
<p>These six controls reduced the median axis ratio by 0.03% to 1.45%, versus 9.82% in the recording. This tests digital resampling of an already recorded image. Real optics, changing aspect, exposure, sharpening, signal strength and compression remain possible contributors. It does not establish physical deformation or physical rotation.</p>
<h2>9. Can the area forecasts beat a constant?</h2>
<p>Starting at frame 432, I formed 20, 30 and 40-frame blocks within black-hot, keeping a final block at least half as long. At three cutoffs (672, 792, 912), each geometric path received one multiplicative scale from the earlier blocks, the median of observed over predicted area. I then scored mean absolute percentage error on the remaining blocks. Two controls carried forward the earlier median or the last observed block. The 7.5, 8 and 24.7 NM predictions all used inverse range squared.</p>
<table><tr><th>First test frame, 30-frame blocks</th><th>8 NM</th><th>24.7 NM</th><th>Earlier median</th><th>Last block</th></tr>
<tr><td>672</td><td>14.74%</td><td>1.74%</td><td>2.63%</td><td>1.37%</td></tr>
<tr><td>792</td><td>19.23%</td><td>1.80%</td><td>1.58%</td><td>1.48%</td></tr>
<tr><td>912</td><td>23.82%</td><td>2.04%</td><td>1.30%</td><td>3.56%</td></tr></table>
<p>With nine thresholds this gives 81 related comparisons. The distant geometric path outperformed both close paths in all 81. The earlier median alone beat it in 43. The last block alone beat it in 45. At least one simple control beat it in 64. Picking the better control afterward would give an unfair advantage, so keep the separate counts. This is retrospective sensitivity analysis of one recording. The distant prediction often succeeds by predicting little change.</p>
<p><b>Repeat range check.</b> Extending the published paired-window idea, I searched the saved paths for same-mode centers at least 90 frames apart and within 0.001 NM in modeled range. I used 31-frame medians and all nine thresholds. At frames 45 and 187 on the 24.7 NM trajectory, the model returns to within 0.00004 NM of the first range, yet the primary measured area grows 5.33%. At frames 387 and 552 on the 7.5 NM trajectory it grows 2.22%. Fifteen pairs qualified across five trajectories. None qualified on the published 8 NM replay under these rules. Center ranges are model outputs and the rest of each window can differ.</p>
<h2>10. Can we recover a known path?</h2>
<p>I treated each of eight simulated 8 NM and eight simulated 24.7 NM histories in turn as a synthetic target. The matching optical setting was removed from both candidate groups. For each path I chose the remaining setting with the lowest mean absolute percentage error in the first 8, 12 or 16 of 20 blocks. I compared the selected predictions over the later blocks without changing the choice. This tests whether the template families can be distinguished under their own assumptions.</p>
<p>With the published normalization and the input angle held fixed, the lower later error selected the generating family in 15/16, 15/16 and 16/16 cases. With the observed angle series supplied, all 16 were recovered at each cutoff. The same settings and shared inputs recur. The synthetic targets contain no independent sensor noise or unknown sources. These results cannot be turned into real-world identification probabilities.</p>
<p>On the actual recording, with angle held fixed and the first 12 blocks used to choose optics, the 8 NM candidate scored 3.21% later error and 24.7 NM scored 2.89%. The earlier median scored 1.58%. Allowing a new scale fitted on the first 12 blocks moved the distant error to 1.34%. The result depends on calibration. The underlying optical parameters and candidate trajectories already reflect study of this footage.</p>
<aside><b>Closing comparison.</b> The accompanying <a href="Gimbal-1.2-Closing-Report.pdf">closing report</a> covers tests 11–15. It extends the analysis to five trajectories, using modeled turning angles. Independent same-mode sensor calibration remains unavailable.</aside>
<p><small>Reproduction files include the corrected mask split, interval definitions, generated comparisons and source hashes. This appendix covers tests 1–10 of the <a href="https://github.com/DrestinBlack/gimbal-reconstruction-audit/tree/main/v1.2">Gimbal reconstruction audit, version 1.2</a>.</small></p></html>''')
