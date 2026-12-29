"""GPU renderer for the sequence. The framebuffer's first scanline is topmost throughout.
All generated takes are read-only. Intermediate video pixels are linear-light floating point.
"""

import re
import subprocess
from pathlib import Path

import moderngl as gl
import numpy as np
from editing import RATE, blocking, select, smooth
from imageio_ffmpeg import get_ffmpeg_exe
from PIL import Image

FF = get_ffmpeg_exe()
art = Path("assets")


def glsl(file):
    return re.sub(
        "#include (\\S+)",
        lambda m: glsl(m.group(1)),
        (Path("luma") / file).read_text(encoding="utf-8-sig"),
    )


def uniforms(prog, **kwargs):
    for key, val in kwargs.items():
        if key in prog:
            prog[key].value = val


def bind(prog, **textures):
    for slot, (key, tex) in enumerate(textures.items()):
        if key in prog:
            tex.use(slot)
            prog[key].value = slot


class MasterStream:
    """Read a master directly when the temporary unpacked cache is absent."""

    def __init__(self, edit):
        self.path = Path("assets/takes") / edit.color.with_suffix(".mkv").name
        self.shape = (edit.nframes, 1440, 2560, 3)
        self.dtype = np.uint16
        self.next = None
        self.pipe = None

    def close(self):
        proc = self.pipe
        if proc is None:
            return
        self.pipe = None
        if self.next < self.shape[0] and proc.poll() is None:
            proc.terminate()
        proc.stdout.close()
        code = proc.wait()
        if self.next == self.shape[0] and code != 0:
            raise RuntimeError(str(self.path) + " decoding failed")

    def __getitem__(self, index):
        if not 0 <= index < self.shape[0]:
            raise IndexError(index)
        # The short cut samples alternate eye frames. Keep a single decoder
        # moving forwards instead of seeking back into each group of pictures.
        if self.pipe is not None and index == self.next + 1:
            skipped = self.pipe.stdout.read(1440 * 2560 * 6)
            if len(skipped) != 1440 * 2560 * 6:
                raise EOFError(str(self.path))
            del skipped
            self.next += 1
        if self.pipe is None or self.next != index:
            self.close()
            vf = f"trim=start_frame={index},scale=iw:ih:out_range=full:in_range=tv:in_color_matrix=bt709"
            args = [
                FF,
                "-v",
                "error",
                "-nostdin",
                "-i",
                str(self.path),
                "-an",
                "-vf",
                vf,
                "-pix_fmt",
                "rgb48le",
                "-f",
                "rawvideo",
                "pipe:1",
            ]
            self.pipe = subprocess.Popen(args, stdout=subprocess.PIPE)
            self.next = index
        data = self.pipe.stdout.read(1440 * 2560 * 6)
        self.next += 1
        if self.next == self.shape[0]:
            self.close()
        return np.frombuffer(data, dtype=np.uint16).reshape(self.shape[1:])


