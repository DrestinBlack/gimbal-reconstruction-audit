"""Measure the credited Zaine Michael edit. No acquisition or publication of media."""
import hashlib
from pathlib import Path
import subprocess
import sys

import numpy as np
from scipy.ndimage import label

source = Path(sys.argv[1])
expected = "8e8537487cddf9c960de9145765abfec50f22c6f1bf3aabcb7d018fe255f82e7"
if hashlib.sha256(source.read_bytes()).hexdigest() != expected:
    raise ValueError("Different edit or transcode. Check alignment and crop coordinates first.")

def axis(a, b):
    # Principal axis, positive clockwise in display coordinates.
    dx, dy = np.linalg.eigh(np.cov(a, b))[1][:, 1]
    return np.degrees(np.arctan2(dy, dx)) % 180

def edge(im, cutoff):
    # Lower boundary of the rotated video, clear of credit and inset.
    mask = im[312:469, 606:743, :].mean(2) > cutoff
    bottom = 468 - mask[::-1].argmax(0)
    col = np.arange(len(bottom))
    ok = mask.any(0) & (bottom < 468)
    for step in range(3):
        if ok.sum() < 85:
            return np.nan
        slope, offset = np.polyfit(col[ok], bottom[ok], 1)
        ok &= abs(bottom - (slope * col + offset)) < 3
    return np.degrees(np.arctan(slope))

y, x = np.mgrid[-30:31, -30:31]
u, v = x * .82 - y * .574, x * .574 + y * .82
rows = []
cmd = ['ffmpeg', '-loglevel', 'error', '-i', str(source), '-map', '0:v:0',
       '-fps_mode', 'passthrough', '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-']
with subprocess.Popen(cmd, stdout=subprocess.PIPE) as proc:
    for n in range(738):
        im = np.frombuffer(proc.stdout.read(818*512*3), np.uint8).reshape(512,818,3)
        g = im[202:263,514:575].mean(2)
        z = g if g[30,30] > np.median(g) else -g
        base = np.median(z)
        row = [n]
        for t in [.35, .45, .55, .65]:
            m, _ = label((z > base + t * (z.max()-base)) & (abs(u)<12) & (abs(v)<12))
            s = m == m[30,30]
            row.append(axis(x[s],y[s]) if m[30,30] and 25<s.sum()<300 else np.nan)
        for side in [-1, 1]:
            s = (u*side>13) & (u*side<22) & (abs(v)<16)
            s &= g > np.percentile(g[s],78)
            row.append(axis(x[s], y[s]))
        red, green = im[295:382,420:750,[0,1]].astype(float).transpose(2,0,1)
        j, i = np.where(red-green>22)
        row.append(axis(i,j)-180 if len(i)>50 else np.nan)
        rows.append(row+[edge(im,t) for t in (6,10,15)])
    if proc.stdout.read() or proc.wait():
        raise ValueError("Unexpected frame count or decode error")
np.savetxt(Path(__file__).with_name('clip.csv'), rows, delimiter=',', comments='',
           header='index,t35,t45,t55,t65,left,right,red,edge6,edge10,edge15',
           fmt=['%d']+['%.6f']*10)
