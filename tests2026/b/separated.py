from pathlib import Path
dest=Path.cwd()
src=Path('audit.py').read_text()
exec(src)
exec(straight[straight.index('names="range_nm'):straight.index('def rms(')])

initial=np.r_[base,[1.,1.,1.,0.,-1.,-3.]]
initial[:3]=[25,300,-68]
initial[11]=.98
idx=[0,1,2,11,*range(12,18)]
def split(c):
 l=Links(group=False)
 good=(F[l.j]<=c)|(F[l.i]>=c)
 for field in ['i','j','dt','p','q']:
  setattr(l,field,getattr(l,field)[good])
 delta=l.q-l.p
 w=np.ones(len(delta))
 for iteration in range(80):
  l.solve=accumulate(l.i,l.j,w)
  l.measured=l.solve(delta)
  e=delta-(l.measured[l.j]-l.measured[l.i])
  v=1/np.sqrt(1+np.sum(e**2,axis=1)/1.5**2)
  if np.max(abs(w-v))<1e-8:break
  w=v
 assert iteration<79
 return l
def rms(a):return np.sqrt(np.mean(a**2,axis=0))
