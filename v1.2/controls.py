import numpy as np,pandas as pd,cv2
raw=np.load('raw.npy',mmap_mode='r')
def mask(f):
 a=raw[f,202:278,272:368].astype(float)
 def get(k):
  n,L,S,C=cv2.connectedComponentsWithStats(k.astype('uint8'))
  j=1+S[1:,4].argmax()
  return np.argwhere(L==j)[:,::-1]-C[j]
 yy,xx=np.indices(a.shape)
 _,L,S,C=cv2.connectedComponentsWithStats((a>110).astype('uint8'))
 x,y=C[1+S[1:,4].argmax()]
 r=np.hypot(xx-x,yy-y)
 return get((a>.4*np.median(a[(r>=13)&(r<=17)])+.6*np.percentile(a[r<7],95))&(r<17))
def angle(q):
 v=np.linalg.eigh(np.cov(q.T))[1][:,-1]
 return (np.degrees(np.arctan2(*v[::-1]))+90)%180-90
def parts(q):
 return np.array([angle(q[q[:,1]<0]),angle(q[q[:,1]>=0])])
rows=[]
for i in range(30):
 q=mask(i)
 for a in [2.22,3.12,12,-12]:
  c,s=np.cos(np.deg2rad(a)),np.sin(np.deg2rad(a))
  r=q@np.array([[c,s],[-s,c]])
  rows.append([i,a,*((parts(r)-parts(q)+90)%180-90)])
d=pd.DataFrame(rows,columns=['frame','imposed','top','bottom'])
d.to_csv('out/control.csv',index=False)
print(d.groupby('imposed').median())
# Repeated split-screen scans for comparison
c=cv2.VideoCapture('input/m0.mp4')
frames=pd.read_csv('out/clip.csv').set_index('clip')
r=[]
for i in range(879):
 _,v=c.read()
 if i%5:continue
 m=v[338:492,365:618].astype(float)
 q=np.argwhere((m.mean(2)>45)&(m.mean(2)<160)&(np.ptp(m,2)<15))
 q=q[np.linalg.norm((q-[72,132])/[74,120],axis=1)<1]
 g=cv2.cvtColor(v,cv2.COLOR_BGR2GRAY)[403:455,934:987]
 r.append([i,frames.navy[i],angle(q[:,::-1]),angle(np.argwhere(g<25)[:,::-1]),len(q)])
v=pd.DataFrame(r,columns=['clip','navy','model','image','pixels'])
v.to_csv('out/scans.csv',index=False)
for i,j in [(30,120),(185,250),(335,395),(490,540),(600,725)]:
 s=v[v['clip'].between(i,j)]
 print(i,j,s.navy.min(),s.navy.max(),(s.iloc[-1]-s.iloc[0])[['model','image']].round(2).values,s.pixels.min(),s.pixels.max())
