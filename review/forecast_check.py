"""Sensitivity of the earlier horizontal forecast to speed limits and line heading."""
from pathlib import Path
import csv
import numpy as np
from scipy.optimize import least_squares

root=Path(__file__).resolve().parents[1]
g=np.loadtxt(root/'data/geometry.csv',delimiter=',',skiprows=1)
t=np.arange(len(g))/3
a=np.arctan2(g[:,4],g[:,5])
def unit(h):
    return np.array([np.sin(h),np.cos(h)])
def residual(p,model):
    r,s,h=p[:3]
    distance=t*s/3600
    if model=='reverse':
        distance=distance*(1-.5*t/h)
        h=-20
    elif model=='shaped':
        # Signed velocity s*(1-(t/h)**p), so h remains the stop time.
        power=p[4]
        distance=distance*(1-(t/h)**power/(1+power))
        h=p[3]
    elif model=='free_line':
        distance=distance*(1-.5*t/h)
        h=p[3]
    xy=r*unit(a[0])+distance[:,None]*unit(np.deg2rad(h))-g[:,1:3]
    return np.rad2deg(np.arctan2(xy[:,0],xy[:,1])-a)
rows=[]
for end in (64,74,84):
    for cap in (350,450,550,650,800):
        for model in ('far','near','reverse','free_line','shaped'):
            lo,hi=([20,150,-130],[50,cap,30]) if model=='far' else ([6,150,-130],[10,cap,30])
            if model in ('reverse','free_line','shaped'):
                lo[2],hi[2]=17,32
            if model in ('free_line','shaped'):
                lo.append(-130)
                hi.append(30)
            if model=='shaped':
                lo.append(1.)
                hi.append(4.)
            starts=[np.array(lo)+k*np.subtract(hi,lo) for k in (.15,.5,.85)]
            if model=='free_line':
                starts.extend([np.r_[q[:3],-20] for q in starts.copy()])
            if model=='shaped':
                starts.append(np.r_[previous,1.])
                starts.extend([[9,160,25,22,1.8],[8,250,24,-20,1.6],[9,200,29,0,3],[7,200,21,-60,2]])
            fits=[least_squares(lambda p:residual(p,model)[:end],q,bounds=(lo,hi),max_nfev=1500) for q in starts]
            best=min(fits,key=lambda f:f.cost)
            assert best.success
            v=residual(best.x,model)
            rms=lambda z:np.sqrt(np.mean(z*z))
            r,s,h=best.x[:3]
            previous=best.x.copy()
            heading=best.x[3] if model in ('free_line','shaped') else (-20 if model=='reverse' else h)
            stop=h if model in ('reverse','free_line','shaped') else ''
            rows.append([end,cap,model,r,s,heading,stop,best.x[4] if model=="shaped" else "",rms(v[:end]),rms(v[end:])])
with (root/'review/forecast_check.csv').open('w',newline='') as f:
    writer=csv.writer(f,lineterminator='\n')
    writer.writerow('train cap family initial_nm initial_ground_kt heading stop_s power train_deg future_deg'.split())
    writer.writerows(rows)
for i in range(0,len(rows),5):
    print(*rows[i][:2],*[round(r[-1],4) for r in rows[i:i+5]],round(rows[i][3],2),round(rows[i+3][5],2))
