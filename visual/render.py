"""Rebuild the visual guide from packaged tables, without refitting any model."""
import argparse

from geometry import one, four
from range_test import two, three
from level import five, six, seven
from compare import eight, nine
from cloud_motion import ten
from conclusions import eleven


def main():
    if not __debug__:
        raise RuntimeError("Run without -O so data checks remain enabled.")
    pages = (one, two, three, four, five, six, seven, eight, nine, ten, eleven)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("page", nargs="?", type=int, choices=range(1, 12),
                        help="Draw only this page (default is all eleven).")
    args = parser.parse_args()
    for index, draw in enumerate(pages, 1):
        if args.page in (None, index):
            draw()
            print(f"Rendered figure {index:02d}")


if __name__ == "__main__":
    main()
