import numpy as np,pandas as pd
def read(n):return pd.read_csv('out/'+n+'.csv')
a=read('cuts').query('start==0 and end==599')
b=read('halves').query('start==0 and end==599 and window==30')
x=a.query("split=='y' and cut==0").set_index('method').sort_index()
for key,col in [('horizontalTopAngle','firstChange'),('horizontalBottomAngle','secondChange')]:
 q=b[b.part==key].set_index('method').sort_index()
 np.testing.assert_allclose(x[col],q.change,atol=1e-8)
 assert (q.change>0).all()
for k,n in [('x',55),('y',5),('row',7)]:
 z=a[a.split==k];assert (z.firstChange*z.secondChange<0).sum()==n
r=read('geometryForecast')
assert len(r)==81 and (r.far<r[['near','adjusted']].min(axis=1)).all()
assert (r.far>r[['medianArea','lastArea']].min(axis=1)).sum()==64
assert (r.far>r.medianArea).sum()==43 and (r.far>r.lastArea).sum()==45
v=read('joint')
assert len(v)==48 and v.aspect.min()>-5.73
assert len(read('raster'))==360
q=read('recovery').query("mode=='fixed_angle' and metric=='absolute'")
assert q.groupby('cut').correct.sum().tolist()==[15,15,16]
assert len(read('returns'))==135
print('Corrected splits, forecast comparisons, optics, controls and return counts checked.')
