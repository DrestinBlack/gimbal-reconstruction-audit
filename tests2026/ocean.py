import numpy as np,itertools
from scipy.ndimage import median_filter
d=np.pi/180
a=np.loadtxt('gf.csv',skiprows=1,delimiter=',')
f,b=a[:,:2].T;b=median_filter(b,11)*d
t=(f-f[0])*1001/30000
sample=np.arange(390,1021,30)
az,dep,rng=np.array([[44,45,46,47,48,49,49,49,49,50,50,51,52,52,53,54,54,55,56,57,58,58],[26,27,27,27,28,28,29,29,29,30,30,31,31,32,32,33,33,34,34,34,35,35],[4.4,4.3,4.2,4.2,4.2,4.1,4,4,3.9,3.9,3.8,3.8,3.7,3.7,3.6,3.6,3.6,3.5,3.5,3.4,3.4,3.4]])
A,E,L=[np.interp(f,sample,x) for x in (-az*d,dep*d,rng*1852)]
def unit(h):return np.c_[np.sin(h),np.cos(h)]
def dot(x,y):return (x*y).sum(1)
def solve(tas,pitch,we,wn,strip):
 V=tas*1852/3600
 yaw=np.r_[0,np.cumsum(-9.80665*np.tan(b[:-1])/V*np.diff(t))]
 h=yaw+A
 air=V*unit(yaw)
 rel=L[:,None]*np.cos(E[:,None])*unit(h)+np.cumsum(air,axis=0)*1001/30000
 # target horizontal velocity w.r.t air estimated only from HUD and nominal aircraft path
 vt=np.polyfit(t[::30],rel[::30],1)[0]
 sea=25000*.3048/np.sin(E)
 velocity=(air-vt)/L[:,None]-(air+np.array([we,wn])*1852/3600)/sea[:,None]
 pred=np.arctan2(-np.sin(E)*dot(velocity,unit(h)),dot(velocity,unit(h+np.pi/2)))/d
 P=pitch*d/np.cos(b)
 add=b-np.arctan(np.tan(P)*np.sin(A))
 proj=np.arctan2(np.sin(b)*np.cos(A)-np.cos(b)*np.sin(P)*np.sin(A),(np.sin(b)*np.sin(A)+np.cos(b)*np.sin(P)*np.cos(A))*np.sin(E)+np.cos(b)*np.cos(P)*np.cos(E))
 x,y,c=a[:,3+3*strip:6+3*strip].T
 raw=np.arctan2(y,x)/d
 valid=(c>.35)&(x>3)&(x<30)&(abs(y)<20)
 ids=np.arange(0,630,30)
 def group(x):return np.array([np.median(x[i:i+30][valid[i:i+30]]) for i in ids])
 m=np.array([group(z) for z in [raw,pred,raw-b/d,raw-add/d,raw-proj/d]])
 err=m[2:]-m[1]
 return m,np.sqrt(np.mean(err**2,axis=1)),np.std(err,axis=1),vt,valid.sum()
rows=[]
for args in itertools.product([360,370,380],[2,3.6,5],[-60,-30,0,30,60],[-60,-30,0,30,60],[0,1,2]):
 m,e,s,v,n=solve(*args)
 rows.append([*args,n,*v,*e,*s])
 if args[:4]==(370,3.6,0,0):
  print(args,n,v,e,s,m[:,0],m[:,-1])
  np.savetxt('sea%d.csv'%args[-1],np.c_[sample[:-1],m.T],delimiter=',',header='frame,raw,predicted,bank,additive,projected')
np.savetxt('ocean.csv',rows,delimiter=',',header='tas,pitch,east,north,strip,n,vte,vtn,bank,additive,projected,bank_shape,add_shape,proj_shape')
for i in [8,11]:
 x=np.array(rows)[:,i:i+3];print('wins',np.bincount(x.argmin(1),minlength=3),np.nanpercentile(x,[0,50,100],axis=0))
