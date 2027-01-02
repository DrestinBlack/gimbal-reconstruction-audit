"""Optional source-level audit. Pass the arXiv PDF and the original WMV."""
# Reference mask from Peings and von Rennenkampff, arXiv:2306.08773v2, Fig A2.
from pathlib import Path
import hashlib, subprocess, sys
import cv2, fitz, numpy as np


pdf,video = map(Path,sys.argv[1:])
for p,h in [(pdf,'da146310ca274893aaa63ba92c573cec6498ef251c68c78002342af1af412121'),
            (video,'78a347be1bd12e28b26ca435d7bd30f4c746e20b34586d3ff1bd074a62e386cd')]:
    if hashlib.sha256(p.read_bytes()).hexdigest()!=h:
        sys.exit(f'Input differs from reference bytes: {p}')
doc=fitz.open(pdf)
im=fitz.Pixmap(doc,doc[21].get_images()[0][0])
Y=np.frombuffer(im.samples,np.uint8).reshape(im.height,im.width,3).mean(2)
# Sample centers of enlarged pixel cells in Fig A2, then restore white margins.
iy=(238+13+np.arange(20)*25.8).astype(int)
ix=(465+13+np.arange(22)*25.8).astype(int)
mask=np.pad(np.uint8(Y[np.ix_(iy,ix)]<128),((7,10),(5,6)))
assert mask.shape==(37,33) and mask.sum()==236
raw=subprocess.check_output(['ffmpeg','-loglevel','error','-i',str(video),'-vf',
    'format=rgb24,crop=100:100:270:190','-vsync','0','-f','rawvideo','-'])
gray=np.rint(np.frombuffer(raw,np.uint8).reshape(1031,100,100,3).mean(3))
hits=[]
for i in range(372,1031):
    M=np.uint8(gray[i]<=47)
    score=cv2.matchTemplate(M,mask,cv2.TM_SQDIFF)
    for y,x in np.argwhere(score<.5):
        assert np.array_equal(M[y:y+37,x:x+33],mask)
        hits.append((i,int(x)+270,int(y)+190))
assert hits==[(773,301,221)]

print('Figure A2',hits,mask.sum())
print('white hot max distribution',np.percentile(gray[:371,30:65,27:67].max((1,2)),[0,50,100]))
import pandas as pd
rows=[]
for i,a in enumerate(gray):
 if i==371:continue
 for threshold in [85,100,110,120,135]:
  b=a[26:70,25:70]
  n,L,S,C=cv2.connectedComponentsWithStats(np.uint8(b>threshold if i<371 else b<=47))
  rows.append([i,'rgb'+str(threshold),S[1:,4].max()])
pd.DataFrame(rows,columns=['index0','method','area']).to_csv('out/rgb.csv',index=False)
