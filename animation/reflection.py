"""Track one moving star as the lake becomes the first reflection on the eyelid."""

import moderngl as gl
from arrival import Studio
from editing import CUTLIST, blocking, smooth
from lumen import MasterStream, uniforms

EDITS = {a.item: a for a in CUTLIST}


def ramp(a, b, x):
    z = min(1.0, max(0.0, (x - a) / (b - a)))
    return z * z * z * (10.0 + z * (6.0 * z - 15.0))


def optics(f):
    return "iris", f - 140, 1.012 + 0.063 * (1.0 - ramp(151, 242, f)), (0.525, 0.462)


def project(p, z, c):
    return (((p[0] - c[0]) * z + c[0] - 0.5) * 16.0 / 9.0, (p[1] - c[1]) * z + c[1])


class Transport:
    """Native motion takes from new animation and the graded originals."""

    def __init__(self, dev):
        self.dev = dev
        self.key = None
        self.track = None
        self.index = -1
        self.tex = dev.texture((2560, 1440), 3, dtype="nu2")
        self.tex.filter = gl.LINEAR, gl.LINEAR
        self.tex.repeat_x = self.tex.repeat_y = False

    def load(self, k, i):
        if k != self.key:
            self.close()
            self.key = k
            self.track = MasterStream(EDITS[k])
            self.index = -1
        if i != self.index:
            self.tex.write(memoryview(self.track[i]), alignment=1)
            self.index = i
        return self.tex

    def close(self):
        if self.track is not None:
            self.track.close()
        self.key = self.index = None


class Cruise(Studio):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        uniforms(self.pipeline("lake")[0], floatingCamera=1)
        self.deck = Transport(self.dev)
        self.plate = self.frame(self.size)
        self.going = False

    def primary(self, f):
        self.t = f / 60.0
        k, i, z, c = optics(f)
        tex = self.deck.load(k, i)
        self.quad(
            "dolly",
            self.plate,
            {"zoom": z, "anchor": c, "relight": int(k == "flight"), "phase": float(i / 173.0)},
            {"animation": tex},
        )
        return k, i, z, c

    def take(self, f, quality=6):
        return super().take(f, quality)

    def draw(self, t):
        if t < 139.5 / 60.0:
            if not self.going:
                self.primary(140)
                self.going = True
            self.t = t
            self.quad(
                "lake",
                self.buffers[0],
                textures={"sky": self.env, "reflection": self.plate.color_attachments[0]},
            )
            self.particles(0, 230)
            self.particles(1, 320)
            self.particles(2, 356, 0.83 * smooth(2.32, 1.937, t))
            self.particles(3, 122, 0.74 * smooth(2.32, 1.89, t))
            self.post(
                glow=0.35 - 0.15 * smooth(1.927, 2.32, t),
                vignette=0.29 - 0.09 * smooth(2.11, 2.32, t),
            )
            return
        super().draw(t)

    def perform(self, t):
        f = round(t * 60.0)
        self.primary(f)
        _, _, z, c = optics(f)
        eyes = (*project((0.329, 0.507), z, c), *project((0.731, 0.441), z, c))
        b = blocking(EDITS["iris"], f)
        opts = dict(
            zoom=1.0,
            anchor=(0.5, 0.5),
            phase=0.0,
            focus=b["focus"] * 0.55,
            cut=0,
            arrival=2,
            highlights=eyes,
            source=(0.0, 0.5),
            shine=0.0,
        )
        self.quad(
            "film",
            self.buffers[0],
            opts,
            {"animation": self.plate.color_attachments[0], "sky": self.env},
        )
        self.particles(10, 130, 0.61 + 0.14 * smooth(4.35, 3.8, t))
        self.post(
            glow=0.068 + (1.0 - smooth(2.33, 2.55, t)) * 0.132,
            vignette=0.153 + 0.047 * (1.0 - smooth(2.33, 2.59, t)),
            crisp=0.135,
            fringe=0.00047,
        )


shot = EDITS["iris"]


class Light(Cruise):
    def __init__(self):
        super().__init__()
        self.sum_light = self.frame(self.size)
        self.arr = self.deck

    def perform(self, t):
        f = round(t * 60.0)
        assert 140 <= f < 265
        if f <= 186:
            return super().perform(t)
        b = blocking(shot, f)
        self.t = t
        tex = self.deck.load("iris", f - shot.first)
        base = self.buffers[0]
        if f < 226:
            # Use just ONE matching cel per frame. Share its camera trajectory
            # between illumination passes, so eyelashes never acquire two edges.
            _, _, zl, cl = optics(f)
            a = ramp(186, 221, f)
            z = zl + (b["zoom"] - zl) * a
            c = tuple(float(x + (y - x) * a) for x, y in zip(cl, b["anchor"]))
            self.quad(
                "dolly", self.plate, dict(zoom=z, anchor=c, relight=0, phase=0.0), {"animation": tex}
            )
            glints = (*project((0.329, 0.507), z, c), *project((0.731, 0.441), z, c))
            opts = dict(
                zoom=1.0,
                anchor=(0.5, 0.5),
                phase=0.0,
                focus=0.0,
                cut=0,
                arrival=2,
                highlights=glints,
                source=(0.0, 0.5),
                shine=0.0,
            )
            self.quad(
                "film", base, opts, {"animation": self.plate.color_attachments[0], "sky": self.env}
            )
            k = ramp(201, 226, f)
            if k > 0.0:
                self.quad(
                    "accumulate",
                    self.sum_light,
                    {"gain": 1.0 - k},
                    {"textureIn": base.color_attachments[0]},
                )
                opts = dict(
                    b,
                    zoom=z,
                    anchor=c,
                    arrival=1,
                    highlights=(*project((0.365, 0.5), z, c), *project((0.769, 0.435), z, c)),
                )
                self.quad("film", base, opts, {"animation": tex, "sky": self.env})
                self.dev.enable(gl.BLEND)
                self.dev.blend_func = gl.ONE, gl.ONE
                self.quad(
                    "accumulate",
                    self.sum_light,
                    {"gain": k},
                    {"textureIn": base.color_attachments[0]},
                )
                self.dev.disable(gl.BLEND)
                self.buffers[0], self.sum_light = self.sum_light, base
        else:
            self.quad("film", base, dict(b, arrival=1), {"animation": tex, "sky": self.env})
        self.particles(10, 130, 0.75)
        self.post(glow=0.068, vignette=0.153, crisp=0.135, fringe=0.00047)
