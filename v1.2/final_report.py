from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics as pm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import simpleSplit
import pandas as pd,numpy as np
from zipfile import ZipFile
import os
fonts=os.getenv('INTER_DIR','/usr/share/fonts/truetype/artifacts/inter').rstrip('/')+'/'
for f,n in [('I','Inter_400Regular.ttf'),('B','Inter_700Bold.ttf'),('M','/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf')]:
 pm.registerFont(TTFont(f,n if n.startswith('/') else fonts+n))
W,H=612,792
C=canvas.Canvas('Gimbal-1.2-Closing-Report.pdf',pagesize=(W,H),pageCompression=1,invariant=1)
C.setTitle('Gimbal | Closing report for version 1.2');C.setAuthor('Alex Boge • Reconstruction audit')
ink='#112C43';teal='#00776C';light='#E9F5F1';muted='#445F72';grey='#D5E0E5';pale='#F1F5F7';amber='#B44D25';white='#FFFFFF';blue='#3166AC'
def color(c):return HexColor(c)
def rect(x,y,w,h,c):
 C.setFillColor(color(c));C.rect(x,H-y-h,w,h,stroke=0,fill=1)
def line(x,y,x1,y1,c=grey,w=.65):
 C.setLineWidth(w);C.setStrokeColor(color(c));C.line(x,H-y,x1,H-y1)
def text(x,y,s,size=10.5,font='I',c=ink,align='left',maxw=None):
 s=str(s);w=pm.stringWidth(s,font,size)
 if maxw and w>maxw+.5:print('wide',x,y,s,w,maxw)
 C.setFillColor(color(c));C.setFont(font,size)
 {'left':C.drawString,'right':C.drawRightString,'center':C.drawCentredString}[align](x,H-y,s)
def para(y,s,x=42,w=528,size=11,leading=15.5,c=ink,limit=None):
 a=simpleSplit(s,'I',size,w)
 if limit and len(a)>limit: print('overflow',y,len(a),limit,s[:30])
 for i,row in enumerate(a):text(x,y+i*leading,row,size,'I',c)
 return y+len(a)*leading
def section(y,s):text(42,y,s,14,'B',ink,maxw=528)
def start(num,slug,title,subtitle):
 C.bookmarkPage('p'+str(num));C.addOutlineEntry(title,'p'+str(num))
 rect(0,0,W,6,teal)
 text(42,36,'GIMBAL    /    RECONSTRUCTION AUDIT',10,'B',teal)
 text(570,36,slug,9,'M',muted,'right')
 line(42,48,570,48)
 text(42,87,title,23,'B',ink,maxw=530)
 para(113,subtitle,size=11.4,leading=16,c=muted,limit=3)
 line(42,747,570,747)
 text(42,767,'ALEX BOGE     /     VERSION 1.2     /     CLOSING REPORT     /     02 JAN 2027',8,'M',muted)
 text(570,767,f'{num:02}    /    06',8.5,'M',teal,'right')
def note(y,h,label,desc):
 rect(42,y,528,h,light);rect(42,y,3,h,teal)
 text(56,y+21,label,11.2,'B',teal)
 para(y+40,desc,56,497,10.35,14,ink,1+int((h-47)/14))
def table(y,heads,rows,widths,h=26,sz=10,mark=None):
 assert sum(widths)==528
 for j,r in enumerate([heads]+rows):
  top=y+j*h
  rect(42,top,528,h,ink if j==0 else (light if j==mark else (white if j%2==0 else pale)))
  x=42
  for k,(val,w) in enumerate(zip(r,widths)):
   text(x+8 if not k else x+w-8,top+h*.5+3.4,val,sz if j else sz-.6,'B' if not j or j==mark else 'I',white if not j else ink,'right' if k else 'left',w-15)
   x+=w
 line(42,y+(1+len(rows))*h,570,y+(1+len(rows))*h)
def path(points,c,w):
 p=C.beginPath()
 for i,(x,y) in enumerate(points):
  if i:p.lineTo(x,H-y)
  else:p.moveTo(x,H-y)
 C.setStrokeColor(color(c));C.setLineWidth(w);C.drawPath(p)
def dot(x,y,c,r=3):
 C.setFillColor(color(c));C.circle(x,H-y,r,fill=1,stroke=0)
