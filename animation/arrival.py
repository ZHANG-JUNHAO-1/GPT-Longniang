"""A self-contained animated application launch at 60 Hz.
The camera is virtual. No live desktop capture or account data is used.
"""

from pathlib import Path

import moderngl as gl
from editing import RATE
from lumen import Engine, uniforms
from PIL import Image

scene = Path("assets/scene")
LEAD = 96
END = 924
RESTING_ALPHA = 0.60


class Studio(Engine):
    arrival = True

    def __init__(self, opacity=RESTING_ALPHA):
        super().__init__()
        if not 0.0 <= opacity <= 1.0:
            raise ValueError("Opacity must be between 0 and 1")
        self.opacity = opacity
        self.cut_frame = self.frame(self.size, "f1")
        self.static = None
        self.bits = {}
        self.icons = dict(
            landscape="violet-dusk",
            taskbar="taskbar",
            desktopTile="tile",
            corner="shortcut",
            caption="label",
            emblem="emblem",
            cursor="pointer",
        )
        self.layout = dict(
            rail="rail-glass",
            menubar="bar-glass",
            composer="composer",
            heading="ready",
            buttons="controls",
            subtitles="subtitle",
            cursor="pointer",
        )

    def gettex(self, name):
        if name not in self.bits:
            custom = Path("build/scene") / (name + ".png")
            with Image.open(custom if custom.is_file() else scene / (name + ".png")) as layer:
                data = layer.convert("RGBa")
                tex = self.dev.texture(layer.size, 4, data.tobytes(), alignment=1)
            tex.repeat_x = tex.repeat_y = False
            tex.build_mipmaps()
            tex.filter = gl.LINEAR_MIPMAP_LINEAR, gl.LINEAR
            self.bits[name] = tex
        return self.bits[name]

    def composite(self, fx, t, images, samples=1, angle=0.42):
        self.t = t
        args = {key: self.gettex(n) for key, n in images.items()}
        args["screen"] = self.final.color_attachments[0]
        if fx == "enter":
            # Feed the sharp film frame directly into the opacity compositor.
            uniforms(
                self.pipeline(fx)[0],
                restingAlpha=self.opacity,
                fullWindow=1,
            )
        if samples == 1:
            self.quad(fx, self.cut_frame, textures=args)
        else:
            if self.multiFrame is None:
                self.multiFrame = self.frame(self.size)
            self.multiFrame.clear(0.0, 0.0, 0.0, 0.0)
            for i in range(samples):
                self.t = t + ((i + 0.5) / samples - 0.5) * angle / RATE
                self.quad(fx, self.buffers[0], textures=args)
                self.dev.enable(gl.BLEND)
                self.dev.blend_func = gl.ONE, gl.ONE
                self.quad(
                    "accumulate",
                    self.multiFrame,
                    {"gain": 1.0 / samples},
                    {"textureIn": self.buffers[0].color_attachments[0]},
                )
                self.dev.disable(gl.BLEND)
            self.t = t
            self.quad(
                "accumulate",
                self.cut_frame,
                {"gain": 1.0},
                {"textureIn": self.multiFrame.color_attachments[0]},
            )
        return self.cut_frame.read(components=4, alignment=1)

    def take(self, f, quality=5):
        if f < 0:
            first = 0
            if self.static != first:
                self.frame_data(first, quality)
                self.static = first
                uniforms(self.pipeline("launch")[0], isShort=0)
            samples = quality + 2 if -34 <= f <= -5 else min(3, quality) if -93 < f < -53 else 1
            return self.composite("launch", (LEAD + f) / 60, self.icons, samples, 0.405)
        if f < 598:
            self.static = None
            n = quality if f < 140 else 2 if (442 < f < 525) else 1
            return self.frame_data(f, n)
        raise ValueError("Use Quiet or Air for the last shot")
