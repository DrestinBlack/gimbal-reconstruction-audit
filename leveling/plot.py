from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
root=Path(__file__).resolve().parent
d=pd.read_csv(root/'paths.csv')
fig,axes=plt.subplots(2,1,figsize=(10,7.4))
fig.subplots_adjust(left=.12,right=.96,top=.80,bottom=.14,hspace=.51)
fig.text(.075,.935,'What happens between matching endpoints?',size=21,weight='bold',color='#142e43')
fig.text(.075,.89,'One constant rotation per panorama forces agreement at the final frame. Positive angles point down.',size=11)
for ax,key,title in zip(axes,['fixed','figure6'],['A    Fixed height difference at the replayed ranges','B    Figure 6 replay with changing relative height']):
    ax.set_title(title,loc='left',weight='bold',pad=10)
    ax.grid(axis='y',alpha=.2)
    ax.spines[['right','top']].set_visible(False)
    ax.axvline(600,color='grey',ls=':',lw=1)
    for k,c,n in [('additive_'+key,'#b9461e','Bank plus pitch'),('projection_'+key,'#007e79','Projected up'),(key,'#233951','Model sightline')]:
        ax.plot(d.frame,d[k],color=c,label=n,lw=2.3,ls='--' if k==key else '-')
        ax.scatter([600],[d[k][60]],s=26,color=c)
    ax.set_ylabel('Change (degrees)')
    ax.set_xticks([0,200,400,600,800,1030])
    ax.set_xlim(0,1030)
axes[1].set_xlabel('Navy video frame   /   frame 600 = 20.02 seconds')
axes[0].legend(loc='lower left',bbox_to_anchor=(-.02,1.17),ncol=3,frameon=False)
fig.text(.075,.025,'Different vertical scales. Conditional comparison only. Data from HeraldOTSS and Mick West.  |  Gimbal audit draft',size=9,color='#40556a')
fig.savefig(root/'comparison.png',dpi=165)
