import cv2 as c,numpy as n
v=c.VideoCapture('GOFAST.wmv'); F=[]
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
from analyze import score,peaks
A=[c.GaussianBlur(a,(9,9),2) for a in F]
for b,r in [(B,14),((140,290,220,80),28),((155,294,210,70),40)]:
 d=run(A,b,2,r)
 a=score(d);t=n.arange(len(a))+2
 good=(d[:,2]>=.85)&(abs(d[:,:2]).max(1)<r)&(t>=600);print("late good",good.sum(),"max",a[good].max(initial=-1),"above 2.7",sum(a[good]>=2.7))
 print(b,r,n.percentile(d[:,2],[5,50,95]),'edge',(abs(d[:,:2]).max(1)>=r).sum())
 for l in [2,600]:
  p=peaks(a,t,l)[:5];print(t[p],a[p].round(2),d[p,2].round(2),sum(a[t>=l]>=2.7))
