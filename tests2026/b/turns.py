exec(open('equal.py').read().split('def one')[0])
# replace the straight velocity law with integral of a constant rate air heading
src=straight[straight.index('    def simulate'):straight.index('names="range_nm')]
import textwrap
src=textwrap.dedent(src).replace('target=track(initial,T[:,None]*vel)','''spin=x[-1]*D*T/T[-1]
    disp=KNOT*kt*np.sinc(spin[:,None]/(2*np.pi))*np.c_[np.sin(heading*D+spin/2),np.cos(heading*D+spin/2),np.zeros(len(T))]+VEL
    target=track(initial,T[:,None]*disp)''').replace('if len(x)>12:dr=dr+D*(KNOTS@x[12:])','if len(x)>13:dr=dr+D*(KNOTS@x[12:-1])')
exec(src)
Links.simulate=simulate
l=Links(group=True);full=Links(group=False)
def do(arg):
 r,roll=arg
 def build(x):return np.r_[r,x[:2],base[3:11],x[2],x[4:],x[3]]
 def fun(x):
  pos,disc,clearance,hud,el=l.simulate(build(x))
  return np.r_[(pos-l.measured).ravel(),25*np.maximum(abs(hud)-.5,0),25*np.maximum(abs(el+2)-.5,0),min(0,disc.min()-4e9)/2e6,min(0,clearance-200)*3]
 bounds=(np.r_[180,-180,.93,-110,np.full(6*roll,-4)],np.r_[520,180,1.03,110,np.full(6*roll,4)])
 tries=[least_squares(fun,np.r_[a,b,1.,c,np.zeros(6*roll)],bounds=bounds,x_scale=bounds[1]-bounds[0],max_nfev=120,ftol=1e-8) for a,b,c in [(250,-68,0),(250,0,-80),(380,-100,80)]]
 best=min(tries,key=lambda x:x.cost)
 x=build(best.x)
 d,err,v=turn(full,x)
 net=x[1]*KNOT*abs(x[-1])*D/T[-1]/9.80665
 row=[r,roll,int(best.success),best.cost,*rms(err),*v,*best.x[:4],net,*(best.x[4:] if roll else np.zeros(6))]
 print(r,roll,best.success,np.round(row[4:10],3),np.round(row[14:19],3),flush=True)
 return row
from multiprocessing import Pool
with Pool(4) as pool:rows=pool.map(do,[(r,m) for r in RANGES for m in (0,1)],chunksize=1)
np.savetxt(dest/'turns.csv',rows,delimiter=',',header='nm,roll,success,cost,x,y,az_fraction,el_fraction,white_log_pct,black_log_pct,behind_nm,clear_ft,disc,visible,speed,heading,ratio,turn,net_g,r0,r1,r2,r3,r4,r5')
