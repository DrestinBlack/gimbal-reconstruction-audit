#!/bin/bash
set -eu
export OPENBLAS_NUM_THREADS=1
mkdir -p input out
west=https://raw.githubusercontent.com/MickWest/Gimbal-Analysis/ed763c234c51dc748f75d0618f3646c1b5d9c87c
curl -fsSL "$west/Studies/Rotation/source/GIMBAL.wmv" -o input/master.wmv
curl -fsSL https://arxiv.org/pdf/2306.08773v2 -o input/paper.pdf
curl -fsSL 'https://api.github.com/repos/HeraldOTSS/UAP-Reconstructions/git/trees/dc201fff270bd99ccb66d310d6105e42d2216fd8?recursive=1' -o input/tree
sha256sum -c <(head -1 pinned.sha256)
python get.py
cp input/Gimbal/05*/audit/Gimbal-Polarity-Audit.zip input/pol.zip
cp input/Gimbal/05*/audit/Gimbal-Timing-Audit.zip input/tim.zip
cp input/GoFast/panorama/{samples,scores}.csv input/
unzip -p input/tim.zip optics.py > optics.py
curl -fsSL https://raw.githubusercontent.com/MickWest/sitrec/85062d0b497a8ff9b3244c74d5e73b00caf285f5/data/gimbal/GimbalData.csv -o input/GimbalData.csv
sha256sum -c pinned.sha256
grep -v mp4 out/sources.sha256 |sha256sum -c -
python input/Gimbal/05*/verify.py
python input/Gimbal/04*/verify.py
python input/GoFast/check.py
python input/GoFast/panorama/calculate.py
python measure.py
python figure.py input/paper.pdf input/master.wmv
python audit.py
python optics_run.py
python robustness.py
python joint.py
python raster.py
python forecast.py
python recovery.py
python checks.py
curl -fsSL 'https://video.twimg.com/amplify_video/2137575331947216896/vid/avc1/1280x720/8RPTIiLZfg31fY4N.mp4' -o input/m0.mp4
curl -fsSL 'https://video.twimg.com/amplify_video/2137575331951419393/vid/avc1/1280x720/abimbLMajKYZjzq1.mp4' -o input/m1.mp4
sha256sum -c out/sources.sha256
python match.py
python sit.py
python controls.py
