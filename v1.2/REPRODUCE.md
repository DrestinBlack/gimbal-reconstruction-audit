# Gimbal reconstruction audit | 1.2 closing package

Alex Boge · January 2, 2027 · [Visual guide](README.md) · [Repository overview](../README.md)

Read [Gimbal-1.2-Closing-Report.pdf](Gimbal-1.2-Closing-Report.pdf) first. It gives the conclusion, the five closing tests, the correction to test 6 and the main source links. [Gimbal-1.2-Review.html](Gimbal-1.2-Review.html) is the self-contained download for tests 1–10. [Read it on GitHub](APPENDIX.md). Its three-path comparison uses different optical inputs from the five-path closing comparison.

## Finding

The released recording establishes a rotating infrared image. Camera geometry predicts much of the total rotation but misses the strongest short swing. The tested close reversals demand very low modeled airspeeds. A distant level aircraft remains plausible. No tested trajectory and optical setting reproduces the full measured change in shape. These comparisons leave range and identity unresolved and do not establish extraordinary performance.

Independent sensor calibration or synchronized range and velocity associated with this source could change the comparison.

## Map

| Test | Question | Main evidence |
| --- | --- | --- |
| 1 | Can a sparse sample reproduce the reported growth? | [out/cadence.csv](out/cadence.csv), [out/eleven.csv](out/eleven.csv), [figure.py](figure.py) |
| 2 | When does the image area grow? | [out/measurements.csv](out/measurements.csv), [audit.py](audit.py) |
| 3 | How do scale and optical assumptions affect the answer? | [out/optics.csv](out/optics.csv), [optics_run.py](optics_run.py) |
| 4 | What does the projected vertical replay reproduce? | [fresh.log](fresh.log), [reproduce.sh](reproduce.sh) |
| 5 | What interval does the posted simulation show? | [out/clip.csv](out/clip.csv), [out/scans.csv](out/scans.csv), [out/sit.csv](out/sit.csv), [out/overlay.csv](out/overlay.csv) |
| 6 | What changes when the mask is split? | [out/halves.csv](out/halves.csv), [out/cuts.csv](out/cuts.csv) |
| 7 | Can area and axes agree at once with the observed angle supplied? | [out/joint.csv](out/joint.csv) |
| 8 | How much change comes from digital rotation? | [out/raster.csv](out/raster.csv) |
| 9 | Can geometric area forecasts beat simple controls? | [out/geometryForecast.csv](out/geometryForecast.csv), [out/returns.csv](out/returns.csv) |
| 10 | Can the procedure recover a known simulation? | [out/recovery.csv](out/recovery.csv), [out/holdout.csv](out/holdout.csv) |
| 11 | What rotation does the pointing history predict? | [t11/README.md](t11/README.md), [t11/orientation.csv](t11/orientation.csv) |
| 12 | Does fitting a second cloud layer help? | [t12/README.md](t12/README.md), [t12/scores.csv](t12/scores.csv) |
| 13 | What flight demands follow from each path? | [t13/Methods.md](t13/Methods.md), [t13/screen.csv](t13/screen.csv) |
| 14 | Does the order of events select a path? | [t14/README.md](t14/README.md), [t14/anchors.csv](t14/anchors.csv), [t14/coverage.csv](t14/coverage.csv), [t14/grid.csv.gz](t14/grid.csv.gz) |
| 15 | Does a single trajectory work across observables? | [t15/README.md](t15/README.md), [t15/comparison.csv](t15/comparison.csv), [t15/settings.csv](t15/settings.csv), [t15/measured.csv](t15/measured.csv) |

Tests share one recording and some inputs. They are not independent votes. Frame indices in the closing report are zero-based. The primary late comparison uses frames 700–759 and 971–1030. The nine outlines show sensitivity to measurement choices. A modeled or reconstructed path is a hypothesis. The reported speeds, reversal frames and distances are not radar observations.

For test 6 use the corrected horizontal partition. Over frames 0–599, the upper and lower portions both turn clockwise under the centroid split. The earlier opposite signs belonged to left and right. The corrected code and tables are included.

## Verify the supplied results offline

From the `v1.2` directory run the following commands before regenerating files. The first checks package integrity with GNU coreutils. The second uses the Python standard library to check key numerical statements in tests 11–15, including recomputing membership in both measured spans. The third runs earlier regression checks with NumPy and pandas installed. These checks read existing outputs.

```sh
sha256sum --check SHA256SUMS
python3 verify_final.py
python3 checks.py
```

## Rebuild the numerical analysis

Use a fresh unpacked copy and keep the supplied tables for comparison. The reference run used Linux, Python 3.12, Bash, curl, unzip, FFmpeg with ffprobe, and GNU coreutils. Network access is needed for original inputs and packages. The scripts fetch public material, verify pinned files and run the upstream scientific replay scripts. Review those scripts before running in your own environment. No private credentials or GPU are needed.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
bash reproduce.sh
bash finish.sh
python checks.py
python verify_final.py
```

The first shell script retrieves the data, checks source hashes, runs the upstream checks and generates the earlier measurements. The second runs tests 11–15 in dependency order. For the source list see reproduce.sh, get.py, pinned.sha256 and out/sources.sha256. The original third-party archives, recordings and temporary decoded frames are omitted. If the two video.twimg.com links expire, the exploratory screen comparison cannot be refreshed without matching copies. The earlier steps in reproduce.sh through checks.py already provide the inputs needed by finish.sh. Do not treat old tables as newly regenerated if a download fails.

The saved console records are fresh.log and finish.log. On a separate rerun all 24 uncompressed closing CSVs matched byte for byte. The 18 earlier CSVs matched except for correlation values in clip.csv and overlay.csv, which differed by at most about 0.0000001. The selected frames were unchanged. Exact hashes are for checking the supplied files before rebuilding. Floating-point results and compressed file metadata may vary.

## Rebuild the four guide graphics

Run `python plots.py` from this directory with NumPy, pandas and Matplotlib installed. This works offline. The first plot uses the five sets of full-frame pixel coordinates in [figures/pixels.csv](figures/pixels.csv). Run `python outlines.py` after `measure.py` to re-extract them from `raw.npy`. It checks the selected area, angle and both axes against the supplied per-frame measurements. Each outline is centered on its own centroid and uses the same scale. The thin line marks its principal axis. Only the camera chart is cropped in time, starting at frame 600. Its zero is the opening 30-frame median of each series. The other figures use the stored timing, direction, cloud, flight and shape measurements.

## Optional report rendering

Run `python review.py` for the offline HTML appendix. Then run `python appendix.py` to export [the GitHub edition](APPENDIX.md) and its six charts. For the PDF, `python final_report.py` uses ReportLab, Inter_400Regular.ttf and Inter_700Bold.ttf in the directory named by INTER_DIR, with DejaVuSansMono.ttf in /usr/share/fonts/truetype/dejavu. The PDF includes embedded fonts. The layout script combines computed plots and tables with edited interpretation and fixed summary numbers. Review prose and rounded numbers manually if inputs change.
