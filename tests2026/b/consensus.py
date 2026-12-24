exec(open('audit.py').read().split('g=np.unique')[0])
data=np.loadtxt(base/'fresh.csv',delimiter=',',skiprows=1)
def mag(x):return np.sqrt(np.mean(np.sum(x*x,axis=1)))
res=[]
for floor in [.55,.65,.75]:
 m=data[data[:,5]>=floor]; centerflow=np.array([np.median(m[m[:,0]==k,3:5],axis=0) if (m[:,0]==k).any() else [0,0] for k in range(206)]); m=m[np.linalg.norm(m[:,3:5]-centerflow[m[:,0].astype(int)],axis=1)<2.5]
 i=m[:,0].astype(int);q=np.bincount(i)[i]>=5
 m=m[q];i=i[q];j=i+1
 delta,sky,theta=load_obs()
 def cvt(k,p):return rotate(p-center,D*theta[F[k],2])-delta[F[k]]
 obj.i,obj.j=i,j
 obj.p=cvt(i,m[:,1:3]);obj.q=cvt(j,m[:,1:3]+m[:,3:5])
 obj.dt=T[j]-T[i];obj.solve=lambda a:None
 def dm(a):return a-np.column_stack([np.bincount(i,x)[i]/np.bincount(i)[i] for x in a.T])
 flow=obj.q-obj.p
 valid=np.linalg.norm(dm(flow),axis=1)<5
 def residual(key):
  par=np.array(list(models['smooth']['parameters'].values()))
  if key=='removed':par=par[:12]
  if key=='zero':return dm(flow)
  return dm(obj.simulate(par,True)['local'])
 a,b,c=[residual(k) for k in ['zero','removed','smooth']]
 for mask in [i>=0,valid]:
  print(floor,sum(mask),*[round(mag(x[mask]),5) for x in (a,b,c,c-b)])
  for k in np.unique(i[mask]):
   z=mask&(i==k)
   res.append([floor,int(mask is valid),k*5,sum(z),*[mag(x[z]) for x in (a,b,c,c-b)]])
np.savetxt(base/'consensus.csv',res,delimiter=',',header='ncc,clip,frame,n,translation,removed,smooth,difference')
