#!/bin/bash
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
sha256sum -c INPUTS.sha256
(cd a; python pose.py; python profile.py)
(cd b; python newflow.py; python spcheck.py; python consensus.py; python shared.py; python turns.py; python equal.py; python finalfit.py; python fixed.py)
python prep.py
python gf.py
python projection.py
python ocean.py
python scenes.py
python stress.py
python summarize.py
python verify_extra.py
python chart.py
