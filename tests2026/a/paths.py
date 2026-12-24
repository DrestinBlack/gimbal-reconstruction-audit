import numpy as np,csv,json,itertools
from pathlib import Path
f,b,az,n,ias=np.loadtxt('Data',skiprows=1).T
rad=3.14159/180
def u(a):return np.stack([np.sin(a*rad),np.cos(a*rad)],axis=-1)
v=np.interp(ias,[238,239,240,241,242],[363,364,366,367,369])
h=np.r_[0,np.cumsum((1091*np.tan(b*rad)/v)[:-1]/3)]
los=u(-az[:5].mean()-.35*np.interp(f,f[np.isfinite(n)],n[np.isfinite(n)]))
still=np.vstack(([0,0],np.cumsum((u(h)*v[:,None])[1:]/10800,axis=0)))
time=(f-1)/30;ft=1852/.3048
data=np.genfromtxt('drops.csv',delimiter=',',names=True)[::2]
assert np.all(data['frame']==f-1)
def rms(x):return np.sqrt((x**2).mean(axis=-1))
