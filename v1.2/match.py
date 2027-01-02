import cv2,numpy as np,pandas as pd
raw=np.load('raw.npy',mmap_mode='r')
cap=cv2.VideoCapture('input/m0.mp4')
def norm(q):
 v=q.astype('f').reshape(len(q),-1)
 v-=v.mean(1)[:,None]
 return v/np.linalg.norm(v,axis=1)[:,None]
refs=norm(raw[:,165:270,252:382])
clips=[]
for f in range(int(cap.get(7))):
 ok,img=cap.read()
 if f%5==0:clips.append(cv2.cvtColor(img,cv2.COLOR_BGR2GRAY))
clips=np.array(clips)
centers=[]
for i in [0,50,110,165]:
 v=clips[i][215:525,770:1150]
 best=(-1,)
 for scale in np.arange(1.41,1.54,.01):
  for j in range(600,1031,20):
   t=cv2.resize(raw[j,165:270,252:382],None,fx=scale,fy=scale)
   _,r,_,(x,y)=cv2.minMaxLoc(cv2.matchTemplate(v,t,cv2.TM_CCOEFF_NORMED))
   if r>best[0]:best=(r,x+770,y+215,t.shape[1],t.shape[0],j)
 print(best,flush=True)
 centers.append(best[1:5])
x,y,w,h=np.rint(np.median(centers,0)).astype(int)
a=norm(np.array([cv2.resize(z[y:y+h,x:x+w],(130,105),interpolation=cv2.INTER_AREA) for z in clips]))
r=a@refs.T
df=pd.DataFrame(dict(clip=np.arange(len(clips))*5,navy=r.argmax(1),corr=r.max(1)))
print(df.iloc[::12].to_string(index=False))
df.to_csv('out/clip.csv',index=False)
