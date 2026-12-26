"""Offline consistency checks and a post hoc test of selecting the flatter estimate."""
import numpy as np,pandas as pd
if not __debug__: raise RuntimeError('Use assertions')
d=pd.read_csv('image_cases.csv')
assert len(d)==d.id.nunique()==1000 and d.high.sum()==100
pred=pd.read_csv('predictions.csv').sort_values('id')
np.testing.assert_allclose(d[['additive','projection']],pred[['additive','projection']])
assert (d['mode']==0).sum()==500
s=pd.read_csv('image_summary.csv')
for row in s.itertuples():
    part=d[(d.split==row.split)&(d['mode']==row.mode)&(d['drop']==row.truth)]
    if row.scope=='higher':part=part[part.high==1]
    z=np.where((part['mode']==0)==(row.rule=='matched'),part.additive,part.projection)
    assert len(z)==row.n
    assert (np.where(abs(z)<.175,0,np.sign(z))==np.sign(row.truth)).sum()==row.correct
    assert (z>=.175).sum()==row.down
    assert abs(np.sqrt(np.mean((z-row.truth)**2))-row.rms)<1e-6
h=d.query('split=="holdout"').copy()
h['flatter']=np.where(h.additive.abs()<h.projection.abs(),h.additive,h.projection)
for key in ['matched','swapped','additive','projection','flatter']:
    z=h[key]
    print(key,'correct at .10, .175, .25',[(np.where(abs(z)<cut,0,np.sign(z))==np.sign(h['drop'])).sum().item() for cut in [.10,.175,.25]],'missed nonlevel',((abs(z)<.175)&(h['drop']!=0)).sum())
g=pd.read_csv('geometry_summary.csv')
assert g.query('subset=="all"')['count'].sum()==100000
for c in ['8nm','8nm_noise','known_start']:
    assert (g[c+'_flag']<=g[c+'_valid']).all() and (g[c+'_closure']<=g[c+'_flag']).all()
q=pd.read_csv('example.csv')
o=np.loadtxt('../geometry.csv',delimiter=',',skiprows=1)[:,1:3]
for k in ['true','near']:
    x,y=(q[[k+'_x',k+'_y']].to_numpy()-o).T
    np.testing.assert_allclose(np.rad2deg(np.arctan2(x,y)),q.bearing,atol=1e-7,rtol=0)
assert np.max(abs(np.diff(q.true_x,2)))<1e-7 and np.max(abs(np.diff(q.true_y,2)))<1e-7
assert q.progress.argmax()==76 and q.progress.iloc[-1]<q.progress.max()
print('Saved tables and identical horizontal bearings checked.')
