"""Export five measured pixel sets from the decoded grayscale video.

Run after measure.py to rebuild the small table used by the first illustration.
This selects the same 60% mask and checks both axis lengths and angle.
"""
import numpy as np
import pandas as pd
import cv2


def component(mask):
    _, labels, stats, _ = cv2.connectedComponentsWithStats(mask.astype("uint8"), 8)
    index = 1 + stats[1:, 4].argmax()
    return np.argwhere(labels == index)[:, ::-1]


def export():
    raw = np.load("raw.npy", mmap_mode="r")
    records = pd.read_csv("out/measurements.csv").query("method == '60'").set_index("index0")
    yy, xx = np.indices((76, 96))
    samples = []
    for frame in [700, 825, 890, 940, 1000]:
        patch = 255.0 - raw[frame, 202:278, 272:368]
        x, y = component(patch > 240).mean(0)
        r = np.hypot(xx - x, yy - y)
        bg = np.median(patch[(r >= 13) & (r <= 17)])
        peak = np.quantile(patch[r < 7], 0.95)
        pts = component((patch > bg + (peak - bg) * 0.60) & (r < 17))
        _, s, v = np.linalg.svd(pts - pts.mean(0), full_matrices=False)
        angle = (np.degrees(np.arctan2(*v[0, ::-1])) + 90) % 180 - 90
        a = records.loc[frame]
        np.testing.assert_allclose([len(pts), angle, *(4*s/np.sqrt(len(pts)))],
                                   [a.area, a.angle, a.major, a.minor], atol=1e-8)
        samples.extend((frame, px + 272, py + 202) for px, py in pts)
    pd.DataFrame(samples, columns=["frame", "x", "y"]).to_csv("figures/pixels.csv", index=False)


if __name__ == "__main__":
    export()
