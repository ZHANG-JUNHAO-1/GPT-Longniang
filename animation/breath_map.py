import numpy as np
from breath_surfaces import contour
from moderngl import LINEAR
from quiet_track import folder as work


def install(s):
    s.static = 696
    c = np.load(work / "last.npy")
    p = np.empty((*c.shape[:2], 4), np.uint8)
    p[:, :, :3] = c
    p[:, :, 3] = 255
    s.raw.color_attachments[0].write(memoryview(p), alignment=1)
    D = contour()
    fld = s.dev.texture((760, 530), 3, D.tobytes(), dtype="f4")
    fld.filter = LINEAR, LINEAR
    fld.repeat_x = fld.repeat_y = False
    s.surface = fld
    s.arr = None
    s.t = 0.0