names=['PRI3','adjusted','jet24.7','level8','level24.7']
labels=['8 NM reversal','7.5 NM reversal','24.7 NM cloud fit','8 NM early fit','24.7 NM early fit']
s=pd.read_csv('t15/comparison.csv').set_index('path').loc[names]
v=pd.read_csv('t15/settings.csv')
start(1,'CONCLUSION   /   TESTS 01–15','What the Gimbal recording establishes','The footage does not establish extraordinary performance, a physical reversal, or physical rotation of the source. Its identity and distance remain unresolved.')
note(163,84,'What the measurements tell us','A distant level aircraft remains plausible. The published close reversals fit some observations, but require unusually low airspeeds under the tested assumptions. No candidate accounts for all the measured changes. Camera geometry predicts much of the image turn.')
section(281,'The strongest test asks one model to explain several measurements')
para(304,'Five paths were each paired with eight optical settings. In the late interval, 20 of 40 combinations landed inside the range of measured area changes. None reproduced how much rounder the patch became. Each dot below represents one optical setting.',size=10.7,limit=3)
text(42,370,'Change in long-axis / short-axis ratio',11,'B')
text(570,370,'More negative means rounder',9,'I',muted,'right')
X=lambda v:183+(v+12)/16*383
rect(X(-11.37),396,X(-8.35)-X(-11.37),139,light)
for a in [-12,-9,-6,-3,0,3]:
 line(X(a),396,X(a),535,grey if a else muted)
 text(X(a),550,f'{a}%',8.5,'M',muted,'center')
text(X(-9.86),390,'Measured span',8.5,'B',teal,'center')
line(X(-9.824),396,X(-9.824),535,teal,1.5)
for j,k in enumerate(names):
 y=410+j*27
 text(42,y+3,labels[j],10,'I',ink)
 for u,x in enumerate(v[v.path==k].aspect):dot(X(x),y+((u%4)-1.5)*3,amber if j<2 else blue,2.45)
para(577,'The measured ratio fell 8.35% to 11.37% across nine ways of outlining the image. The largest simulated decrease was 4.11%. The shaded span shows sensitivity to the outline. The line marks the primary measurement. These trials share one video.',size=10.2,leading=14,c=muted,limit=3)
section(647,'What could change the conclusion?')
para(669,'Independent calibration could test the optical assumptions. Synchronized range and velocity tied to the infrared source could distinguish paths that look similar on screen. The released clip lacks these measurements. The accompanying tables allow readers to check the analysis for errors.',limit=4)
C.showPage()
start(2,'11   /   CAMERA GEOMETRY','Camera geometry predicts the broad turn','An ideal camera model predicts the direction and approximate size of the turn from the pointing history. It misses the fastest movement and the absolute alignment of the patch.')
p=pd.read_csv('t11/prediction.csv'); a=pd.read_csv('out/measurements.csv').query("method=='60'");obs=np.interp(np.arange(1031),a.index0,np.unwrap(a.angle.to_numpy(),period=180));obs-=np.median(obs[:30])
pred=p.pred_change.to_numpy();pred-=np.median(pred[:30])
text(42,177,'Counterclockwise change from the opening 30 frames',11,'B')
for x,c,k in [(325,teal,'Measured image'),(458,amber,'Ideal camera')]:
 line(x,199,x+18,199,c,2);text(x+23,202,k,9.5,'I')
X=lambda n:83+(n-600)*476/430
Y=lambda n:225+(n+15)*1.28
for n in [0,30,60,90,120]:
 y=Y(n);line(83,y,559,y);text(75,y+3,str(n)+'°',9,'M',muted,'right')
for f in [600,700,800,900,1000]:
 text(X(f),419,f,9,'M',muted,'center')
for values,c,w in [(obs,teal,1.1),(pred,amber,1.9)]:
 path([(X(n),Y(-values[n])) for n in range(600,1031)],c,w)
text(322,437,'Video frame, counting from zero',9,'I',muted,'center')
table(459,['Comparison','Recording','Camera model'],[['Net counterclockwise turn','111.88°','112.31°'],['Halfway point','Frame 893','Frame 901'],['Strongest turn over 15 frames','30.19°','14.96°'],['Center of strongest turn','Frame 981.5','Frame 927.5']],[246,138,144],24,10.3)
para(603,'The predictor projects the aircraft nose and up directions onto the camera image using displayed bank and azimuth, assumed pitch and −2° elevation. It takes no measured target angles as inputs. Each series uses its own opening median to compare change. Across 27 variants the predicted turn ranged from about 103° to 128°.',size=10.5,leading=14.4,limit=4)
para(677,'The nominal mean absolute change error was 3.58°. The uncalibrated radial axis missed absolute orientation by 34.04° on average. The fastest swing arrived 1.80 seconds early in the model. These results support an optical contribution without proving its mechanism.',size=10.5,leading=14.4,limit=4)
C.showPage()
start(3,'12–13   /   CLOUDS AND FLIGHT','What do the clouds and speeds rule out?','A second cloud layer did not improve the prediction. The flight calculations reveal a separate constraint on the two close reversals.')
section(170,'12    Cloud motion across frames')
para(192,'I tracked 855 central patches across 102 ten-frame intervals in the original footage. I fitted cloud depths and winds using four time blocks and tested the fifth, rotating through all five. A second set of 1,402 archived matches provides a tracker cross-check.',size=10.6,limit=3)
table(246,['Endpoint error, RMS pixels','One layer','Two layers','No parallax'],[['Fresh matches, fixed pointing','17.49','18.13','6.86'],['Archived matches, fixed pointing','17.74','18.17','6.69'],['Fresh, remove common shift','3.40','3.60','3.44']],[234,88,96,110],25,10)
para(368,'Suppressing translational parallax worked better than either physical layer model. The original pointing history already uses cloud motion. Adding translation can count motion twice. The test cannot assign a cloud height or directly measure range. Paths that share one observer and camera produce the same cloud forecast.',size=10.45,leading=14.1,limit=4)
section(450,'13    Flight demands at the nominal wind')
D=pd.read_csv('t13/sensitivity.csv').query('wind_kt==120 and wind_from==-35 and span==13').set_index('path')
rows=[]
for j,k in enumerate(names):
 z=D.loc[k]
 rows.append([labels[j],f'{z.minimum_speed:.1f} kt',('<0.001 g' if z.peak_acceleration_g<.001 else f'{z.peak_acceleration_g:.2f} g'),'Outside' if j<2 else 'Inside'])
