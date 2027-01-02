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
data=pd.read_csv('out/measurements.csv').query("method=='60'").set_index('index0')
def measure(mask):
 n,l,s,c=cv2.connectedComponentsWithStats(mask.astype('uint8'))
 k=1+s[1:,4].argmax()
 p=np.argwhere(l==k)
 b,a=4*np.sqrt(np.linalg.eigvalsh(np.cov(p.T,bias=True)))
 return [len(p),a,b,a/b]
ix=np.r_[700:760,971:1031]
def change(arr):
 a,b=np.split(np.array(arr),2)
 return 100*(np.median(b,axis=0)/np.median(a,axis=0)-1)
q=data.loc[ix,['area','major','minor']].copy()
q['aspect']=q.major/q.minor
real=change(q)
print('observed',real)
for j,(_,row) in enumerate(pars.iterrows()):
 kernels=list(o.pupil(row))
 for path in ['PRI3','jet24.7','adjusted']:
  x=tracks[path]
  for mode in ['replay','fixed_angle']:
   r=row.copy()
   values=[]
   for i in ix:
    r.log_gain=row.log_gain+2*np.log10(x[840]/x[i])
    img=o.image(r,kernels,0 if mode=='fixed_angle' else angles[i]-angles.loc[830:855].median(),0)
    cx,cy,_=region(img<15)
    d=np.hypot(o.xx+24-cx,o.yy+24-cy)
    t=.4*np.median(img[(d>=13)&(d<=17)])+.6*np.percentile(img[d<7],5)
    values.append(measure((img<t)&(d<17)))
   out.append([mode,path,j,*change(values)])
a=pd.DataFrame(out,columns='mode path setting area major minor aspect'.split())
a.to_csv('out/joint.csv',index=False)
print(a.groupby(['mode','path'])[['area','major','minor','aspect']].agg(['min','median','max']).round(2).to_string())
print('directions',a.assign(ok=(a.major<0)&(a.minor>0)).groupby(['mode','path']).ok.sum())
