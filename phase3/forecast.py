"""Can horizontal bearings predict later bearings? Three parameters per family."""
import numpy as np,pandas as pd
from scipy.optimize import least_squares
g=np.loadtxt('../geometry.csv',delimiter=',',skiprows=1)
o=g[:,1:3];t=np.arange(104)/3;D=np.pi/180
a=np.arctan2(g[:,4],g[:,5])
def unit(h):return np.stack([np.sin(h),np.cos(h)],axis=-1)
def bearing(params,kind):
    r,s,h=params
    if kind=='reverse':
        # -20 degree straight line. Third parameter is stop time in seconds.
        offset=(s/3600*(t-.5*t*t/h))[:,None]*unit(-20*D)
    else:offset=(s/3600*t)[:,None]*unit(h*D)
    d=r*unit(a[0])+offset-o
    return np.arctan2(d[:,0],d[:,1])
rows=[]
for end in [64,74,84]:
 for model,lo,hi in [('far',[20,150,-130],[50,650,30]),('near',[6,150,-130],[10,650,30]),('reverse',[6,150,17],[10,650,32])]:
    err=lambda p:(bearing(p,model)-a)/D
    fits=[least_squares(lambda p:err(p)[:end],np.array(lo)+(np.array(hi)-lo)*k,bounds=(lo,hi),max_nfev=1500) for k in [.15,.5,.85]]
    best=min(fits,key=lambda x:x.cost)
    v=err(best.x)
    rows.append([end,model,*best.x,np.mean(v[:end]**2)**.5,np.mean(v[end:]**2)**.5,best.success])
df=pd.DataFrame(rows,columns='train_count family nm knots heading_or_stop train_RMS future_RMS converged'.split())
df.to_csv('forecast.csv',index=False)
print(df.to_string(index=False))
