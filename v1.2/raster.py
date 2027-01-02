import cv2,numpy as np,pandas as pd
from zipfile import ZipFile
raw=np.load('raw.npy',mmap_mode='r')
d=pd.read_csv(ZipFile('input/pol.zip').open('frames.csv')).query("method=='60'").set_index('index0')
yy,xx=np.indices((76,96))
def region(b):
 n,l,s,c=cv2.connectedComponentsWithStats(b.astype('uint8'))
 k=1+s[1:,4].argmax()
 return c[k],np.argwhere(l==k)
def shape(a):
 (x,y),_=region(a<15)
 r=np.hypot(xx-x,yy-y)
 t=.4*np.median(a[(r>=13)&(r<=17)])+.6*np.percentile(a[r<7],5)
 c,q=region((a<t)&(r<17))
 b,l=4*np.sqrt(np.linalg.eigvalsh(np.cov(q.T,bias=True)))
 return [len(q),l,b,l/b]
out=[]
for i in range(700,760):
 j=i+271
 a=raw[i,202:278,272:368].astype('f')
 orig=shape(a)
 assert orig[0]==d.area[i]
 for name,interp in [('linear',1),('cubic',2),('nearest',0)]:
  for shift in [False,True]:
   src=d.loc[i,['cx','cy']].to_numpy(float)
   M=cv2.getRotationMatrix2D(tuple(src),d.angle[i]-d.angle[j],1.)
   if shift:M[:,2]+=d.loc[j,['cx','cy']].to_numpy(float)-src
   v=cv2.warpAffine(a,M,(96,76),flags=interp,borderMode=cv2.BORDER_REFLECT)
   out.append([i,j,name,shift,*orig,*shape(v)])
p=pd.DataFrame(out,columns='i j kernel shift area major minor aspect area2 major2 minor2 aspect2'.split())
p.to_csv('out/raster.csv',index=False)
for key,z in p.groupby(['kernel','shift']):
 x=z.iloc[:,4:].median().values
 print(key,np.round(100*(x[4:]/x[:4]-1),3))
