exec(open('ocean.py').read().split('rows=[]')[0])
rows=[]
for hd in range(0,360,5):
 m,e,s,vt,n=solve(370,3.6,101*np.sin(hd*d),101*np.cos(hd*d),1)
 err=m[[0,2,3,4]]-m[1]
 rows.append([hd,*np.sqrt((err**2).mean(1)),*err.std(1)])
np.savetxt('wind.csv',rows,delimiter=',',header='to_relative,raw,bank,add,projected,raw_sd,bank_sd,add_sd,proj_sd')
x=np.array(rows)
print('best',x[:,1:].min(0),'winner',np.bincount(x[:,1:5].argmin(1)))
S=np.genfromtxt('scenes.csv',names=True,delimiter=',')
res=[]
for sec,az0,b0,fr,alt in [(124,45,-.1,-2.56,-2.13),(128,49,-12.11,-2.75,-8.91),(132,49,-14.36,-2.83,-10.19),(137,53,-15.45,-2.97,-10.37),(141,56,-15.98,-3.08,-10.18)]:
 k=np.argmin((A/d+az0)**2+(b/d+b0)**2)
 p=3.6*d/np.cos(b0*d);B=b0*d;a0=-az0*d
 proj=np.arctan2(np.sin(B)*np.cos(a0)+np.cos(B)*np.sin(p)*np.sin(a0),(np.sin(B)*np.sin(a0)-np.cos(B)*np.sin(p)*np.cos(a0))*np.sin(E[k])+np.cos(B)*np.cos(p)*np.cos(E[k]))/d
 j=S[(S['scene']==527)&(S['shift']==1)&(S['strip']==1)]
 z=np.interp(f[k],j['frame']+15,j['raw'])
 res.append([sec,az0,b0,fr,alt,f[k],E[k]/d,proj,z,z+b0+fr,z+alt])
print(np.round(res,2))
np.savetxt('display.csv',res,delimiter=',',header='sec,left,bank,frustum,alternate,approxFrame,dep,projected,rawError,addError,alternateError')
