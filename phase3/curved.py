"""Sensitivity of a straight level target to Earth curvature and an observer velocity offset."""
import numpy as np,pandas as pd
D=np.pi/180
fit=pd.read_csv('fit.csv').iloc[-1]
g=np.loadtxt('../geometry.csv',delimiter=',',skiprows=1)
t=np.arange(104)/3
def unit(a):return np.array([np.sin(a*D),np.cos(a*D),0])
def tangent(pos):
    z=pos/np.linalg.norm(pos,axis=1)[:,None]
    x=np.cross([0,1,0],z);x/=np.linalg.norm(x,axis=1)[:,None]
    return x,np.cross(z,x),z
def rotate(x):
    return np.stack([x@unit(-20),x@unit(70)],axis=1)
rows=[]
for radius in [3440.065,3440.065*7/6,1e8]:
    R=radius+25000/6076.12
    start=np.r_[g[0,4:6]/np.linalg.norm(g[0,4:6])*fit.horizontal_nm,R-fit.horizontal_nm*np.tan(2*D)]
    r=np.linalg.norm(start)
    vel=unit(fit.heading_deg);vel-=start*(start@vel)/r**2
    ang=t*fit.speed_kt/3600/r
    target=start*np.cos(ang[:,None])+vel/np.linalg.norm(vel)*r*np.sin(ang[:,None])
    for offset in [0,-30,30]:
        for wind in [-35,55]:
            observer=g[:,1:4]+t[:,None]*unit(wind)*offset/3600
            observer[:,2]=np.sqrt(R**2-np.sum(observer[:,:2]**2,axis=1))
            x,y,z=tangent(observer)
            v=target-observer
            u=v/np.linalg.norm(v,axis=1)[:,None]
            az=np.arctan2((u*x).sum(1),(u*y).sum(1))
            el=np.arcsin((u*z).sum(1))
            ray=np.stack([np.sin(az),np.cos(az),az*0],axis=1)
            cross=unit(70)
            dist=((8*np.cos(2*D)*ray[0]-g[:,1:4])@cross)/(ray@cross)
            progress=(g[:,1:4]+ray*dist[:,None])@unit(-20)
            rows.append([radius,offset,wind,(el[0]-el[-1])/D,(progress[9]-progress[0])*1200,(progress[-1]-progress[-10])*1200])
df=pd.DataFrame(rows,columns='radius_nm velocity_error_kt direction_deg net_drop_deg first_kt last_kt'.split()).drop_duplicates(['radius_nm','velocity_error_kt','direction_deg'])
df.to_csv('curved.csv',index=False,float_format='%.8f')
print(df.to_string(index=False))
