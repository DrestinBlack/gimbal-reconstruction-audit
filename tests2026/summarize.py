from pathlib import Path
import numpy as np
import csv
def table(name):return np.genfromtxt(name+'.csv',names=True,delimiter=',',dtype=None,encoding='utf8').view(np.recarray)
def save(name,cols,rows):
 with open(name+'.csv','w',newline='') as f:
  w=csv.writer(f,lineterminator='\n');w.writerow(cols.split());w.writerows([[round(float(v),6) for v in r] for r in rows])
x=table('b/finalfit')
a=x[(x.cut==1030)&(x.fixed==0)]
b=x[x.cut==700];c=x[x.cut==800];s=table('b/shared');f=table('b/fixed')
straight=table('b/equal');st=straight[(straight.cut==1030)&(straight.roll==1)]
assert all(np.array_equal(a.nm,i.nm) for i in [b,c,s,f,st])
for i in [a,b,c,s,f]:
 assert np.all(i.success) and np.min(i.disc)>0 and np.min(i.visible)>0 and np.min(i.behind)>0 and np.min(i.clear)>200
valid=(st.success==1)&(st.disc>0)&(st.visible>0)&(st.behind_nm>0)&(st.clear_ft>200)
save('comparison','nm fitX fitY later700X later700Y later800X later800Y sharedX sharedY fixedX fixedY azFraction elFraction white black speed heading ratio turn netG CL TW maxKnot straightX straightY straightValid',zip(a.nm,a.x,a.y,b.lateX,b.lateY,c.lateX,c.lateY,s.x,s.y,f.x,f.y,a.az,a.el,a.white,a.black,a.kt,a.heading,a.ratio,a.turn,a.net_g,a.CL,a.TW,np.max(abs(np.array([a['r%d'%j] for j in range(6)])),0),st.x,st.y,valid))
q=table('a/profiles');sel=q[(q.mode=='line')&(q.law=='additive')&(q.window==21)]
save('vertical','nm rms lateRMS minFt endFt minKt maxKt peakCL',zip(sel.R,sel.rms,sel.late_rms,sel.min_ft,sel.end_ft,sel.min_kt,sel.max_kt,sel.CL))
u=table('scenes');rows=[]
for n in [527,700]:
 for strip in range(3):
  r=u[(u.scene==n)&(u.strip==strip)&(u.shift==1)]
  rows.append([n,strip,*[np.mean(r[k]**2)**.5 for k in ['raw','bank','additive','projected','basis']]])
save('sea','scene strip raw bank additive projected fittedBasis',rows)
o = table('ocean')
nominal = o[(o.tas == 370) & (o.pitch == 3.6) & (o.east == 0) & (o.north == 0)]
assert np.array_equal(nominal.strip, [0, 1, 2])
keys = 'strip bank additive projected bank_shape add_shape proj_shape'
save('hud', keys, zip(*(nominal[k] for k in keys.split())))
