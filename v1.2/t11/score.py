"""Evaluate saved predictions without supplying target inputs to forward model."""
from forward import pred,variants
import numpy as np, pandas as pd
from pathlib import Path
p=Path('../v12/out/measurements.csv')
if not p.exists():p=Path('../out/measurements.csv')
t=pd.read_csv(p)
def axis(x):return (x+90)%180-90
def unwrap(x):return np.rad2deg(np.unwrap(2*np.deg2rad(x)))/2
def med(q,a,b):return np.median(q[a:b+1])
def delta(q,a,b,c,d):return med(q,c,d)-med(q,a,b)
def stats(x):
    s=med(x,0,29)
    total=med(x,1001,1030)-s
    sm=pd.Series(x).rolling(5,center=True,min_periods=1).median().to_numpy()
    def cross(t):
        k=np.flatnonzero((sm-s)/total>=t) if total<-10 else []
        return int(k[0]) if len(k) else np.nan
    # Compare trajectories by paired changes. No fitted absolute offset.
    return dict(early=delta(x,0,29,570,599),total=total,p10=cross(.1),p50=cross(.5),p90=cross(.9),
                peak_center=np.argmin(sm[15:]-sm[:-15])+7.5,peak15=np.min(sm[15:]-sm[:-15]))
def difs(x,obs):
    # Common reference interval on both sides for relative-change metrics only.
    err=(x-med(x,0,29))-(obs-med(obs,0,29))
    return dict(rel_mae=np.mean(abs(err)),late_rel_mae=np.mean(abs(err[600:])),max_rel=np.max(abs(err)),
                step30_mae=np.mean(abs(np.diff(x[::30])-np.diff(obs[::30]))),
                step30_late=np.mean(abs(np.diff(x[600::30])-np.diff(obs[600::30]))))
d={}
for m,g in t.groupby('method'):
    # Do not score the mixed video frame 371. For median/peak timing interpolate only this gap.
    d[str(m)]=np.interp(np.arange(1031),g.index0,unwrap(g.angle.to_numpy()))
obs=d['60']
frame=np.arange(len(obs))
skip=frame!=371
def compare(x):
    q=difs(x,obs)
    err=(x-med(x,0,29))-(obs-med(obs,0,29))
    q['rel_mae']=np.mean(abs(err[skip]))
    q['max_rel']=np.max(abs(err[skip]))
    return {**stats(x),**q}
s=pd.DataFrame([dict(method='measured_'+k,**stats(x)) for k,x in d.items()]+
               [dict(method=k,**compare(pred[k].to_numpy())) for k in ['pred_change','world_level','fixed_screen','inverted','reset_0.5','reset_1.0','reset_1.5','reset_2.0','hud_0','hud_15','hud_30']])
s.to_csv('orientation.csv',index=False,float_format='%.6f')
print(s.round(2).to_string(index=False))
variants_table=pd.DataFrame([dict(pitch0=a,elevation=b,halfwidth_frames=c,**compare(x)) for (a,b,c),x in variants()])
variants_table.to_csv('sensitivity.csv',index=False,float_format='%.6f')
print(variants_table.agg(['min','median','max']).round(2).to_string())
rows=[]
for col in ['radial_axis','perpendicular_axis']:
    e=axis(pred[col].to_numpy()-obs)
    rows.append(dict(hypothesis=col,mae_deg=np.mean(abs(e[skip])),mae_late_deg=np.mean(abs(e[600:])),
                     first30_signed_deg=med(e,0,29),last30_signed_deg=med(e,1001,1030)))
a=pd.DataFrame(rows)
a.to_csv('absolute.csv',index=False,float_format='%.6f')
print(a.round(2))
effects=[]
for name,x in [('pred_change',pred.pred_change.to_numpy()),('observed',obs)]:
    for a,b,c,z in [(689,709,730,750),(784,804,834,854),(834,854,949,969),(949,969,1000,1020)]:
        effects.append([name,a,b,c,z,delta(x,a,b,c,z)])
e=pd.DataFrame(effects,columns='method start1 end1 start2 end2 degrees'.split())
e.to_csv('episodes.csv',index=False,float_format='%.6f')
print(e.round(2))
# Retrospective consistency bound, deliberately separate from forecast.
def lowerbound(x,q):
    # Require a constant instrument basis offset alpha for roll/nod plus free yaw.
    # Smallest magnitude of the out-of-plane angle at each time, given a
    # roll-plane error delta, is asin(sin(off_axis) * abs(sin(delta))).
    vals=[]
    grid=np.arange(-90,90,.05)
    sine=np.sin(np.deg2rad(pred.off_axis.to_numpy()[skip]))
    resid=axis((x-pred.radial_axis.to_numpy())[skip])
    for tolerance in (0,2,5,10):
        scores=[]
        for block in np.array_split(grid,18):
            delta=np.maximum(0,abs(axis(resid[None,:]-block[:,None]))-tolerance)
            scores.extend((np.sin(np.deg2rad(delta))*sine[None,:]).max(axis=1))
        k=np.argmin(scores)
        mismatch=axis(resid-grid[k])
        req=np.rad2deg(np.arcsin(np.sin(np.deg2rad(np.maximum(abs(mismatch)-tolerance,0)))*sine))
        vals.append([q,tolerance,grid[k],np.max(req),np.argmax(req),np.sum(req>1.5)])
    return vals
u=pd.DataFrame(lowerbound(obs,'raw')+lowerbound(pd.Series(obs).rolling(5,center=True,min_periods=1).median().to_numpy(),'median5'),columns=['measure','tolerance','best_alpha','minimax_yaw','idx_in_valid','above1p5'])
u['worst_frame']=frame[skip][u.pop('idx_in_valid')]
u.to_csv('bound.csv',index=False,float_format='%.6f')
print(u.round(3).to_string(index=False))
