import numpy as np,pandas as pd,cv2
from scipy.spatial.transform import Rotation
from scipy.signal import savgol_filter
fps=29.97
R=6378137.
az=-pd.read_csv('input/GimbalData.csv').iloc[:1031,5].values
frames=np.arange(1031)
el=-2.01+.025*frames/1031
cp=np.array([[0,-.155],[181.334,-.132],[433.866,-.091],[354.555,-.102],[718.438,-.055],[632.133,-.069],[1030,-.013],[897.667,-.023]])
t=np.linspace(0,1,20001)[:,None]
pts=[]
for i in [0,2,4]:
 a,b,d,c=cp[i:i+4]
 if i:b=2*a-b
 pts.extend((1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t*t*c+t**3*d)
cloud=np.interp(frames,*np.array(pts).T)
def unit(v):return v/np.linalg.norm(v)
def rot(v,axis,angle):return Rotation.from_rotvec(np.radians(angle)*axis).apply(v)
def fly(wind=120,windfrom=280,cloudrun=False):
 p=np.array([0.,R+25000*.3048,0.]);u=np.array([0.,1.,0.])
 h=rot([0,0,-1],u,0 if cloudrun else -315)
 w=rot([0,0,-1],u,180-windfrom)*wind*1852/3600/fps
 rate=0.;rates=[];positions=[];rays=[]
 for i in range(1030 if cloudrun else 1031):
  u=unit(p)
  los=rot(h,u,-az[i])
  right=np.cross(h,u)
  positions.append(p.copy())
  rays.append(np.cos(np.radians(el[i]))*los+np.sin(np.radians(el[i]))*u)
  step=h*351*1852/3600/fps
  if cloudrun:
   a=unit(los)*np.sqrt(p@p-(R+11740*.3048)**2)
   b=a-step
   rate=(np.degrees(np.arctan2(b[2],b[0])-np.arctan2(a[2],a[0]))-az[i+1]+az[i])*fps+cloud[i]
   rates.append(rate)
  else:rate=turn[min(i,1029)]
  p+=step+(0 if cloudrun else w)
  u=unit(p);h=rot(h,u,-rate/fps);h-=u*(u@h)
 if cloudrun:return rates
 return np.array(positions),np.array(rays)
turn=fly(cloudrun=True)
results=[]
for wind,direction in [(120,280),(90,280),(120,275),(120,285)]:
 p,r=fly(wind,direction)
 for nm in [8,9]:
  for heading in [325,295]:
   f=rot([0,0,-1],np.array([0,1.,0]),-heading);n=np.cross(f,[0,1,0])
   dist=((p[0]+1852*nm*r[0]-p)@n)/(r@n)
   q=p+dist[:,None]*r
   along=(q-q[0])@f
   acc=np.diff(q,2,axis=0)*fps**2
   tilt=np.degrees(np.arctan2(acc@f,9.81-acc[:,1]))
   k=np.argmax(abs(along-along[0]))
   j=np.argmax(abs(along[:951]))
   print(wind,direction,nm,heading,'turn',j,'tilt',np.round(tilt[[860,880,900,920,935]],2),'end',round(dist[-1]/1852,3))
   results.append(pd.DataFrame(dict(wind=wind,fromDeg=direction,nm=nm,heading=heading,frame=frames,rangeNM=dist/1852,alongM=along,tilt=np.r_[tilt,np.nan,np.nan])))
pd.concat(results).to_csv('out/sit.csv',index=False)
# Measure the two displayed silhouettes separately (screen coordinates).
cap=cv2.VideoCapture('input/m0.mp4')
def angle(q):
 v=np.linalg.eigh(np.cov(q.T))[1][:,-1]
 return (np.degrees(np.arctan2(*v))+90)%180-90
rows=[]
for i in range(126):
 _,img=cap.read()
 if i<30 or i%5:continue
 a=img[338:492,365:618].astype(float)
 g=cv2.cvtColor(img,cv2.COLOR_BGR2GRAY)[403:455,934:987]
 for lo in [36,45,54]:
  mask=(a.mean(2)>lo)&(a.mean(2)<160)&(np.ptp(a,2)<15)
  q=np.argwhere(mask)
  q=q[np.linalg.norm((q-[72,132])/[74,120],axis=1)<1]
  rows.append([i,lo,angle(q),angle(np.argwhere(g<25)),len(q)])
v=pd.DataFrame(rows,columns=['clip','cut','model','image','pixels']).merge(pd.read_csv('out/clip.csv'))
print(v.query('cut==45').round(2).to_string(index=False))
v.to_csv('out/overlay.csv',index=False)
