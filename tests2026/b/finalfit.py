exec(open('turns.py').read().split('def do(arg)')[0])
def work(task):
 global KNOTS
 cut,fix=task
 l=split(cut)
 KNOTS=CubicSpline(np.linspace(0,cut,6),np.eye(6),bc_type='natural')(np.minimum(F,cut))
 keep=F<=cut
 rows=[]
 for r in RANGES:
  def build(x):return np.r_[r,x[:2],base[3:11],1 if fix else x[2],x[4:],x[3]]
  def fun(x):
   pos,disc,clearance,hud,el=l.simulate(build(x))
   return np.r_[(pos-l.measured)[keep].ravel(),25*np.maximum(abs(hud[keep])-.5,0),25*np.maximum(abs(el[keep]+2)-.5,0),min(0,disc[l.j<=cut/5].min()-1e8)/2e6,min(0,clearance-200)*3]
  bounds=(np.r_[180,-180,.93,-110,np.full(6,-4)],np.r_[520,180,1.03,110,np.full(6,4)])
  tries=[least_squares(fun,np.r_[a,b,1.,c,np.zeros(6)],bounds=bounds,x_scale=bounds[1]-bounds[0],max_nfev=110,ftol=1e-8) for a,b,c in [(250,-68,0),(250,0,-80),(380,-100,80),(260,-25,-45)]]
  best=min(tries,key=lambda x:x.cost)
  x=build(best.x)
  d,err,v=turn(l,x)
  net=x[1]*KNOT*abs(x[-1])*D/T[-1]/9.80665
  later=rms(err[~keep]-err[keep][-1]) if cut<1030 else [0,0]
  q=.5*1.225*(1-.0065*d['alt']*FT/288.15)**4.256*(x[1]*KNOT)**2
  cl=9.80665*np.hypot(1,net)*350/q
  row=[cut,fix,r,int(best.success),best.cost,*rms(err[keep]),*later,*v,x[1],x[2],x[11],x[-1],net,cl,q*(.022+.08*cl**2)/350/9.80665,*x[12:18]]
  print(cut,fix,r,best.success,np.round(row[5:10],3),flush=True)
  rows.append(row)
 return rows
from multiprocessing import Pool
with Pool(4) as pool:rows=pool.map(work,[(1030,0),(1030,1),(700,0),(800,0)])
np.savetxt(dest/'finalfit.csv',np.vstack(rows),delimiter=',',header='cut,fixed,nm,success,cost,x,y,lateX,lateY,az,el,white,black,behind,clear,disc,visible,kt,heading,ratio,turn,net_g,CL,TW,r0,r1,r2,r3,r4,r5')
