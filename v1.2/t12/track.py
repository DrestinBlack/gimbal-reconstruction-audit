"""Independent full-frame Gimbal cloud matches. No scene or target trajectory enters tracking."""
import numpy as np,cv2,pandas as pd
from pathlib import Path
from hashlib import sha256
import subprocess
here=Path(__file__).resolve().parent
p=here.parent/'raw.npy'
if p.exists(): images=np.load(p,mmap_mode='r')
else:
 raw=subprocess.check_output(['ffmpeg','-v','error','-i',str(here.parent/'input/master.wmv'),'-an','-fps_mode','passthrough','-pix_fmt','gray','-f','rawvideo','-'])
 images=np.frombuffer(raw,'u1').reshape(1031,480,640)
assert sha256(images).hexdigest()=='1f1d6890808908719005e46988b31deb177c9378fe0d0a0585b77e2c50145bed'
def peak(src,dst,x,y,back=False):
    h=18
    patch=src[y-h:y+h+1,x-h:x+h+1]
    sx,sy=(-77,-39) if back else (-16,-16)
    xmin=max(108,x+sx-h);ymin=max(266,y+sy-h)
    xmax=min(463,x+sx+93+h+1);ymax=min(411,y+sy+55+h+1)
    search=dst[ymin:ymax,xmin:xmax]
    if min(search.shape)<2*h+3:return
    surf=cv2.matchTemplate(search,patch,cv2.TM_CCOEFF_NORMED)
    _,mx,_,(a,b)=cv2.minMaxLoc(surf)
    if mx<.74 or a*b==0 or a+1==surf.shape[1] or b+1==surf.shape[0]:return
    def sub(l,r):return .5*(r-l)/(2*mx-r-l+1e-12)
    return np.array([xmin+h+a+sub(float(surf[b,a-1]),float(surf[b,a+1])),ymin+h+b+sub(float(surf[b-1,a]),float(surf[b+1,a]))]),mx
rows=[]
for i in range(0,1030,10):
    j=i+10
    if i<=371<=j:continue
    for x in range(133,429,42):
        for y in [289,327,365]:
            m=peak(images[i],images[j],x,y)
            if m is None:continue
            q,score=m
            u,v=np.rint(q).astype(int)
            n=peak(images[j],images[i],u,v,True)
            if n is None:continue
            fb=np.linalg.norm(n[0]+q-[x+u,y+v])
            if fb<=2.5:rows.append((i,j,x,y,*q,score,fb))
obs=pd.DataFrame(rows,columns='i j x0 y0 x1 y1 ncc fb'.split())
obs=obs.groupby('i').filter(lambda g:g.x0.nunique()>=3 and len(g)>=5)
obs.to_csv(here/'observations.csv',index=False)
print('retained',len(obs),obs.i.nunique(),obs.groupby('y0').size())
print(obs.assign(dx=obs.x1-obs.x0,dy=obs.y1-obs.y0).describe().round(2))
