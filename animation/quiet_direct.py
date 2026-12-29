"""English mouth timing & tiny sustained secondary actions in the ChatGPT shot."""

import numpy as np
from arrival import Studio
from moderngl import LINEAR
from quiet_track import anchors
from scipy.interpolate import PchipInterpolator

# f is local to the original 99-frame greeting. At frame 0 the shot starts;
# the /w/ onset in the approved take is at 13.3. Leading gestures precede sound.
# width relative to neutral | aperture in head widths | protrusion | teeth | tongue tip | lifted corners
speech_keys = [
    (0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0),
    (6, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0),
    (8, 0.93, 0.016, 0.09, 0.0, 0.0, 0.83),
    (11, 0.575, 0.105, 0.72, 0.0, 0.0, 0.54),
    (13.5, 0.354, 0.153, 1.0, 0.0, 0.0, 0.17),  # W
    (15.2, 0.415, 0.16, 0.93, 0.0, 0.0, 0.22),
    (17.2, 0.748, 0.227, 0.24, 0.58, 0.0, 0.63),
    (20, 1.018, 0.325, 0.0, 0.98, 0.01, 0.96),  # e
    (22, 1.024, 0.308, 0.0, 1.0, 0.06, 1.0),
    (24.7, 0.98, 0.222, 0.0, 0.92, 0.64, 0.92),
    (26.7, 0.922, 0.16, 0.0, 0.85, 1.0, 0.84),  # l, tongue touches alveolar ridge
    (29.5, 0.824, 0.119, 0.115, 0.77, 0.15, 0.71),
    (31.1, 0.8, 0.13, 0.18, 0.74, 0.01, 0.69),  # k, lips stay apart
    (34.7, 0.848, 0.235, 0.14, 0.62, 0.0, 0.68),  # unstressed vowel
    (36.7, 0.861, 0.239, 0.117, 0.57, 0.0, 0.71),
    (38.2, 0.876, 0.158, 0.065, 0.42, 0.0, 0.80),
    (40.2, 0.897, 0.0, 0.0, 0.0, 0.0, 0.81),  # m
    (44, 0.9, 0.0, 0.0, 0.0, 0.0, 0.83),
    (47.2, 0.904, 0.0, 0.0, 0.0, 0.0, 0.85),
    (50.5, 0.86, 0.0, 0.06, 0.0, 0.0, 0.7),  # b closure
    (52, 0.89, 0.069, 0.03, 0.58, 0.0, 0.73),
    (54, 0.994, 0.282, 0.0, 0.95, 0.0, 0.9),
    (57.8, 1.055, 0.418, 0.0, 0.99, 0.0, 0.95),  # a, single stressed opening
    (60.1, 1.058, 0.42, 0.0, 0.98, 0.0, 0.96),
    (63.4, 1.045, 0.392, 0.0, 0.96, 0.0, 0.98),
    (67, 1.01, 0.332, 0.0, 0.94, 0.0, 0.97),
    (70.6, 0.98, 0.265, 0.0, 0.9, 0.0, 0.96),
    (74.1, 0.965, 0.168, 0.0, 0.84, 0.0, 0.92),
    (77.4, 0.952, 0.111, 0.0, 0.81, 0.0, 0.9),
    (79.8, 0.965, 0.113, 0.0, 0.78, 0.0, 0.92),  # final k, unvoiced release at f80
    (81.1, 0.98, 0.119, 0.0, 0.77, 0.0, 0.94),
    (83.5, 0.993, 0.063, 0.0, 0.66, 0.0, 0.98),
    (86.3, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0),
    (98, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0),
]


def timing(keys):
    k = np.asarray(keys, dtype="d")
    return PchipInterpolator(k[:, 0], k[:, 1:], axis=0)


lips = timing(speech_keys)
# A quick downstroke and a slower easing out, with no distortion of the iris.
blink = timing(
    [
        (0, 0.0),
        (844, 0.0),
        (846, 0.025),
        (848, 0.19),
        (850, 0.585),
        (852, 0.923),
        (853.25, 1.0),
        (855.25, 1.0),
        (857, 0.885),
        (860, 0.53),
        (862, 0.289),
        (865, 0.081),
        (868, 0.006),
        (869, 0.0),
        (930, 0.0),
    ]
)


def params(f, data):
    t = max(0, min(98, f - 598))
    w, h, r, d, l, s = lips(t)
    k = data[t]
    # Darkest areas of original mouth have small frame-to-frame fluctuations;
    # use the tracked, smoothed jaw frame for the new ink instead.
    return dict(
        pose=tuple(float(x) for x in k),
        vowel=(w, h, r, d),
        expr=(l, s, float(t)),
        lid=(float(blink(f)[0]), float(blink(f - 0.28)[0])),
    )


class Quiet(Studio):
    def __init__(self):
        super().__init__()
        self.raw = self.final
        self.done = self.frame(self.size, "f1")
        self.anchor = anchors()
        from quiet_eye import geometry

        lookup = geometry()
        iris = self.dev.texture((lookup.shape[1], 4), 4, lookup.tobytes(), dtype="f4")
        iris.filter = LINEAR, LINEAR
        iris.repeat_x = iris.repeat_y = False
        from quiet_motion import motion, pendant

        self.wind = motion()
        points = pendant()
        boundaries = self.dev.texture((points.shape[0], 1), 3, points.tobytes(), dtype="f4")
        boundaries.filter = LINEAR, LINEAR
        boundaries.repeat_x = boundaries.repeat_y = False
        self.extra = {"margin": iris, "chainArt": boundaries}

    def act(self, f):
        self.t = f / 60.0
        w = self.wind[max(f - 696, 0)]
        spec = params(f, self.anchor)
        spec.update(breeze=tuple(w[:3]), trailing=tuple(w[3:6]), hinge=tuple(w[6:]))
        self.quad("quiet", self.done, spec, {"plate": self.raw.color_attachments[0], **self.extra})

    def take(self, f, quality=5):
        self.final = self.raw
        if self.static != 696:
            self.static = min(f, 696)
            self.frame_data(self.static, 1)
        self.act(f)
        self.final = self.done
        samples = (
            quality
            if 698 <= f <= 751
            else min(3, quality)
            if 766 <= f <= 822 or 850 <= f <= 890
            else 1
        )
        buf = self.composite("enter", f / 60, self.layout, samples, 0.335)
        self.final = self.raw
        return buf
