"""Check whether the competing frame corrections alone remove the central image rotation."""
import numpy as np, pandas as pd
from render import nominal,A,D
axis=pd.read_csv('../axis.csv')
out=[]
for i,j in [(0,600),(700,950),(750,930),(800,920),(0,1030)]:
    # 5-frame median already supplied. Use 3rd and antepenultimate frame for filter boundaries.
    k=max(2,i);l=min(1028,j)
    diff=(axis.median5_deg.iloc[l]-axis.median5_deg.iloc[k]+90)%180-90
    row=[k,l,diff]
    for r in nominal:
        delta=np.diff(np.interp([k,l],A[:,0],r/D))[0]
        row.extend([delta,abs(abs(diff)-abs(delta))])
    out.append(row)
df=pd.DataFrame(out,columns='from_frame to_frame axis_change additive_change minimum_remaining_A projected_change minimum_remaining_P'.split())
print(df)
df.to_csv('axis_test.csv',index=False)
w=pd.read_csv('../leveling/flow.csv')
print('initial and final corrections',nominal[:,[0,-1]]/D)
for lag in [2,5,10]:
    print('lag and apparent accumulated rotation',lag,w.loc[w.end-w.start==lag,'rotation'].sum()/D)
