import numpy as np
from scipy.linalg import solveh_banded
from pathlib import Path
wd=Path('../b/west')
K=wd/'Studies/Katana/results'
def table(p):return np.genfromtxt(p,delimiter=',',names=True)
H=table(K/'display.csv')
L=table(K/'local_motion.csv')
b,z=H['bank_deg'],H['azimuth_deg']
def additive(pitch):
 return -b-np.degrees(np.arctan(np.tan(np.radians(pitch))*np.sin(np.radians(z))))
add=additive(3.6/np.cos(np.radians(b)))
print('additive max difference',max(abs(add-L['additive_deg'])))
proj=L['projected_deg']
m=np.loadtxt(wd/'Claims/data/matches.csv',delimiter=',',skiprows=1)
def align(angles,m=m,xy=False):
 r=np.exp(-1j*np.radians(angles[::5]))
 n=len(r)
 rows=m[m[:,1]<5*n]
 i,j=(rows[:,:2].astype(int)//5).T
 def p(k):return (rows[:,k]-317.5)+1j*(rows[:,k+1]-241.5)
 delta=p(2)*r[i]-p(4)*r[j]
 w=np.ones(len(i))
 def count(ix,a):return np.bincount(ix,a,minlength=n)
 for _ in range(60):
  band=np.zeros((4,n));band[0]=count(i,w)+count(j,w)
  for gap in [1,2,3]:band[gap]=-count(i,w*(j-i==gap))
  rhs=np.array([count(j,w*x)-count(i,w*x) for x in [delta.real,delta.imag]]).T
  out=solveh_banded(band[:,1:],rhs[1:],lower=True)
  t=np.r_[0,out[:,0]+1j*out[:,1]]
  nw=1/np.sqrt(1+abs(t[j]-t[i]-delta)**2/2.25)
  if max(abs(nw-w))<1e-9:break
  w=nw
 return t if xy else t.imag*.35/428

if __name__=='__main__':
 np.savetxt('drops.csv',np.c_[np.arange(207)*5,align(add),align(proj)],delimiter=',',header='frame,additive,projected')
