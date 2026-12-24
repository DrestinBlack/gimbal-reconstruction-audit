exec(open('audit.py').read().split('g=np.unique')[0])
import cv2 as cv
cv.setNumThreads(1)
cap=cv.VideoCapture(str(base.parent/'a/navy.wmv'))
frames=[]
for z in range(1031):
 success,x=cap.read();assert success
 if z%5==0:
  x=x[:,:,1].astype('f')
  frames.append(cv.GaussianBlur(x,(5,5),1)-cv.GaussianBlur(x,(21,21),5))
out=[]
for k,(a,b) in enumerate(zip(frames,frames[1:])):
 if k==74:continue
 for y in [115,303,346]:
  for x in range(180,450,37):
   q=cv.matchTemplate(b[y-41:y+42,x-62:x+63],a[y-19:y+20,x-19:x+20],cv.TM_CCOEFF_NORMED)
   _,v,_,(j,h)=cv.minMaxLoc(q)
   if v<.55 or j in (0,86) or h in (0,44):continue
   def sub(x,i):
    a,b,c=x[i-1:i+2];return .5*(a-c)/(a+c-2*b+1e-10)
   out.append([k,x,y,j-43+sub(q[h],j),h-22+sub(q[:,j],h),v])
np.savetxt(base/'fresh.csv',out,delimiter=',',header='index,x,y,dx,dy,ncc')
