"""Secondary spring motion sampled at 480 Hz. One gentle gust, small echoes.
The earring pivots at the mounting chain; its soft fringe follows a little later.
"""

import numpy as np
from scipy.interpolate import PchipInterpolator


def motion():
    fps = 480.0
    n = 4 * int(fps)
    d = 1.0 / fps

    def ramp(t):
        x = np.clip(t, 0.0, 1.0)
        return x * x * (3.0 - 2.0 * x)

    time = np.arange(n) / fps

    # Wind speed is signed. First swing eases in, with no impact at the cut.
    def breeze(t):
        return ramp(t / 0.48) * (
            0.83 * np.sin(t * 2.32 + 0.58)
            + 0.24 * np.sin(t * 3.97 - 0.08)
            + 0.11 * np.sin(t * 6.11 + 0.2)
        )

    def solve(target, freq, damping):
        x = np.zeros_like(time)
        v = 0.0
        w = freq * 2.0 * np.pi
        for i in range(1, len(x)):
            v += (w * w * (target[i] - x[i - 1]) - 2.0 * damping * w * v) * d
            x[i] = x[i - 1] + v * d
        return x

    # Each lock responds at its own distance from the pin. Roots stay fixed.
    a = solve(breeze(time), 1.11, 0.665)
    b = solve(0.35 * breeze(time - 0.1) + 0.65 * a, 0.988, 0.61)
    c = solve(0.31 * breeze(time - 0.25) + 0.69 * b, 0.84, 0.63)
    fly = solve(
        0.81 * breeze(time - 0.12) + 0.22 * np.sin(5.42 * time) * ramp(time / 0.5), 1.31, 0.73
    )
    long = solve(0.43 * breeze(time - 0.07) + 0.57 * fly, 0.73, 0.76)
    tip = solve(0.62 * long + 0.38 * breeze(time - 0.11), 0.853, 0.71)
    # Damped compound pendulum driven by the same changing wind.
    # The window has finished landing as the last gust passes. The lighter
    # locks still drift, while the heavier drop loses energy and settles.
    calm = 1.0 - 0.815 * ramp((time - 2.19) / 0.94)
    chain = solve(breeze(time - 0.025) * calm, 0.842, 0.56)
    silk = solve(0.81 * chain + 0.19 * breeze(time - 0.107) * calm, 0.999, 0.525)
    hinge1 = 0.0226 * chain
    hinge2 = 0.0252 * silk
    raw = np.array([a, b, c, fly, long, tip, hinge1, hinge2]).T
    return raw[::8]


def pendant():
    # In the tilted axes of the earring. Left/right boundaries of chain,
    # cabochon, silk hem and its scalloped bottom edge, in source pixels.
    width = np.array(
        [
            (0, -1, 6),
            (19, -10, 11),
            (27, -12, 10),
            (33, -14, 10),
            (43, -12, 12),
            (48, -6, 14),
            (52, -2, 15),
            (62, -2, 18),
            (70, 2, 18),
            (76, 4, 14),
            (81, 4, 14),
            (86, 1, 18),
            (90, -1, 22),
            (95, -6, 25),
            (101, -10, 29),
            (114, -11, 32),
            (121, -9, 31),
            (128, -6, 31),
            (136, -9, 33),
            (150, -12, 37),
            (171, -16, 41),
            (183, -18, 43),
            (200, -21, 46),
            (218, -24, 49),
            (248, -30, 51),
            (268, -34, 52),
            (289, -39, 54),
            (306, -43, 55),
            (323, -45, 55),
            (332, -42, 55),
            (345, -41, 53),
            (372, -40, 52),
        ]
    )
    hem = np.array(
        [
            (-82, 318),
            (-48, 321),
            (-44, 325),
            (-34, 330),
            (-25, 333),
            (-11, 336.5),
            (1, 339.4),
            (17, 341),
            (25, 341.1),
            (35, 339.5),
            (46, 335.7),
            (54, 332),
            (62, 329),
        ]
    )
    grid = np.arange(401.0)
    sides = PchipInterpolator(width[:, 0], width[:, 1:], axis=0)(np.minimum(grid, 370))
    base = PchipInterpolator(*hem.T)(np.clip(grid - 90, -82, 62))
    return np.column_stack((sides, base)).astype("f")
