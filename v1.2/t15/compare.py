"""One geometry per row. Per-setting outputs keep all conditional observables together."""
from pathlib import Path
from zipfile import ZipFile
import sys
import numpy as np,pandas as pd,cv2
here=Path(__file__).resolve().parent
root=here.parent
sys.path[:0]=[str(root/'t12'),str(root)]
from cloud import basis,C,F
import optics as o
out=root/'v12/out' if (root/'v12/out').exists() else root/'out'
obs=pd.read_csv(out/'measurements.csv')
real=obs.query("method=='60'").set_index('index0')
def save(t,n):t.to_csv(here/(n+'.csv'),index=False,float_format='%.8f')
def rms(x):return np.sqrt(np.mean(np.square(x)))
def axis(a):return (a+90)%180-90
def change(a):return np.median(a[1001:1031])-np.median(a[:30])
def trend(a):return 100*(np.median(a[971:1031])/np.median(a[700:760])-1)
def series(g):
    return np.interp(np.arange(1031),g.index,np.unwrap(g.angle.to_numpy(),period=180))
angle=series(real)
paths=pd.read_csv(root/'t13/tracks.csv')
az=pd.read_csv(root/'t13/scores.csv').query("segment=='all'").set_index('path')
flight=pd.read_csv(root/'t13/sensitivity.csv').query('span==13 and wind_kt==120 and wind_from==-35').set_index('path')
bank=np.deg2rad(pd.read_csv(root/'t11/prediction.csv').bank.to_numpy())
T=pd.read_csv(root/'t14/anchors.csv').set_index('path')
matches=pd.read_csv(root/'t12/observations.csv').query('x0<=301').reset_index(drop=True)
def direct(t,g,depth):
    # Same initial tangent coordinates / 30 Hz as the native candidate. Include small change in observer z.
    i,j=matches[['i','j']].values.astype(int).T
    ctr,M=basis(g)
    ctr[:,2]=t.observer_z_m
    r=np.einsum('nij,nj->ni',M[i],np.c_[(matches[['x0','y0']].values-C)/F,np.ones(len(i))])
    if depth:
        R=6378620.
        p=ctr[i]+[0.,0.,R]
        b=np.sum(p*r,axis=1); c=np.sum(p*p,axis=1)-(R-depth)**2
        disc=b*b-np.sum(r*r,axis=1)*c
        assert (disc>0).all() and (b<0).all()
        d=c/(-b+np.sqrt(disc))
        a=np.deg2rad(-35)
        drift=(j-i)[:,None]/30*(120*1852/3600)*np.array([-np.sin(a),-np.cos(a),0])
        r=r*d[:,None]+ctr[i]+drift-ctr[j]
    q=np.einsum('nji,nj->ni',M[j],r)
    return np.linalg.norm(C+F*q[:,:2]/q[:,2:]-matches[['x1','y1']].values,axis=1)
def geometry(t):
    # Project aircraft roll and forward vector on each path's own look direction.
    s,c=np.sin,np.cos
    a=np.radians((t.bearing_deg-t.heading_deg).values);e=np.radians(t.elevation_deg.values)
    p=np.deg2rad(3.6)/c(bank)
    roll=np.arctan2(s(bank)*c(a)-s(p)*c(bank)*s(a),
        (s(bank)*s(a)+s(p)*c(bank)*c(a))*s(e)+c(p)*c(bank)*c(e))
    nose=np.arctan2(-s(a)*c(p),s(p)*c(e)-c(a)*c(p)*s(e))
    return np.degrees(roll),np.degrees(np.unwrap(nose+roll))
def components(mask):
    _,l,s,c=cv2.connectedComponentsWithStats(mask.astype('uint8'))
    k=1+s[1:,4].argmax()
    return c[k],np.argwhere(l==k)[:,::-1]
def measure(img):
    (cx,cy),_=components(img<15)
    d=np.hypot(o.xx+24-cx,o.yy+24-cy)
    cut=.4*np.median(img[(d>=13)&(d<=17)])+.6*np.percentile(img[d<7],5)
    _,q=components((img<cut)&(d<17))
    cov=np.cov(q.T,bias=True)
    vals,v=np.linalg.eigh(cov)
    b,a=4*np.sqrt(vals)
    return len(q),a,b,a/b,axis(np.degrees(np.arctan2(v[1,1],v[0,1])))