table(466,['Trajectory','Min. airspeed','Peak acceleration','Both screens'],rows,[172,111,134,111],23.8,9.8)
para(630,'Both reversals require more lift than even the relaxed model permits in all 15 combinations of wind and smoothing. All three level examples pass both hypothetical aircraft screens. The nominal calculation assumes 120 kt wind from 35° left of the observer’s initial heading and a four-second smoothing span.',size=10.35,leading=14.2,limit=4)
para(697,'These are modeled demands. A different aircraft, thrust mechanism or path could behave differently. No aircraft type or measured airspeed follows from this comparison.',size=10.3,leading=14,c=muted,limit=3)
C.showPage()
start(4,'14   /   EVENT TIMING','Which turn follows the reversal?','The original 8 NM reconstruction puts the horizontal reversal near frame 770. The first short image turn had already happened. The main turn would begin about 3.25 seconds later.')
section(173,'Image turns and reconstructed motion')
X=lambda f:60+492*(f-680)/340
for f in [700,750,800,850,900,950,1000]:
 line(X(f),215,X(f),328,grey);text(X(f),344,f,9,'M',muted,'center')
for i,(f,g) in enumerate([(717,729),(815,831),(867,924),(979,984)]):
 rect(X(f),235,X(g)-X(f),19,teal);text((X(f)+X(g))/2,227,['First','Second','Sustained','Last'][i],9,'B',teal,'center')
line(X(769.61),200,X(769.61),299,amber,1.6)
text(X(769.61),194,'Reversal',9.5,'B',amber,'center')
line(X(769.61),282,X(867),282,amber,1.3)
for f in [769.61,867]:dot(X(f),282,amber,2.8)
text((X(769.61)+X(867))/2,274,'3.25 s',10,'B',amber,'center')
line(X(945),261,X(945),323,blue,1.4)
text(X(945)-5,311,'Minimum horizontal airspeed',9,'B',blue,'right')
line(60,328,552,328,muted)
para(370,'Green bars span 10% to 90% of each measured step. The grid reversal follows the first onset by 1.76 seconds. Minimum horizontal airspeed is a different event, centered at frame 945. The recording provides no synchronized radar timestamp for either event.',size=10.3,leading=14.3,limit=3)
section(437,'How much does the event definition matter?')
para(459,'From 34,595 geometric variations, 10,472 began at 6–8 NM and closed by 10–20%. All use the same family of straight horizontal ground lines. Changing which image turn counts as a match changes the result.',size=10.55,limit=3)
table(512,['Condition','Cases','Share'],[['Before the sustained turn, any lead','10,472','100%'],['Within 2 seconds before the sustained turn','1,768','16.9%'],['Within 2 seconds before any of the four turns','9,554','91.2%'],['Near first step and air minimum in main turn*','556','5.3%']],[344,95,89],24,10)
para(652,'* Ground reversal within one second either side of the first onset, with minimum horizontal airspeed inside the sustained 10–90% interval. The windows illustrate sensitivity. These counts are neither independent trials nor probabilities. The crew’s sequence is compatible with the reconstruction, but it does little to select a unique path.',size=10.25,leading=14.5,c=muted,limit=5)
C.showPage()
start(5,'15   /   JOINT COMPARISON','Keep the same flight for every test','Each row uses the same trajectory to predict pointing, background motion and optical behavior. The two examples that start at 24.7 nautical miles are different flights.')
section(168,'Direction and cloud residuals')
rows=[]
for k,label in zip(names,labels):
 a=s.loc[k]
 rows.append([label,f'{a.az_rms:.3f}°',f'{a.el_rms:.3f}°',f'{a.cloud_rms:.2f} px',f'{a.rot_change_mae:.2f}°'])
