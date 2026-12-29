"""A short inhale and release, solved in a camera-space upper-body rig.
Camera Y down, Z away from lens. Joints are laid out in reference projection
at rest. Child transforms contain the parent's new joint position so that the
sleeve, hand, and upper arm keep their attachment during the gesture.
"""

import numpy as np
from scipy.interpolate import CubicSpline
from scipy.spatial.transform import Rotation

fps = 60
T0 = 718
last = 923
origin = np.array([1280.0, 720.0])
focal = 2680.0


def lift(x, y, z):
    return np.array([*((np.array([x, y]) - origin) * z / focal), z])


def project(pt):
    return origin + focal * pt[:2] / pt[2]


def ident():
    return np.eye(4)


def orientation(u, v, w):
    return Rotation.from_rotvec((u, v, w)).as_matrix()


def around(pivot, R, delta):
    m = ident()
    m[:3, :3] = R
    m[:3, 3] = pivot + delta - R @ pivot
    return m


def step(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3.0 - 2.0 * x)


def close(f):
    # Begins after the window's glass transition. A relaxed, asymmetric
    # eyelid stroke with zero velocity at the upper and lower limits.
    a = step((f - 843.6) / 12.0)
    b = step((f - 858.35) / 16.65)
    return a * (1.0 - b)


def oscillator(target, frequency, ratio, h):
    vel = 0.0
    omega = frequency * 2.0 * np.pi
    x = np.zeros_like(target)
    for i in range(1, len(target)):
        vel += h * (omega * omega * (target[i] - x[i - 1]) - 2.0 * ratio * omega * vel)
        x[i] = x[i - 1] + h * vel
    return x


# Landmark positions in the actual painted pose, depth from the virtual camera.
landmarks = {
    "neck": (1615.0, 843.0, 2564.0),
    "iris": (1609.0, 488.0, 2348.0),
    "crown": (1421.0, 154.0, 2475.0),
    "horn": (1011.0, 214.0, 2536.0),
    "sternum": (1704.0, 1044.0, 2365.0),
    "clasp": (1664.0, 945.0, 2435.0),
    "chest": (1760.0, 1216.0, 2304.0),
    "shoulder": (1204.0, 923.0, 2680.0),
    "sleeve": (1096.0, 996.0, 2534.0),
    "elbow": (1059.0, 1262.0, 2160.0),
    "cuff": (893.0, 1130.0, 1855.0),
    "wrist": (817.0, 1206.0, 1670.0),
    "palm": (581.0, 1122.0, 1585.0),
    "thumb": (313.0, 944.0, 1495.0),
    "tip": (250.0, 1083.0, 1436.0),
    "pinky": (544.0, 1160.0, 1447.0),
    "star": (676.0, 924.0, 1610.0),
    "far": (2050.0, 1046.0, 2675.0),
}
joints = {k: lift(*p) for k, p in landmarks.items()}


def move(matrix, pt):
    return matrix[:3, :3] @ pt + matrix[:3, 3]


class Rig:
    def __init__(self):
        d = 1.0 / 480
        t = np.arange(0, 4.2, d)
        # She has just finished speaking. Let the inhale come gently and
        # release for longer. The lateral weight shift trails chest expansion.
        phase = t / 1.395
        q = step(phase)
        # Allow a quarter second after the ribs settle for the wrist, lifted
        # fingers and hanging jewel to finish their return without a hard stop.
        ex = np.clip((t - 1.395) / 1.781, 0.0, 1.0)
        e = step(ex + 0.144 * ex * (1.0 - ex))
        drive = q * (1.0 - e)
        rib = oscillator(drive, 3.65, 0.86, d)
        collar = oscillator(rib, 3.02, 0.825, d)
        balance = oscillator(rib, 1.39, 0.875, d)
        arm = oscillator(collar, 2.66, 0.742, d)
        fore = oscillator(arm, 2.23, 0.74, d)
        palm = oscillator(fore, 1.87, 0.76, d)
        distal = oscillator(palm, 2.25, 0.812, d)
        neck = oscillator(collar, 2.11, 0.84, d)
        nape = oscillator(neck, 1.74, 0.81, d)
        floaty = oscillator(palm, 1.81, 0.71, d)
        # No second, unrelated oscillation. Angular compensation arises from
        # acceleration of the forearm, which slightly leads the palm.
        self.state = CubicSpline(
            t, np.stack([rib, collar, balance, arm, fore, palm, distal, neck, nape, floaty], axis=1)
        )

    def solve(self, f):
        sec = max(0.0, (f - T0) / fps)
        rib, col, bal, arm, fore, palm, finger, neck, nape, star = self.state(sec)
        sw = 1.27 * bal - 0.37 * col
        top = around(
            joints["sternum"],
            orientation(-0.0036 * rib, 0.00083 * bal, -0.00128 * bal),
            np.array([sw, -4.91 * rib, -3.94 * rib]),
        )
        collar = around(
            joints["clasp"],
            orientation(-0.0019 * col, 0.0005 * bal, -0.00113 * bal),
            np.array([sw, -4.03 * col, -2.07 * col]),
        )
        head = around(
            joints["neck"],
            orientation(-0.00186 * neck, -0.00136 * bal, 0.00217 * nape),
            np.array([1.19 * bal - 0.36 * neck, -3.42 * neck, -1.37 * neck]),
        )
        far = around(
            joints["far"],
            orientation(-0.0014 * col, 0.0, 0.00083 * bal),
            np.array([sw + 1.09 * col, -2.94 * col, -0.37 * col]),
        )
        # Foreshortened near arm. Shoulder girdle moves very little; each
        # small rotation about the following joint adds leverage outwards.
        S, E, W = (joints[k] for k in ("shoulder", "elbow", "wrist"))
        upper = around(
            S,
            orientation(-0.00141 * arm, 0.00065 * arm, 0.00131 * bal),
            np.array([sw - 1.43 * col, -2.83 * col, 0.74 * col]),
        )
        forearm = around(
            E, orientation(-0.00048 * fore, -0.00095 * fore, 0.00108 * arm), move(upper, E) - E
        )
        hand = around(
            W, orientation(-0.00182 * palm, -0.00007 * fore, 0.00813 * palm), move(forearm, W) - W
        )
        # Each fingertip inherits the carpal pose. A sub-pixel relaxation of
        # the digits comes last; there is no oscillating finger animation.
        knuckle = lift(572.0, 1211.0, 1518.0)
        digits = around(
            knuckle,
            orientation(-0.00202 * finger, 0.0005 * finger, 0.00813 * palm + 0.0012 * finger),
            move(hand, knuckle) - knuckle,
        )
        return dict(
            headM=head,
            claspM=collar,
            thoraxM=top,
            otherM=far,
            upperM=upper,
            foreM=forearm,
            handM=hand,
            fingerM=digits,
        ), np.array([rib, col, bal, star])

    def series(self, frames):
        result = {}
        parts = {
            "headM": ("neck", "iris", "crown", "horn"),
            "claspM": ("clasp",),
            "thoraxM": ("chest", "sternum"),
            "upperM": ("shoulder", "sleeve", "elbow"),
            "foreM": ("cuff", "wrist"),
            "handM": ("palm", "thumb", "star"),
            "fingerM": ("tip", "pinky"),
            "otherM": ("far",),
        }
        for f in frames:
            D, A = self.solve(f)
            for k, names in parts.items():
                for n in names:
                    p = joints[n]
                    dy = project(move(D[k], p)) - project(p)
                    result.setdefault(n, []).append(dy)
        return {k: np.array(v) for k, v in result.items()}
