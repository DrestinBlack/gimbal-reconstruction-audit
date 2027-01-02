from zipfile import ZipFile
import pandas as pd,numpy as np,cv2
import optics as o
z=ZipFile('input/tim.zip')
pars=pd.read_csv(z.open('parameters.csv')).query('extended==0')
angles=pd.read_csv('out/measurements.csv').query("method=='60'").set_index('index0').angle
obs=pd.read_csv('out/measurements.csv').query("method=='60'").set_index('index0').area
tracks=pd.read_csv(ZipFile('input/pol.zip').open('tracks.csv'))
ref=pd.read_csv(z.open('series.csv'))
out=[]
def region(a):
 n,L,S,C=cv2.connectedComponentsWithStats(a.astype(np.uint8))
 k=1+S[1:,4].argmax()
 return *C[k],S[k,4]
for j,(_,row) in enumerate(pars.iterrows()):
 kernels=list(o.pupil(row))
 for path in ['PRI3','jet24.7','adjusted']:
  x=tracks[path]
  for mode in ['replay','fixed_angle','fixed_gain']:
   r=row.copy()
   values=[]
   for i in range(372,1031,5):
    r.log_gain=row.log_gain+(0 if mode=='fixed_gain' else 2*np.log10(x[840]/x[i]))
    img=o.image(r,kernels,0 if mode=='fixed_angle' else angles[i]-angles.loc[830:855].median(),0)
    cx,cy,_=region(img<15)
    d=np.hypot(o.xx+24-cx,o.yy+24-cy)
    t=.4*np.median(img[(d>=13)&(d<=17)])+.6*np.percentile(img[d<7],5)
    values.append(region((img<t)&(d<17))[2])
   y=np.interp(tracks.index0,range(372,1031,5),values)
   y*=obs.loc[372:431].median()/np.median(y[372:432])
   for i in range(432,1017,30):
    out.append([mode,path,'point'+str(j),i,obs.loc[i:i+29].median(),np.median(y[i:i+30])])
a=pd.DataFrame(out,columns='mode path model index0 observed predicted'.split())
a.to_csv('out/optics.csv',index=False)
v=a.query("mode=='replay'").merge(ref.query('start==372'),on=['path','model','index0'])
print(len(v),abs(v.predicted_x-v.predicted_y).max(),abs(v.observed_x-v.observed_y).max())
a['err']=100*abs(a.predicted/a.observed-1)
for start,end in [(432,1030),(432,911),(912,1030)]:
 k=a[a.index0.between(start,end)].groupby(['mode','model','path']).err.mean().unstack()
 print(start,end,k.groupby(level=0).median(),(k.PRI3<k['jet24.7']).groupby(level=0).sum())
