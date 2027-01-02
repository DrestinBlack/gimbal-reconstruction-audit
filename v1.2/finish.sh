#!/bin/bash
set -eu
export OPENBLAS_NUM_THREADS=1
(cd t11 && python forward.py && python score.py)
python t12/track.py
python t12/cloud.py
python t12/test_layers.py
python t13/dynamics.py input
python t14/timing.py
python t15/compare.py
