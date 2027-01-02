"""Retrospective comparison of event definitions, not an inference of radar time."""
from pathlib import Path
import numpy as np, pandas as pd,zipfile
dest=Path(__file__).resolve().parent
root=dest.parent
def save(t,n):
    t.to_csv(dest/(n+'.csv'),index=False,float_format='%.8f')
FPS=30000/1001
d=pd.read_csv(root/('v12/out/measurements.csv' if (root/'v12/out/measurements.csv').exists() else 'out/measurements.csv'))
# Match the four episode reference plateaus in 11. Use a five-frame running median, and require five consecutive frames beyond threshold.
windows=[(689,709,730,750),(784,804,834,854),(834,854,949,969),(949,969,1000,1020)]
def episodes(angle):
    z=pd.Series(angle).rolling(5,center=True,min_periods=1).median().to_numpy()
    ans=[]
    for a,b,c,h in windows:
        y0,y1=np.median(angle[a:b+1]),np.median(angle[c:h+1])
        # extension into the reference window allows a sustained crossing at 90%
        x=(z[b+1:h+1]-y0)/(y1-y0)
        ans.append([b+1+np.flatnonzero(np.convolve((x>=k).astype(int),np.ones(5),'valid')==5)[0] for k in [.10,.25,.50,.90]])
    return np.array(ans)
data=[]
for m,g in d.groupby('method'):
    q=np.interp(np.arange(1031),g.index0,np.unwrap(g.angle.to_numpy(),period=180))
    data.extend([[m,i+1,*r] for i,r in enumerate(episodes(q))])
E=pd.DataFrame(data,columns='method event p10 p25 p50 p90'.split())
save(E,'events')
print(E.groupby('event').agg({k:['min','median','max'] for k in ['p10','p25','p50','p90']}))
primary=E[E.method=='60']
events=primary.p10.to_numpy()
print('primary',primary.to_string(index=False))
# Reconstruction arithmetic mirrors HeraldOTSS's PRI3 replay, including the original pi approximation and nominal 30 Hz for speed.
z=zipfile.ZipFile(root/'input/tim.zip')
r=pd.read_csv(z.open('reference.csv'))
f=r.frame.to_numpy()-1
mid=(f[1:]+f[:-1])/2
rad=3.14159/180
def unit(a):return np.stack([np.sin(a*rad),np.cos(a*rad)],axis=-1)
def cross(a,b):return a[...,0]*b[...,1]-a[...,1]*b[...,0]
def dot(a,b):return (a*b).sum(-1)
B=unit(r.bearing_deg.to_numpy())*np.cos(r.elevation_deg.to_numpy()[:,None]*rad)
obs=r[['jet_x_nm','jet_y_nm']].values
air=obs+f[:,None]/108000*120*unit(-35)
def zero(u):
    neg=(u[:,:-1]>=0)&(u[:,1:]<0)
    ix=np.arange(len(u))
    k=neg.shape[1]-1-np.argmax(neg[:,::-1],axis=1)
    with np.errstate(divide='ignore',invalid='ignore'):
        j=mid[k]+10*u[ix,k]/(u[ix,k]-u[ix,k+1])
    return np.where((u[:,0]>0)&(u[:,-1]<0)&neg.any(axis=1),j,np.nan),np.sum(np.diff(np.sign(u),axis=1)!=0,axis=1)
def stats(s,w,v,h,grid=False):
    u=unit(w);a=unit(h)
    jet=air-v[:,None,None]*f[None,:,None]/108000*u[:,None,:]
    den=cross(B[None],a[:,None,:])
    rng=cross(s[:,None,None]*B[0]-jet,a[:,None,:])/den
    if grid:rng=r.grid_nm.to_numpy()[None,:]
    xyz=jet+rng[:,:,None]*B
    vel=np.diff(xyz,axis=1)*10800
    ax=dot(vel,a[:,None,:]);wind=dot(vel,u[:,None,:])
    turn,count=zero(ax)
    av=vel+v[:,None,None]*u[:,None,:]
    ua=dot(av,u[:,None,:])
    airturn,_=zero(ua)
    speed=np.linalg.norm(av,axis=-1)
    return pd.DataFrame(dict(start_nm=s,from_deg=w,wind_kt=v,axis_deg=h,valid=(rng.min(1)>0)&(den.min(1)*den.max(1)>0),upwind=wind[:,0]>0,peak_ground_kt=np.linalg.norm(vel,axis=-1).max(1),closure_pct=100*(1-rng[:,-1]/s),changes=count,turn=turn,min_ground_at=mid[np.linalg.norm(vel,axis=-1).argmin(1)],min_air_at=mid[speed.argmin(1)],min_air_kt=speed.min(1),air_upwind_zero=airturn))