class Engine:
    arrival = False

    def __init__(self, w=2560, h=1440):
        # EGL lets a workstation without an active X display render off screen.
        import os

        backend = os.environ.get("DRAGON_GL_BACKEND")
        self.dev = gl.create_standalone_context(
            require=430, **({"backend": backend} if backend else {})
        )
        self.size = (w, h)
        print(self.dev.info["GL_RENDERER"], self.size, flush=True)
        self.ct = {}
        self.edit = None
        self.footage = None
        self.upload_stamp = None
        self.buffers = [self.frame((max(1, w >> i), max(1, h >> i))) for i in range(7)]
        self.multiFrame = None
        self.gather = False
        self.final = self.frame(self.size, dtype="f1")
        self.keyframes = {}
        self.env = self.texture("sky")
        self.baseline = {
            "glow": 0.13,
            "vignette": 0.17,
            "grain": 0.006,
            "fringe": 0.0013,
            "crisp": 0.0,
        }

    def frame(self, size, dtype="f2"):
        color = self.dev.texture(size, 4, dtype=dtype)
        color.repeat_x = color.repeat_y = False
        color.filter = gl.LINEAR, gl.LINEAR
        return self.dev.framebuffer(color_attachments=[color])

    def texture(self, name):
        if name not in self.keyframes:
            with Image.open(art / (name + ".png")) as src:
                tex = self.dev.texture(src.size, len(src.getbands()), src.tobytes(), alignment=1)
            tex.repeat_x = tex.repeat_y = False
            tex.build_mipmaps()
            tex.filter = gl.LINEAR_MIPMAP_LINEAR, gl.LINEAR
            self.keyframes[name] = tex
        return self.keyframes[name]

    def pipeline(self, name, vs="quad"):
        if name not in self.ct:
            shader = self.dev.program(
                vertex_shader=glsl(vs + ".vert"), fragment_shader=glsl(name + ".frag")
            )
            self.ct[name] = shader, self.dev.vertex_array(shader, [])
        return self.ct[name]

    def quad(self, shader, fb, options={}, textures={}):
        fb.use()
        program, quad = self.pipeline(shader)
        uniforms(program, resolution=self.size, T=self.t, **options)
        bind(program, **textures)
        quad.render(gl.TRIANGLES, vertices=3)

    def particles(self, flock, count, amount=1.0, localTime=0.0, source=(0.0, 0.0)):
        if amount < 0.0001:
            return
        prog, vao = self.pipeline("flock", "flock")
        uniforms(
            prog,
            resolution=self.size,
            T=self.t,
            flock=flock,
            amount=float(amount),
            localTime=float(localTime),
            source=source,
        )
        self.dev.enable(gl.BLEND)
        self.dev.blend_func = gl.ONE, gl.ONE_MINUS_SRC_ALPHA
        vao.render(gl.TRIANGLE_STRIP, vertices=4, instances=count)
        self.dev.disable(gl.BLEND)

    def post(self, **kwargs):
        if self.gather:
            self.settings = kwargs
            return
        texture = lambda i: self.buffers[i].color_attachments[0]
        for i in range(1, len(self.buffers)):
            self.quad("soft", self.buffers[i], {"first": int(i == 1)}, {"src": texture(i - 1)})
        views = {"footage": texture(0), **{"mip" + str(i): texture(i + 1) for i in range(6)}}
        self.quad("grade", self.final, {**self.baseline, **kwargs}, views)

    def frame_data(self, index, quality=1, shift=0.0):
        t = (index + shift) / RATE
        if quality <= 1:
            self.draw(t)
        else:
            if self.multiFrame is None:
                self.multiFrame = self.frame(self.size)
            self.gather = True
            self.multiFrame.clear(0.0, 0.0, 0.0, 0.0)
            for j in range(quality):
                dt = ((j + 0.5) / quality - 0.5) * 0.58 / RATE
                self.draw(t + dt)
                self.dev.enable(gl.BLEND)
                self.dev.blend_func = gl.ONE, gl.ONE
                self.quad(
                    "accumulate",
                    self.multiFrame,
                    {"gain": 1.0 / quality},
                    {"textureIn": self.buffers[0].color_attachments[0]},
                )
                self.dev.disable(gl.BLEND)
            self.gather = False
            self.buffers[0], self.multiFrame = self.multiFrame, self.buffers[0]
            self.t = t
            self.post(**self.settings)
        return self.final.read(components=4, alignment=1)

    def draw(self, t):
        self.t = t
        base = self.buffers[0]
        if t < 139.5 / RATE:
            self.quad("lake", base, textures={"sky": self.env})
            self.particles(0, 230)
            self.particles(1, 320)
            self.particles(2, 356, 0.83)
            self.particles(3, 122, 0.74)
            self.post(
                glow=0.35 - 0.15 * smooth(2.119, 2.32, t),
                vignette=0.29 - 0.09 * smooth(2.11, 2.32, t),
            )
        else:
            self.perform(t)

    def perform(self, t):
        frame = round(t * RATE)
        # Keep a subframe sample on its own side of a cut.
        edit = select(frame)
        frame = min(edit.end - 1, max(edit.first, frame))
        opts = blocking(edit, frame)
        n = edit.layer
        if edit != self.edit:
            self.edit = edit
            if isinstance(getattr(self, "arr", None), MasterStream):
                self.arr.close()
            self.arr = MasterStream(edit)
            count, h, w, channels = self.arr.shape
            if self.footage is not None:
                self.footage.release()
            self.footage = self.dev.texture((w, h), channels, dtype="nu2")
            self.footage.repeat_x = self.footage.repeat_y = False
            self.footage.filter = gl.LINEAR, gl.LINEAR
            self.upload_stamp = -1
        index = frame - edit.first
        tex = self.footage
        if index != self.upload_stamp:
            tex.write(memoryview(self.arr[index]), alignment=1)
            self.upload_stamp = index
        if self.arrival:
            opts["arrival"] = 1
            if n == 5:
                opts["focus"] = 0.0
        self.quad("film", self.buffers[0], opts, {"animation": tex, "sky": self.env})
        self.particles(10, 130, 0.75 if n == 1 else 0.61)
        if n == 2:
            self.particles(11, 73, 0.81, source=opts["source"])
        if n == 5:
            self.particles(12, 474)
            self.particles(13, 65, 0.85)
        if n == 5:
            self.particles(11, 64, 0.82, source=opts["source"])
            if not self.arrival:
                self.particles(14, 271, 0.92, source=opts["source"])
        self.post(
            glow=0.068 + (1.0 - smooth(2.33, 2.55, t)) * 0.132,
            vignette=0.153 + 0.047 * (1.0 - smooth(2.33, 2.59, t)),
            crisp=0.135,
            fringe=0.00047,
        )
