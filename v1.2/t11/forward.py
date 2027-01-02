"""Target-angle-free forward test. Run from this directory. Requires numpy, pandas."""
import numpy as np, pandas as pd
from pathlib import Path
from hashlib import sha256
from itertools import product
from urllib.request import urlopen
base='https://raw.githubusercontent.com/HeraldOTSS/UAP-Reconstructions/dc201fff270bd99ccb66d310d6105e42d2216fd8/Gimbal/04-Projected-Vertical/replay/gimbal/'
def fetch(name):
    path=Path('../input/Gimbal/04-Projected-Vertical/replay/gimbal')/name
    data=path.read_bytes() if path.exists() else urlopen(base+name).read()
    assert sha256(data).hexdigest()==hashes[name]
    return data
hashes={'attitude.csv':'98c6e803168d5a94ac15d42f43c227f36bd6be126222647a030704cac042cbaa'}
import io
import json
hashes["hud_pixels.json"]="e4a08afb1e31c9843db69423df4ee858d70294d93e443307ac79370d3db03b3f"
f=np.arange(1031)
t=pd.read_csv(io.BytesIO(fetch('attitude.csv')))
az=np.interp(f,t.frame,t.az_display_deg)
bank=np.interp(f,t.frame,t.bank_deg)
def azimuth(span):
    if not span:return az
    a=np.pad(az,span,'edge')
    return np.convolve(a,np.ones(span*2+1)/(span*2+1),'valid')
def geometry(az,bank,base_pitch=3.6,el=-2.0):
    a=np.deg2rad(az)
    b=np.deg2rad(bank)
    p=np.deg2rad(base_pitch)/np.cos(b)
    e=np.deg2rad(el)+np.zeros_like(a)
    sa,ca=np.sin(a),np.cos(a)
    sp,cp=np.sin(p),np.cos(p)
    se,ce=np.sin(e),np.cos(e)
    sb,cb=np.sin(b),np.cos(b)
    # Coordinates right, forward, up. Positive b = left bank.
    look=np.array([sa*ce,ca*ce,se])
    right=np.array([ca,-sa,sa*0])
    up=np.array([-sa*se,-ca*se,ce])
    nose=np.array([sp*0,cp,sp])
    plane_up=np.array([-sb,-sp*cb,cp*cb])
    def dot(x,y):return (x*y).sum(axis=0)
    def theta(x):return np.rad2deg(np.unwrap(np.arctan2(dot(x,right),dot(x,up))))
    assert np.max(np.abs(dot(look,right)))<1e-10
    assert np.max(np.abs(dot(look,up)))<1e-10
    assert np.max(np.abs(dot(plane_up,nose)))<1e-10
    roll=-theta(plane_up)
    radial=theta(nose)
    off=np.rad2deg(np.arccos(np.clip(dot(nose,look),-1.,1.)))
    # Independent cross-check rotating into display axes via the horizontal perpendicular to look and aircraft up
    v1=np.cross(look.T,plane_up.T).T; v2=np.cross(v1.T,look.T).T
    alternative=np.rad2deg(np.unwrap(np.arctan2(dot(v1,nose),dot(v2,nose))))
    assert abs((alternative-radial-roll+180)%360-180).max()<1e-8
    return np.rad2deg(p),roll,radial,off
def change(x):return x-x[0]
def reset(ideal,off,limit):
    # Track with an inner-steering allowance. Above the limit, re-center immediately.
    outer=np.full(ideal.size,ideal[0])
    for i in range(1,len(ideal)):
        delta=np.deg2rad(ideal[i]-outer[i-1])
        need=abs(np.sin(np.deg2rad(off[i]))*np.sin(delta))
        outer[i]=ideal[i] if need>np.sin(np.deg2rad(limit)) else outer[i-1]
    return outer
p,roll,radial,off=geometry(az,bank)
optical=radial+roll
pred=pd.DataFrame(dict(frame=f,az=az,bank=bank,pitch=p,elevation=-2.,roll=roll,
                       off_axis=off,radial=radial,pred_change=change(optical),
                       radial_axis=(optical+180)%180-90,perpendicular_axis=(optical+90)%180-90,
                       fixed_screen=0.,world_level=change(roll),inverted=change(-optical)))
for l in [.5,1.,1.5,2.]:
    pred['reset_'+str(l)]=change(reset(optical,off,l))
hud=pd.DataFrame(json.loads(fetch("hud_pixels.json"))["rows"])
assert np.array_equal(hud.frame,f)
for span in (0,15,30):
    s=hud.az_deg.to_numpy()
    if span:s=np.convolve(np.pad(s,span,"edge"),np.ones(span*2+1)/(span*2+1),"valid")
    _,beta,r,_=geometry(s,-hud.bank_pixel_deg.to_numpy())
    pred["hud_"+str(span)]=change(beta+r)
pred.to_csv('prediction.csv',index=False,float_format='%.10f')
def variants():
    for pitch0,el,span in product([2.,3.6,5.],[-2.5,-2.,-1.5],[0,15,30]):
        p,b,r,d=geometry(azimuth(span),bank,pitch0,el)
        yield (pitch0,el,span),change(b+r)
if __name__=='__main__':
    print(pred.iloc[[0,300,600,700,815,875,915,985,-1]].round(2).to_string(index=False))
    list(variants())
