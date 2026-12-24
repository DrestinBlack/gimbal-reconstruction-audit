exec(open('separated.py').read().split('results=[]')[0])
import csv
Y=np.loadtxt(dest.parent/'counts.csv',delimiter=',',skiprows=1)
def size(r):
 vals=[]
 for m in [Y[:,0]<366,Y[:,0]>=379]:
  e=np.log(Y[m,3:]*np.interp(Y[m,0],F,r)[:,None]**2)
  vals.append(np.median(100*np.std(e,axis=0)))
 return vals
print('constant',size(np.ones(len(F))))
def turn(l,x):
 d=l.simulate(x,True);err=d['pos']-l.measured
 h=d['hud'];e=d['elevation']
 return d,err,[np.mean(abs(h)<=.5),np.mean(abs(e+2)<=.5),*size(d['range']),np.min(d['distance']-d['range'][l.i]),np.min(d['clearance']),d['discr'].min(),d['visible'].min()]
RANGES=[6,8,10,15,20,24,30,40,50]
def one(task):
 global KNOTS
 R,cut,roll=task
 l=split(cut)
 t=F<=cut
 KNOTS=CubicSpline(np.linspace(0,cut,6),np.eye(6),bc_type='natural')(np.minimum(F,cut))
 candidates=[]
 for speed,heading in [(260,-68),(440,-30)]:
  x=initial.copy() if roll else base.copy()
  x[:3]=[R,speed,heading]
  if roll:x[12:]=0
  x,res=fit(l,x,[1,2,11]+(list(range(12,18)) if roll else []),iterations=110,show=False,hud_weight=25,train=t)
  candidates.append((res.cost,x,res.success))
 cost,x,ok=min(candidates,key=lambda a:a[0])
 d,err,v=turn(l,x)
 test=~t if cut!=1030 else t
 row=[R,cut,roll,int(ok),cost,*rms(err[t]),*rms(err[test]-err[t][-1] if cut!=1030 else err),*v,x[1],x[2],x[11],*(x[12:] if roll else np.zeros(6))]
 print(R,cut,roll,ok,np.round(row[5:13],3),flush=True)
 return row
from multiprocessing import Pool
with Pool(4) as pool:
 rows=pool.map(one,[(r,c,m) for r in RANGES for m in (0,1) for c in (1030,800,700)],chunksize=1)
np.savetxt(dest/'equal.csv',rows,delimiter=',',header='nm,cut,roll,success,cost,x,y,test_x,test_y,az_fraction,el_fraction,white_log_pct,black_log_pct,behind_nm,clear_ft,disc,visible,speed,heading,ratio,r0,r1,r2,r3,r4,r5')
