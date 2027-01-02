from pathlib import Path
import numpy as np,pandas as pd, cv2, subprocess, hashlib,zipfile
p=Path('input/master.wmv')
assert hashlib.sha256(p.read_bytes()).hexdigest()=='78a347be1bd12e28b26ca435d7bd30f4c746e20b34586d3ff1bd074a62e386cd'
buf=subprocess.check_output(['ffmpeg','-v','error','-i',str(p),'-an','-fps_mode','passthrough','-pix_fmt','gray','-f','rawvideo','-'])
print('gray',hashlib.sha256(buf).hexdigest())
raw=np.frombuffer(buf,np.uint8).reshape(1031,480,640)
np.save('raw.npy',raw)
def points(mask):
 n,lab,stats,c=cv2.connectedComponentsWithStats(mask.astype('uint8'),8)
 k=1+stats[1:,4].argmax()
 return np.argwhere(lab==k)[:,::-1].astype(float)
def axis(q):
 u,s,v=np.linalg.svd(q-q.mean(0),full_matrices=False)
 return (np.degrees(np.arctan2(*v[0,::-1]))+90)%180-90,*list(4*s/np.sqrt(len(q)))
rows=[]
Y,X=np.indices((76,96))
for i,img in enumerate(raw[:,202:278,272:368]):
 if i==371:continue
 hot=i<371
 a=img.astype(float) if hot else 255.-img
 x,y=points(a>(110 if hot else 240)).mean(0)
 r=np.hypot(X-x,Y-y)
 b=np.median(a[(r>=13)&(r<=17)])
 peak=np.quantile(a[r<7],.95)
 cuts=dict(zip(['low','mid','high','A2'],[85,110,135,110] if hot else [225,240,250,207.5]))
 for k in (30,40,50,60,70):cuts[str(k)]=b+(peak-b)*k/100
 for m,t in cuts.items():
  q=points((a>t)&(r<17))
  angle,major,minor=axis(q)
  parts=[]
  if i<600:
   for deg in [48,90,angle]:
    h=(q-q.mean(0))@np.array(([0.,1.] if deg==90 else [np.cos(np.radians(deg)),np.sin(np.radians(deg))]))
    for half in [q[h<0],q[h>=0]]:
     aa,l,w=axis(half)
     parts.extend([aa,l/w,len(half)])
  rows.append([i,m,len(q),major,minor,angle,*parts])
df=pd.DataFrame(rows,columns=['index0','method','area','major','minor','angle']+[a+b+c for a in ('fixed','horizontal','moving') for b in ('Top','Bottom') for c in ('Angle','Ratio','Count')])
df.to_csv('out/measurements.csv',index=False)
ref=pd.read_csv(zipfile.ZipFile('input/pol.zip').open('frames.csv'))
assert (df[['index0','method']]==ref[['index0','method']]).all().all()
print('area matches',sum(df.area==ref.area),len(df),'max delta',abs(df.area-ref.area).max())
print('axis matches',sum(abs(df.major-ref.major)<1e-7),sum(abs(df.minor-ref.minor)<1e-7))
print(df.query("method=='A2' and index0==773").area)
