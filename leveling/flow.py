"""Track the Navy WMV without using the archived displacements."""
import sys, hashlib
from pathlib import Path
import cv2 as cv
import numpy as np
import pandas as pd
from numpy import sin,cos
root=Path(__file__).resolve().parent
cv.setNumThreads(1)
assert hashlib.sha256(Path(sys.argv[1]).read_bytes()).hexdigest()=='78a347be1bd12e28b26ca435d7bd30f4c746e20b34586d3ff1bd074a62e386cd'
video=cv.VideoCapture(sys.argv[1])
frames=[]
while True:
    ok,img=video.read()
    if not ok:break
    y=cv.cvtColor(img,cv.COLOR_BGR2GRAY)[265:406,112:470]
    y=cv.GaussianBlur(y,(7,7),1.5)
    y=(y.astype(float)-y.mean())/y.std()
    if len(frames)>=372:y=-y
    frames.append(np.clip(128+34*y,0,255).astype('uint8'))
assert len(frames)==1031
def track(i,j):
    src,dst=frames[i],frames[j]
    # Use one rough template only to seed the optical flow search.
    score=cv.matchTemplate(dst,src[35:106,85:273],cv.TM_CCOEFF_NORMED)
    _,peak,_,pos=cv.minMaxLoc(score)
    pts=np.mgrid[30:329:12,23:119:12].reshape(2,-1).T.copy().astype('float32')
    first=pts+np.array(pos,'float32')-[85.,35.]
    def flow(a,b,x,y):
        return cv.calcOpticalFlowPyrLK(a,b,x,y.copy().astype('float32'),winSize=(31,31),maxLevel=1,
               flags=cv.OPTFLOW_USE_INITIAL_FLOW,criteria=(3,30,.01))[:2]
    q,ok=flow(src,dst,pts,first)
    back,ok2=flow(dst,src,q,pts)
    mask=(ok[:,0]>0)&(ok2[:,0]>0)&(np.linalg.norm(back-pts,axis=1)<1)&(np.linalg.norm(q-first,axis=1)<8)
    mask&=(q[:,0]>16)&(q[:,0]<342)&(q[:,1]>16)&(q[:,1]<125)
    d=(q-pts)[mask].astype(float)
    # Least squares for small rotation and translation, trimming high residuals.
    t=(pts[mask].astype(float)-[205,-25])[:,::-1]*[-1,1]
    good=np.ones(len(d),bool)
    for _ in range(4):
        assert good.sum()>=10,(i,j,peak,good.sum())
        h=t[good]-t[good].mean(0)
        omega=(h*d[good]).sum()/(h*h).sum()
        u=np.mean((d-omega*t)[good],axis=0)
        good=np.linalg.norm(d-omega*t-u,axis=1)<2.5
    return [i,j,peak,good.sum(),*u,omega,*np.median(d,axis=0)]
a=pd.read_csv(sys.argv[2])
b,z=np.deg2rad([a.bank_deg,a.az_display_deg])
p=np.deg2rad(3.6)/cos(b)
e=np.deg2rad(-2)
r=-sin(b)*cos(z)+sin(p)*cos(b)*sin(z)
u=sin(b)*sin(e)*sin(z)+sin(p)*cos(b)*sin(e)*cos(z)+cos(p)*cos(b)*cos(e)
angles={'additive':b-np.arctan(np.tan(p)*sin(z)),'projection':np.arctan2(-r,u)}
out=[]
summary=[]
for lag in [10,5,2]:
    rows=[track(i,i+lag) for i in range(0,1030,lag)]
    out.extend(rows)
    w=np.array(rows)
    for method,k in [('rigid',4),('median',7)]:
        for name,roll in angles.items():
            theta=np.interp(w[:,:2],a.frame,roll).mean(1)
            path=np.r_[0,np.cumsum((w[:,k]-1j*w[:,k+1])*np.exp(1j*theta)*.35/426)]
            bow=max(abs((path*path[-1].conjugate()/abs(path[-1])).imag))
            summary.append([lag,method,name,path.real[-1],path.imag[-1],bow])
pd.DataFrame(out,columns='start end seed_ncc retained dx dy rotation median_x median_y'.split()).to_csv(root/'flow.csv',index=False,float_format='%.9f')
df=pd.DataFrame(summary,columns='lag method rule sweep drop bow'.split())
print(df.to_string(index=False))
df.to_csv(root/'flow_summary.csv',index=False,float_format='%.9f')
