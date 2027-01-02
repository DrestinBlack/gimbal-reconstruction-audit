"""Gimbal - dynamic demand conditional on reference observer, not type certification."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from scipy.optimize import least_squares
from scipy.signal import savgol_filter
from zipfile import ZipFile
here=Path(__file__).resolve().parent
source=Path(sys.argv[1] if len(sys.argv)>1 else here.parent/'input')
z=ZipFile(source/'tim.zip')
p=ZipFile(source/'pol.zip')
ref=pd.read_csv(z.open('reference.csv'))
tracks=pd.read_csv(p.open('tracks.csv'))
adj=pd.read_csv(z.open('retuned.csv')).query('start==7.5 and closure<7').iloc[0]
f,bank,az,n,ias=np.loadtxt(z.open('input.txt'),skiprows=1).T
frame=(f-1).astype(int)
assert np.array_equal(frame,np.arange(0,1031,10))
time=frame/30; N=104; dt=1/3
rad=np.pi/180; R=6378620.; NM=1852.; kt=NM/3600; g=9.80665
def norm(v):return np.linalg.norm(v,axis=-1)
def unit(a):return np.stack([np.sin(a*rad),np.cos(a*rad)],axis=-1)
def los(b,e):return np.c_[unit(b)*np.cos(e*rad)[:,None],np.sin(e*rad)]
def head(u):return np.arctan2(u[...,0],u[...,1])/rad
def rms(x):return np.sqrt(np.mean(x*x))
def dot(x,y):return np.sum(x*y,axis=1)
tas=np.interp(ias,np.arange(238,243),[363,364,366,367,369])
h=np.r_[0,np.cumsum(1091*np.tan(3.14159*bank/180)[:-1]/tas[:-1]/3)]
jet=ref[['jet_x_nm','jet_y_nm']].values*NM
def shell(xy,r):return np.c_[xy,np.sqrt(r*r-norm(xy)**2)-R]
Cs=shell(jet,R);Cf=np.c_[jet,np.zeros(N)]
B=ref.bearing_deg.values;E=ref.elevation_deg.values
# Reference uses 3.14159 for angular conversion.
LOS=los(B*3.14159/np.pi,E*3.14159/np.pi)
wind=-120*kt*unit(-35)
def level(distance,psi,speed):
 p=distance*NM*los(np.array([-53.6]),np.array([-2.]))[0]
 xy=p[:2]+time[:,None]*(speed*kt*unit(psi)+wind)
 return shell(xy,norm(p+[0,0,R]))
def fit(d):
 def residual(q):
  x=level(d,*q)-Cs
  return ((x/norm(x)[:,None]-LOS)[:72]).ravel()/rad
 res=min((least_squares(residual,[a,350],bounds=([-180,250],[180,500]),ftol=1e-12,gtol=1e-12) for a in [-130,-75,-30,80,150]),key=lambda y:y.cost)
 return res.x
def demands(X,wx,span=13,flat=False):
 def derivative(order):
  return savgol_filter(X,span,3,deriv=order,axis=0,delta=dt,mode='interp')
 v=derivative(1)
 a=derivative(2)
 vertical=np.tile([0.,0.,1.],(N,1)) if flat else (X+[0,0,R])/norm(X+[0,0,R])[:,None]
 wind3=np.c_[np.tile(wx,(N,1)),-(vertical[:,:2]@wx)/vertical[:,2]]
 va=v-wind3
 speed=norm(va)
 h=va/speed[:,None]
 right=np.cross(h,vertical)
 right/=norm(right)[:,None]
 up=np.cross(right,h)
 F=a+g*vertical
 bank=np.degrees(np.arctan2(dot(F,right),dot(F,up)))
 load=np.hypot(dot(F,right),dot(F,up))/g
 return dict(speed_kt=speed/kt,ground_kt=norm(v[:,:2])/kt,air_heading_deg=head(va),climb_fpm=dot(v,vertical)*60/.3048,bank_deg=bank,load_g=load,accel_g=norm(a)/g,energy_Wkg=dot(F,va),axial_g=dot(F,h)/g,flight_path_deg=np.arcsin(dot(h,vertical))/rad),h
allknots=[];sensitivity=[];scans=[];envelopes=[]
def score(name,C,T,flat=False):
 delta=T-C
 U=delta/norm(delta)[:,None]
 b=head(U);e=np.arcsin(U[:,2])/rad
 r=norm(delta)/NM
 if name in tracks:np.testing.assert_allclose(tracks[name][::10],r,rtol=0,atol=1e-7)
 alt=25000+(T[:,2] if flat else norm(T+[0,0,R])-R)/.3048
 vals,A=demands(T,wind,flat=flat)
 z=dict(path=name,index0=frame,time_s=time,observer_x_m=C[:,0],observer_y_m=C[:,1],observer_z_m=C[:,2],target_x_m=T[:,0],target_y_m=T[:,1],target_z_m=T[:,2],heading_deg=h,bearing_deg=b,elevation_deg=e,range_nm=r,altitude_ft=alt,
  az_display_deg=-az,az_err_deg=b-h+az,el_err_deg=e+2,los_err_deg=np.arccos(np.clip(dot(U,LOS),-1,1))/rad,aspect_deg=np.arccos(np.clip(dot(U,A),-1,1))/rad,**vals)
 a=pd.DataFrame(z)
 allknots.append(a)
 for span in [7,13,21]:
  for speed,wdeg in [(90,-35),(120,-35),(150,-35),(120,-50),(120,-20)]:
   m,H=demands(T,-speed*kt*unit(wdeg),span,flat)
   # Explicitly assumed aerodynamic screens, not measured aircraft parameters.
   for config,rho,ws,cl_limit,tw_limit,bank_limit,load_limit in [('example',.60,2000,1.5,.4,60.,2.5),('relaxed',.70,1000,2.5,.8,75.,4.)]:
    q=.5*rho*(m['speed_kt']*kt)**2
    cl=m['load_g']*ws/q
    tw=m['axial_g']+q*(.02+.05*cl**2)/ws
    ok=(cl<=cl_limit)&(abs(m['bank_deg'])<=bank_limit)&(m['load_g']<=load_limit)&(tw>=0)&(tw<=tw_limit)
    envelopes.append(dict(path=name,span=span,wind_kt=speed,wind_from=wdeg,config=config,max_CL=max(cl),min_TW=min(tw),max_TW=max(tw),max_W_S_at_CL_limit=min(cl_limit*q/m['load_g']),CL_exceedances=sum(cl>cl_limit),airbrake_nodes=sum(tw<0),thrust_exceedances=sum(tw>tw_limit),bank_exceedances=sum(abs(m['bank_deg'])>bank_limit),load_exceedances=sum(m['load_g']>load_limit),pass_nodes=sum(ok),pass_all=all(ok)))
   # Check positional distortion caused by the derivative smoother.
   smooth=savgol_filter(T,span,3,axis=0,mode='interp')-C
   err=np.arccos(np.clip(dot(U,smooth)/norm(smooth),-1,1))/rad
   sensitivity.append(dict(path=name,span=span,wind_kt=speed,wind_from=wdeg,minimum_speed=m['speed_kt'].min(),maximum_speed=m['speed_kt'].max(),peak_load=m['load_g'].max(),peak_abs_bank=abs(m['bank_deg']).max(),peak_acceleration_g=m['accel_g'].max(),peak_abs_axial_g=abs(m['axial_g']).max(),peak_power_Wkg=m['energy_Wkg'].max(),min_power_Wkg=m['energy_Wkg'].min(),peak_climb_fpm=abs(m['climb_fpm']).max(),max_smooth_los_deg=err.max(),max_smooth_shift_m=norm(smooth-delta).max()))
 for prefix,select in [('all',slice(None)),('first',slice(None,72)),('last',slice(72,None))]:
  k=a.iloc[select]
  scans.append(dict(path=name,segment=prefix,az_rms_deg=rms(k.az_err_deg),az_inside=np.sum(abs(k.az_err_deg)<=.5),el_rms_deg=rms(k.el_err_deg),el_inside=np.sum(abs(k.el_err_deg)<=.5),los_rms_deg=rms(k.los_err_deg),n=len(k),aspect_start=k.aspect_deg.iloc[0],aspect_end=k.aspect_deg.iloc[-1],aspect_min=k.aspect_deg.min(),aspect_max=k.aspect_deg.max(),min_ground_kt=k.ground_kt.min(),min_alt_ft=k.altitude_ft.min(),max_alt_ft=k.altitude_ft.max(),end_range=k.range_nm.iloc[-1]))
for name in ['PRI3','adjusted']:
 score(name,Cf,Cf+tracks[name].values[::10,None]*NM*LOS,True)
score('jet24.7',Cs,level(24.7,-70.98038547660822,250))
for r in [8,24.7]:
 pars=fit(r)
 print('level',r,*pars)
 score('level'+str(r),Cs,level(r,*pars))
a=pd.concat(allknots,ignore_index=True)
a.to_csv(here/'knots.csv',index=False,float_format='%.11g')
def full(v):
 n=np.arange(1031)
 result=pd.DataFrame({k:np.interp(n,frame,v[k]) for k in v.columns if k!='path'})
 result.insert(0,'path',v.path.iloc[0])
 result['index0']=n
 return result
pd.concat([full(v) for v in allknots]).to_csv(here/'tracks.csv',index=False,float_format='%.11g')
s=pd.DataFrame(sensitivity);s.to_csv(here/'sensitivity.csv',index=False,float_format='%.9g')
t=pd.DataFrame(scans);t.to_csv(here/'scores.csv',index=False,float_format='%.9g')
print(t.round(3).to_string(index=False));print(s.query('span==13 and wind_kt==120 and wind_from==-35').round(3).to_string(index=False))

w=pd.DataFrame(envelopes); w.to_csv(here/'screen.csv',index=False,float_format='%.9g')
print(w.query('span==13 and wind_kt==120 and wind_from==-35').round(3).to_string(index=False))
print(w.groupby(['path','config']).pass_all.sum())
assert np.max(abs(a.loc[a.path=='jet24.7','speed_kt']-250))<.01
assert np.max(abs(a.loc[a.path=='level24.7','climb_fpm']))<.01
assert np.max(abs(a.loc[a.path=='PRI3','los_err_deg']))<1e-5
