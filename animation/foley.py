"""Fit the click foley, original opening and bell release to the desktop sequence."""

import numpy as np
from scipy import signal
from scipy.io import wavfile

sr = 48000


def n(seconds):
    return round(sr * seconds)


def load(name):
    rate, v = wavfile.read("assets/audio/" + name + ".wav")
    assert rate == sr
    return v / 32768 if v.dtype == np.int16 else v.astype(float)


def amp(x):
    return 10.0 ** (x / 20)


def dB(x):
    return 20 * np.log10(np.maximum(x, 1.0e-10))


def rms(x):
    return (x * x).mean() ** 0.5


def level(x, d):
    return x * amp(d - dB(rms(x)))


def ease(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def shape(x, rise, fall):
    u = np.arange(len(x)) / sr
    return x * ease(u / rise)[:, None] * ease((u[-1] - u) / fall)[:, None]


def clean(x, lo, hi):
    return signal.sosfiltfilt(signal.butter(2, (lo, hi), "band", fs=sr, output="sos"), x, axis=0)


def insert(track, y, start):
    j = n(start)
    assert j >= 0 and j + len(y) <= len(track)
    track[j : j + len(y)] += y


desktop = 1.6
switch = clean(load("clicks"), 132, 12450)
motion = load("motion")


def click(x, where, pair, delay, peak):
    # Keep the real down and up transients, shortening only the dead time.
    for j, sec in enumerate(pair):
        part = switch[n(sec - 0.029) : n(sec + 0.052)]
        part = shape(part, 0.01, 0.02)
        part *= amp(peak - 1.0 * j - dB(np.max(abs(part))))
        insert(x, part, where - 0.029 + delay * j)
