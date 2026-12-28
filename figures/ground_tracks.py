"""Render the paired ground tracks. Run python figures/ground_tracks.py from the root."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
import numpy as np
g=np.loadtxt(ROOT / 'data/geometry.csv',delimiter=',',skiprows=1)
t=(g[:,0]-1)/30
a,b=[g[:,1:4]+g[:,4:7]*g[:,k,None] for k in (7,8)]
e=(a[-1]-a[0])[:2]; e/=np.linalg.norm(e)
rot=np.array([e,[e[1],-e[0]]]).T
A,B=[(x[:,:2]-a[0,:2])@rot for x in [a,b]]
v,w=[np.diff(x[:,0])*10800 for x in [A,B]]

# Rotate to the horizontal start-to-finish direction. Positive right is down on the map.
assert len(t)==104 and np.allclose(np.diff(t),1/3)
np.testing.assert_allclose(a[[0,-1]], b[[0,-1]],atol=1e-9)
assert np.argmax(A[:,0])==77 and np.all(v[:77]>0) and np.all(v[77:]<0)
assert np.all(w>0) and np.max(abs(A[:,1]))<1e-9
assert np.allclose(g[:,8],np.linspace(g[0,7],g[-1,7],104),rtol=0,atol=1e-9)
assert np.allclose(g[[0,-1],7],[8,6.93339],atol=.00001)
assert abs(t[51]-17)<1e-9

import matplotlib as mpl
mpl.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.font_manager import FontProperties
from matplotlib.patches import FancyArrowPatch
from matplotlib.lines import Line2D
bg='#0b1d2c';white='#f4f8fb';muted='#bfd1db';gold='#ffb465';cyan='#58e1ce';grid='#2b4354'
F=plt.figure(figsize=(10,11.5),facecolor=bg,dpi=200)
def font(sz,b=False):
 return FontProperties(family='DejaVu Sans',weight='bold' if b else 'normal',size=sz)
def label(x,y,s,n=14,c=white,b=False,ha='left'):
 return F.text(x/1000,1-y/1150,s,color=c,fontproperties=font(n,b),ha=ha,va='center')
def line(y):
 F.add_artist(Line2D([.05,.95],[1-y/1150]*2,color=grid,lw=1.2))
label(50,40,'GIMBAL    /    RECONSTRUCTION AUDIT     /     0.9',11,cyan,True)
label(950,40,'Alex Boge   @alexboge',11,muted,True,'right')
label(47,96,'Do the sightlines require a reversal?',31,white,True)
label(50,147,'Same 104 modeled sightlines, observer, wind and endpoints.',18)
label(50,182,'Both start at 8 NM and end at 6.933 NM from the observing aircraft.',16,muted)
line(214)
label(50,245,'01    Ground tracks from above',17,white,True)
label(950,246,'Equal scale   /   Colored dots every 5 s',12,muted,False,'right')
def axis(x,y,wid,hei):
 ax=F.add_axes([x/1000,1-(y+hei)/1150,wid/1000,hei/1150],facecolor='none')
 for v0 in ax.spines.values():v0.set_visible(False)
 ax.tick_params(length=0,pad=8,labelcolor=muted)
 ax.set_axisbelow(True);ax.grid(True,color=grid,linewidth=.7)
 return ax
ax=axis(85,310,824,268)
ax.set_xlim(0,1.3);ax.set_ylim(268/824*1.3,0)
ax.set_xticks([]);ax.set_yticks([])
def txt(ax,x,y,s,c,n=13,b=True,h='center'):
 ax.text(x,y,s,ha=h,va='center',fontproperties=font(n,b),color=c,clip_on=False)
def dot(ax,x,y,c,size=7):
 ax.plot(x,y,'o',ms=size,mec=bg,mew=1.4,mfc=c,clip_on=False,zorder=6)
def arrow(x1,y1,x2,y2,c):
 ax.add_patch(FancyArrowPatch((x1,y1),(x2,y2),arrowstyle='-|>',mutation_scale=18,color=c,lw=2.2,clip_on=False,zorder=4,shrinkA=0,shrinkB=0))
for i in [51]:
 ax.plot([A[i,0],B[i,0]],[0,B[i,1]],'--',lw=1.7,color=muted)
for P,c in [(A,gold),(B,cyan)]:
 ax.plot(*P.T,color=c,lw=3.5,clip_on=False)
 dot(ax,*P[15:91:15].T,c,7)
 dot(ax,*P[51],white,8)
dot(ax,0,0,white,11);dot(ax,*A[-1],white,11);dot(ax,*A[77],gold,9)
txt(ax,0,-.042,'START',white,11)
txt(ax,A[-1,0],-.042,'END',white,11)
txt(ax,A[77,0],-.042,'TURN',gold,11)
arrow(.58,0,.665,0,gold);arrow(1.235,-.001,1.125,-.001,gold)
arrow(*B[26],*B[29],cyan);arrow(*B[79],*B[82],cyan)
txt(ax,.395,.055,'Straight ground line',gold,14)
txt(ax,.46,.218,'Curved track',cyan,14)
txt(ax,.46,.263,'Linear change in range',muted,11,False)
txt(ax,1.009,.181,'17 s  /  Same sightline',white,11,True,'left')
txt(ax,1.009,.223,'Two positions',muted,11,False,'left')
ax.plot([1.09,1.29],[.37,.37],color=muted,lw=2,marker='|',ms=8)
txt(ax,1.19,.407,'0.2 NM',muted,10,False)
line(605)
label(50,639,'02    Progress along the start-to-end line',17,white,True)
label(950,639,'Position along line (NM)',12,muted,False,'right')
z=axis(106,681,817,209)
z.set_xlim(0,t[-1]);z.set_ylim(0,1.35)
z.set_xticks([0,5,10,15,20,25,30,34.33333],['0','5','10','15','20','25','30','34.3 s'])
z.set_yticks([0,.4,.8,1.2])
for item in z.get_xticklabels()+z.get_yticklabels():item.set_fontproperties(font(10))
z.axhline(A[-1,0],ls='--',color=muted,lw=1,alpha=.65)
for P,c in [(A,gold),(B,cyan)]:
 z.plot(t,P[:,0],color=c,lw=3)
 dot(z,t[15:91:15],P[15:91:15,0],c,6)
dot(z,t[77],A[77,0],gold,9);dot(z,t[-1],A[-1,0],white,10)
txt(z,8,1.18,f'Doubles back {A[77,0]-A[-1,0]:.3f} NM',gold,13)
txt(z,25,.31,'Advances on all 103 intervals',cyan,13)
label(505,955,'Elapsed model time in seconds',12,muted,False,'center')
line(981)
label(50,1017,'The straight track doubles back.',19,white,True)
label(50,1055,'The curved track fits the same directions without reversing.',18,cyan,True)
label(50,1092,f'These are geometric examples. The curved path departs up to {max(B[:,1]):.3f} NM from the line.',13,muted)
label(50,1127,'DrestinBlack/gimbal-reconstruction-audit     /     838c3d8     /     data/geometry.csv     /     verify.py',10,muted)
F.savefig(ROOT / 'figures/Gimbal-Two-Ground-Tracks.png',dpi=200)
