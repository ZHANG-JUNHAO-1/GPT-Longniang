"""The six sections of the 944-frame shot list. Half-open intervals at 60 fps."""

import gc

from arrival import Studio
from breathe import Air
from profile_shot import Portrait
from quiet_direct import Quiet
from quiet_track import capture
from reflection import Light

# start, stop, renderer, offset into its own frame clock
SHOTS = [
    (0, 182, Studio, -96),
    (182, 361, Light, -96),
    (361, 468, Studio, -96),
    (468, 618, Portrait, -468),
    (618, 738, Quiet, -20),
    (738, 944, Air, -20),
]


def frames(opacity=0.60, only=None):
    """Generate RGBA pixels from the original graded takes plus animated layers."""
    tracked = False
    for first, stop, renderer, offset in SHOTS:
        if only is not None and not first <= only < stop:
            continue
        print(f"[{first:3}, {stop:3}) {renderer.__name__}", flush=True)
        if renderer in (Quiet, Air) and not tracked:
            # Track the real mouth and retain a pristine final pose for both
            # the dialog and the independent shoulder/arm/hand rig.
            capture()
            gc.collect()
            tracked = True
        scene = renderer()
        scene.opacity = opacity
        timeline = range(first, stop) if only is None else [only]
        try:
            for i in timeline:
                yield scene.take(i + offset)
        finally:
            stream = getattr(scene, "arr", None)
            if hasattr(stream, "close"):
                stream.close()
            del scene
            gc.collect()
