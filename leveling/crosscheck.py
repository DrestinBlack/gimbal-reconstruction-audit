"""Nonoverlapping two-frame displacements from the earlier cloud jolt study."""
from pathlib import Path
import sys, numpy as np, pandas as pd
root=Path(__file__).resolve().parent
s=pd.read_csv(sys.argv[1])
a=pd.read_csv(sys.argv[2])
assert np.array_equal(s.frame,np.arange(2,1031))
assert np.array_equal(a.frame,np.arange(0,1031,10))
m=s.frame.to_numpy()-1
b=np.deg2rad(np.interp(m,a.frame,a.bank_deg))
z=np.deg2rad(np.interp(m,a.frame,a.az_display_deg))
p=np.deg2rad(3.6)/np.cos(b)
e=np.deg2rad(-2)
from numpy import sin,cos
r=-sin(b)*cos(z)+sin(p)*cos(b)*sin(z)
u=sin(b)*sin(e)*sin(z)+sin(p)*cos(b)*sin(e)*cos(z)+cos(p)*cos(b)*cos(e)
bad=s.correlation.to_numpy()<.75
assert list(m[bad])==[371,372]
v=(s.dx-1j*s.dy).to_numpy()*.35/426
rows=[]
for rule,roll in [('additive',b-np.arctan(np.tan(p)*sin(z))),('projection',np.arctan2(-r,u))]:
 for mode in ['interpolate','zero','unfiltered']:
    w=v.copy()
    if mode=='interpolate':w[bad]=np.interp(m[bad],m[~bad],v[~bad])
    if mode=='zero': w[bad]=0
    for start in [0,1]:
        path=np.r_[0,np.cumsum((w*np.exp(1j*roll))[start::2])]
        chord=path*np.conj(path[-1])/abs(path[-1])
        rows.append([rule,mode,start,start+2*(len(path)-1),path.real[-1],path.imag[-1],max(abs(chord.imag))])
df=pd.DataFrame(rows,columns='rule switch start end sweep drop bow'.split())
print(df.to_string(index=False))
df.to_csv(root/'crosscheck.csv',index=False,float_format='%.9f')
