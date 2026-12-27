"""Original three-family comparison using the corrected anchor-only splits."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'review'))
from forecast_check import compare, write_results


if __name__ == '__main__':
    rows = compare(caps=(650,), models=('far', 'near', 'reverse'))
    write_results(Path(__file__).with_suffix('.csv'), rows)
    for row in rows:
        print(row[0], row[6], round(row[-1], 5))