table(185,['Flight','Azimuth','Elevation','Cloud motion','Turn error'],rows,[157,86,82,106,97],25,10)
para(356,'Azimuth and elevation are RMS errors at 104 samples. Cloud error uses a fixed 2,400 m depth and 120 kt wind, unlike the fitted layers in test 12. Turn error is the mean absolute error in relative orientation using each flight’s own look direction. Test 11 used the displayed directions.',size=10.25,leading=14.25,limit=4)
section(431,'Optical predictions for the late interval')
rows=[['Measured image','+0.63%','−5.92%','+6.90%','−9.82%']]
for k,label in zip(names,labels):
 a=v[v.path==k]
 rows.append([label,*[f'{a[x].median():+.2f}%'.replace('-','−') for x in ['area','major','minor','aspect']]])
table(447,['Flight','Area','Long axis','Short axis','Axis ratio'],rows,[156,86,96,97,93],23.8,9.9,1)
para(634,'Compare medians in frames 700–759 and 971–1030. Each model row summarizes eight settings. The predicted orientation now drives the optics. The historical optical parameters were developed using this same footage, so this is a conditional test.',size=10.3,leading=14,limit=4)
para(692,'The cloud fit has the lowest cloud error. The other 24.7 NM example fits the displayed bearing more closely. Combining those strengths into one score for a single distant flight would misrepresent the evidence.',size=10.3,leading=14,limit=3)
C.showPage()
start(6,'01–10   /   CONTEXT AND SOURCES','How to read the evidence','The archive includes the measurements, assumptions and code for all 15 tests. The results below connect the earlier work to the closing comparison.')
for y,label,body in [
(164,'01–03    Area growth depends on how the patch is measured','The reconstructed Figure A2 mask matches frame 773 at all 1,221 positions. Eleven samples spaced by 100 frames can yield about 15% growth, but the exact original values are missing. Under fixed geometry, a 15% increase in area implies 6.75% closure. A 15% increase in length implies 13.04%. Neither determines the range of this infrared signature.'),
(273,'04–05    Panorama checks and simulation footage','The Study 04 replay passed 58 numeric checks. All 315 GoFast score rows matched. The posted Sitrec screen recording repeatedly scans a short interval and shows different viewpoints. Its original controls were unavailable. I exclude that screen comparison from the physical conclusion.'),
(368,'06    Why the direction of the cut matters','An earlier script labeled a left/right partition as upper/lower. With a horizontal cut through the centroid, the upper and lower portions turn clockwise by 5.93° and 9.77° over the first 600 frames. The earlier +8.49° and −7.01° apply to the left and right. Moving the cut can change a sign.'),
(464,'07–10    Calibration matters','Digital rotation controls reduced the axis ratio by at most 1.45%. The distant geometric fit beat both nearby reversals across 81 related area comparisons. Carrying forward the earlier median alone beat that distant fit in 43. Simulated trajectories can be distinguished within their own optical assumptions. Real sensor calibration remains unavailable.')]:
 section(y,label);para(y+21,body,size=10.4,leading=14,limit=5 if y==164 else 4)
line(42,555,570,555)
section(580,'Primary materials and replays')
host='https://github.com/HeraldOTSS/UAP-Reconstructions/tree/dc201fff270bd99ccb66d310d6105e42d2216fd8/'
for i,(t,url) in enumerate([
('Peings and von Rennenkampff · Paper, Fig. 7 and Appendix A','https://arxiv.org/pdf/2306.08773v2'),
('Mick West · Navy recording mirror and rotation measurements','https://github.com/MickWest/Gimbal-Analysis/tree/ed763c234c51dc748f75d0618f3646c1b5d9c87c/Studies/Rotation'),
('HeraldOTSS · Projected vertical','%sGimbal/04-Projected-Vertical'%host),
('HeraldOTSS · Apparent size and archived paths','%sGimbal/05-Apparent-Size'%host),
('Alex Boge · Published reconstruction audit','https://github.com/DrestinBlack/gimbal-reconstruction-audit')]):
 y=603+i*18;text(42,y,t,9.9,'B',teal);C.linkURL(url,(42,H-y-3,564,H-y+10),relative=0)
para(707,'AI-assisted analysis for Alex Boge. Frame indices start at zero. NM means nautical miles. The 1,031-frame Navy WMV matched the reference SHA-256. The package records source hashes and rerun instructions.',size=9.35,leading=12.6,c=muted,limit=3)
C.showPage();C.save()
