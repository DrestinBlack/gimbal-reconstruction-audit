import pandas as pd, numpy as np
data=pd.read_csv('predictions.csv').merge(pd.read_csv('scratch/key.csv'),on='id',validate='1:1')
assert len(data)==1000
data['split']=np.where(data.id>=800,'holdout','development')
data['matched']=np.where(data['mode']==0,data.additive,data.projection)
data['swapped']=np.where(data['mode']==1,data.additive,data.projection)
def cls(v):return np.where(abs(v)<.175,0,np.sign(v))
results=[]
for scope,sub in [('all',data),('higher',data[data.high==1])]:
 for (split,mode,drop),rows in sub.groupby(['split','mode','drop']):
    for name in ['matched','swapped']:
        err=rows[name]-rows['drop']
        results.append([scope,split,mode,drop,name,len(rows),sum(cls(rows[name])==cls(rows['drop'])),sum(rows[name]>=.175),err.mean(),np.sqrt((err**2).mean())])
df=pd.DataFrame(results,columns='scope split mode truth rule n correct down bias rms'.split())
df.to_csv('image_summary.csv',index=False,float_format='%.7f')
print(df.query('split=="holdout"').to_string(index=False))
data.sort_values('id').to_csv('image_cases.csv',index=False,float_format='%.8f')
