from pathlib import Path
import csv,math
def read(name):
 with (Path(__file__).parent/(name+'.csv')).open() as f:return [{k:float(v) for k,v in r.items()} for r in csv.DictReader(f)]
rows=read('comparison')
assert len(rows)==9
for k in ('fit','later700','later800','shared','fixed'):
 print(k, min(rows,key=lambda r:math.hypot(r[k+'X'],r[k+'Y']))['nm'])
for x in rows:
 g=abs(math.radians(x['turn']))*x['speed']*1852/3600/(1030*1001/30000)/9.80665
 assert abs(g-x['netG'])<1e-6 and x['azFraction']<.75 and x['elFraction']==1
assert all(x['fitX']<2.3 and x['fitY']<1.7 for x in rows[4:])
assert sum(r['straightValid'] for r in rows)==7
z=read('vertical')
assert max(r['rms'] for r in z)<.008
assert 35<z[1]['minKt']<36
assert len(read('sea'))==6
for r in read('sea'):assert r['fittedBasis']<.5 and r['bank']>17
print('Summary checks passed. These check the tables only.')
