"""Score the stored parameters without refitting. Optional argument verifies the raw input."""
import argparse
import csv
from itertools import product
from math import atan2, cos, degrees, isclose, radians, sin, sqrt
from pathlib import Path

from forecast_check import CAPS, CUTOFFS, FAMILIES, ROOT, observations, split


def read(name):
    with (ROOT / name).open(newline='') as f:
        return list(csv.DictReader(f))


def score(row, data, initial):
    # Evaluate the integrated signed velocity independently of the optimizer.
    r, v, heading = (float(row[k]) for k in ('initial_nm', 'initial_ground_kt', 'heading'))
    angle = radians(heading)
    errors = []
    for frame, bearing, ox, oy in data:
        t = (frame - 1) / 30
        dt = t
        if row['stop_s']:
            p = float(row['power'] or 1)
            dt -= t ** (1 + p) / ((1 + p) * float(row['stop_s']) ** p)
        x = r * sin(initial) + v * dt * sin(angle) / 3600 - ox
        y = r * cos(initial) + v * dt * cos(angle) / 3600 - oy
        errors.append(degrees(atan2(x, y) - bearing) ** 2)
    return sqrt(sum(errors) / len(errors))


def check(source=None):
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    data = observations(source)
    rows = read('review/forecast_check.csv')
    expected = list(product(CUTOFFS, CAPS, FAMILIES))
    assert [(int(r['cutoff_label']), int(r['cap']), r['family']) for r in rows] == expected
    assert read('phase3/forecast.csv') == [
        r for r in rows if r['cap'] == '650' and r['family'] in ('far', 'near', 'reverse')]
    for cutoff, n, last, first in [(631, 15, 601, 671), (731, 16, 671, 741), (831, 17, 741, 851)]:
        train, test = split(data, cutoff)
        assert (len(train), len(test), train[-1, 0], test[0, 0]) == (n, 20-n, last, first)
        for cap in CAPS:
            group = [r for r in rows if int(r['cutoff_label']) == cutoff and int(r['cap']) == cap]
            for r in group:
                assert [int(r[k]) for k in ('train_n', 'test_n', 'last_train_label',
                                           'first_test_label')] == [n, 20-n, last, first]
                assert 150 <= float(r['initial_ground_kt']) <= cap
                assert bool(r['stop_s']) == (r['family'] in ('reverse', 'free_line', 'shaped'))
                assert bool(r['power']) == (r['family'] == 'shaped')
                for part, name in [(train, 'train_deg'), (test, 'future_deg')]:
                    assert isclose(score(r, part, train[0, 1]), float(r[name]),
                                   rel_tol=0, abs_tol=1e-10), (cutoff, cap, r['family'], name)
            best = min(group, key=lambda r: float(r['future_deg']))
            assert best['family'] == ('shaped' if cutoff == 831 else 'far')
    print('Checked all 75 fits, the nine Phase 3 rows and the three sweep splits.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', nargs='?', type=Path, help='Pinned Data_Banking-Az-nFov')
    check(parser.parse_args().source)
