"""Create the two-panel summary from the audit outputs."""
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.ticker import PercentFormatter
f=pd.read_csv('family.csv')
m=pd.read_csv('growth.csv').query('width==30 and cutoff=="L50_area_px" and path=="line_nm"')
fig,axes=plt.subplots(1,2,figsize=(12,4.7))
fig.subplots_adjust(top=.75,bottom=.23,left=.07,right=.97,wspace=.24)
fig.text(.07,.90,'Same starting range. Different predictions for image growth.',size=19,weight='bold')
fig.text(.07,.82,'Each dot represents one range history through the same 104 directions. All start at 8 NM.',size=12)
for ax,col,title,obs in zip(axes,['white_pct','black_pct'],['White-hot segment','Black-hot segment'],m.observed):
    ax.set_title(title,loc='left',size=13,weight='bold')
    ax.set_axisbelow(True)
    ax.grid(axis='y',color='#dbe4eb')
    ax.scatter(f.curve_pct,f[col],c='#12578b',s=9)
    ax.axhline(obs,color='#ae3f18',lw=2)
    ax.text(1,obs+1.4,f'Measured  +{obs:.2f}%',color='#ae3f18',weight='bold')
    ax.set(ylim=(-10,42),xlim=(-3,103),xticks=[0,50,100],xticklabels=['Straight line','Halfway','Curved path'])
    ax.yaxis.set_major_formatter(PercentFormatter(decimals=0))
    ax.spines[['top','right','left']].set_visible(False)
    ax.tick_params(length=0,pad=6)
fig.text(.07,.076,'Blue dots assume constant projected emitting area. Orange shows the change in thresholded infrared area.',size=11)
fig.text(.07,.023,'30-frame medians within each polarity  /  Measurements by Mick West  /  Boge Gimbal reconstruction audit 0.6',size=10,color='#46525c')
fig.savefig('comparison.png',dpi=135)