series=[]
for params in ([8,-35,120,-20],[8,-35,120,-20],[7.5,-35,120,-31.682436651718525]):
    series.append(stats(*(np.array([p]) for p in params),grid=not series))
a=pd.concat(series,ignore_index=True);a['path']=['PRI3 grid','PRI3','adjusted']
for i,frame in enumerate(events):a['lead_to_step'+str(i+1)+'_s']=(frame-a.turn)/FPS
save(a,'anchors')
print(a.round(3).to_string(index=False))
assert abs(a.turn[1]-770)<1 and abs(a.turn[2]-768.695)<.01
# Factorial grid. This is a coverage study, never a prior probability over aircraft.
grid=np.array(np.meshgrid(np.arange(6,10.01,.25),np.arange(-45,-24,2),np.arange(90,151,15),np.arange(-36,1),indexing='ij')).reshape(4,-1)
g=pd.concat([stats(*q) for q in np.array_split(grid,40,axis=1)],ignore_index=True)
g.to_csv(dest/'grid.csv.gz',compression={'method':'gzip','mtime':0},index=False,float_format='%.7f')
base=g.valid & g.upwind
near=base&g.start_nm.between(6,8)&g.closure_pct.between(10,20)
cases={'positive and upwind':base,'6-8 NM, 10-20% closure':near,'same, 120 kt':near&(g.wind_kt==120),'same, 120 kt from -35':near&(g.wind_kt==120)&(g.from_deg==-35),'same, one crossing':near&(g.changes==1),'same, peak <= 600 kt':near&(g.peak_ground_kt<=600),'same, peak <= 450 kt':near&(g.peak_ground_kt<=450)}
summ=[]
for label,mask in cases.items():
    sub=g[mask];t=sub.turn.values
    for pct in ['p10','p25','p50']:
        ev=primary[pct].to_numpy()
        gap=(ev[2]-t)/FPS
        row=dict(group=label,endpoint=pct,n=len(sub),reversing=int(np.isfinite(t).sum()),before_first=int(sum(t<ev[0])),before_main=int(sum(gap>0)),median_lead=np.nanmedian(gap),lead05=np.nanquantile(gap,.05),lead95=np.nanquantile(gap,.95))
        for width in [.5,1,2,4]:
            row['main_0to'+str(width)+'s']=int(sum((gap>=0)&(gap<=width)))
            row['any_0to'+str(width)+'s']=int((((ev[None,:]-t[:,None])>=0)&((ev[None,:]-t[:,None])<=width*FPS)).any(axis=1).sum())
            row['first_plusminus'+str(width)+'s']=int(sum(abs(ev[0]-t)<=width*FPS))
        row['ground_first_1s_and_air_min_in_main']=int(sum((abs(ev[0]-t)<=FPS)&sub.min_air_at.between(ev[2],primary.p90.iloc[2])))
        summ.append(row)
S=pd.DataFrame(summ);save(S,'coverage')
print(S.query("endpoint=='p10'").round(3).to_string(index=False))
# Illustrate selection effects by shifting whole 4-event pattern within fixed bounds; no wraparound.
# Shifts are possible placements only. No credible uniform-time distribution exists for an actual aircraft.
pl=[]
for lo,hi in [(0,1030),(372,1030),(600,1030)]:
    for pct in ['p10','p25','p50']:
        ev=primary[pct].to_numpy()
        shift=np.arange(lo-ev[0],hi-primary.p90.iloc[-1]+1)
        for tol in [.5,1,2,4]:
            gap=(ev[None,:]+shift[:,None]-a.turn[0])/FPS
            hit=(gap>=0)&(gap<=tol)
            pl.append([lo,hi,pct,tol,len(shift),hit[:,2].sum(),hit.any(axis=1).sum(),(np.abs(gap[:,0])<=tol).sum(),(np.abs(gap)<=tol).any(axis=1).sum()])
P=pd.DataFrame(pl,columns='start end endpoint seconds placements main_after any_after first_either any_either'.split())
save(P,'placement')
print(P.query("endpoint=='p10'").to_string(index=False))
