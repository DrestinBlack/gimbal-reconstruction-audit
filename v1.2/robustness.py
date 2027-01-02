import numpy as np,pandas as pd,cv2
from zipfile import ZipFile
from pathlib import Path
d=pd.read_csv('out/measurements.csv')
raw=np.load('raw.npy',mmap_mode='r')
ref=pd.read_csv(ZipFile('input/pol.zip').open('frames.csv'))
rows=[]
def orient(p):
 x,y=(p-p.mean(0)).T
 moment=np.sum((x+1j*y)**2)
 return moment/abs(moment)
for fr in [*range(30),*range(341,371),*range(372,402),*range(570,600)]:
 im=raw[fr,202:278,272:368]
 for a in ref[ref.index0==fr].itertuples():
  Y,X=np.ogrid[:76,:96]
  r=ref[(ref.index0==fr)&(ref.method=='mid')].iloc[0]
  mask=(im>a.threshold if fr<371 else im<a.threshold)&((X-r.cx)**2+(Y-r.cy)**2<17**2)
  _,l,s,_=cv2.connectedComponentsWithStats(mask.astype('uint8'))
  q=np.argwhere(l==1+s[1:,4].argmax())[:,::-1]+[272,202]
  assert len(q)==a.area
  for kind,cuts in [('row',range(234,243)),('y',range(-3,4)),('x',range(-3,4))]:
   for cut in cuts:
    v=q[:,int(kind!='x')]
    use=v<(cut if kind=='row' else v.mean()+cut)
    if min(use.sum(),(~use).sum())<5:continue
    rows.append([fr,a.method,kind,cut,orient(q[use]),orient(q[~use])])
v=pd.DataFrame(rows,columns=['frame','method','split','cut','one','two'])
g=v.groupby(['method','split','cut'])
results=[]
for start,stop in [(0,599),(0,370),(372,599)]:
 for key,s in g:
  first=s[s.frame.between(start,start+29)];last=s[s.frame.between(stop-29,stop)]
  if len(first)!=30 or len(last)!=30:continue
  changes=[np.degrees(np.angle(last[c].mean()/first[c].mean()))/2 for c in ['one','two']]
  results.append([*key,start,stop,*changes])
a=pd.DataFrame(results,columns='method split cut start end firstChange secondChange'.split())
a.to_csv('out/cuts.csv',index=False)
print(a.query("method=='60' and start==0 and end==599").round(2).to_string(index=False))
for s in ['row','x','y']:
 t=a.query('split==@s and start==0 and end==599')
 print(s,len(t),(t.firstChange*t.secondChange<0).sum())
for start,stop in [(0,599),(0,370),(372,599),(700,1030)]:
 n=60 if start==700 else 30
 t=d.copy();t['aspect']=t.major/t.minor
 ratio=t[t.index0.between(stop-n+1,stop)].groupby('method').aspect.median()/t[t.index0.between(start,start+n-1)].groupby('method').aspect.median()
 print('ratio',start,stop,((ratio-1)*100).round(2).to_dict())
# Compare non-overlapping windows centered at the nearest two returns, within modes only.
r=pd.read_csv(ZipFile('input/pol.zip').open('tracks.csv'))
rows=[]
for path in ['PRI3','adjusted','jet24.7','line8.0','jet20.0','jet34024.7']:
 for i,j in [(0,370),(372,1030)]:
  x=r[path].values
  for f in range(i+15,j-104,30):
   k=np.arange(f+90,j-14)
   h=k[np.argmin(abs(x[k]-x[f]))]
   if abs(x[h]-x[f])>.001:continue
   def med(k):return d[d.index0.between(k-15,k+15)].groupby('method')[['area','major','minor']].median()
   for m,w in ((med(h)/med(f)-1)*100).iterrows():rows.append([path,f,h,x[f],x[h],m,*w])
v=pd.DataFrame(rows,columns='path first second range1 range2 method area major minor'.split())
v.to_csv('out/returns.csv',index=False)
print(v.groupby(['path','first','second']).area.agg(['min','median','max']).round(2).to_string())
