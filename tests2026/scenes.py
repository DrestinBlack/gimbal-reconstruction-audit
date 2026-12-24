exec(open('ocean.py').read().split('rows=[]')[0])
import json
def norm(v):return v/np.linalg.norm(v,axis=1)[:,None]
def angles(n,shift):
 j=json.load(open('scene%d.json'%n))
 p,tg,c,m=[np.array(j[k])[390+shift:1022+shift] for k in ['platform_ecef_m','target_ecef_m','frame_center_ecef_m','camera_basis_ecef']]
 up=norm(p*[1,1,1.0067395])
 ray=norm(tg-p)
 right=norm(np.cross(ray,up));down=np.cross(ray,right)
 v=c[:-1]-p[1:]
 def ang(x,y):return np.arctan2(dot(v,y[1:]),dot(v,x[1:]))/d
 def delta(x,y):
  def proj(z,k):return dot(z,k[1:])/dot(z,ray[1:])
  return proj(v,x)-proj(tg[1:]-p[1:],x),proj(v,y)-proj(tg[1:]-p[1:],y)
 # remove the finite initial offset by comparing bearings relative to tracked target at both times
 def step(axis):
  return dot(v,axis[1:])/dot(v,ray[1:])-dot(c[:-1]-p[:-1],axis[:-1])/dot(c[:-1]-p[:-1],ray[:-1])
 return np.arctan2(step(down),step(right))/d,np.arctan2(-dot(m[:,:,0],up),dot(m[:,:,1],up))[:-1]/d
out=[]
for n,shift in itertools.product([527,700],[0,1,2]):
 pred,roll=angles(n,shift)
 print(n,shift,'check',pred[[0,200,-1]],roll[[0,200,-1]])
 for strip in range(3):
  m=solve(370,3.6,0,0,strip)[0]
  group=lambda x:np.median(x[:630].reshape(-1,30),1)
  r=np.vstack([m[0],m[2:],m[0]+group(roll)])-group(pred)
  print('rms',np.sqrt((r*r).mean(1)).round(2),'centered',r.std(1).round(2))
  out.extend([[n,shift,strip,sample[k],group(pred)[k],group(roll)[k],*r[:,k]] for k in range(21)])
np.savetxt('scenes.csv',out,delimiter=',',header='scene,shift,strip,frame,theta,roll,raw,bank,additive,projected,basis')
