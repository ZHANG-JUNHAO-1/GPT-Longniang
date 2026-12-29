"""Cut list in delivery-frame coordinates. The out frame is exclusive."""

from dataclasses import dataclass
from pathlib import Path

import numpy as np
from scipy.interpolate import PchipInterpolator

RATE = 60
COUNTS = dict(iris=45, wish=41, look=29, hello=45)
# Source cadence, measured from adjacent-frame optical flow. Double up the
# sampling intervals where the generated motion advances twice as far.
CADENCE = {
    "look": (0.321, (9, 20)),
    "wish": (0.315, (15, 28)),
    "hello": (0.292, (15, 30)),
    "iris": (0.198, (5, 8, 15, 30)),
}


def cadence(item, n, indices):
    if item not in CADENCE:
        return indices
    delta, pivots = CADENCE[item]
    samples = []
    sign = -1
    for i in range(1, n):
        if i in pivots:
            sign = -sign
        samples.append(1.0 + delta * sign)
        sign = -sign
    grid = np.r_[0.0, np.cumsum(samples)]
    grid *= (n - 1) / grid[-1]
    return np.interp(indices, grid, np.arange(n))


def clamp(t):
    return min(max(t, 0.0), 1.0)


def smooth(a, b, t):
    x = clamp((t - a) / (b - a))
    return x * x * (3.0 - 2.0 * x)


@dataclass
class Edit:
    item: str
    first: int
    end: int
    layer: int
    keys: tuple = ()

    def __post_init__(self):
        self.nframes = self.end - self.first
        n = COUNTS[self.item]
        self.curve = PchipInterpolator(
            *zip(*(self.keys or [(self.first, 0), (self.end - 1, n - 1)])), extrapolate=False
        )
        self.times = cadence(self.item, n, np.asarray(self.curve(np.arange(self.first, self.end))))
        assert (
            not np.any(np.isnan(self.times))
            and self.times.min() >= -0.001
            and self.times.max() <= n - 0.9999
        )
        self.color = Path(f"{self.first}_{self.item}.mkv")

    def pos(self, f):
        return clamp((f - self.first) / (self.nframes - 1))


CUTLIST = [
    Edit("iris", 140, 265, 1, keys=((140, 0), (174, 10), (200, 21), (235, 33), (264, 44))),
    Edit("wish", 265, 372, 2, keys=((265, 0), (306, 14), (351, 32), (371, 40))),
    Edit("look", 372, 424, 3, keys=((372, 0), (408, 19), (423, 28))),
    Edit("hello", 598, 697, 5, keys=((598, 0), (629, 15), (655, 29), (674, 38), (696, 44))),
]


def select(f):
    return next(cut for cut in CUTLIST if cut.first <= f < cut.end)


def track(t, keys):
    x = np.array(keys)
    return tuple(float(np.interp(t, x[:, 0], y)) for y in x[:, 1:].T)


# Positions of light sources and optical highlights in the plates
def blocking(edit, frame):
    t = frame / RATE
    u = edit.pos(frame)
    n = edit.layer
    x = y = 0.0
    look = (0.365, 0.50, 0.769, 0.435)
    shine = 0.0
    scale = 1.0
    centre = (0.5, 0.5)
    focus = 0.0
    if n == 1:
        scale = 1.013 + 0.058 * (1.0 - u) ** 1.64
        centre = (0.52, 0.431)
        shine = smooth(0.41, 0.99, u)
        focus = (1.0 - smooth(2.346, 2.596, t)) * 4.7
        x, y = 0.365, 0.5
    elif n == 2:
        x, y = track(
            u,
            [
                (0, 0.341, 0.671),
                (0.21, 0.337, 0.596),
                (0.51, 0.32, 0.516),
                (0.76, 0.297, 0.414),
                (1, 0.265, 0.304),
            ],
        )
        scale = 1.007 + u * 0.031
        centre = (0.475, 0.47)
        shine = 0.149 + 0.315 * smooth(0.04, 0.76, u)
    elif n == 3:
        x, y = track(
            u, [(0, 0.09, 0.115), (0.42, 0.033, 0.07), (0.872, 0.001, 0.052), (1.0, -0.03, 0.02)]
        )
        shine = 0.284 * (1.0 - u)
        scale = 1.0 + 0.052 * u
        centre = (0.49, 0.359)
    else:
        x, y = track(
            u,
            [
                (0, 0.48, 0.602),
                (0.3, 0.4, 0.636),
                (0.51, 0.35, 0.638),
                (0.75, 0.31, 0.636),
                (1, 0.264, 0.64),
            ],
        )
        shine = 0.327
        scale = 1.0 + 0.025 * (1.0 - u)
        centre = (0.53, 0.45)
        focus = 4.1 * smooth(11.39, 11.62, t)
    if edit.item in TIMED_LIGHT:
        x, y, signal = track(float(edit.times[frame - edit.first]), TIMED_LIGHT[edit.item])
        shine *= signal

    def transform(x, y):
        return (
            (centre[0] + (x - centre[0]) * scale - 0.5) * 16.0 / 9.0,
            centre[1] + (y - centre[1]) * scale,
        )

    return dict(
        cut=n,
        zoom=scale,
        anchor=centre,
        source=transform(x, y),
        shine=shine,
        highlights=(*transform(*look[:2]), *transform(*look[2:])),
        focus=focus,
        phase=u,
    )


TIMED_LIGHT = {
    "look": [
        (0, 0.0902, 0.1135, 1.0),
        (4, 0.0727, 0.101, 1.0),
        (8, 0.0547, 0.089, 1.0),
        (11, 0.0416, 0.079, 1.0),
        (16, 0.023, 0.067, 1.0),
        (21, 0.004, 0.056, 0.6),
        (24, -0.011, 0.047, 0.0),
    ],
}
for shot in ["wish", "hello"]:
    readings = Path("assets/takes") / (shot + ".trace")
    if readings.exists():
        p = np.loadtxt(readings)[:, :2]
        from scipy.ndimage import gaussian_filter1d

        p = gaussian_filter1d(p, 0.69, mode="nearest", axis=0)
        TIMED_LIGHT[shot] = [(i, x, y, 1.0) for i, (x, y) in enumerate(p)]
