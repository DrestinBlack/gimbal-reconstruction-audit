import cv2 as c,numpy as n
v=c.VideoCapture('GIMBAL.wmv'); F=[]
while True:
 ok,a=v.read()
 if not ok: break
 F.append(c.cvtColor(a,c.COLOR_BGR2GRAY))
print(len(F))
def track(a,b,x,y,w,h,r=14):
 mat=c.matchTemplate(b[y-r:y+h+r,x-r:x+w+r],a[y:y+h,x:x+w],c.TM_CCOEFF_NORMED)
 _,m,_,(i,j)=c.minMaxLoc(mat)
 def sub(u,v,w):return .5*(u-w)/(u-2*v+w+1e-9)
 return [i-r+sub(*mat[j,i-1:i+2]) if 0<i<2*r else i-r,j-r+sub(*mat[j-1:j+2,i]) if 0<j<2*r else j-r,m]
c.setNumThreads(1)
def run(A,b,k=2,r=14):
 return n.array([track(a,z,*b,r) for a,z in zip(A,A[k:])])
B=(125,275,250,105)
D={'raw':run(F,B)}
for threshold in [35,50,65]:
 P=[]
 for f in F:
  y,x=n.where(f[213:265,292:346]<threshold)
  P.append([x.mean(),y.mean()] if len(x)>10 else [n.nan,n.nan])
 D['target'+str(threshold)]=n.array(P)
for s in [2,1,3]:
 A=[c.GaussianBlur(a,(4*s+1,)*2,s) for a in F]
 D['blur'+str(s)]=run(A,B)
 if s==2:
  for i,b in enumerate([(125,275,110,105),(235,275,130,105),(125,250,145,130)]):D['area'+str(i)]=run(A,b)
  for k in [1,2,4]:D['lag'+str(k)]=run(A,(140,290,220,80),k,28)
  D['tiles']=n.stack([run(A,(x,y,65,44)) for y in (280,340) for x in (125,205,285,365)],1)
n.savez('motion.npz',**D)
