from verify import *
import matplotlib as mpl
import matplotlib.pyplot as plt
mpl.rcParams.update({'svg.fonttype':'none','svg.hashsalt':'gimbal','font.size':11,
    'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#becbd4',
    'text.color':'#132f46','axes.labelcolor':'#29465c','xtick.color':'#426075','ytick.color':'#426075'})
fig,ax=plt.subplots(1,2,figsize=(11.6,5.2),gridspec_kw={'width_ratios':[1,1.5]})
fig.subplots_adjust(left=.08,bottom=.21,right=.97,top=.78,wspace=.25)
fig.text(.05,.90,'Same sightlines and endpoints, two different speed histories',fontsize=18,weight='bold')
for k,c,title in [(7,'#b24323','Straight ground line'),(8,'#006e73','Curved ground track')]:
    P=path(k)
    x=[r[0]-P[0][0] for r in P]; y=[r[1]-P[0][1] for r in P]
    ax[0].plot(x,y,color=c,lw=2.6)
    ax[0].scatter(x[15:-1:15],y[15:-1:15],s=30,color=c)
    for i in [38,94]:
        ax[0].annotate('',xy=(x[i+3],y[i+3]),xytext=(x[i-3],y[i-3]),arrowprops=dict(arrowstyle='-|>',color=c,mutation_scale=16))
    v=speeds(P,1)
    ax[1].plot([(i+.5)/3 for i in range(103)],v,lw=2.4,color=c,label=title)
    i=v.index(min(v))
    ax[1].annotate(f'{v[i]:.1f} kt',((i+.5)/3,v[i]),xytext=(-40,14 if k==7 else -22),textcoords='offset points',color=c,weight='bold')
for i,label in [(0,'Start'),(-1,'End')]:
    ax[0].scatter(x[i],y[i],s=44,color='#132f46',zorder=4)
    ax[0].annotate(label,(x[i],y[i]),xytext=((10,0) if i==0 else (-34,0)),textcoords='offset points',weight='bold')
ax[0].set(aspect='equal',xlabel='Right (NM)',ylabel='Forward (NM)',xlim=(-.75,.6),ylim=(-.08,1.55))
ax[1].set(xlabel='Time (seconds)',ylabel='3D airspeed (knots)',ylim=(0,470))
ax[1].legend(frameon=False,loc='upper right')
for a in ax:a.set_axisbelow(True);a.grid(color='#e2e9ec')
fig.text(.05,.035,'8 NM initial range   /   Dots every 5 seconds   /   Both tracks are reconstructions. Only the straight track doubles back.',fontsize=10)
fig.savefig(ROOT/'figures/tracks.svg',metadata={'Date':None})
