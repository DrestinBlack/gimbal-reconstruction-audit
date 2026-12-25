import numpy as n
from scipy.ndimage import median_filter
D=n.load('motion.npz')
axis=n.genfromtxt('axis.csv',delimiter=',',skip_header=1)[:,3]
def residual(d,w=21):
 return d-median_filter(d,size=(w,1),mode='nearest')
def peaks(a,t,lo=600,sep=15):
 p=[]
 for i in n.argsort(-a):
  if t[i]>=lo and all(abs(i-j)>=sep for j in p):p.append(int(i))
 return p
def score(d,w=21):return n.linalg.norm(residual(d[:,:2],w),axis=1)
if __name__=='__main__':
 for f in [.1,.25,.5]:
  ons=[next(i for i in range(l,l+80) if axis[i-1]<=x+(y-x)*f) for l,x,y in [(700,50.22,40.83),(800,41.59,24.09),(850,24.09,-41.14),(960,-41.14,-64.97)]]
  print(f,ons)
  if f==.1:ref=n.array(ons)
 for name in ['raw','blur1','blur2','blur3','area0','area1','area2','lag1','lag2','lag4']:
  d=D[name];t=n.arange(len(d))+1+(1031-len(d))/2
  a=score(d);p=peaks(a,t)
  print(name,t[p[:5]],a[p[:5]].round(2))
  if name=='blur2':
   pp=peaks(a,t,1);print('whole',t[pp[:12]],a[pp[:12]].round(2),d[pp[:12],2].round(2))
   for lo in [400,600,700]:
    q=t[peaks(a,t,lo)[:5]];N=1031-lo
    dist=n.abs((q[None,:,None]+n.arange(N)[:,None,None]-ref)%N)
    print(lo,q,[(w,int(((n.minimum(dist,N-dist).min(1)<=w).sum(1)==4).sum()),N) for w in [3,5,10]])
   for w in [11,21,31,41]:
    print(w,t[peaks(score(d,w),t)[:5]])
   n.savetxt('series.csv',n.c_[t,d,residual(d[:,:2]),a,axis[1:-1]],delimiter=',',fmt='%.5f',header='frame,dx,dy,correlation,rx,ry,magnitude,angle5',comments='')
