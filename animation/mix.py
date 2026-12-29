"""Dialogue-free, 48 kHz stereo score and spot-effects mix, with lookahead peak control."""

from pathlib import Path

import numpy as np
from scipy import interpolate, ndimage, signal
from scipy.io import wavfile

rate = 48000
t = np.arange(rate * 15) / rate


def db(x):
    return 20 * np.log10(np.maximum(1e-10, x))


def amp(x):
    return 10 ** (x * 0.05)


def curve(keys):
    return amp(interpolate.PchipInterpolator(*zip(*keys))(t)[:, None])


def load(name, low):
    sr, pcm = wavfile.read(Path("assets/audio") / (name + ".wav"))
    assert sr == rate and len(pcm) == len(t) and pcm.shape[1] == 2
    x = pcm / 32768.0
    return signal.sosfiltfilt(signal.butter(2, low, btype="highpass", fs=sr, output="sos"), x, axis=0)


fx = load("motion", 28) * curve(
    [
        (0, 3),
        (1.045, 3.2),
        (1.105, 11),
        (1.43, 23.5),
        (2.81, 29),
        (3.68, 29),
        (4.42, 27),
        (5.32, 26),
        (5.94, 25),
        (6.27, 21),
        (6.64, 13.2),
        (7, 3.0),
        (7.25, 3.7),
        (7.48, -1),
        (7.6, -4.5),
        (7.76, -6.4),
        (8, -5),
        (8.32, 2.2),
        (8.76, 5),
        (9.21, 8),
        (10.08, 11),
        (10.9, 10.7),
        (11.42, 12.8),
        (11.74, 11),
        (12.65, 15),
        (13.6, 17),
        (15, 8),
    ]
)


def stereo(x, side_gain=1.0):
    center = x.mean(axis=1)
    side = (x[:, 0] - x[:, 1]) * 0.5
    side = signal.sosfiltfilt(signal.butter(2, 132, btype="highpass", fs=rate, output="sos"), side)
    return np.column_stack((center + side * side_gain, center - side * side_gain))


fx = stereo(fx, 0.91)
# A backwash of glass over the approach, made from the ending of the same wind cue.
wind = fx[int(11.37 * rate) : int(12.51 * rate)][::-1]
wind = signal.resample_poly(wind, 8, 9, axis=0)
wind = signal.sosfiltfilt(
    signal.butter(2, 7250, btype="lowpass", fs=rate, output="sos"), wind, axis=0
)
wind = wind * np.hanning(len(wind))[:, None] ** 0.72 * np.linspace(0.25, 1.2, len(wind))[:, None]
ambient = np.zeros_like(fx)
ambient[: len(wind)] = wind * amp(-39.75 - db(np.mean(wind**2) ** 0.5))
ambient[: len(wind), 0] *= np.linspace(1.15, 0.83, len(wind))
ambient[: len(wind), 1] *= np.linspace(0.8, 1.13, len(wind))


# Keep both transient families distinct while leaving room for the swell at the downbeat.
def limiter(x, ceiling=-1.5):
    px = np.max(np.abs(x), axis=-1)
    mx = ndimage.maximum_filter1d(px, 1921, origin=560)
    mx2 = ndimage.maximum_filter1d(px, 589, origin=-41)
    g1 = ndimage.gaussian_filter1d(np.minimum(0, ceiling - db(mx)), 180)
    g2 = ndimage.gaussian_filter1d(np.minimum(0, ceiling - db(mx2)), 45)
    level = np.minimum(g1, g2)
    return x * amp(level[:, None])


def master(sound, gain):
    sound = sound.copy()
    sound[:768] *= (0.5 - 0.5 * np.cos(np.linspace(0, np.pi, 768)))[:, None]
    sound[-24000:] *= (0.5 + 0.5 * np.cos(np.linspace(0, np.pi, 24000)))[:, None]
    y = limiter(sound * amp(gain))
    return y


def music():
    score = load("score", 31) * curve(
        [
            (0, 18),
            (0.2, 21.5),
            (1.4, 21),
            (3.1, 20.5),
            (3.86, 20),
            (4.32, 14.8),
            (4.6, 13.6),
            (5.32, 12.1),
            (5.79, 5.3),
            (6.0, 4.8),
            (6.4, 5.3),
            (7.0, 3.25),
            (7.55, 2.25),
            (8.6, 2.65),
            (9.68, 1.6),
            (10.34, 1.25),
            (10.79, 2.3),
            (11.5, 5.7),
            (11.76, 6.6),
            (12.48, 7.6),
            (13.9, 9.6),
            (15, 9.6),
        ]
    )
    # The first four seconds of the performance are mostly antiphase. Preserve the
    # stronger, delicate harp line in the centre even on a single phone speaker.
    cross = np.clip((t - 3.98) / 0.38, 0.0, 1.0)
    cross = cross * cross * (3.0 - 2.0 * cross)
    score[:, 1] *= cross * 2.0 - 1.0
    score = stereo(score, 0.88) * curve(
        [
            (0, -3.4),
            (1.4, -3.4),
            (2.5, -3.9),
            (3.38, -5.1),
            (3.81, -4.6),
            (4.39, -0.1),
            (4.7, 0),
            (15, 0),
        ]
    )
    return score
