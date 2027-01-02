"""Run from the unpacked directory. Uses only Python's standard library."""
import csv
import gzip
import math
from pathlib import Path

def rows(name):
    p = Path(name + '.csv')
    with p.open(newline='', encoding='utf-8') as src:
        return list(csv.DictReader(src))

def check(value, message):
    if not value:
        raise ValueError(message)

def near(value, target, tol=0.005):
    check(math.isclose(float(value), target, abs_tol=tol), f'{value} vs {target}')

ori = {r['method']: r for r in rows('t11/orientation')}
check(len(rows('t11/prediction')) == 1031, 'Frame count')
a, b = ori['measured_60'], ori['pred_change']
for r, total, peak in [(a,-111.88,-30.19),(b,-112.31,-14.96)]:
    near(r['total'], total)
    near(r['peak15'], peak)
near((float(a['peak_center'])-float(b['peak_center']))*1001/30000, 1.80)
near(b['rel_mae'], 3.58)
print('11  Relative and peak camera turns verified.')

cloud = {r['model']: r for r in rows('t12/scores')
         if r['data']=='central' and r['mode']=='absolute'}
for model, rms in [('single',17.49),('two',18.13),('infinite',6.86)]:
    r = cloud[model]
    check((r['n'],r['pairs']) == ('855','102'), 'Central patch count')
    near(r['rms'],rms)
print('12  Central cloud scores and sample sizes verified.')

jets = {'PRI3','adjusted','level8','jet24.7','level24.7'}
screens = rows('t13/screen')
for flight in jets:
    for config in ['example','relaxed']:
        cells = [r for r in screens if r['path']==flight and r['config']==config]
        check(len({(r['span'],r['wind_kt'],r['wind_from']) for r in cells}) == 15, flight)
        if flight in ('PRI3','adjusted'):
            check(all(int(r['CL_exceedances'])>0 for r in cells),flight)
        else:
            check(all(r['pass_all']=='True' for r in cells),flight)
print('13  Five paths checked under 15 conditions and two aircraft screens.')

ev = [r for r in rows('t14/events') if r['method']=='60']
check([int(r['p10']) for r in ev] == [717,815,867,979], 'Step onsets')
ref = next(r for r in rows('t14/anchors') if r['path']=='PRI3 grid')
near(ref['lead_to_step1_s'],-1.76)
near(ref['lead_to_step3_s'],3.25)
r = next(r for r in rows('t14/coverage') if r['group']=='6-8 NM, 10-20% closure' and r['endpoint']=='p10')
check([int(r[k]) for k in ('n','before_main','main_0to2s','any_0to2s','ground_first_1s_and_air_min_in_main')] == [10472,10472,1768,9554,556], 'Timing coverage')
with gzip.open('t14/grid.csv.gz','rt') as f:
    check(sum(1 for _ in f)-1 == 34595,'Grid size')
print('14  Timing, grid size and event counts verified.')

measured, settings = rows('t15/measured'), rows('t15/settings')
check(len(measured)==9 and len(settings)==40, 'Trials')
check({r['path'] for r in settings}==jets, 'Flight set')
for flight in jets:
    check(len({r['optical_setting'] for r in settings if r['path']==flight})==8,flight)
for metric, hits in [('area',20),('aspect',0)]:
    values = [float(r[metric]) for r in measured]
    inside = [min(values)<=float(r[metric])<=max(values) for r in settings]
    check(sum(inside)==hits,metric)
    check(inside==[r['in_'+metric]=='True' for r in settings],metric+' flags')
near(min(values),-11.37)
near(max(values),-8.35)
near(min(float(r['aspect']) for r in settings),-4.11)
print('15  20 of 40 area matches, 0 of 40 axis ratio matches.')
