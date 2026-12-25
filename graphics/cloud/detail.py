from analyze import *
T=D['tiles']
x=n.array([(x,y) for y in (280,340) for x in (125,205,285,365)])
x=x-x.mean(0)
X=n.c_[x,n.ones(8)]
b=n.einsum('ij,tjk->tik',n.linalg.pinv(X),T[:,:,:2])
rot=n.rad2deg((b[:,0,1]-b[:,1,0])/2)
scale=(b[:,0,0]+b[:,1,1])*50
R=residual(D['blur2'][:,:2])
Q=residual(n.median(T[:,:,:2],axis=1))
print('tile agreement',n.percentile(abs(rot[598:]),[50,95,99]))
for f in [720,815,865,984,1002]:
 i=f-2
 print(f,'tile NCC min',T[i,:,2].min().round(2),'rotation',rot[i].round(3),'scale%',scale[i].round(2),'tile median',Q[i].round(2),'delta10 angle',round(axis[f+4]-axis[f-6],2))
 for th in [35,50,65]:
  p=D['target'+str(th)]
  u=residual(p[2:]-p[:-2])
  print(th,u[i].round(2),'remaining',(R[i]-u[i]).round(2))
 print('raw angle range',axis[f-6:f+5].round(1))
print('min NCC frames',n.where(D['blur2'][:,2]<.85)[0]+2)
for w in [3,5,8,10]:
 t=n.arange(600,1032-w-2)
 a=abs(axis[t-1+w]-axis[t-1-w])
 p=peaks(a,t,600,30)[:6]
 print('angle only',w,t[p],a[p].round(1))
print('edge',n.where(abs(D['blur2'][:,:2]).max(1)>=14)[0]+2)
