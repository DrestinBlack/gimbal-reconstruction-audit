"""Recompute reported contrasts from saved results. From repository root run python limits/verify.py."""
from pathlib import Path
import csv

if not __debug__:
    raise RuntimeError('Run with assertions enabled')

folder = Path(__file__).parent
def table(path):
    with (folder/path).open() as f:
        return list(csv.DictReader(f))

rows = table('replay.csv')
assert len(rows)==54
refs = [r for r in rows if r['test']=='reference']
assert len(refs) == 18
print('Exact hashes:',sum(r['hash_check']=='exact' for r in refs), 'of',len(refs))
for r in refs:
    status = r['hash_check']
    if status!='exact':
        assert status.startswith('one_count_pixel_')
        y,x=divmod(int(status.split('_')[-1]),428)
        assert not (140<=y<192 and 188<=x<240)
obs = table('../graphics/cloud/axis.csv')
assert [int(r['frame_zero']) for r in obs] == list(range(1031))
point = {int(r['frame']): r for r in rows if r['test']=='point' and r['moving']=='1'}
held = {int(r['frame']): r for r in rows if r['test']=='point_axis_held' and r['moving']=='1'}
assert len(point) == len(held) == 9 and point.keys() == held.keys()
assert all(float(r['input_deg']) == float(point[70]['input_deg']) for r in held.values())

# Compare the displayed changes and the signed endpoint offsets separately.
def delta(records, key, start, end):
    return float(records[end][key]) - float(records[start][key])

offsets = {i: float(point[i]['a50']) - float(obs[i]['median5_deg']) for i in (767, 935, 1020)}
print('Point minus recorded median (degrees)', offsets)
assert round(offsets[767], 2) == 2.18 and round(offsets[935], 2) == 2.24
assert round(offsets[935] - offsets[767], 2) == 0.07
assert round(offsets[1020] - offsets[935], 2) == -4.11

expected = {
    (70, 540): (0.44, 1.65, 5.22, 5.41, 0.08),
    (767, 935): (-80.88, -81.54, -79.15, -81.47, 0.50),
    (935, 1020): (-21.79, -22.41, -27.41, -26.52, 0.07),
}
for (first, last), published in expected.items():
    print(first,last)
    fields = [(obs, 'angle_deg'), (obs, 'median5_deg'), (point, 'input_deg'),
              (point, 'a50'), (held, 'a50')]
    changes = tuple(round(delta(data, key, first, last), 2) for data, key in fields)
    print('Recorded raw, median, supplied angle, point, held:', changes)
    assert changes == published, (changes, published)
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
