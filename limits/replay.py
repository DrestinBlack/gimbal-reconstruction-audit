"""Replay West's nine samples, then replace the source with a single point."""
import csv
import hashlib
import json
import sys
from pathlib import Path
from unittest.mock import patch
import numpy as np
from scipy import ndimage

base = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(base))
for file, digest in {
    "optics.py": "fce4a45c1fe6d3c89a4ecc9d50bf07c04745167a67bf74a8b02c329245105f75",
    "optics.json": "91870b1db6bb9bc9b018fbc0b5ae0c31f16ff23fa4f910ebc35e57a472fd8747",
    "samples.csv": "385a3c49bf362787b3f0ca8dc19756d795a594258592ca96a77dd44e2636aee9",
    "samples.npz": "8843abf96f82d739fef67612905980b8afba9e86755ac92e8c7371021cfad671",
}.items():
    if hashlib.sha256((base/file).read_bytes()).hexdigest() != digest:
        raise ValueError("Unexpected input " + file)
import optics

def orientation(image, white, fraction):
    crop = image[140:192,188:240].astype(float)
    a = crop - np.median(crop)
    if not white:
        a = -a
    labels, _ = ndimage.label(a >= fraction*a.max())
    y, x = np.where(labels == labels[26,26])
    assert labels[26,26] and 20 < len(x) < 800
    values, vectors = np.linalg.eigh(np.cov(x,y))
    dx,dy = vectors[:,1]
    return (np.degrees(np.arctan2(dy,dx))+90)%180-90, np.sqrt(values[1]/values[0])

# Diagnostic only. No pixel is changed in the images used for measurement.
def verify(image, raw, expected):
    digest = lambda a: hashlib.sha256(a.tobytes()).hexdigest()
    if digest(image) == expected:
        return 'exact'
    for idx in np.argsort(abs(raw.ravel()%1-.5))[:100]:
        trial = image.copy()
        value = int(image.flat[idx])
        alt = value + (1 if raw.flat[idx]>value else -1)
        if 0 <= alt <= 255:
            trial.flat[idx] = alt
            if digest(trial) == expected:
                return f'one_count_pixel_{idx}'
    return 'unresolved'

camera = optics.Camera(json.loads((base/'optics.json').read_text()))
samples = list(csv.DictReader((base/'samples.csv').open()))
point = np.zeros((11,11))
point[5,5] = 1.
original = np.rint
rows = []
with np.load(base/'samples.npz',allow_pickle=False) as data:
    for sample in samples:
        group = sample['group']
        row = {k:np.float64(v) for k,v in sample.items()
               if k!='group' and not k.endswith('_sha256')}
        for moving in [True,False]:
            for test in ['reference','point','point_axis_held']:
                r = row.copy()
                if test=='point_axis_held':
                    r['axis']=np.float64(samples[0]['axis'])
                disk = data[group+'_disk'] if test=='reference' else point
                with patch.object(np,'rint',wraps=original) as capture:
                    image = camera.render(r,data[group+'_sky'],disk,moving)
                    raw = capture.call_args.args[0]
                status = verify(image,raw,sample['moving_sha256' if moving else 'fixed_sha256']) if test=='reference' else 'control'
                values = [orientation(image,row['frame']<372,t) for t in [.35,.50,.65]]
                rows.append([group,int(row['frame']),int(moving),test,r['axis'],status,
                             *[round(a,5) for a,b in values],round(values[1][1],5)])
with Path(__file__).with_name('replay.csv').open('w',newline='') as f:
    writer=csv.writer(f,lineterminator='\n')
    writer.writerow('group frame moving test input_deg hash_check a35 a50 a65 ratio50'.split())
    writer.writerows(rows)
