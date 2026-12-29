"""Long profile, with the guiding light and the particle field on separate clocks."""

from pathlib import Path
from types import SimpleNamespace

import numpy as np
from arrival import Studio
from editing import CUTLIST, blocking
from lumen import MasterStream
from moderngl import LINEAR

duration = 150
place = Path("assets/takes")
positions = np.loadtxt(place / "go.txt")[:, 0]
assert len(positions) == duration and positions[105] == 39.0


class Portrait(Studio):
    def __init__(self):
        super().__init__()
        self.arr = MasterStream(SimpleNamespace(color=Path("side-150.npy"), nframes=duration))
        self.arr.path = place / "side-150.mkv"
        self.tex = self.dev.texture(self.size, 3, dtype="nu2")
        self.tex.repeat_x = self.tex.repeat_y = False
        self.tex.filter = LINEAR, LINEAR

    def take(self, index):
        k = positions[index]
        i = int(k)
        frac = float(k - i)
        shot = CUTLIST[2]
        a = blocking(shot, 372 + i)
        b = blocking(shot, 372 + min(i + 1, 51))
        attrs = dict(a, arrival=1)
        for n in ("zoom", "phase", "shine"):
            attrs[n] = a[n] * (1.0 - frac) + b[n] * frac
        for n in ("source", "anchor", "highlights"):
            attrs[n] = tuple(x * (1.0 - frac) + y * frac for x, y in zip(a[n], b[n]))
        self.tex.write(memoryview(self.arr[index]), alignment=1)
        # Follow the guiding star along its actual curve. The particles
        # continue drifting with the breeze on the real playback clock.
        self.t = (372 + k) / 60
        self.quad("film", self.buffers[0], attrs, {"animation": self.tex, "sky": self.env})
        self.t = (372 + index) / 60
        self.particles(10, 130, 0.61)
        self.post(glow=0.068, vignette=0.153, crisp=0.135, fringe=0.00047)
        return self.final.read(components=4, alignment=1)
