import numpy as np,pandas as pd
d=pd.read_csv('out/optics.csv')
# Leave one optical setting out of both competing template banks.
rows=[];actual=[]
for mode in ['replay','fixed_angle']:
 t=d[(d['mode']==mode)&d.path.isin(['PRI3','jet24.7'])]
 for cut in [8,12,16]:
  for metric in ['absolute','scaled']:
   def scores(y,z):
    if metric=='scaled':z=z*np.median(y[:cut]/z[:cut])
    err=100*abs(z/y-1)
    return err[:cut].mean(),err[cut:].mean()
   a=t.pivot(index='index0',columns=['path','model'],values='predicted')
   def run(y,omit):
    pair=[]
    for path in ['PRI3','jet24.7']:
     res=[(*scores(y,z.values),k) for k,z in a[path].items() if k!=omit]
     pair.append(min(res))
    return [*pair[0],*pair[1]]
   for (path,k),v in a.items():
    rows.append([mode,cut,metric,path,k,*run(v.values,k)])
   y=t.groupby('index0')['observed'].first().values
   actual.append([mode,cut,metric,*run(y,None),100*np.mean(abs(np.median(y[:cut])/y[cut:]-1)),100*np.mean(abs(y[cut-1]/y[cut:]-1))])
cols='train8 test8 model8 train24 test24 model24'.split()
s=pd.DataFrame(rows,columns=['mode','cut','metric','truth','omit',*cols])
s['correct']=np.where(s.truth=='PRI3',s.test8<s.test24,s.test24<s.test8)
s.to_csv('out/recovery.csv',index=False)
print(s.groupby(['mode','metric','cut','truth']).correct.sum().unstack().to_string())
q=pd.DataFrame(actual,columns=['mode','cut','metric',*cols,'constantMedian','last'])
print(q.round(3).to_string(index=False))
q.to_csv('out/holdout.csv',index=False)
