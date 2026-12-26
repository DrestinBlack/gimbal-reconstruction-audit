"""Stress test a fixed ground line, in NM, seconds, degrees. No calibrated probability inference."""
import numpy as np, pandas as pd
from pathlib import Path
rng=np.random.default_rng(7226)
g=np.loadtxt('../geometry.csv',delimiter=',',skiprows=1)
obs=g[:,1:3]
t=np.arange(104)/3
D=np.pi/180
def vec(h):
    return np.stack((np.sin(h),np.cos(h)),axis=-1)
def cross(a,b):return a[...,0]*b[...,1]-a[...,1]*b[...,0]
def recover(rays,observer,R):
    direction=vec(-20*D)
    start=observer[:,0]+R[:,None]*rays[:,0]
    scale=cross(start[:,None]-observer,direction)/cross(rays,direction)
    u=((observer+scale[:,:,None]*rays-start[:,None])*direction).sum(-1)
    # Positive progress across first three seconds and negative across final three
    reversal=((u[:,9]-u[:,0])*1200>50)&((u[:,-1]-u[:,-10])*1200< -50)
    valid=(scale.min(1)>0)&(scale.max(1)<100)&(np.abs(np.diff(scale,axis=1)).max(1)<.05)
    return reversal,valid,scale,u
# Reproduce reference geometry before applying new test.
ref=g[:,4:6]/np.linalg.norm(g[:,4:6],axis=1)[:,None]
r,v,d,u=recover(ref[None],obs[None],np.array([8*np.cos(2*D)]))
print('8 NM reference flag, valid, maximum horizontal range discrepancy',r,v,max(abs(d[0]-g[:,7]*np.linalg.norm(g[:,4:6],axis=1))))
assert r[0] and v[0] and max(abs(d[0]-g[:,7]*np.linalg.norm(g[:,4:6],axis=1)))<1e-4
def generate(n):
    family=np.arange(n)%4
    R=rng.uniform(20,50,n)
    near=family>=2
    R[near]=rng.uniform(6,10,near.sum())
    h=rng.uniform(-90,-15,n)*D
    speed=rng.uniform(180,600,n)
    omega=rng.uniform(-.9,.9,n)*D
    angle=rng.uniform(-55,-52,n)*D
    start=vec(angle)*R[:,None]
    turn=np.where(family==2,omega,0)[:,None]*t
    dist=speed[:,None]*t/3600*np.sinc(turn/(2*np.pi))
    target=start[:,None]+dist[:,:,None]*vec(h[:,None]+turn/2)
    # Deliberate close reversals on the assumed line, with varying turn times.
    rev=family==3
    stop=rng.uniform(20,29,rev.sum())[:,None]
    travel=rng.uniform(250,450,rev.sum())[:,None]*(t-t**2/(2*stop))/3600
    target[rev]=start[rev,None]+travel[:,:,None]*vec(-20*D)
    observer=obs[None]*rng.uniform(.98,1.02,(n,1,1))
    delta=target-observer
    bearings=np.arctan2(delta[:,:,0],delta[:,:,1])
    height=-R[:,None]*np.tan(2*D)-(family[:,None]==1)*rng.uniform(500,2000,(n,1))/6076.12*t/t[-1]
    el=np.arctan2(height,np.linalg.norm(delta,axis=2))
    errors=rng.normal(0,.005,bearings.shape)+rng.uniform(-.05,.05,(n,1))*(t/t[-1])
    # Estimator receives only bearings, nominal observer and imposed initial distance.
    return bearings,errors,el,R,family
def score(bearings,errors,el,R):
    results={}
    for case,ang,o,start in [('8nm',bearings,obs,np.full(len(R),8.)),('8nm_noise',bearings+errors*D,obs,np.full(len(R),8.)),('known_start',bearings,obs,R)]:
        flag,valid,scale,u=recover(vec(ang),o[None],start)
        results[case+'_valid']=valid
        results[case+'_flag']=flag&valid
        results[case+'_closure']=valid&flag&(scale[:,-1]/start>.84)&(scale[:,-1]/start<.9)
    results['sweep']=np.ptp(bearings,axis=1)/D
    results['elev']=np.ptp(el,axis=1)/D
    return pd.DataFrame(results)
chunks=[]
for k in range(100):
    b,e,el,R,y=generate(1000)
    df=score(b,e,el,R)
    df['family']=np.array(['far_level','far_descend','near_turn','near_reverse'])[y]
    df['split']='holdout' if k>=80 else 'development'
    df['angular_subset']=(df.sweep.between(2,5)&(df.elev<.5))
    chunks.append(df)
allcases=pd.concat(chunks)
summary=[]
for subset in ['all','angular_subset']:
    sub=allcases if subset=='all' else allcases[allcases.angular_subset]
    counts=sub.groupby(['split','family']).agg({**{c:'sum' for c in df if c.endswith(('_flag','_valid','_closure'))},'sweep':'size'}).rename(columns={'sweep':'count'})
    counts['subset']=subset
    summary.append(counts)
table=pd.concat(summary)
table.to_csv('geometry_summary.csv')
print(table.loc['holdout'].to_string())
