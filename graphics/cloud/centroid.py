import cv2 as c,numpy as n
v=c.VideoCapture('GIMBAL.wmv'); F=[]
while True:
 ok,a=v.read()
 if not ok: break
 F.append(c.cvtColor(a,c.COLOR_BGR2GRAY))
print(len(F))
from analyze import *
R=residual(D['blur2'][:,:2])
for th in [25,35,45,55,65]:
 P=[]
 for f in F[590:]:
  a,b,s,p=c.connectedComponentsWithStats((f[205:275,283:357]<th).astype(n.uint8))
  if a<2:P.append([n.nan,n.nan]);continue
  P.append(p[1+s[1:,4].argmax()])
 P=n.array(P)
 u=residual(P[2:]-P[:-2])
 print(th,[(f,u[f-592].round(2).tolist()) for f in [720,815,865,984,1002]])
