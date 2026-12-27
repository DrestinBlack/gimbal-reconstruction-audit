"""Regenerate the numerical geometry from the pinned third-party table."""
import csv, hashlib, sys
# Reimplementation of https://github.com/ypeings/Gimbal-UAP/blob/0ed79b37dafc5f263ee24102ba7cc41310e5180f/Gimbal_LoS_main.py
from pathlib import Path
import numpy as np

def rebuild(source):
    assert hashlib.sha256(Path(source).read_bytes()).hexdigest() == 'f1f7e3365dbdf8281d9d9566f392aff5adcae460431b8357a81f8394e3822a55'
    f, bank, az, n, ias = np.loadtxt(source,skiprows=1).T
    assert np.all(f == 1+10*np.arange(104))
    rad = 3.14159/180  # historical convention
    def u(a):
        return np.stack((np.sin(a*rad),np.cos(a*rad)),axis=-1)
    v = np.interp(ias,[238,239,240,241,242],[363,364,366,367,369])
    h = np.r_[0,np.cumsum((1091*np.tan(bank*rad)/v)[:-1]/3)]
    wind = -120*u(-35)
    obs = np.vstack(([0,0],np.cumsum((u(h)*v[:,None]+wind)[1:]/10800,axis=0)))
    ok = np.isfinite(n)
    bearings = -az[:5].mean()-.35*np.interp(f,f[ok],n[ok])
    el = (-2+np.arange(104)*.05/104)*rad
    rays = np.c_[u(bearings)*np.cos(el[:,None]),np.sin(el)]
    normal = u(70)
    ground = np.c_[obs,np.zeros(len(f))]
    r = ((8*rays[0,:2]-obs)@normal)/(rays[:,:2]@normal)
    linear = np.linspace(8,r[-1],len(r))
    # Check the change in imposed sweep rate on either side of model label 131.
    j = np.flatnonzero(f[ok] == 131).item()
    rates = .35 * 30 * np.diff(n[ok]) / np.diff(f[ok])
    np.testing.assert_allclose(rates[j-1:j+1], [.175, .13125])
    i = np.flatnonzero(f == 131).item()
    dv = linear[i]*1852*np.cos(el[i])*abs(rates[j]-rates[j-1])*rad
    assert 11.1 < dv < 11.2 and 3.39 < 3*dv/9.80665 < 3.41
    # Reproduce the historical discrete heading search separately for timing.
    grid = [8.]
    for i in range(1,len(f)):
        test = np.arange(grid[-1]-.05,grid[-1]+.05,.0001)
        dx,dy = (obs[i]-obs[i-1]+test[:,None]*rays[i,:2]-grid[-1]*rays[i-1,:2]).T
        grid.append(test[np.argmin(abs(np.arctan(dx/dy)/rad+20))])
    return np.c_[f,ground,rays,r,linear,grid],wind

if __name__ == '__main__':
    A,wind = rebuild(sys.argv[1])
    root = Path(__file__).resolve().parent
    saved = np.loadtxt(root/'data/geometry.csv',delimiter=',',skiprows=1)
    assert np.max(abs(A-saved)) < 1e-8
    print('All 104 rows regenerated from the pinned input.')
