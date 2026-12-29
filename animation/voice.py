"""Cut and mix the approved English reading. All original Sound files remain untouched."""

import numpy as np
from mix import amp, db, rate
from scipy import interpolate, ndimage, signal
from scipy.io import wavfile


def at(t):
    return round(t * rate)


def envelope(n, keys):
    return interpolate.PchipInterpolator(*zip(*keys))(np.arange(n) / rate)


def smooth(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3.0 - 2.0 * x)


def filt(data, cut, style, order=2):
    return signal.sosfiltfilt(
        signal.butter(order, cut, btype=style, fs=rate, output="sos"), data, axis=0
    )


def rms(data):
    return db(np.mean(data * data) ** 0.5)


def read(rest=0.093):
    sr, x = wavfile.read("assets/audio/greeting.wav")
    assert sr == rate and len(x) == at(3.0) and x.dtype == np.int16
    v = x.mean(1) / 32768.0
    # Syllables at frames 614, 629 and 651. Open the consonant closure
    # on her blink, leaving both vowels and the aspirated ending intact.
    v = filt(v, 98, "highpass", 3)
    v -= 0.125 * filt(v, [255, 390], "bandpass", 2)
    v += 0.522 * filt(v, 1650, "highpass", 2)
    v += 0.17 * filt(v, 5100, "highpass", 2)
    v *= amp(
        envelope(
            len(v),
            [
                (0, 0),
                (0.5, 0),
                (0.7, 0),
                (0.849, 0.72),
                (0.908, 1.1),
                (0.987, 1.55),
                (1.062, 0.22),
                (1.16, 0.2),
                (1.272, 0.51),
                (1.32, 1.0),
                (1.425, 1.72),
                (1.534, 3.74),
                (1.692, 5.0),
                (2.0, 0.0),
                (3.0, 0.0),
            ],
        )
    )
    u = np.arange(len(v)) / rate
    a = smooth((u - 0.51) / 0.096) * smooth((1.224 - u) / 0.033)
    b = smooth((u - 1.216) / 0.013) * smooth((1.871 - u) / 0.112)
    delta = at(rest)
    line = np.zeros_like(v)
    line += v * a
    line[delta:] += (v * b)[:-delta]
    # Light levelling without changing the timbre of her first breath.
    env = ndimage.uniform_filter1d(line**2, at(0.033))
    comp = -np.maximum(db(np.maximum(1e-15, env) ** 0.5) + 26.0, 0) * 0.51
    line *= amp(ndimage.gaussian_filter1d(comp, at(0.005)))
    line *= amp(-15.8 - rms(line[at(0.681) : at(1.201)]))
    return line


def space(line):
    # Short reflections, followed by a dark stereo diffusion tail.
    rng = np.random.default_rng(32248)
    n = at(1.86)
    u = np.arange(n) / rate
    wet = []
    for i in [0, 1]:
        noise = rng.standard_normal(n)
        noise = filt(noise, [310, 6160], "bandpass")
        top = filt(noise, 2440, "highpass")
        noise -= top * (1.0 - np.exp(-6.8 * u))
        tap = noise * np.exp(-4.75 * u) * smooth((u - 0.046) / 0.085) * smooth((1.84 - u) / 0.22)
        tap /= np.linalg.norm(tap)
        for k, s in enumerate(
            ([0.036, 0.061, 0.097, 0.155, 0.219], [0.045, 0.071, 0.105, 0.161, 0.238])[i]
        ):
            tap[at(s)] += [0.39, 0.298, -0.23, 0.188, 0.145][k]
        tail = signal.oaconvolve(filt(line, 233, "highpass"), tap)
        wet.append(tail)
    wet = np.column_stack(wet)
    wet *= amp(rms(line) - rms(wet[: len(line)]) - 18.85)
    return wet
