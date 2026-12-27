"""Run from early/. Uses only the named input tables. No network calls."""
import numpy as np
import pandas as pd

med = np.nanmedian
c = pd.read_csv('clip.csv')
assert np.array_equal(c['index'], np.arange(738))
def change(y, w=30):
    return med(y[613-w:613]) - med(y[14:14+w])

# Decoded windows, not exact source indexes. See README for counter offset.
records = []
for n in [15, 30, 45, 60]:
    for t in ('t35','t45','t55','t65'):
        for b in ('edge6','edge10','edge15'):
            delta = (c[t]-c[b]).to_numpy()
            a, z = delta[14:14+n], delta[613-n:613]
            records.append([n,t,b,np.isfinite(a).sum(),np.isfinite(z).sum(),
                            change(c[t],n),change(c[b],n),change(delta,n),change(c.red,n)])
out = pd.DataFrame(records, columns='width target edge valid_start valid_end target_deg edge_deg relative_deg red_deg'.split())
out.to_csv('windows.csv', index=False, float_format='%.5f')
print(out.groupby('width').relative_deg.agg(['min','max']))
print(out[out.width==30].agg({'target_deg':['min','max'],'edge_deg':['min','max'],'red_deg':['min','max']}))
print('count minima',out.valid_start.min(),out.valid_end.min())
print('brackets',change(c.left),change(c.right))
print('original 29-frame end',[(med(y[584:613])-med(y[14:44])) for y in
      [c[t]-(c.left+c.right)/2 for t in ['t35','t45','t55','t65']]])
axis=pd.read_csv('../graphics/cloud/axis.csv')
s=pd.read_csv('streaks.csv')
assert np.array_equal(axis.frame_zero,np.arange(1031))
assert np.array_equal(s.frame[:120],np.arange(0,600,5))
a=axis.angle_deg.to_numpy()[:600].reshape(20,30)
v=s.streak.to_numpy()[:120].reshape(20,6)
print("missing",np.isnan(a).sum(1),np.isnan(v).sum(1))
az=med(a,1)
cloud=med(v,1)
d=az-az[0]
e=cloud-cloud[0]
print('patch, cloud, difference',d[-1],e[-1],d[-1]-e[-1])
print('prediction RMS, fixed to frame / cloud',*[np.sqrt(np.mean(err[1:]**2)) for err in [d,d-e]])
pd.DataFrame(dict(start=np.arange(20)*30,patch=d,cloud=e,residual=d-e)).to_csv('drift.csv',index=False,float_format='%.5f')
assert abs(d[-1]-3.456)<.001 and abs(e[-1]-18.6195)<.001

g=pd.read_csv('../data/geometry.csv')
blob=pd.read_csv('gimbal_blob.csv')
assert np.array_equal(blob.frame,np.arange(2,1031))
assert list(blob.frame[blob.failed]) == [371,372,373,374]
growth=[]
for name,lo,hi in [('white',2,370),('black',375,1030)]:
    m=blob[blob.frame.between(lo,hi)]
    for n in (15,30,50):
        for level in ('L50_area_px','L10_area_px'):
            def ratio(y):
                return med(y[-n:])/med(y[:n])
            obs=ratio(m[level].to_numpy())
            for col in ['line_nm','curve_nm']:
                r=np.interp(m.frame+1,g.frame,g[col])
                pred=ratio(r**-2)
                growth.append([name,n,level,col,100*(obs-1),100*(pred-1),100*(obs/pred-1)])
df=pd.DataFrame(growth,columns='mode width cutoff path observed predicted extra_factor_pct'.split())
print(df.query('width==30 and cutoff=="L50_area_px"').round(3).to_string(index=False))
print(df.groupby(['mode','path']).extra_factor_pct.agg(['min','max']))
df.to_csv('growth.csv',index=False,float_format='%.5f')

