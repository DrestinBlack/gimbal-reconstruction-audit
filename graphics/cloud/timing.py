"""Check saved one-based cloud peaks and angle crossings without video or packages."""
import csv
from math import hypot, isclose, isfinite
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MIN_CORRELATION = 0.85
# Search starts and rounded before/after angles from the original gallery analysis.
TURNS = ((700, 50.22, 40.83), (800, 41.59, 24.09),
         (850, 24.09, -41.14), (960, -41.14, -64.97))
FRACTIONS = (0.10, 0.25, 0.50)


def crossings(axis, fraction):
    """axis[0] is picture 1. Find the first crossing of each falling axis."""
    return [next(i for i in range(start, min(start + 80, len(axis) + 1))
                 if axis[i - 1] <= before + (after - before) * fraction)
            for start, before, after in TURNS]


def table(name):
    with (ROOT / name).open(newline='') as stream:
        return list(csv.DictReader(stream))


def top_five(series, start):
    accepted = [r for r in series if r['frame'] >= start and r['correlation'] >= MIN_CORRELATION]
    chosen = []
    for row in sorted(accepted, key=lambda r: -r['magnitude']):
        label = int(row['frame'])
        if all(abs(label - other) >= 15 for other in chosen):
            chosen.append(label)
            if len(chosen) == 5:
                return chosen
    raise ValueError("Fewer than five separated peaks")


def check():
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    source = table('axis.csv')
    assert [int(r['frame_zero']) for r in source] == list(range(1031))
    assert [int(r['paper_label']) for r in source] == list(range(1, 1032))
    axis = [float(r['median5_deg'] or 'nan') for r in source]
    series = [{k: float(v) for k, v in row.items()} for row in table('series.csv')]
    assert [r['frame'] for r in series] == list(range(2, 1031))
    for r in series:
        # series.csv retains five decimals. axis.csv retains six.
        value = axis[int(r['frame']) - 1]
        assert isfinite(value) == isfinite(r['angle5'])
        if isfinite(value):
            assert isclose(value, r['angle5'], abs_tol=5.1e-6)
        assert isclose(hypot(r['rx'], r['ry']), r['magnitude'], abs_tol=1.3e-5)
    excluded = [int(r['frame']) for r in series if r['correlation'] < MIN_CORRELATION]
    ranked = top_five(series, 2)
    print("Excluded:", excluded, "ranked peaks:", ranked)
    assert excluded == [372, 373]
    assert ranked == top_five(series, 600) == [984, 1002, 865, 720, 815]
    assert all(series[i - 2]['correlation'] > 0.97 for i in ranked)
    expected = [[718, 813, 868, 980], [718, 816, 871, 980], [722, 818, 891, 983]]
    for fraction, reference, count in zip(FRACTIONS, expected, (4, 3, 3)):
        times = crossings(axis, fraction)
        nearest = [min(ranked, key=lambda p: abs(p - t)) for t in times]
        offsets = [p - t for p, t in zip(nearest, times)]
        matches = sum(abs(d) <= 4 for d in offsets)
        print(f"{fraction:.0%} crossings {times}, peak minus crossing {offsets}, matches {matches}/4")
        assert times == reference and nearest == [720, 815, 865, 984] and matches == count


if __name__ == '__main__':
    check()
