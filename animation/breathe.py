"""Camera-space joints, eye motion and two-surface rendering of the near hand."""

import moderngl as gl
import numpy as np
from breath_map import install
from breath_rig import Rig, close
from lumen import bind, glsl, uniforms
from quiet_direct import Quiet


class Air(Quiet):
    def __init__(self):
        super().__init__()
        install(self)
        self.rig = Rig()
        self.program = self.dev.program(
            vertex_shader=glsl("restPose.vert"), fragment_shader=glsl("restPose.frag")
        )
        self.meshes = [self.mesh(-16, -16, 2592, 1472, 4), self.mesh(176, 862, 756, 526, 2)]
        self.layers = self.frame(self.size)
        self.mix = self.frame(self.size)
        self.extra = dict(self.extra, plate=self.raw.color_attachments[0], handField=self.surface)

    def mesh(self, x, y, width, height, spacing):
        w = width // spacing + 1
        h = height // spacing + 1
        base = np.arange(w * h, dtype=np.int32).reshape(h, w)[:-1, :-1].reshape(-1, 1)
        ind = base + np.array([0, 1, w, w, w + 1, 1], np.int32)
        indices = self.dev.buffer(ind.tobytes())
        vao = self.dev.vertex_array(self.program, [], index_buffer=indices, index_element_size=4)
        return (x, y, w, spacing), vao, indices

    def joint_sample(self, f, fb):
        mtx, values = self.rig.solve(f)
        T = f / 60.0
        wd = f - 696
        i = int(wd)
        w = self.wind[i] + (wd - i) * (self.wind[i + 1] - self.wind[i])
        # Weak counter-swing from head acceleration at the suspended drop.
        # The hand light reacts with a slightly greater lag than the fingers.
        u = values[1] - values[2]
        w[6] += 0.0098 * u
        w[7] += 0.0135 * u
        args = dict(
            resolution=self.size,
            T=T,
            lid=(float(close(f)), float(close(f - 0.225))),
            breeze=tuple(w[:3]),
            trailing=tuple(w[3:6]),
            hinge=tuple(w[6:]),
            lightTravel=(1.17 * values[3], -7.78 * values[3] - 0.25 * u),
            breath=tuple(values),
        )
        fb.use()
        fb.clear()
        pr = self.program
        for k, m in mtx.items():
            pr[k].write(m.T.astype("f").tobytes())
        uniforms(pr, **args)
        bind(pr, **self.extra)
        for k, (spec, vao, _) in enumerate(self.meshes):
            if k:
                self.dev.enable(gl.BLEND)
                self.dev.blend_func = gl.ONE, gl.ONE_MINUS_SRC_ALPHA
            uniforms(pr, hand=k, grid=spec)
            vao.render(gl.TRIANGLES)
            if k:
                self.dev.disable(gl.BLEND)

    def act(self, f):
        self.t = f / 60.0
        if 844 <= f <= 875:
            # Tiny exposure integration around the lash, not a blur of the
            # composited window. The sharp edges of menu and type are separate.
            self.mix.clear()
            for lag, weight in ((-0.204, 0.238), (0.0, 0.524), (0.204, 0.238)):
                self.joint_sample(f + lag, self.layers)
                self.dev.enable(gl.BLEND)
                self.dev.blend_func = gl.ONE, gl.ONE
                self.quad(
                    "accumulate",
                    self.mix,
                    {"gain": weight},
                    {"textureIn": self.layers.color_attachments[0]},
                )
                self.dev.disable(gl.BLEND)
            self.quad(
                "accumulate", self.done, {"gain": 1.0}, {"textureIn": self.mix.color_attachments[0]}
            )
        else:
            self.joint_sample(f, self.done)
