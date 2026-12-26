"""Estimate texture direction within single images. No displacement input."""
import cv2 as cv, numpy as np, pandas as pd, sys
from pathlib import Path
from numpy import cos,sin
cv.setNumThreads(1)
a=pd.read_csv(sys.argv[2])
b,z=np.deg2rad([a.bank_deg,a.az_display_deg])
p=np.deg2rad(3.6)/cos(b)
e=np.deg2rad(-2)
r=-sin(b)*cos(z)+sin(p)*cos(b)*sin(z)
u=sin(b)*sin(e)*sin(z)+sin(p)*cos(b)*sin(e)*cos(z)+cos(p)*cos(b)*cos(e)
add=np.rad2deg(b-np.arctan(np.tan(p)*sin(z)))
proj=np.rad2deg(np.arctan2(-r,u))
v=cv.VideoCapture(sys.argv[1])
out=[]
for i in range(1031):
    ok,img=v.read()
    assert ok
    if i%10:continue
    for scale in [2,4,8]:
        y=cv.GaussianBlur(cv.cvtColor(img,cv.COLOR_BGR2GRAY).astype(float),(0,0),scale)
        dx,dy=np.gradient(y)[::-1]
        for top in [282,335]:
            field=(dx+1j*dy)[top:top+52,146:430]
            tensor=(field**2).sum()
            line=np.angle(-tensor,deg=True)/2
            err=lambda t:abs((line-t+90)%180-90)
            out.append([i,scale,top,line,abs(tensor)/(abs(field)**2).sum(),err(add[i//10]),err(proj[i//10])])
d=pd.DataFrame(out,columns='frame sigma top line coherence additive projection'.split())
d.to_csv(Path(__file__).with_name('texture.csv'),index=False,float_format='%.8f')
print(d.groupby([d.frame>=500,'sigma','top'])[['additive','projection']].mean())
