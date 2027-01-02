from zipfile import ZipFile
import numpy as np,pandas as pd
m=pd.read_csv('out/measurements.csv').pivot(index='index0',columns='method',values='area')
r=pd.read_csv(ZipFile('input/pol.zip').open('tracks.csv')).set_index('index0')
rows=[]
for window in [20,30,40]:
 # Only retain blocks with at least half of the intended length.
 starts=np.arange(432,1032-window//2,window)
 def blocks(x):return np.array([x.loc[i:i+window-1].median() for i in starts])
 obs=blocks(m);pred=blocks(r[['PRI3','adjusted','jet24.7']]**-2)
 for anchor in [672,792,912]:
  cut=sum(starts<anchor)
  for j,k in enumerate(m.columns):
   y=obs[:,j]
   def loss(z):return 100*np.mean(np.abs(z/y[cut:]-1))
   errors=[loss(pred[cut:,i]*np.median(y[:cut]/pred[:cut,i])) for i in range(3)]
   rows.append([window,anchor,starts[cut],k,*errors,loss(np.median(y[:cut])),loss(y[cut-1])])
a=pd.DataFrame(rows,columns='width anchor firstTest method near adjusted far medianArea lastArea'.split())
a.to_csv('out/geometryForecast.csv',index=False)
print(a.query("method=='60' and width==30").round(2).to_string(index=False))
for name,g in a.groupby('anchor'):
 print(name,len(g),'far beats near',sum(g.far<g.near),'constant beats both',sum(g.medianArea<g[['near','far']].min(axis=1)),'wins',g.iloc[:,4:].idxmin(axis=1).value_counts().to_dict())
print(a.iloc[:,4:].median())
