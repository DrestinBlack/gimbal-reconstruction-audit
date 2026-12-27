from pathlib import Path
import csv,math
if not __debug__: raise RuntimeError('Use assertions')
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

def error(row, mode):
    return math.hypot(row[mode+'X'], row[mode+'Y'])

assert [min(rows, key=lambda r: error(r, k))['nm'] for k in ('fit', 'fixed')] == [24, 20]
assert [round(error(row, k), 2) for k in ('fit', 'fixed') for row in rows[4:6]] == [1.57, 1.02, 1.55, 2.37]
assert all(round(row['azFraction'] * 207) == 144 for row in rows[4:])
hud = read('hud')
assert [r['strip'] for r in hud] == [0, 1, 2]
assert [round(hud[1][k], 2) for k in ('bank','additive','projected','bank_shape','add_shape','proj_shape')] == [
    18.07, 20.90, 17.10, 4.05, 4.22, 2.12]
assert [round(row['projected'], 2) for row in read('sea')] == [17.74, 17.35, 17.50, 18.24, 17.85, 18.00]
print('Saved tables checked, including observer scale and Go Fast summaries.')
