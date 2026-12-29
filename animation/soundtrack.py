"""Mix the two 944-frame releases from independent sources at 48 kHz.

Both prints have the same effects and English line. The musical
stem is added before ducking, limiting and the profile crossfade.
"""

import foley as ui
import mix as sound
import numpy as np
import voice
from scipy import signal
from scipy.io import wavfile

sr = 48000
n = ui.n
total = 944


def ease5(t):
    a = t.clip(0, 1)
    return a * a * a * (10.0 + a * (6.0 * a - 15.0))


def dub(dry, voice_db):
    t = np.arange(len(dry)) / sr
    depth = 7.65
    v = voice.envelope(
        n(15.0),
        [
            (0, 0),
            (9.67, 0),
            (9.861, -0.74),
            (9.985, -2.6),
            (10.16, -depth),
            (10.29, -depth - 0.35),
            (10.55, -depth + 0.12),
            (10.778, -depth + 1.41),
            (10.946, -depth + 1.78),
            (11.19, -depth + 2.21),
            (11.387, -2.11),
            (11.686, 0),
            (15, 0),
        ],
    )
    center = voice.filt(dry.mean(1), [290, 3490], "bandpass")
    x = (dry.astype(float) - (0.205 * center * voice.smooth(-v / 4.8))[:, None]) * sound.amp(v)[
        :, None
    ]
    line = voice.read(0.093)
    start = n(9.52)
    for clip in (line[:, None], voice.space(line)):
        x[start : start + len(clip)] += clip * sound.amp(voice_db)
    x *= voice.smooth((t[-1] - t) / 0.136)[:, None]
    return sound.limiter(x, -1.79).astype("f")


def desktop(clean, effect_db):
    x = np.zeros((17 * sr, 2))
    motion = ui.motion
    hush = ui.clean(motion[n(7.61) : n(9.18)][::-1], 66, 1040)
    ui.insert(x, ui.level(ui.shape(hush, 1.38, 0.23), -38.2), 0.001)
    step = signal.resample_poly(ui.clean(motion[n(6.67) : n(7.324)], 94, 5880), 7, 8, axis=0)
    ui.insert(x, ui.level(ui.shape(step, 0.245, 0.088), -37.5), 1.068)
    ui.click(x, 0.80, (0.552, 0.683), 0.077, -10.9)
    ui.click(x, 1.0, (2.122, 2.267), 0.087, -11.7)
    ui.click(x, 1.6 + 13.822, (2.122, 2.267), 0.111, -17.85)
    x *= sound.amp(effect_db)
    ui.insert(x, clean, 1.6)
    # Extend the final glint from this same mix, including when music is off.
    tail = ui.clean(clean[n(12.04) : n(13.01)], 220, 7200)
    for j in range(3):
        a = ui.shape(tail if j % 2 == 0 else tail[::-1], 0.385, 0.455)
        ui.insert(x, ui.level(a, -49.0 - 5.65 * j), 1.6 + 12.637 + 0.616 * j)
    return ui.shape(x, 0.012, 0.062).astype("f")


def conform(b):
    lo, hi, trim = 486, 532, -0.6
    s, e = lo * 800, hi * 800
    delta = (1020 - total) * 800
    u = ease5(np.linspace(0.0, 1.0, e - s))[:, None]
    x = b[delta:].copy()
    x[:s] = b[:s]
    fade = np.cos(0.5 * np.pi * u) * b[s:e] + np.sin(0.5 * np.pi * u) * b[s + delta : e + delta]
    x[s:e] = fade * (10.0 ** (trim * 4.0 * u * (1 - u) / 20.0))
    return x


def render_audio(with_music, path, score_db=0.0, effect_db=0.0, voice_db=0.0):
    base = sound.fx * sound.amp(effect_db)
    if with_music:
        base = sound.music() * sound.amp(score_db) + base
    dry = sound.master(base + sound.ambient * sound.amp(effect_db), 1.48).astype("f")
    clean = dub(dry, voice_db)
    result = conform(desktop(clean.astype("d"), effect_db))
    if result.shape != (total * 800, 2) or not np.isfinite(result).all():
        raise ValueError("Invalid audio render")
    peak = np.max(abs(result))
    if peak > 0.998:
        result *= 0.998 / peak
    wavfile.write(path, sr, result.astype(np.float32))
    return path
