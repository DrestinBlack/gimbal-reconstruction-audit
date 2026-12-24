import numpy as np,cv2 as c
from scipy.ndimage import map_coordinates
c.setNumThreads(1)
a=np.load('raw.npy',mmap_mode='r')
rows=[]
for i in range(390,1021):
 x=a[i].astype('f')
 t=np.deg2rad(np.arange(-4,25,.1));r=np.r_[-78:-28,28:78];xx=317+r*np.cos(t[:,None]);yy=183+r*np.sin(t[:,None])
 scores=np.array([map_coordinates(x,[yy+j,xx],order=1).mean(1) for j in range(-4,5)])
 bank=np.rad2deg(t[scores.max(0).argmax()])
 def hp(x):return c.GaussianBlur(x,(5,5),1.1)-c.GaussianBlur(x,(19,19),4)
 X,Y=map(hp,[x,a[i+1].astype('f')])
 row=[i,bank,scores.max()]
 for y in (100,290,350):
  mat=c.matchTemplate(Y[y-60:y+60,120:490],X[y-30:y+30,195:415],c.TM_CCOEFF_NORMED)
  _,v,_,(j,k)=c.minMaxLoc(mat)
  def sub(s,i):
   if i==0 or i==len(s)-1:return 0
   l,m,r=s[i-1:i+2];return .5*(l-r)/(l+r-2*m+1e-9)
  row.extend([j-75+sub(mat[k],j),k-30+sub(mat[:,j],k),v])
 rows.append(row)
np.savetxt('gf.csv',rows,delimiter=',',header='frame,bank,score,'+','.join('dx%d,dy%d,ncc%d'%(j,j,j) for j in range(3)))
