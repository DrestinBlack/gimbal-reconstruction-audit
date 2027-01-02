import numpy as np,pandas as pd,zipfile
from pathlib import Path
d=pd.read_csv('out/measurements.csv')
rgb=pd.read_csv('out/rgb.csv')
a=pd.concat([d,rgb]).pivot(index='index0',columns='method',values='area')
rows=[]; series=[]
for m,y in a.items():
 for i in range(31):
  ix=i+100*np.arange(11)
  raw=y.loc[ix].values
  for kind,k in [('ratio',1),('offset',1),('ratio30',30)]:
   u=y.loc[371-k:370].median()
   v=y.loc[372:371+k].median()
   z=np.where(ix<371,raw,raw+u-v if kind=='offset' else raw*u/v)
   fit=np.polyval(np.polyfit(np.arange(11),z,1),[0,10])
   rows.append([m,i,kind,100*(z[-1]/z[0]-1),100*(fit[1]/fit[0]-1)])
   series.extend([[m,i,kind,j,b,c] for j,b,c in zip(ix,raw,z)])
pd.DataFrame(series,columns='method first correction frame raw corrected'.split()).to_csv('out/eleven.csv',index=False)
s=pd.DataFrame(rows,columns='method first correction endpoints trend'.split())
s.to_csv('out/cadence.csv',index=False)
print(s.query("correction=='ratio' and first<2 and method in ['60','rgb110','A2']"))
print(s.query("method in ['rgb110','60']").groupby(['method','correction'])[['endpoints','trend']].agg(['min','median','max']).round(2))
print('rgb773',a.loc[773,'rgb110'])
t=pd.read_csv(zipfile.ZipFile('input/pol.zip').open('tracks.csv')).set_index('index0')[['PRI3','adjusted','jet24.7']]**-2
obs=d.query("method=='60'").set_index('index0')
def change(x):return 100*(x.loc[971:1030].median()/x.loc[700:759].median()-1)
print(change(a),change(t),change(obs[['major','minor']]))
print('whole',100*(obs.area.loc[971:].median()/obs.area.loc[:59].median()*obs.area.loc[341:370].median()/obs.area.loc[372:401].median()-1))
for start,last in [(0,370),(372,1030)]:
 y=obs.area
 scaled=t*y.loc[start:start+59].median()/t.loc[start:start+59].median()
 print(start,np.mean([abs(scaled.loc[i:i+29].median()/y.loc[i:i+29].median()-1)*100 for i in range(start+60,last-13,30)],axis=0))
ang=[]
for m,g in d.query('index0<600').groupby('method'):
 for window in (15,30,60):
  for start,end in [(0,370),(372,599),(0,599)]:
   for col in ['angle','horizontalTopAngle','horizontalBottomAngle','fixedTopAngle','fixedBottomAngle','movingTopAngle','movingBottomAngle']:
    x=g.set_index('index0')[col]
    first=x.loc[start:start+window-1];last=x.loc[end-window+1:end]
    def ax(x):return np.degrees(np.angle(np.mean(np.exp(2j*np.radians(x)))))/2
    ang.append([m,window,start,end,col,ax(first),ax(last),(ax(last)-ax(first)+90)%180-90])
ang=pd.DataFrame(ang,columns='method window start end part initial final change'.split())
ang.to_csv('out/halves.csv',index=False)
k=ang.query('start==0 and end==599 and window==30')
print(k.pivot(index='method',columns='part',values='change').round(2).to_string())
print(ang.query("method=='60' and window==30 and part in ['angle','horizontalTopAngle','horizontalBottomAngle']").round(2).to_string(index=False))
for name in ['scores','samples']:
 x,y=[pd.read_csv('input/'+p+name+'.csv') for p in ['','GoFast/panorama/']]
 print(name,len(x),abs(x.select_dtypes('number')-y.select_dtypes('number')).max().max())
 assert x.select_dtypes('object').equals(y.select_dtypes('object'))
z=zipfile.ZipFile(next(Path('input/Gimbal').glob('05*/audit/*Ellipse*')))
grid=pd.read_csv(z.open('wide.csv.gz'),compression='gzip')
v=grid[grid.closure.between(10,20)]
print('grid',len(grid),len(v),v.late.min())
print(pd.read_csv(z.open('response.csv')).groupby('path').localarea.median())
