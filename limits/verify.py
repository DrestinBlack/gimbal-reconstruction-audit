"""Recompute reported contrasts from saved results. From repository root run python limits/verify.py."""
from pathlib import Path
import csv
import numpy as np

folder = Path(__file__).parent
def table(path):
    with (folder/path).open() as f:
        return list(csv.DictReader(f))

rows = table('replay.csv')
assert len(rows)==54
refs = [r for r in rows if r['test']=='reference']
print('Exact hashes:',sum(r['hash_check']=='exact' for r in refs), 'of',len(refs))
for r in refs:
    status = r['hash_check']
    if status!='exact':
        assert status.startswith('one_count_pixel_')
        y,x=divmod(int(status.split('_')[-1]),428)
        assert not (140<=y<192 and 188<=x<240)
obs = table('../graphics/cloud/axis.csv')
for first,last in ((70,540),(767,935)):
    print(first,last)
    for key in ['angle_deg','median5_deg']:
        print(key,float(obs[last][key])-float(obs[first][key]))
    for moving in ('1','0'):
        for test in ('point','point_axis_held'):
            by_frame={int(r['frame']):r for r in rows if r['test']==test and r['moving']==moving}
            diff = [round(float(by_frame[last][key])-float(by_frame[first][key]),5)
                    for key in ('input_deg','a35','a50','a65')]
            print(moving,test,diff)
            if first==767:
                assert max(abs(x) for x in diff[1:])<2 if test.endswith('held') else min(abs(x) for x in diff[1:])>75
f=table('flight.csv')
assert len(f)==404
for lag in sorted({r['lag_s'] for r in f}):
    a = [r for r in f if r['lag_s']==lag]
    print(lag,len(a),sum(int(r['above_light'])>0 for r in a))
s=table('sensitivity.csv')
assert len(s)==14
for i in (0,7):
    assert float(s[i]['max_along'])>70000/43340>float(s[i+3]['max_along'])