# Vary range history at the same 104 rays, keeping both endpoints.
o=g[['observer_x','observer_y','observer_z']].to_numpy()
rays=g[['ray_x','ray_y','ray_z']].to_numpy()
line=g.line_nm.to_numpy()
curve=g.curve_nm.to_numpy()
dt=1/3
wind=-120*np.array([np.sin(-35*3.14159/180),np.cos(-35*3.14159/180),0])
samples=[]
for k in range(101):
    r=line+k/100*(curve-line)
    pos=o+r[:,None]*rays
    chord=(pos[-1]-pos[0])[:2]
    vel=np.diff(pos,axis=0)*3600/dt
    progress=vel[:,:2]@(chord/np.linalg.norm(chord))
    air=np.linalg.norm(vel-wind,axis=1)
    accel=np.linalg.norm(np.diff(vel,axis=0),axis=1)*1852/3600/dt/9.80665
    expected=[]
    for first,last in [(2,370),(375,1030)]:
        rng=np.interp(np.arange(first,last+1)+1,g.frame,r)
        expected.append(100*(med(rng[-30:]**-2)/med(rng[:30]**-2)-1))
    samples.append([k,r.min(),r.max(),progress.min(),sum(progress<0),air.min(),air.max(),accel.max(),*expected])
df=pd.DataFrame(samples,columns='curve_pct min_nm max_nm min_along_kt negative_intervals min_air_kt max_air_kt peak_net_g white_pct black_pct'.split())
df.to_csv('family.csv',index=False,float_format='%.6f')
assert (df.max_nm<10).all() and np.allclose(line[[0,-1]],curve[[0,-1]])
assert df.negative_intervals.iloc[0]>0 and df.negative_intervals.iloc[-1]==0
i=np.argmax(abs(line-curve))
print('largest gap',g.frame.iloc[i],line[i],curve[i],abs(line[i]-curve[i]))
print(df[df.min_along_kt>0].shape,df.iloc[[0,50,100]].round(3).to_string(index=False))

ref = pd.read_csv('growth.csv')
white,black = ref[(ref.width==30)&(ref.cutoff=='L50_area_px')&(ref.path=='line_nm')].observed
best=(df.white_pct-white).abs().idxmin()
print('early fit',df.loc[best].to_dict())
print('late minimum',df.black_pct.min())
assert df.black_pct.min() > black+15
assert df.min_along_kt.gt(0).sum()==25
assert np.isfinite(d).all() and np.isfinite(e).all()
assert out.relative_deg.min()>0

# Even variable weights cannot escape the pointwise interval.
# Minimize final apparent area and maximize initial apparent area.
low = np.minimum(curve,line)
high = np.maximum(curve,line)
for width in [15,30,50]:
    start = np.arange(375,375+width)+1
    end = np.arange(1031-width,1031)+1
    floor = 100*(med(np.interp(end,g.frame,high)**-2) /
                 med(np.interp(start,g.frame,low)**-2)-1)
    largest=ref[(ref['mode']=='black')&(ref.width==width)].observed.max()
    print('width, bound, highest observed',width,floor,largest)
    assert floor>largest

# Kinematic screen, uniform horizontal wind. Local up is positive.
for path in (line,curve):
    xyz = (o + path[:,None] * rays) * 1852
    velocity = np.diff(xyz, axis=0)/dt - wind*1852/3600
    acceleration = np.diff(velocity,axis=0)/dt
    specific = acceleration/9.80665 + [0,0,1]
    speed = np.linalg.norm(velocity,axis=1)
    tangent = np.diff(speed)/dt/9.80665
    print('peak specific force, peak abs speed derivative in g',
          np.linalg.norm(specific,axis=1).max(),abs(tangent).max())
    for lag in (3,6):
        averaged = (xyz[lag:]-xyz[:-lag])/(lag*dt)-wind*1852/3600
        delta = np.linalg.norm(averaged[lag:],axis=1)-np.linalg.norm(averaged[:-lag],axis=1)
        print('window seconds, peak abs speed derivative in g',lag*dt,abs(delta).max()/(lag*dt*9.80665))
