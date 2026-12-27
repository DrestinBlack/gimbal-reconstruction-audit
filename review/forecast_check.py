"""Compare extrapolations at original sweep anchors. All frame labels are one-based."""
import argparse
import csv
import hashlib
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares

ROOT = Path(__file__).resolve().parents[1]
# Peings, Data_Banking-Az-nFov at 0ed79b37dafc5f263ee24102ba7cc41310e5180f.
# Populated (Frame, nFOV) pairs only. Pass the original file to verify the transcription.
ANCHORS = np.array([
    (1, 0), (31, .43), (71, 1), (101, 1.5), (131, 2), (171, 2.5),
    (211, 3), (251, 3.5), (291, 4), (331, 4.5), (371, 5), (431, 5.5),
    (481, 6), (531, 6.5), (601, 7), (671, 7.5), (741, 8), (851, 8.5),
    (911, 8.75), (1031, 9),
])
SOURCE_SHA256 = 'f1f7e3365dbdf8281d9d9566f392aff5adcae460431b8357a81f8394e3822a55'
CUTOFFS = (631, 731, 831)
CAPS = (350, 450, 550, 650, 800)
FAMILIES = ('far', 'near', 'reverse', 'free_line', 'shaped')
COLUMNS = ('cutoff_label last_train_label first_test_label train_n test_n cap family '
           'initial_nm initial_ground_kt heading stop_s power train_deg future_deg').split()


def observations(source=None):
    if source is not None:
        if hashlib.sha256(Path(source).read_bytes()).hexdigest() != SOURCE_SHA256:
            raise ValueError('Unexpected source digest. Check the pinned input in REPRODUCE.md.')
        raw = np.loadtxt(source, skiprows=1)
        np.testing.assert_array_equal(raw[np.isfinite(raw[:, 3])][:, [0, 3]], ANCHORS)
        np.testing.assert_allclose(raw[:5, 2].mean(), 53.6)
    g = np.loadtxt(ROOT / 'data/geometry.csv', delimiter=',', skiprows=1)
    frame, sweep = ANCHORS.T
    indices = np.searchsorted(g[:, 0], frame)
    np.testing.assert_array_equal(g[indices, 0], frame)
    # Same first-five azimuth average, field width and historical pi as rebuild.py.
    angle = (-53.6 - .35 * sweep) * (3.14159 / 180)
    np.testing.assert_allclose(angle, np.arctan2(g[indices, 4], g[indices, 5]),
                               rtol=0, atol=1e-12)
    return np.column_stack((frame, angle, g[indices, 1:3]))


def split(data, cutoff):
    before = data[data[:, 0] < cutoff]
    after = data[data[:, 0] > cutoff]
    if not (len(before) and len(after) and len(before) + len(after) == len(data)):
        raise ValueError('Cutoff must lie strictly between original sweep anchors')
    return before, after


def unit(h):
    return np.array([np.sin(h), np.cos(h)])


def residual(p, model, obs, initial):
    t = (obs[:, 0] - 1) / 30
    r, s, h = p[:3]
    distance = t * s / 3600
    if model in ('reverse', 'free_line', 'shaped'):
        stop = h
        power = p[4] if model == 'shaped' else 1.
        distance *= 1 - (t / stop) ** power / (1 + power)
        h = -20 if model == 'reverse' else p[3]
    xy = r * unit(initial) + distance[:, None] * unit(np.deg2rad(h)) - obs[:, 2:4]
    return np.rad2deg(np.arctan2(xy[:, 0], xy[:, 1]) - obs[:, 1])


def fit(train, model, cap, free_fit=None):
    lo, hi = ([20, 150, -130], [50, cap, 30]) if model == 'far' else (
        [6, 150, -130], [10, cap, 30])
    if model in ('reverse', 'free_line', 'shaped'):
        lo[2], hi[2] = 17, 32
    if model in ('free_line', 'shaped'):
        lo.append(-130)
        hi.append(30)
    if model == 'shaped':
        lo.append(1.)
        hi.append(4.)
    starts = [np.array(lo) + k * np.subtract(hi, lo) for k in (.15, .5, .85)]
    if model == 'free_line':
        starts.extend([np.r_[q[:3], -20] for q in starts.copy()])
    if model == 'shaped':
        starts.append(np.r_[free_fit, 1.])
        starts.extend([[9, 160, 25, 22, 1.8], [8, 250, 24, -20, 1.6],
                       [9, 200, 29, 0, 3], [7, 200, 21, -60, 2]])
    fits = [least_squares(residual, q, args=(model, train, train[0, 1]),
                          bounds=(lo, hi), max_nfev=1500) for q in starts]
    best = min(fits, key=lambda f: f.cost)
    if not best.success:
        raise RuntimeError(best.message)
    return best.x


def rms(z):
    return np.sqrt(np.mean(z * z))


def compare(source=None, caps=CAPS, models=FAMILIES):
    data = observations(source)
    rows = []
    for cutoff in CUTOFFS:
        train, test = split(data, cutoff)
        for cap in caps:
            free_fit = None
            for model in models:
                p = fit(train, model, cap, free_fit)
                if model == 'free_line':
                    free_fit = p
                r, s, h = p[:3]
                heading = p[3] if model in ('free_line', 'shaped') else (
                    -20 if model == 'reverse' else h)
                stop = h if model in ('reverse', 'free_line', 'shaped') else ''
                rows.append([cutoff, int(train[-1, 0]), int(test[0, 0]), len(train),
                             len(test), cap, model, r, s, heading, stop,
                             p[4] if model == 'shaped' else '',
                             rms(residual(p, model, train, train[0, 1])),
                             rms(residual(p, model, test, train[0, 1]))])
    return rows


def write_results(path, rows):
    with path.open('w', newline='') as out:
        writer = csv.writer(out, lineterminator='\n')
        writer.writerow(COLUMNS)
        writer.writerows(rows)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path, nargs='?', help='Pinned Data_Banking-Az-nFov')
    rows = compare(parser.parse_args().source)
    write_results(ROOT / 'review/forecast_check.csv', rows)
    print('cutoff cap', *FAMILIES)
    for i in range(0, len(rows), len(FAMILIES)):
        print(rows[i][0], rows[i][5], *[round(r[-1], 5) for r in rows[i:i+len(FAMILIES)]])
