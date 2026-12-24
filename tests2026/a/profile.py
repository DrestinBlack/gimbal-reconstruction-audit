exec(open('extend.py').read().split('rho,H=run(8')[0])
from scipy.signal import savgol_filter
rr,H=run(8,-35,15,120,2)
rows=[];plots=[]
for mode in ['scaled','line','constant','linear15']:
 for R0 in [6,8,10,15,20,24,30,40,50]:
  rho={'scaled':rr*R0/8,'line':run(R0,-35,15,120,2)[0],'constant':np.full_like(rr,rr[0]*R0/8),'linear15':rr[0]*R0/8*(1-.15*time/time[-1])}[mode]
  if rho.min()<=0:continue
  for law in ['additive','projected']:
   y=data[law]
   M=np.c_[time,time**2]
   H0=R0*np.sin(rad*2)
   z=(H0-rho*np.tan((2+y)*rad))*ft
   def fit(take):
    a=np.linalg.lstsq(M[take],z[take],rcond=None)[0]
    pred=angles(rho,H0-M@a/ft)-2
    return a,pred
   co,pred=fit(time>=0);later=time>20
   e=fit(~later)[1]-y
   vert=M@co
   down=H0-vert/ft
   dist=np.hypot(rho,down)
   xy=(still+rho[:,None]*los)*1852
   vz=(co[0]+2*co[1]*time)*.3048
   for w in [0,11,21,31]:
    if w:
     vel,acc=[savgol_filter(xy,w,3,deriv=k,delta=1/3,axis=0) for k in [1,2]]
    else:
     vel=np.gradient(xy,1/3,axis=0);acc=np.gradient(vel,1/3,axis=0)
    a3=np.c_[acc,np.full(len(time),2*co[1]*.3048)]
    v3=np.c_[vel,vz];speed=np.linalg.norm(v3,axis=1)
    force=a3+[0,0,9.80665]
    along=(force*v3).sum(1)/speed
    lift=np.linalg.norm(force-along[:,None]*v3/speed[:,None],axis=1)
    gamma=np.degrees(np.arcsin(vz/speed))
    # generic wing loading and standard density at representative altitude
    alt=7620-down*1852
    density=1.225*(1-.0065*alt/288.15)**4.256
    q=.5*density*speed**2
    cl=lift*350/q
    thrust=(along+q*(.022+.08*cl**2)/350)/9.80665
    rows.append([mode,R0,law,w,rms(pred-y),rms(e[later]),*co,min(vert),vert[-1],min(vz)*60/.3048,max(vz)*60/.3048,min(speed)*3600/1852,max(speed)*3600/1852,max(abs(gamma)),max(np.linalg.norm(a3,axis=1))/9.80665,max(lift)/9.80665,max(cl),max(thrust),min(alt),dist[-1],max(pred),sum(abs(pred)>.5)])
    if w==21 and R0==8 and mode=='line' and law=='additive':
     plots=np.c_[f-1,time,rho,vert,vz,speed,gamma,cl,thrust,pred,y,np.linalg.norm(a3,axis=1)/9.80665]
with open('profiles.csv','w') as out:
 wr=csv.writer(out);wr.writerow('mode,R,law,window,rms,late_rms,a,b,min_ft,end_ft,min_fpm,max_fpm,min_kt,max_kt,max_abs_angle,net_g,lift_g,CL,TW,min_alt_m,end_range,peak_drop,out_bins'.split(','));wr.writerows(rows)
np.savetxt('profile.csv',plots,delimiter=',',header='frame,t,rho,ft,vz_ms,speed_ms,gamma,CL,TW,pred,obs,net_g')
for row in rows:
 m,r,l,w=row[:4]
 if l=='additive' and (w==21 and r in [8,24,50] or r==8 and m=='line'):print(row[:4],np.round(row[4:],4))
