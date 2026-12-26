"""Randomized cloud imaging challenge. Run from phase3 with ../inputs/attitude.csv and ../geometry.csv."""
import numpy as np, cv2 as cv, multiprocessing as mp, os
from pathlib import Path
cv.setNumThreads(1)
G=np.loadtxt('../geometry.csv',delimiter=',',skiprows=1)
A=np.loadtxt('../inputs/attitude.csv',delimiter=',',skiprows=1)
D=np.pi/180
B,Z=A[:,2]*D,A[:,1]*D
P=D*3.6/np.cos(B)
def rolls(b,z,p):
    from numpy import sin,cos
    e=-2*D
    right=-sin(b)*cos(z)+sin(p)*cos(b)*sin(z)
    up=sin(b)*sin(e)*sin(z)+sin(p)*cos(b)*sin(e)*cos(z)+cos(p)*cos(b)*cos(e)
    return np.array([b-np.arctan(np.tan(p)*sin(z)),np.arctan2(-right,up)])
nominal=rolls(B,Z,P)
# Optical axis at start, transverse and vertical coordinate basis
az=np.arctan2(G[0,4],G[0,5])
front=np.array([np.sin(az),np.cos(az)])
side=np.array([np.cos(az),-np.sin(az)])
def generate(i):
    rng=np.random.default_rng(761300+i)
    high=(i%100)//10==0
    w=426 if high else 160
    h=240 if high else 90
    n=104 if high else 53
    t=np.linspace(0,1,n)
    interp=lambda y:np.interp(t,np.linspace(0,1,104),y)
    mode=i%10//5
    drop=[0,.35,-.35,0,0][i%5]

    phase=1-(1-t)**1.65
    sweep=rng.uniform(2.6,3.8)
    angle=-D*sweep*phase
    depression=D*(2+drop*t)
    bank=B+rng.normal(0,.25)*D
    pitch=rng.uniform(2,5)*D/np.cos(bank)
    roll=interp(rolls(bank,Z,pitch)[mode])+D*(rng.uniform(-.6,.6)+t*rng.uniform(-.45,.45))
    fov=rng.uniform(.34,.36)
    focal=w/(2*np.tan(fov*D/2))
    x=interp(G[:,1:3]@side)-rng.uniform(-.7,.7)*t
    y=interp(G[:,1:3]@front)-rng.uniform(-.7,.7)*t
    distance=rng.uniform(62,95)
    depths=distance*np.linspace(.88,1.12,8 if high else 2)
    # Co-moving cloud sheets with multi-scale density fields. Slant depths in NM.
    scale=w/(D*.35)
    size=(3*w,16*w)
    layers=[]
    for depth in depths:
        im=np.zeros(size,np.float32)
        for k in [5,12,31,70]:
            im+=cv.resize(rng.standard_normal((k*3,k*10),dtype=np.float32),size[::-1],interpolation=cv.INTER_CUBIC)*(5/k)**.42
        layers.append(im)
    Y,X=np.mgrid[:h,:w].astype('float32')
    X=(X-w/2)/focal.astype('float32') if hasattr(focal,'astype') else (X-w/2)/focal
    Y=(Y-h/2)/np.float32(focal)
    X=X.astype('float32')
    file=Path('scratch')/str(i)
    images=[]
    for j in range(n):
        c,s=np.float32(np.cos(roll[j])),np.float32(np.sin(roll[j]))
        u,v=c*X+s*Y,-s*X+c*Y
        a,b=np.float32(np.cos(angle[j])),np.float32(np.sin(angle[j]))
        m,l=np.float32(np.cos(depression[j])),np.float32(np.sin(depression[j]))
        forward=m-l*v
        inv=1/(a*forward-b*u)
        rx=(b*forward+a*u)*inv
        rz=(l+m*v)*inv
        pix=np.zeros_like(X)
        for depth,layer in zip(depths,layers):
            k=np.float32((depth-y[j])*scale/depth)
            xx=rx*k+np.float32(x[j]*scale/depth+w*10)
            zz=rz*k+np.float32(1.5*w-scale*np.tan(2*D))
            pix+=cv.remap(layer,xx,zz,cv.INTER_LINEAR,borderMode=cv.BORDER_REFLECT_101)
        pix*=np.float32(21/np.sqrt(len(layers)))
        pix=cv.GaussianBlur(pix,(5,5),.9)
        pix+=rng.standard_normal(pix.shape,dtype=np.float32)*2.5
        images.append(np.clip(128+pix,0,255).astype('uint8'))
    np.save(str(file),images)
    return i,mode,drop,high,distance,fov,sweep
def measure(i):
    images=np.load('scratch/%s.npy'%i)
    n,h,w=images.shape
    t=np.linspace(0,1,n)
    pred=[]
    matches=[]
    for src,dst in zip(images,images[1:]):
        x=w//3;y=h//3
        M=cv.matchTemplate(dst,src[y:h-y,x:w-x],cv.TM_CCOEFF_NORMED)
        _,val,_,(a,b)=cv.minMaxLoc(M)
        def sub(p,q,r):return .5*(p-r)/(p-2*q+r+1e-12)
        dx=a-x+(sub(*M[b,a-1:a+2]) if 0<a<M.shape[1]-1 else 0)
        dy=b-y+(sub(*M[b-1:b+2,a]) if 0<b<M.shape[0]-1 else 0)
        matches.append((dx-1j*dy)*.35/w)
    for r in nominal:
        phi=np.interp(t,np.linspace(0,1,104),r)
        pred.append(np.sum(matches*np.exp(.5j*(phi[1:]+phi[:-1]))).imag)
    return i,*pred
def run(i):
    truth=generate(i)
    result=measure(i)
    if i>=10:os.unlink('scratch/%s.npy'%i)
    return truth,result
if __name__=='__main__':
    Path('scratch').mkdir(exist_ok=True)
    with mp.Pool(6) as pool:
        data=pool.map(run,np.random.default_rng(27).permutation(1000),chunksize=2)
    truth,pred=zip(*data)
    np.savetxt('predictions.csv',pred,delimiter=',',fmt=['%d','%.8f','%.8f'],header='id,additive,projection',comments='')
    np.savetxt('scratch/key.csv',truth,delimiter=',',fmt='%.9g',header='id,mode,drop,high,depth,fov,sweep',comments='')
