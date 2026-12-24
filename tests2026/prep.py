import cv2 as c,numpy as np
c.setNumThreads(1)
cap=c.VideoCapture('gf.wmv');a=[]
while True:
 ok,x=cap.read()
 if not ok:break
 a.append(x[:,:,1])
a=np.array(a);print(a.shape);np.save('raw.npy',a)
tiles=[]
for i in range(300,len(a),30):
 x=a[i];y=np.hstack([x[40:62,296:354],x[215:237,130:185],x[145:167,405:480],x[415:437,150:215],x[226:248,300:340]])
 tiles.append(np.pad(y,((1,1),(30,0))))
 c.putText(tiles[-1],str(i),(0,15),0,.34,255)
c.imwrite('hud.png',np.vstack(tiles))
c.imwrite('check.png',np.hstack([x[100:310,195:435] for x in a[[360,510,780,1020]]]))
