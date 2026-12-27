"""Fit straight motion to the modeled horizontal bearings, then impose a near line on those generated directions."""
import numpy as np, pandas as pd
from scipy.optimize import least_squares
g=np.loadtxt('../geometry.csv',delimiter=',',skiprows=1)
o=g[:,1:3]
t=np.arange(104)/3
D=np.pi/180
def unit(a):return np.stack([np.sin(a),np.cos(a)],axis=-1)
def az(x):return np.arctan2(x[:,0],x[:,1])
a=az(g[:,4:6])
def ray(par):
    r,s,h=par
    return unit(a[0])*r+t[:,None]/3600*unit(h*D)*s-o
# This synthetic construction uses the full record. See forecast.py for temporal splits.
result=least_squares(lambda p: (az(ray(p))-a)/D,[30,450,-50],
                     bounds=([20,150,-130],[50,650,30]),ftol=1e-13,xtol=1e-13,gtol=1e-13)
if not result.success:
    raise RuntimeError(result.message)
fit=result.x
err=(az(ray(fit))-a)/D
row=[len(g),*fit,np.mean(err*err)**.5,max(abs(err))]
print(row)
pd.DataFrame([row],columns='train_n horizontal_nm speed_kt heading_deg train_rms_deg max_abs_deg'.split()).to_csv('fit.csv',index=False)
# Exact horizontal projection and a bounded range-grid analogue, both using synthetic bearings
true=ray(fit)
direction=unit(az(true))
depression=np.arctan2(fit[0]*np.tan(2*D),np.linalg.norm(true,axis=1))
elevation=np.deg2rad(np.linspace(-2,-1.95,104,endpoint=False))
lines=direction*np.cos(elevation[:,None])
def grid(lines):
    d=[8.]
    for i in range(1,104):
        j=np.arange(d[-1]-.05,d[-1]+.05,.0001)
        delta=o[i]+j[:,None]*lines[i]-(o[i-1]+d[-1]*lines[i-1])
        cost=np.abs(np.arctan(delta[:,0]/delta[:,1])/D+20)
        d.append(j[cost.argmin()])
    return np.array(d)
ref=grid(g[:,4:6])
print('ref grid max difference',max(abs(ref-g[:,9])))
assert np.max(np.abs(ref-g[:,9]))<.001
d=grid(lines)
path=o+lines*d[:,None]
report=pd.DataFrame(dict(frame=g[:,0]-1,seconds=t,true_x=(true+o)[:,0],true_y=(true+o)[:,1],near_x=path[:,0],near_y=path[:,1],near_slant=d,progress=(path-path[0])@unit(-20*D),bearing=az(true)/D,reference=a/D,true_depression=depression/D,assumed_depression=-elevation/D))
report.to_csv('example.csv',index=False,float_format='%.9f')
u=report.progress.to_numpy()
print('peak',u.argmax(),u.max(),'speeds',u[9]*1200,(u[-1]-u[-10])*1200,'end',d[-1],'elevation mismatch',max(abs(depression+elevation))/D)
sensitivity=[]
for h in [-35,-30,-25,-20,-15,-10,-5]:
    n=unit((h+90)*D)
    for r in [6,8,10,15,20,25,30,35,40,45,50]:
        sl=((r*lines[0]-o)@n)/(lines@n)
        u=(o+sl[:,None]*lines-r*lines[0])@unit(h*D)
        sensitivity.append([h,r,u[9]*1200,(u[-1]-u[-10])*1200,sl[-1],np.max(abs(np.diff(sl)))])
pd.DataFrame(sensitivity,columns='heading initial first_kt last_kt final maxstep'.split()).to_csv('line_sensitivity.csv',index=False)
