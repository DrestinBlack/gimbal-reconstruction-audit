# Reproduction guide

Start at the repository root. Do not use Python optimization flags, which disable assertions. The checks below run offline with their stated inputs. The optional [early data helper](early/inputs.py) downloads two public CSVs if absent and checks their hashes. No GPU is required.

## Version 1.2

From the repository root, check the numerical claims for tests 11–15 with stock Python 3.10 or newer. This command reads committed tables and needs no network connection.

```sh
(cd v1.2 && python3 verify_final.py)
```

The [version 1.2 guide](v1.2/REPRODUCE.md) maps the 15 questions to their data, covers the earlier regression checks and shows how to redraw the figures or repeat the source analysis. The full replay uses its own environment, pinned inputs and working directory. Check `sha256sum -c SHA256SUMS` before regenerating files.

## Offline check

Run `python verify.py` with stock Python 3.10+. Expect minimum interval airspeeds 33.54 and 226.18 kt, ground and air window centers 751 and 931, and an area-based closure of 6.75%. Run `sha256sum -c SHA256SUMS` on Linux to check the packaged files.

The check reconstructs both paths from the same rays. It verifies that the curved ranges interpolate between the analytic endpoints, all ranges place the target on the specified rays, and every curved interval makes positive ground progress. It checks the lateral bound at label 771, window centers and within-mode area changes. It does not independently establish the rays.

Additional offline checks use the saved tables. With stock Python run `python graphics/cloud/timing.py`, `python limits/verify.py` and `python tests2026/verify_extra.py`. With NumPy run `python tests2026/projection.py`. With NumPy and SciPy run `python review/check_forecast.py` to check the original sweep splits and all saved forecast scores without running an optimizer. The [forecast guide](review/CONCLUSIONS.md#does-the-earlier-forecast-pick-a-winner) covers refitting.

## Visual edition

To reproduce [the eleven figures](visual/README.md) from the repository root, use Python 3.12 with NumPy 2.3.5 and Matplotlib 3.10.8. The visual guide needs only those two packages and the tables already in the repository. It reads no video, runs no simulations and fits no models.

```sh
python visual/render.py
```

For one plot, append a number from 1 to 11. For example, `python visual/render.py 4` draws the sideways bound. The script replaces the requested PNG files in `visual/`. Run the checksum check on the original checkout first. Fonts and renderer builds can change PNG bytes. The plotting code checks key inputs and results, and each caption links to its data and to the underlying analysis. These are presentation checks of existing results. To check the calculations, use the offline commands above.

## Ground-track comparison

Run `python figures/ground_tracks.py` with NumPy and Matplotlib to regenerate the [two-panel plot](figures/Gimbal-Two-Ground-Tracks.png) from `data/geometry.csv`. The 104 samples include interpolated directions. Model time is (frame label minus 1) divided by 30. At each sample the script adds the observer position to the unit sightline multiplied by either `line_nm` or `curve_nm`.

The top panel rotates both horizontal paths to put the common start-to-end direction along the page, with equal scales. The dashed segment at label 511 joins the two positions in ground projection. The lower panel plots signed displacement from the start along that same axis. Its dashed line marks the final displacement. The straight path reaches its sampled maximum at label 771. Font and renderer versions may change PNG bytes.

## Source-level replay

Use Python 3.12.16 and FFmpeg 7.1.6 for the tested setup. Other decoder or package versions may produce different pixel rounding. Use a virtual environment and install the optional dependencies with `python -m pip install -r requirements.txt`. Keep external inputs outside this repository. Confirm exact bytes before interpreting a disagreement.

1. Save [Data_Banking-Az-nFov](https://raw.githubusercontent.com/ypeings/Gimbal-UAP/0ed79b37dafc5f263ee24102ba7cc41310e5180f/Data_Banking-Az-nFov) from the pinned Peings repository as `../input`. Run `python rebuild.py ../input`. This reimplements the bearing recurrence in its simplified form and checks all numerical rows against the source table. The constant 3.14159 reproduces the source convention.
2. Save the [paper](https://arxiv.org/pdf/2306.08773) as `../paper.pdf`. Obtain `2 - GIMBAL.wmv` from the [Navy FOIA Reading Room](https://www.secnav.navy.mil/foia/readingroom/SitePages/Home.aspx?RootFolder=%2Ffoia%2Freadingroom%2FCaseFiles%2FUAP%20INFO%2FUAP%20DOCUMENTS) as `../master.wmv`. A web-stream transcode is unsuitable. Run `python pixels.py ../paper.pdf ../master.wmv`. The source checks include exact SHA-256 values. The archived local copies were tested. Live download availability and byte identity may change.
3. Run `python figures.py` to regenerate the chart. Font rendering may vary.

## Conventions and files

- `data/geometry.csv` contains one-based frames 1–1031 by tens, observer position in ground-frame NM relative to initial observer position, unit direction in right/forward/up axes, and three slant ranges. The line and curve columns are the controlled comparison. The grid column is the separate historical search for the timing check. Speed conversion is 10,800 intervals per hour. Wind points opposite the −35° source bearing.
- `data/counts.csv` contains 652 zero-based frames 379–1030, previously measured crop centers and black-hot counts. We use these centers as supplied analysis inputs. The script independently recomputes every count from the WMV. Crop size is 33 × 37. The figure search is independent of those centers.
- `pixels.py` samples the enlarged cells on PDF page 22 and restores white margins. Its search covers every fitting integer placement inside x=270–369 and y=190–289 from frame 372 onward. It rounds the mean of decoded RGB channels and selects values ≤47. A full binary match occurs at frame 773 with top left (301,221). The threshold is specific to this conversion. Native luma differs.
- `verify.py` compares the black-hot samples at 400+k and 1000+k, k=0…30. It linearly interpolates reconstructed ranges on the native-frame index. The complete set of eleven frames is k+100j, j=0…10. The comparison avoids inferring the authors' undocumented mode adjustment.
- Supporting context in [Limits](review/LIMITS.md) summarizes separate investigations. This compact review release does not reproduce those campaigns. Do not cite it as a full archive of the project.

## Sources and reuse

Yannick Peings and Marik von Rennenkampff, [Reconstruction of Potential Flight Paths for the January 2015 Gimbal UAP](https://arxiv.org/abs/2306.08773v2), 2023, especially Figs. 5–7 and A2. [Original reconstruction](https://github.com/ypeings/Gimbal-UAP/tree/0ed79b37dafc5f263ee24102ba7cc41310e5180f). [Graves' account](https://ryangraves.substack.com/p/gimbal). Prior discussion of [scenario dependence](https://www.metabunk.org/threads/which-gimbal-scenario-is-more-likely-%E2%80%94-30-nm-or-10-nm.12344/).

See [provenance](PROVENANCE.md) for West’s earlier work and the timing discussion. [Reuse terms](LICENSE) apply only to original contributions.
