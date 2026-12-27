"""Necessary along-track force proxy at multiple time scales, not a flight envelope."""
from pathlib import Path
import numpy as np
import csv

here = Path(__file__).resolve().parent
g = np.loadtxt(here.parent/'data/geometry.csv',delimiter=',',skiprows=1)
wind = -120 * np.array([np.sin(-35*3.14159/180),np.cos(-35*3.14159/180),0])*1852/3600
gravity = 9.80665
rows = []
for k in range(101):
    r = g[:,7]+(g[:,8]-g[:,7])*k/100
    position = 1852*(g[:,1:4]+g[:,4:7]*r[:,None])
    for lag in (1,3,6,9):
        dt=lag/3
        v=(position[lag:]-position[:-lag])/dt-wind
        centered=(v[lag:]+v[:-lag])/2
        speed=np.linalg.norm(centered,axis=1)
        specific=(v[lag:]-v[:-lag])/(dt*gravity)+[0,0,1]
        along=(specific*centered).sum(1)/speed
        normal=np.linalg.norm(specific-along[:,None]*centered/speed[:,None],axis=1)
        assert np.allclose(normal**2+along**2,(specific**2).sum(1))
        rows.append([k,round(dt,5),round(along.max(),5),round(along.min(),5),
                     round(normal.max(),5),int(g[lag+along.argmax(),0]),
                     int((along>70000/43340).sum()),int((along>70000/60000).sum())])
with (here/'flight.csv').open('w',newline='') as f:
    writer=csv.writer(f,lineterminator='\n')
    writer.writerow('curve_pct lag_s max_along min_along max_normal peak_label above_light above_60000'.split())
    writer.writerows(rows)
for i in range(4):
    a=np.array(rows[i::4])
    print(a[[0,100]],a[:,2].min(),(a[:,6]>0).sum())

# Repeat with a small controlled smoothing of position. Hold endpoints fixed.
effects=[]
for k in (0,100):
    r=g[:,7+k//100]
    p=1852*(g[:,1:4]+g[:,4:7]*r[:,None])
    for passes in range(7):
        line=p-1852*g[:,1:4]
        ranges=np.linalg.norm(line,axis=1)
        delta=np.linalg.norm(line/ranges[:,None]-g[:,4:7],axis=1)
        deviation=np.degrees(2*np.arcsin(delta/2))
        v=np.diff(p,axis=0)*3-wind
        u=v[1:]+v[:-1]
        u/=np.linalg.norm(u,axis=1)[:,None]
        force=np.diff(v,axis=0)*3/gravity+[0,0,1]
        demand=np.sum(force*u,axis=1)
        effects.append([k,passes,round(deviation.max(),7),round(abs(ranges-1852*r).max(),4),
                        round(demand.max(),5),round(demand.min(),5)])
        p[1:-1]=(p[:-2]+2*p[1:-1]+p[2:])/4
with (here/'sensitivity.csv').open('w',newline='') as f:
    writer=csv.writer(f,lineterminator='\n')
    writer.writerow('curve_pct passes max_direction_deg max_range_m max_along min_along'.split())
    writer.writerows(effects)