with ZipFile(root/'input/tim.zip') as z:
    params=pd.read_csv(z.open('parameters.csv')).query('extended==0')
ranges=[]
for m,d in obs.groupby('method'):
    r=d.set_index('index0').reindex(range(1031))
    ranges.append([m,*[trend(v.values) for v in (r.area,r.major,r.minor,r.major/r.minor)]])
ranges=pd.DataFrame(ranges,columns='method area major minor aspect'.split())
save(ranges,'measured')
print(ranges.round(2).to_string(index=False),flush=True)
rows=[];perframe=[];scores=[]
ix=np.r_[np.arange(372,1031,5),700:760,971:1031]
ix=np.unique(ix)
A=np.zeros((1031,5)); frame=np.arange(1031)
for name,t in paths.groupby('path',sort=False):
    t=t.reset_index(drop=True)
    assert (t.index0==frame).all()
    roll,ideal=geometry(t)
    cam=np.column_stack([t.observer_x_m,t.observer_y_m,t.bearing_deg,t.elevation_deg,roll])
    x=t.range_nm.values
    err=direct(t,cam,2400)
    blank=direct(t,cam,None)
    valid=frame!=371
    mae=np.mean(abs(((ideal-np.median(ideal[:30]))-(angle-np.median(angle[:30])))[valid]))
    peak=np.argmin(ideal[15:]-ideal[:-15])+7.5
    a=az.loc[name];f=flight.loc[name]
    rows.append([name,a.az_rms_deg,a.el_rms_deg,rms(err),np.median(err),rms(blank),trend(x**-2),change(ideal),mae,peak,f.minimum_speed,f.peak_acceleration_g,T.loc[name,'turn'] if name in T.index else np.nan])
    perframe.append(pd.DataFrame(dict(path=name,frame=frame,relative_az_deg=t.bearing_deg-t.heading_deg,roll_deg=roll,predicted_rotation=ideal-np.median(ideal[:30]),observed_rotation=np.where(valid,angle-np.median(angle[:30]),np.nan))))
    for k,(_,r0) in enumerate(params.iterrows()):
        # Archived kernels have already seen Gimbal. Replace all per-frame image orientation inputs by modeled ones.
        r=r0.copy();kernels=list(o.pupil(r));base=np.median(ideal[830:856])
        for i in ix:
            r.log_gain=r0.log_gain+2*np.log10(x[840]/x[i])
            A[i]=measure(o.image(r,kernels,ideal[i]-base,0))
        A[ix,4]=np.unwrap(A[ix,4],period=180)
        pred=np.stack([np.interp(frame,ix,A[ix,h]) for h in range(5)])
        growth=[trend(y) for y in pred[:4]]
        area=pred[0]*real.area.loc[372:431].median()/np.median(pred[0,372:432])
        e=axis(pred[4]-angle)
        blocks=np.array([100*abs(np.median(area[i:i+30])/real.area.loc[i:i+29].median()-1) for i in range(432,1017,30)])
        ok=[ranges[key].min()<=v<=ranges[key].max() for key,v in zip(['area','major','minor','aspect'],growth)]
        scores.append([name,k,*growth,*ok,blocks.mean(),np.mean(abs(e[432:])),np.mean(abs(axis(e[432:]-np.median(e[372:432]))))])
    print(name,rows[-1],flush=True)
s=pd.DataFrame(rows,columns='path az_rms el_rms cloud_rms cloud_median no_parallax_rms geometric_area rotation rot_change_mae fastest_center min_air_kt peak_g turn'.split())
v=pd.DataFrame(scores,columns='path optical_setting area major minor aspect in_area in_major in_minor in_aspect area_mape orientation_mae anchored_mae'.split())
save(pd.concat(perframe),'relative');save(v,'settings');save(s,'comparison')
print(s.round(3).to_string(index=False))
print(v.groupby('path')[['area','major','minor','aspect','area_mape','orientation_mae','anchored_mae']].median().round(3).to_string())
print(v.groupby('path')[['in_area','in_major','in_minor','in_aspect']].sum())
print(v.groupby('path')[['area','aspect']].agg(['min','max']).round(3))
print('joint hits',v[['in_area','in_major','in_minor','in_aspect']].all(axis=1).sum())
assert len(v)==40 and v.select_dtypes(include='number').notna().all().all()
