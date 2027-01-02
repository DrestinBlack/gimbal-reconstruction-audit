"""Forecast pixel coordinates from a fixed ground-relative camera and a drifting shell."""
import numpy as np,pandas as pd
from pathlib import Path
from zipfile import ZipFile
here=Path(__file__).resolve().parent
C=np.array([317.5,241.5])
F=428./(2*np.tan(np.deg2rad(.35/2)))
def reference():
    z=ZipFile(here.parent/'input/tim.zip')
    t=pd.read_csv(z.open('reference.csv'))
    n=np.arange(1031)
    p=np.array([np.interp(n,t.frame-1,t[c]) for c in ['jet_x_nm','jet_y_nm','bearing_deg','elevation_deg']]).T
    p[:,:2]*=1852.
    f=here.parent/'pvwork/gimbal/attitude.csv'
    if f.exists():a=pd.read_csv(f)
    else:a=pd.read_csv(here.parent/'input/Gimbal/04-Projected-Vertical/replay/gimbal/attitude.csv')
    A,B=[np.deg2rad(np.interp(n,a.frame,a[c])) for c in ['az_display_deg','bank_deg']]
    s,c=np.sin,np.cos
    P=np.deg2rad(3.6)/c(B)
    E=np.deg2rad(-2.)
    roll=np.arctan2(s(B)*c(A)-s(P)*c(B)*s(A),(s(B)*s(A)+s(P)*c(B)*c(A))*s(E)+c(P)*c(B)*c(E))
    return np.column_stack((p,np.rad2deg(roll)))
def basis(camera):
    s,c=np.sin,np.cos
    a,e,r=np.deg2rad(camera[:,2:5]).T
    ctr=np.c_[camera[:,:2],np.zeros(len(a))]
    ahead=np.c_[s(a)*c(e),c(a)*c(e),s(e)]
    right=np.c_[c(a),-s(a),0*a]
    down=np.c_[s(a)*s(e),c(a)*s(e),-c(e)]
    across=right*c(r[:,None])-down*s(r[:,None])
    below=right*s(r[:,None])+down*c(r[:,None])
    return ctr,np.stack((across,below,ahead),axis=-1)
def project(obs,camera,depth_m=2400.,wind_kt=120.):
    """Predict destination pixel coordinates from start pixels. Invalid rays return nan."""
    i,j=obs[['i','j']].values.astype(int).T
    ctr,B=basis(np.asarray(camera))
    d=np.c_[(obs[['x0','y0']].values-C)/F,np.ones(len(i))]
    ray=np.einsum('nij,nj->ni',B[i],d)
    a=np.sum(ray**2,axis=1)
    R=6371000.+7620.
    p=ctr[i]+[0.,0.,R]
    b=np.sum(p*ray,axis=1)
    c=np.sum(p**2,axis=1)-(R-depth_m)**2
    disc=b*b-a*c
    t=np.where((disc>=0)&(b<0),c/(-b+np.sqrt(np.maximum(0,disc))),np.nan)
    rad=np.radians(-35.)
    shift=((j-i)*(1001/30000)*wind_kt*(1852/3600))[:,None]*np.array([-np.sin(rad),-np.cos(rad),0])
    v=ctr[i]+ray*t[:,None]+shift-ctr[j]
    v=np.einsum('nji,nj->ni',B[j],v)
    return C+F*v[:,:2]/v[:,2,None]
if __name__=='__main__':
    cam=reference()
    pd.DataFrame(cam,columns='east_m north_m bearing_deg elevation_deg roll_deg'.split()).to_csv(here/'camera.csv',index_label='frame')
    q=pd.read_csv(here/'observations.csv')
    p=project(q,cam)
    print(p[:2],len(p),np.isfinite(p).all(),np.sqrt(np.mean(np.sum((p-q[['x1','y1']].values)**2,1))))
