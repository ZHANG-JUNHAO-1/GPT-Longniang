"""Reference tracker on the current, unflattened greeting shot."""

from pathlib import Path

import numpy as np
from scipy.signal import savgol_filter

folder = Path("build/quiet").resolve()
folder.mkdir(exist_ok=True, parents=True)
pos = (1400, 605)


def capture():
    from arrival import Studio

    studio = Studio()
    crops = []
    for f in range(598, 697):
        buf = studio.frame_data(f, 1)
        px = np.frombuffer(buf, np.uint8).reshape(1440, 2560, 4)[:, :, :3]
        crops.append(px[605:835, 1400:1720, :].copy())
    np.save(folder / "speak.npy", np.asarray(crops))
    np.save(folder / "last.npy", px)
    if hasattr(studio.arr, "close"):
        studio.arr.close()


def find_edges(im):
    y, x = np.indices(im.shape[:2])
    r, g, b = im.astype(float).transpose(2, 0, 1)
    mask = (g < 182) & (r - g > 37) & (r - b > 18) & (y >= 49) & (y < 131) & (x > 101) & (x < 248)
    yy, xx = np.nonzero(mask)
    a, c = np.min(xx), np.max(xx)
    d = np.median(yy[xx < a + 3])
    e = np.median(yy[xx > c - 3])
    ang = np.arctan2(e - d, c - a)
    h = (yy - (d + e) * 0.5) * np.cos(ang) - (xx - (a + c) * 0.5) * np.sin(ang)
    return np.array([a + pos[0], d + pos[1], c + pos[0], e + pos[1], h.min(), h.max()])


def track():
    if not (folder / "speak.npy").exists():
        capture()
    return np.array([find_edges(f) for f in np.load(folder / "speak.npy")])


def anchors():
    data = track()
    data[:, :4] = savgol_filter(data[:, :4], 11, 2, axis=0)
    l, u, r, d, m, h = data.T
    return np.stack(
        [0.5 * (l + r) + 0.5, 0.5 * (u + d) + 0.5, np.arctan2(d - u, r - l), np.hypot(r - l, d - u)],
        axis=1,
    )
