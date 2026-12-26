"""Sensitivity extension using HeraldOTSS's archived matches and Mick West's range replay."""
import numpy as np, pandas as pd
from pathlib import Path
import sys, hashlib
root=Path(__file__).resolve().parent
def read(n):
    f=Path(sys.argv[1])/(n+'.csv')
    assert hashlib.sha256(f.read_bytes()).hexdigest()==hashes[f.name], f
    return pd.read_csv(f)
hashes={line.split()[1]:line.split()[0] for line in (root/'inputs.sha256').read_text().splitlines()}
P,A,L,H,T=map(read,['patches','attitude','navy_levels','figure6-height','tilt'])
rad=np.pi/180
f=A.frame.to_numpy()
assert np.array_equal(f,T.wmv_zero) and np.array_equal(f+1,H.frame)
x=H.horizontal_nm.to_numpy()
fixed=np.arctan(x[0]*np.tan(2*rad)/x)/rad-2
np.testing.assert_allclose(fixed,T.fixed_down,atol=1e-6)
paper=H.model_elevation_deg.iloc[0]-H.model_elevation_deg.to_numpy()
def shifts(cut,omit,translate):
    out=[]
    for i in f[:-1]:
        w=P[(P.start==i)&(P.end==i+10)&(P.y!=omit)&(P.ncc>=cut)]
        v=w[['dx','dy']].to_numpy()
        t=np.column_stack((240-w.y,w.x-317))
        keep=np.linalg.norm(v-np.median(v,0),axis=1)<8
        if keep.sum()<3: return None
        for _ in range(4):
            s=t[keep]-t[keep].mean(0)
            slope=0 if translate else (s*v[keep]).sum()/max(1,(s*s).sum())
            z=v-slope*t
            u=np.median(z[keep],0)
            k=np.linalg.norm(z-u,axis=1)<4
            if k.sum()>=3:keep=k
        out.append(complex(u[0],-u[1])*.35/426)
    return np.array(out)
a,b=np.deg2rad([A.az_display_deg,A.bank_deg])
rows=[]
paths=dict(frame=f,fixed=fixed,figure6=paper)
for cut in [.65,.72,.80,.85]:
 for omit in [0,303,338,373]:
  for trans in [False,True]:
   v=shifts(cut,omit,trans)
   for pitch in [2,3.6,5]:
    p=pitch*rad/np.cos(b)
    e=-2*rad
    from numpy import sin,cos
    right=-sin(b)*cos(a)+sin(p)*cos(b)*sin(a)
    up=sin(b)*sin(e)*sin(a)+sin(p)*cos(b)*sin(e)*cos(a)+cos(p)*cos(b)*cos(e)
    for name,r in [('additive',b-np.arctan(np.tan(p)*sin(a))),('projection',np.arctan2(-right,up))]:
        row=dict(cut=cut,omit=omit,translation_only=trans,pitch=pitch,rule=name,complete=v is not None)
        rows.append(row)
        if v is None: continue
        path=np.r_[0,np.cumsum(v*np.exp(.5j*(r[:-1]+r[1:])))]
        aligned=path*np.conj(path[-1])/abs(path[-1])
        row.update(drop=path.imag[-1],bow=max(abs(aligned.imag)),at600=path.imag[60])
        base=(cut,omit,trans,pitch)==(.72,0,False,3.6)
        if base:
            ref=L[L.rule==name]
            np.testing.assert_allclose(path,ref.sweep+1j*ref['drop'],atol=1e-10,rtol=0)
            paths[name]=path.imag
            paths[name+'_chord']=aligned.imag
        for key,target in [('fixed',fixed),('figure6',paper)]:
            theta=np.arcsin(target[-1]/abs(path[-1]))-np.angle(path[-1])
            fit=(path*np.exp(1j*theta)).imag
            assert abs(fit[-1]-target[-1])<1e-10
            row[key+'_offset']=theta/rad
            row[key+'_600_error']=fit[60]-target[60]
            row[key+'_interior_rms']=np.mean((fit-target)[1:-1]**2)**.5
            if base: paths[name+'_'+key]=fit
R=pd.DataFrame(rows)
R.to_csv(root/'tests.csv',index=False,float_format='%.10f')
pd.DataFrame(paths).to_csv(root/'paths.csv',index=False,float_format='%.10f')
print(R.query('cut==0.72 and omit==0 and not translation_only and pitch==3.6').to_string(index=False))
print(R.groupby('rule').complete.sum())
print(R.groupby('rule')[['drop','bow','fixed_600_error','figure6_600_error']].agg(['min','max']).T)
print(R.query('pitch==3.6').groupby('rule')[['drop','bow']].agg(['min','max']))
