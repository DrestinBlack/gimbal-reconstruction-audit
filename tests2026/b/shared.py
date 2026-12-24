exec(open('turns.py').read().split('def do(arg)')[0])
param=np.array(list(models['smooth']['parameters'].values()))
def common(r):
 def build(x):return np.r_[r,x[:2],param[3:],x[2]]
 def fun(x):
  pos,disc,clearance,hud,el=l.simulate(build(x))
  return np.r_[(pos-l.measured).ravel(),25*np.maximum(abs(hud)-.5,0),25*np.maximum(abs(el+2)-.5,0),min(0,disc.min()-4e9)/2e6,min(0,clearance-200)*3]
 tries=[least_squares(fun,x,bounds=([180,-180,-110],[520,180,110]),x_scale=[340,360,220],max_nfev=120) for x in [(250,-68,0),(250,0,-80),(380,-100,80),(260,-25,-45)]]
 best=min(tries,key=lambda x:x.cost)
 d,err,v=turn(full,build(best.x))
 return [r,int(best.success),best.cost,*rms(err),*v,*best.x]
rows=[common(r) for r in RANGES]
np.savetxt(dest/'shared.csv',rows,delimiter=',',header='nm,success,cost,x,y,az,el,white,black,behind,clear,disc,visible,speed,heading,turn')
print(np.array(rows)[:,[0,1,3,4,5,13,15]].round(3))
