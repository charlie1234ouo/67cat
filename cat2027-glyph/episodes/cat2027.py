"""Crying cat swapping 2026 for 2027, typed in code characters.

A new episode for the FORM//FLUX engine (MIT, see LICENSE).  The cat
is not a cut-out picture: head, ears, body and paws are curved sheets
typeset with glyphs, and the year digits are point clouds of single
characters.  The left paw lowers the 6, the right paw raises the 7,
then the 7 settles into the year's last slot.
"""
import numpy as np

from engine import renderer, sampling
from engine.episode import Episode
from engine.geometry import Part, ellipsoid, lerp, smooth
from engine.lighting import Lights
from engine.timeline import Cue

FONT_5x7 = {
    "2": ["01110", "10001", "00001", "00010", "00100", "01000", "11111"],
    "0": ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    "6": ["00110", "01000", "10000", "11110", "10001", "10001", "01110"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
}
DIGIT_W, DIGIT_H = 0.32, 0.50
SLOT_Y = 0.28
SLOTS_X = [-1.30, -0.96, -0.62, -0.28]   # complete 2026 on the left
SEVEN_X = 1.12                            # 7 held up on the right
CAT_X = 0.34


def ear(cx, lean):
    """One triangular ear sheet, tip leaning outward."""
    u = np.linspace(-1, 1, 26)[None, :, None]
    v = np.linspace(0, 1, 22)[None, None, :]
    width = 0.30 * (1 - v) ** 0.85 + 0.012
    x = cx + u * width + lean * v * 0.16
    y = np.broadcast_to(1.04 + v * 0.60, x.shape)
    z = 0.02 + 0.10 * (1 - u ** 2) * np.sin(np.pi * v) - 0.10 * v
    return np.stack([x, y, z], -1)[0]


def inner_ear(cx, lean):
    u = np.linspace(-1, 1, 18)[None, :, None]
    v = np.linspace(0, 1, 16)[None, None, :]
    width = 0.17 * (1 - v) ** 0.9 + 0.008
    x = cx + lean * 0.03 + u * width + lean * v * 0.13
    y = np.broadcast_to(1.12 + v * 0.40, x.shape)
    z = 0.10 + 0.05 * (1 - u ** 2) * np.sin(np.pi * v)
    return np.stack([x, y, z], -1)[0]


def digit_points(char):
    """Pixel-font digit as a cloud of single-character sheets."""
    rng = np.random.default_rng(ord(char))
    pts = []
    cell_x, cell_y = DIGIT_W / 5, DIGIT_H / 7
    for r, line in enumerate(FONT_5x7[char]):
        for j, bit in enumerate(line):
            if bit != "1":
                continue
            for a in (-0.25, 0.25):
                for b in (-0.25, 0.25):
                    pts.append([(j - 2 + a) * cell_x,
                                (3 - r + b) * cell_y, 0.0])
    pts = np.array(pts) + rng.normal(0, 0.004, (len(pts), 3))
    return pts


def sheets_at(points, size):
    """Tiny square sheets, one glyph each (as in taipei101 sparks)."""
    half = size / 2
    corners = np.array([[-half, -half, 0], [-half, half, 0],
                        [half, -half, 0], [half, half, 0]])
    return (points[:, None, None] + corners.reshape(2, 2, 3)[None])


def swap_pose(t):
    """2026 stays complete on the left; its 6 sinks with the left paw
    while the right paw raises the 7 on the right.  The paws bounce
    alternately four beats over the swap, like the reference meme,
    then settle on 2027."""
    down = smooth(0.1, 1.6, t)
    up = smooth(0.15, 1.65, t)
    # four alternating beats: one beat every 0.4s from 0.1s to 1.7s,
    # left paw down / right paw up, then reverse, amplitude fading
    # out as the swap settles
    beat = np.sin(np.pi * (t - 0.1) / 0.4)
    amp = 0.16 * smooth(0.1, 0.25, t) * (1.0 - smooth(1.4, 1.75, t))
    bounce = amp * beat
    six = np.array([SLOTS_X[3], SLOT_Y - 0.42 * down - bounce, 0.68])
    seven = np.array([SEVEN_X,
                      SLOT_Y - 0.47 + 0.47 * up + bounce, 0.68])
    # paws up just below the chin on both sides, palms up cupping
    # the digits at cheek height, following them as they swap;
    # digits may overlap the body, as in the reference meme
    paw_l = np.array([SLOTS_X[3], six[1] - DIGIT_H / 2 - 0.12, 0.58])
    paw_r = np.array([1.05, seven[1] - DIGIT_H / 2 - 0.12, 0.58])
    return six, seven, paw_l, paw_r


class Cat2027(Episode):
    title = "cat2027"
    duration = 2.0
    rest_time = 1.9
    formed = True
    drift_share = 0.0
    sparkle = 0.35
    fill, glow, halo = 0.06, 0.20, 0.95
    parts = [Part("body", "fur", glyph=0.040, density=0.78),
             Part("head", "fur", glyph=0.039, density=0.78),
             Part("ears", "fur", glyph=0.032, density=1.10),
             Part("inner_ears", "pink", glyph=0.030, density=1.05),
             Part("muzzle", "cream", glyph=0.030, density=1.10),
             Part("stripes", "tan", glyph=0.028, density=1.0),
             Part("eyes", "dark", glyph=0.028, density=1.0, lift=0.55, relief=0.25),
             Part("eye_shine", "tear", glyph=0.022, density=1.1, lift=1.2),
             Part("nose", "pink", glyph=0.026, density=1.05),
             Part("tears", "tear", single=True, chars="*+.", lift=1.4),
             Part("paw_l", "cream", glyph=0.030, density=1.10),
             Part("paw_r", "cream", glyph=0.030, density=1.10),
             Part("year", "white", single=True, chars="@#%&", lift=1.6),
             Part("six", "white", single=True, chars="@#%&", lift=1.6),
             Part("seven", "white", single=True, chars="@#%&", lift=1.7)]
    palette = {
        "fur": ((0.16, 0.10, 0.04), (0.72, 0.55, 0.34),
                (0.98, 0.87, 0.66)),
        "cream": ((0.20, 0.14, 0.07), (0.88, 0.74, 0.52),
                  (1.00, 0.94, 0.80)),
        "tan": ((0.12, 0.07, 0.02), (0.52, 0.36, 0.18),
                (0.78, 0.60, 0.36)),
        "pink": ((0.18, 0.05, 0.06), (0.82, 0.42, 0.42),
                 (1.00, 0.72, 0.68)),
        "dark": ((0.05, 0.02, 0.01), (0.30, 0.16, 0.08),
                 (0.62, 0.42, 0.26)),
        "tear": ((0.02, 0.05, 0.08), (0.35, 0.65, 0.85),
                 (0.85, 0.96, 1.00)),
        "white": ((0.25, 0.25, 0.25), (0.92, 0.92, 0.90),
                  (1.00, 1.00, 0.98)),
    }
    lights = Lights(key=(-0.45, 0.85, 0.80), ambient=0.45, rim=0.45)
    light_target = (0.1, -0.1, 0.0)

    def setup(self):
        if getattr(self, "ready", False):
            return
        self.ready = True
        self.digits = {c: digit_points(c) for c in "2067"}
        year = []
        for char, x in zip("202", SLOTS_X[:3]):
            year.append(self.digits[char] + [x, SLOT_Y, 0.68])
        self.year_pts = np.concatenate(year)
        rng = np.random.default_rng(27)
        tears = []
        for ex in (CAT_X - 0.34, CAT_X + 0.34):
            for k in range(14):
                tears.append([ex + rng.normal(0, 0.05),
                              0.38 - 0.035 * k - rng.uniform(0, 0.05),
                              0.48])
        self.tear_pts = np.array(tears) + [0, 0, 0.10]
        self.part_index = {p.name: i for i, p in enumerate(self.parts)}

    def cues(self):
        return [Cue(0.0, ear, "growing ears"),
                Cue(0.1, swap_pose, "bouncing the paws"),
                Cue(0.5, digit_points, "raising the seven"),
                Cue(0.9, sampling.lay_text, "typesetting fur"),
                Cue(1.3, swap_pose, "settling 2027"),
                Cue(1.7, renderer.Studio.render_frame, "rendering")]

    def pose(self, t):
        self.setup()
        bob = 0.02 * np.sin(np.pi * (t - 0.1) / 0.4) \
            * (1.0 - smooth(1.4, 1.75, t))
        six, seven, paw_l, paw_r = swap_pose(t)
        stripes = [ellipsoid([CAT_X + dx, 1.10, 0.32],
                             [0.04, 0.09, 0.08], 18, 14)
                   for dx in (-0.20, 0.0, 0.20)]
        return {
            "body": ellipsoid([CAT_X, -0.52 + bob, -0.05],
                              [0.66, 0.62, 0.32], 64, 40)[None],
            "head": ellipsoid([CAT_X, 0.62 + bob, 0.02],
                              [0.84, 0.68, 0.38], 72, 46)[None],
            "ears": np.stack([ear(CAT_X - 0.50, -1),
                              ear(CAT_X + 0.50, 1)]),
            "inner_ears": np.stack([inner_ear(CAT_X - 0.50, -1),
                                    inner_ear(CAT_X + 0.50, 1)]),
            "muzzle": ellipsoid([CAT_X, 0.26 + bob, 0.30],
                                [0.32, 0.20, 0.18], 44, 28)[None],
            "stripes": np.stack(stripes),
            "eyes": np.stack([
                ellipsoid([CAT_X - 0.34, 0.66 + bob, 0.40],
                          [0.17, 0.215, 0.07], 40, 28),
                ellipsoid([CAT_X + 0.34, 0.66 + bob, 0.40],
                          [0.17, 0.215, 0.07], 40, 28)]),
            "eye_shine": np.stack([
                ellipsoid([CAT_X - 0.40, 0.77 + bob, 0.49],
                          [0.038, 0.052, 0.03], 24, 18),
                ellipsoid([CAT_X + 0.28, 0.77 + bob, 0.49],
                          [0.038, 0.052, 0.03], 24, 18),
                ellipsoid([CAT_X - 0.27, 0.58 + bob, 0.49],
                          [0.016, 0.022, 0.03], 24, 18),
                ellipsoid([CAT_X + 0.41, 0.58 + bob, 0.49],
                          [0.016, 0.022, 0.03], 24, 18)]),
            "nose": ellipsoid([CAT_X, 0.34 + bob, 0.47],
                              [0.11, 0.075, 0.04], 30, 20)[None],
            "tears": sheets_at(self.tear_pts + [0, bob, 0], 0.035),
            "paw_l": ellipsoid(paw_l, [0.30, 0.17, 0.14], 40, 26)[None],
            "paw_r": ellipsoid(paw_r, [0.28, 0.17, 0.14], 40, 26)[None],
            "year": sheets_at(self.year_pts, 0.044),
            "six": sheets_at(self.digits["6"] + six, 0.044),
            "seven": sheets_at(self.digits["7"] + seven, 0.044),
        }

    def births(self):
        self.setup()
        pose = self.pose(self.rest_time)
        return {name: np.full(p.shape[:3], -2.0)
                for name, p in pose.items()}

    def tones(self):
        self.setup()
        rng = np.random.default_rng(9)
        pose = self.pose(self.rest_time)
        tones = {}
        for name, p in pose.items():
            shape = p.shape[:3]
            v = np.linspace(0, 1, shape[2])[None, None, :]
            base = {"eyes": 0.62, "eye_shine": 0.95, "nose": 0.55, "inner_ears": 0.5,
                    "stripes": 0.45, "year": 0.9, "six": 0.9,
                    "seven": 0.95, "tears": 0.85}.get(name, 0.55)
            tones[name] = np.clip(
                base + 0.25 * (v - 0.5)
                + rng.uniform(-0.12, 0.12, shape), 0, 1)
        return tones

    def tint(self, t, tone, text):
        self.text_part = text.part
        if not hasattr(self, "eye_mask"):
            # additive glyphs cannot draw black: switch off the fur
            # characters behind the eyes so the dark eye glyphs show
            pose = self.pose(self.rest_time)
            flat = np.concatenate(
                [pose[p.name].reshape(-1, 3) for p in self.parts])
            pos = text.gather(flat)
            mask = np.zeros(text.count, bool)
            for ex in (CAT_X - 0.34, CAT_X + 0.34):
                inside = (((pos[:, 0] - ex) / 0.20) ** 2
                          + ((pos[:, 1] - 0.48) / 0.14) ** 2) < 1.0
                mask |= inside & (text.part
                                  == self.part_index["head"])
            self.eye_mask = mask
        return tone

    def finish(self, t, gain, loose):
        gain = gain.copy()
        fade = 1.0 - 0.25 * smooth(1.4, 1.85, t)
        gain[self.text_part == self.part_index["six"]] *= fade
        gain[self.eye_mask] = 0.0
        return gain, loose

    def camera(self, t):
        aim = np.array([-0.05, -0.05, 0.0])
        eye = aim + np.array([0.10, 0.22, 12.8])
        return eye, aim, 0.0
