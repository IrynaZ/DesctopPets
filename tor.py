"""Tor and Hela - desktop pet cats.  Python 3 + tkinter + Pillow.

Run:  pythonw tor.py   (or START.bat)
      python tor.py --selftest      (no window: both cats + ball, forced events)
      python tor.py --autoquit 5    (quit after 5 seconds)
"""
import os
import random
import sys

from PIL import Image

# ----------------------------------------------------------------- config
IS_MAC = sys.platform == "darwin"
IS_WIN = sys.platform.startswith("win")
# inside a PyInstaller bundle the data files live in sys._MEIPASS
HERE = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
MAC_DOCK_MARGIN = 80    # Mac without pyobjc: px kept free at the bottom for the Dock
SPRITES = os.path.join(HERE, "assets", "sprites")   # assets/sprites/<cat>/<anim>/NN.png, ball/NN.png

# ---- per-cat settings. A cat with no sprites at all is skipped.
# ChatGPT drew each strip at its own size; ANIM_SIZE evens them out (relative to idle, measured on the
# standing cat with its tail up: ~386 px in idle units; sleep from the T1b sleep/walk proportion).
# Re-measure after regenerating a strip. Animations not listed here use 1.0.
FPS = 18                # ticks per second
TOR_HEIGHT = 150        # on-screen height of the sitting cat in px
CATS = {
    "tor": {
        "name": "Tor",
        "height": TOR_HEIGHT,
        "anim_size": {"idle": 1.0, "walk": 2.03, "stretch": 1.31, "liedown": 1.10,
                      "dragged": 1.12, "sleep": 0.88, "groom": 1.15, "run": 1.6,
                      "pounce": 1.37, "scratch": 1.03, "play": 1.07, "hiss": 0.90, "box": 1.09},
        # personality: bossy. fight_start = chance per tick to start a fight when both are free and
        # close; avoid = chance to ignore the other cat's approach; win = relative weight of winning a
        # fight; meet_start = weight to be the one who starts a nose-meeting; meet_accept = chance to
        # accept a meeting; sleep_scale shortens/lengthens sleeps; weights overrides WEIGHTS.
        "fight_start": 1.0 / (40 * FPS), "avoid": 0.0, "win": 0.35,
        "meet_start": 0.8, "meet_accept": 1.0, "sleep_scale": 0.7,
        "weights": {"liedown": 1}, "fight_label": "Pick a fight",
    },
    "hela": {              # slim tortoiseshell, smaller than Tor
        "name": "Hela",
        "height": round(TOR_HEIGHT * 0.85),
        "anim_size": {"idle": 1.0, "walk": 2.01, "stretch": 1.41, "liedown": 1.14, "dragged": 1.15,
                      "sleep": 1.08, "groom": 1.07, "run": 1.58, "pounce": 1.46, "scratch": 1.16,
                      "play": 1.12, "hiss": 0.98, "box": 1.30},
        # personality: aloof towards Tor (starts fights only from her own menu, often ignores him, wins more)
        # and a huntress / playful chaser: plays with the ball and pounces more, sleeps less, bats the ball
        # more often per session (play_bats), steals the ball from Tor while he plays (steals = chance per
        # second while she is free), ambushes him (ambush_every = mean seconds between ambushes while both
        # are free and in range; 0 = never). An ambush is not a fight: only Tor starts those.
        "fight_start": 0.0, "avoid": 0.4, "win": 0.65,
        "meet_start": 0.2, "meet_accept": 0.7, "sleep_scale": 0.8,
        "weights": {"idle": 1, "liedown": 1, "groom": 1, "play": 5, "pounce": 6, "come": 5},
        "play_bats": (3, 7), "steals": 0.02, "ambush_every": 60, "fight_label": "Start a fight",
    },
}

KEY_COLOR = "#FF00FF"   # transparent colour key; must not appear in the art

# ticks per animation frame (at FPS)
FRAME_TICKS = {"idle": 5, "walk": 3, "sleep": 8, "stretch": 4, "liedown": 5, "dragged": 4,
               "groom": 5, "run": 2, "pounce": 4, "scratch": 4, "play": 4, "hiss": 6, "box": 4}
WALK_SPEED = 2.0        # px per tick
COME_SPEED = 3.5        # px per tick when walking to the mouse (run)
RUN_SPEED = 5.0         # px per tick when chasing the ball
BOB_PX = 2              # up/down bob for walk/run when only a still pose exists
GRAVITY = 1.2           # px/tick^2 when dropped
LAND_TICKS = 5          # frame "landing"
GETUP_TICKS = 8         # frame 4 before idle
DRAG_THRESHOLD = 4      # px before a press becomes a drag
EDGE_MARGIN = 10        # keep cat centre this far inside the screen

# timings in seconds (min, max)
IDLE_TIME = (3, 9)
LIE_HOLD = (3, 8)       # lying before dozing off
SLEEP_TIME = (20, 60)
BUBBLE_TIME = 1.5
SLEEP_AFTER_LIE = 0.8   # chance to fall asleep after lying (else gets up)
COME_DELAY = 2.0        # "Come here": seconds before the cat samples the mouse position

# weights for what to do after idling (come / pounce / play only when they are possible)
WEIGHTS = {"idle": 3, "walk": 5, "stretch": 2, "liedown": 2, "groom": 2, "scratch": 1,
           "come": 3, "pounce": 3, "play": 2}
MOUSE_NEAR = 250        # px above the floor within which the mouse attracts the cat
BUBBLE_H = 34           # headroom above the cat for the bubble
BUBBLE_TEXT = "mrr!"
HEART_TEXT = "♥"
REACT_STRETCH_CHANCE = 0.5

# pounce: mouse low on the screen and within POUNCE_RANGE px of the cat
POUNCE_RANGE = 250
POUNCE_MIN = 40
# scratch: walk to the nearest screen edge, face it, loop frames 1-3, then frame 4
SCRATCH_LOOPS = (3, 5)
SCRATCH_INSET = 0.4     # cat centre distance from the screen edge, in cat widths

# ball / play
BALL_SIZE = 36          # px height of the yarn ball
BALL_FRICTION = 0.972   # vx multiplier per tick on the floor
BALL_AIR = 0.999
BALL_BOUNCE = 0.55      # vertical bounce energy kept
BALL_WALL = 0.8         # horizontal energy kept when hitting a screen edge
BALL_GRAVITY = 0.8
BALL_SPIN_PX = 7        # px of rolling per ball frame
BALL_LINGER = 25        # seconds the idle ball stays on screen after play
BALL_THROW_MAX = 40
KICK_FRAME = 2          # play frame at which the ball is kicked (frames 2-3)
KICK_SPEED = (9, 16)    # px/tick
KICK_HOP = (2, 6)       # upward px/tick
PLAY_BATS = (2, 5)      # kicks before the cat loses interest
PLAY_REACH = 0.45       # stand this many cat-widths from the ball
PLAY_SLOW = 1.5         # ball must be slower than this (px/tick) to be batted
PLAY_TIMEOUT = 20       # seconds of chasing before giving up

# cats together
MEET_CHANCE = 1.0 / (45 * FPS)   # per tick, when both idle and close enough
MEET_MAX_DIST = 700
MEET_GAP = 0.3          # gap between face-to-face cats, in (w1+w2) units
MEET_TIME = 3.0         # seconds of hearts
MEET_WAIT = 20          # seconds to wait for the partner
JOIN_CHANCE = 1.0 / (20 * FPS)   # idle cat lies down beside a sleeping one
JOIN_MAX_DIST = 900

# fights (World-driven). Hiss: frames 0-3 then hold; box: frames 0-3 per round.
FIGHT_MAX_DIST = 900          # natural fights only when the cats are this close
FIGHT_COOLDOWN = (180, 360)   # seconds after a finished fight
FIGHT_COOLDOWN_CANCEL = 60    # seconds after a cancelled / avoided fight
FIGHT_GAP = 0.35              # face-off gap, in (w1+w2) units
FIGHT_MIN_GAP = 0.2           # boxing steps never get closer than this
FIGHT_APPROACH_TIMEOUT = 25   # seconds
FIGHT_TOTAL_LIMIT = 60        # seconds: a fight is always cancelled after this
HISS_TICKS = 6                # ticks per hiss frame
FACEOFF_HOLD = 1.5            # seconds holding hiss frame 3
BOX_ROUNDS = (2, 3)
BOX_TICKS = 4                 # ticks per box frame
BOX_PAUSE = 8                 # ticks between rounds
BOX_STEP = 6                  # px stepped toward the other cat per swat
BOX_BOTH = 0.4                # chance that both cats box in a round
CLOUD_TIME = (2.5, 3.5)       # seconds
CLOUD_TICKS = 3               # ticks per cloud frame
CLOUD_JITTER = 5              # px left-right shake
CLOUD_HEIGHT = 175            # px height of the dust cloud
SMUG_TIME = 2.5               # winner sits this long, then grooms
SOCIAL_COOLDOWN = 40          # seconds after Hela ignored somebody / an ambush (shared by meets, fights, ambushes)
AVOID_RUN_DIST = 500
FIGHT_FAILSAFE = 60           # seconds a cat may stay in one fight state
FIGHT_STATES = ("fight_wait", "fight_pose", "fight_smug", "fight_cloud")

# ambush (cat with "ambush_every"): creep up, crouch (pounce frames 0-1), leap to a spot next to the
# victim, who yelps and runs a bit. Ball steal (cat with "steals"): takes the ball from a playing cat.
STALK_SPEED = 1.5             # px per tick while creeping
AMBUSH_MIN_DIST = 120         # cats must be this far apart (and at most AMBUSH_MAX_DIST) to start one
AMBUSH_MAX_DIST = 600
AMBUSH_LEAP = 220             # the creeping cat crouches when this close
AMBUSH_LEAP_MAX = 400         # longest leap
AMBUSH_HOLD = 1.6             # seconds of crouching
AMBUSH_GAP = 0.35             # landing gap, in (w1+w2) units (like FIGHT_GAP)
AMBUSH_RUN_DIST = 250         # the victim runs this far
AMBUSH_GROOM = 0.5            # chance the ambusher grooms afterwards (else sits)
AMBUSH_TIMEOUT = 40           # seconds: an ambush is always dropped after this
AMBUSH_TEXT = "!"
STEAL_TEXT = "hmph!"
STEAL_COOLDOWN = 60           # seconds between steals

PLACEHOLDER_SIZE = (120, 100)

BASE_ANIMS = {"idle": "sit_front", "walk": "walk", "sleep": "sleep",
              "stretch": "stretch", "dragged": "walk", "liedown": "sleep"}
# new animations: fallback = the frames of another animation
EXTRA_ANIMS = {"groom": "idle", "run": "walk", "pounce": "stretch", "scratch": "stretch",
               "play": "stretch", "hiss": "stretch", "box": "scratch"}
PLAY_STATES = ("play_go", "play_bat")


# ----------------------------------------------------------------- sprites
def load_folder(d):
    if not os.path.isdir(d):
        return []
    names = sorted(n for n in os.listdir(d) if n.endswith(".png") and n[:-4].isdigit())
    return [Image.open(os.path.join(d, n)).convert("RGBA") for n in names]


def prep(im, scale):
    """Scale with NEAREST, binarise alpha; RGB on the key colour (Win) or RGBA (Mac)."""
    w = max(1, round(im.width * scale))
    h = max(1, round(im.height * scale))
    im = im.resize((w, h), Image.NEAREST)
    mask = im.getchannel("A").point(lambda a: 255 if a >= 128 else 0)
    if IS_MAC:  # the Mac window is truly transparent: keep alpha, no colour key
        im.putalpha(mask)
        return im
    key = tuple(int(KEY_COLOR[i:i + 2], 16) for i in (1, 3, 5))
    bg = Image.new("RGB", im.size, key)
    bg.paste(im.convert("RGB"), (0, 0), mask)
    return bg


def placeholder():
    from PIL import ImageDraw
    im = Image.new("RGBA", PLACEHOLDER_SIZE, (0, 0, 0, 0))
    ImageDraw.Draw(im).ellipse((0, 0, PLACEHOLDER_SIZE[0] - 1, PLACEHOLDER_SIZE[1] - 1),
                               fill=(230, 160, 80, 255), outline=(90, 50, 30, 255))
    return im


def cat_has_art(key):
    d = os.path.join(SPRITES, key)
    return bool(load_folder(os.path.join(d, "idle"))) or \
        os.path.exists(os.path.join(d, "poses", "sit_front.png"))


class Sprites:
    """Scaled frames per animation for one cat (every animation always exists)."""

    def __init__(self, key, cfg, art_key=None):
        base = os.path.join(SPRITES, art_key or key)
        own_idle = bool(load_folder(os.path.join(base, "idle")))
        sizes = cfg["anim_size"]
        raw = {}                      # anim -> (frames, size factor, bob)
        for anim, pose in BASE_ANIMS.items():
            frames = load_folder(os.path.join(base, anim))
            if frames:
                raw[anim] = (frames, sizes.get(anim, 1.0) if own_idle else 1.0, False)
                continue
            p = os.path.join(base, "poses", pose + ".png")
            if os.path.exists(p):
                img = Image.open(p).convert("RGBA")
                n = {"walk": 4, "dragged": 5}.get(anim, 1)
                raw[anim] = ([img] * n, 1.0, anim == "walk")
            else:
                raw[anim] = ([placeholder()], 1.0, anim == "walk")
        for anim, alias in EXTRA_ANIMS.items():
            frames = load_folder(os.path.join(base, anim))
            if frames:
                raw[anim] = (frames, sizes.get(anim, 1.0) if own_idle else 1.0, False)
            else:
                raw[anim] = raw[alias]
        ref = raw["idle"][0][0]
        bbox = ref.getchannel("A").getbbox()
        ref_h = (bbox[3] - bbox[1]) if bbox else ref.height
        self.scale = cfg["height"] / ref_h
        cache = {}
        self.frames, self.bob = {}, {}
        for anim, (lst, size, bob) in raw.items():
            out = []
            for im in lst:
                k = (id(im), size)
                if k not in cache:
                    cache[k] = prep(im, self.scale * size)
                out.append(cache[k])
            self.frames[anim] = out
            self.bob[anim] = bob
        self.w = max(f.width for l in self.frames.values() for f in l)
        self.h = max(f.height for l in self.frames.values() for f in l)

    def count(self, anim):
        return len(self.frames[anim])


class BallSprites:
    """Yarn ball frames (assets/sprites/ball/NN.png or a drawn fallback)."""

    def __init__(self):
        raw = load_folder(os.path.join(SPRITES, "ball"))
        if not raw:
            raw = self._drawn()
        heights = []
        for im in raw:
            bb = im.getchannel("A").getbbox()
            heights.append(bb[3] - bb[1] if bb else im.height)
        scale = BALL_SIZE / max(1, max(heights))
        self.frames = [prep(im, scale) for im in raw]
        self.w = max(f.width for f in self.frames)
        self.h = max(f.height for f in self.frames)

    @staticmethod
    def _drawn():
        import math
        from PIL import ImageDraw
        out, s = [], 40
        for i in range(4):
            im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
            d = ImageDraw.Draw(im)
            d.ellipse((1, 1, s - 2, s - 2), fill=(214, 70, 80, 255), outline=(110, 30, 40, 255), width=2)
            a = i * math.pi / 4
            cx = cy = s / 2
            r = s / 2 - 5
            d.line((cx - r * math.cos(a), cy - r * math.sin(a), cx + r * math.cos(a), cy + r * math.sin(a)),
                   fill=(240, 150, 150, 255), width=2)
            d.arc((8, 8, s - 8, s - 8), 20 + i * 45, 200 + i * 45, fill=(240, 150, 150, 255), width=2)
            out.append(im)
        return out

    def count(self):
        return len(self.frames)


class CloudSprites:
    """Dust cloud frames (assets/sprites/cloud/NN.png or a drawn grey fallback)."""

    def __init__(self):
        raw = load_folder(os.path.join(SPRITES, "cloud"))
        if not raw:
            raw = self._drawn()
        heights = []
        for im in raw:
            bb = im.getchannel("A").getbbox()
            heights.append(bb[3] - bb[1] if bb else im.height)
        scale = CLOUD_HEIGHT / max(1, max(heights))
        self.frames = [prep(im, scale) for im in raw]
        self.w = max(f.width for f in self.frames) + 2 * CLOUD_JITTER
        self.h = max(f.height for f in self.frames)

    @staticmethod
    def _drawn():
        import math
        from PIL import ImageDraw
        W, H = 280, 140
        out = []
        for i in range(4):
            im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(im)
            rr = random.Random(i)
            for _ in range(14):   # puffy blobs
                cx, cy = rr.randint(50, W - 50), rr.randint(45, H - 45)
                r = rr.randint(28, 46)
                g = rr.randint(150, 200)
                d.ellipse((cx - r, cy - r * 0.8, cx + r, cy + r * 0.8), fill=(g, g, g, 255),
                          outline=(95, 95, 95, 255), width=2)
            for k in range(5):   # dark paw blobs sticking out
                a = (i * 0.6 + k * 1.3) % (2 * math.pi)
                cx, cy = W / 2 + math.cos(a) * 95, H / 2 + math.sin(a) * 40
                d.ellipse((cx - 10, cy - 8, cx + 10, cy + 8), fill=(205, 110, 50, 255),
                          outline=(80, 45, 25, 255), width=2)
            out.append(im)
        return out

    def count(self):
        return len(self.frames)


class Cloud:
    """The fight dust cloud (position/animation, no tkinter)."""

    def __init__(self, sprites, work_area):
        self.sp = sprites
        self.floor = work_area[3]
        self.active = False
        self.x = 0.0
        self.t = 0

    def start(self, x):
        self.active, self.x, self.t = True, x, 0

    def stop(self):
        self.active = False

    @property
    def frame(self):
        return (self.t // CLOUD_TICKS) % self.sp.count()

    @property
    def jitter(self):
        import math
        return int(CLOUD_JITTER * math.sin(self.t * 0.9))

    def update(self):
        if self.active:
            self.t += 1


# ----------------------------------------------------------------- ball
class Ball:
    """Yarn ball physics, independent of tkinter."""

    def __init__(self, sprites, work_area):
        self.sp = sprites
        self.left, self.top, self.right, self.floor = work_area
        self.active = False
        self.held = False
        self.owner = None           # the Brain playing with it
        self.x = self.vx = self.vy = 0.0
        self.y = float(self.floor)
        self.spin = 0.0
        self.rest = 0
        self.kicks = 0

    @property
    def frame(self):
        return int(self.spin / BALL_SPIN_PX) % self.sp.count()

    @property
    def radius(self):
        return self.sp.w / 2

    def spawn(self, x, y=None):
        self.active = True
        self.held = False
        self.x = max(self.left + self.radius, min(self.right - self.radius, x))
        self.y = float(self.floor if y is None else y)
        self.vx = self.vy = 0.0
        self.rest = 0

    def kick(self, vx, vy):
        self.vx, self.vy = vx, -abs(vy)
        self.rest = 0
        self.kicks += 1

    def grab(self):
        self.held = True
        self.vx = self.vy = 0.0
        self._px, self._py = self.x, self.y

    def release(self):
        self.held = False
        lim = BALL_THROW_MAX
        self.vx = max(-lim, min(lim, self.vx))
        self.vy = max(-lim, min(lim, self.vy))

    @property
    def settled(self):
        return self.active and not self.held and abs(self.vx) < PLAY_SLOW and \
            self.y >= self.floor - 1 and abs(self.vy) < 1

    def update(self):
        if not self.active:
            return
        if self.held:   # position set by the window; derive a throw velocity from motion
            self.vx = 0.5 * self.vx + 0.5 * (self.x - self._px)
            self.vy = 0.5 * self.vy + 0.5 * (self.y - self._py)
            self._px, self._py = self.x, self.y
            self.spin += self.vx
            self.rest = 0
            return
        self._py = self.y
        self.x += self.vx
        self.vy += BALL_GRAVITY
        self.y += self.vy
        r = self.radius
        if self.y >= self.floor:
            self.y = float(self.floor)
            self.vy = -self.vy * BALL_BOUNCE if self.vy > 2.5 else 0.0
            self.vx *= BALL_FRICTION
        else:
            self.vx *= BALL_AIR
        if abs(self.vx) < 0.05:
            self.vx = 0.0
        if self.x < self.left + r:
            self.x, self.vx = self.left + r, abs(self.vx) * BALL_WALL
        elif self.x > self.right - r:
            self.x, self.vx = self.right - r, -abs(self.vx) * BALL_WALL
        self.spin += self.vx
        moving = abs(self.vx) > 0.05 or self.y < self.floor - 1
        self.rest = 0 if (moving or self.owner) else self.rest + 1
        if self.rest >= BALL_LINGER * FPS:
            self.active = False


# ----------------------------------------------------------------- brain
class Brain:
    """One cat's state machine, independent of tkinter (used by --selftest too)."""

    def __init__(self, key, cfg, sprites, world):
        self.key, self.name = key, cfg["name"]
        self.cfg = cfg
        self.sp = sprites
        self.world = world
        self.rng = world.rng
        self.left, self.top, self.right, self.bottom_floor = world.wa
        self.x = self.rng.uniform(self.left + 200, self.right - 200)
        self.y = float(self.bottom_floor)       # bottom edge of cat (screen y)
        self.vy = 0.0
        self.facing = 1                          # 1 right, -1 left
        self.target = self.x
        self.speed = WALK_SPEED
        self.arrive = "idle"                     # state to enter on arrival
        self.arrive_face = None
        self.partner = None
        self.mouse = None                        # (x, y) set by the app
        self.bubble = 0
        self.bubble_text = BUBBLE_TEXT
        self.hidden = False
        self.cloud = False                       # inside the fight dust cloud (window hidden)
        self.state = None
        self.forced_sleep = False
        self.come_timer = 0
        self.play_left = 0
        self.kicked = False
        self.seq = []
        self.si = 0
        self.pounce_end = "idle"                 # state after a pounce (an ambush may end in "groom")
        self.stalk_phase = "creep"
        self.pt = 0
        self.set_state("idle")

    @property
    def ball(self):
        return self.world.ball

    @property
    def invisible(self):
        return self.hidden or self.cloud

    @property
    def fighting(self):
        f = self.world.fight
        return f is not None and self in (f.a, f.b)

    # -- helpers
    def secs(self, rng_pair):
        return int(self.rng.uniform(*rng_pair) * FPS)

    def say(self, text, seconds=BUBBLE_TIME):
        self.bubble_text = text
        self.bubble = int(seconds * FPS)

    def anim_for(self, state):
        if state == "walk":
            return "run" if self.speed > WALK_SPEED + 0.01 else "walk"
        return {"idle": "idle", "stretch": "stretch", "liedown": "liedown", "lying": "liedown",
                "sleep": "sleep", "wake": "liedown", "drag": "dragged", "fall": "dragged",
                "land": "dragged", "getup": "dragged", "groom": "groom", "pounce": "pounce",
                "scratch": "scratch", "play_go": "run", "play_bat": "play",
                "meet_wait": "idle", "meet_love": "idle", "fight_wait": "idle",
                "fight_pose": "hiss", "fight_smug": "idle", "fight_cloud": "idle",
                "stalk": "walk"}[state]

    def set_state(self, state, **kw):
        if self.state in PLAY_STATES and state not in PLAY_STATES:
            if self.ball.owner is self:
                self.ball.owner = None
        if state != "pounce":
            self.pounce_end = "idle"
        self.state = state
        self.t = 0
        self.sub = 0
        self.until = kw.get("until", 0)
        self.reverse = kw.get("reverse", False)
        self.anim = self.anim_for(state)
        n = self.sp.count(self.anim)
        self.frame = n - 1 if self.reverse else 0
        if state == "lying":
            self.frame = n - 1
            self.until = self.secs(LIE_HOLD)   # was unreachable in the elif chain below
        elif state == "fall":
            self.frame = min(2, n - 1)
        elif state == "land":
            self.frame = min(3, n - 1)
        elif state == "getup":
            self.frame = min(4, n - 1)
        elif state == "idle":
            self.until = self.secs(IDLE_TIME)
        elif state == "sleep":
            self.until = int(self.secs(SLEEP_TIME) * self.cfg.get("sleep_scale", 1.0))
        elif state == "lying":
            self.until = self.secs(LIE_HOLD)
        elif state == "meet_wait":
            self.until = int(MEET_WAIT * FPS)
        elif state == "meet_love":
            self.until = int(MEET_TIME * FPS)
            self.say(HEART_TEXT, MEET_TIME)
        elif state == "scratch":
            loops = self.rng.randint(*SCRATCH_LOOPS)
            self.seq = [min(i, n - 1) for i in [0] + [1, 2, 3] * loops + [4]]
            self.si = 0
            self.frame = self.seq[0]
        elif state == "fight_smug":
            self.until = int(SMUG_TIME * FPS)
        elif state == "play_bat":
            self.kicked = False
        elif state == "play_go":
            self.until = PLAY_TIMEOUT * FPS
        elif state == "stalk":
            self.stalk_phase = "creep"
            self.pt = 0

    def _advance(self, loop):
        """Advance the frame counter. Returns True when a once-anim finished."""
        self.sub += 1
        if self.sub < FRAME_TICKS.get(self.anim, 4):
            return False
        self.sub = 0
        n = self.sp.count(self.anim)
        self.frame += -1 if self.reverse else 1
        if 0 <= self.frame < n:
            return False
        if loop:
            self.frame %= n
            return False
        self.frame = max(0, min(n - 1, self.frame))
        return True

    def face(self, tx):
        if tx != self.x:
            self.facing = 1 if tx > self.x else -1

    def clamp_x(self, x):
        return max(self.left + EDGE_MARGIN, min(self.right - EDGE_MARGIN, x))

    def walk_to(self, tx, speed=WALK_SPEED, arrive="idle", face=None):
        self.target = self.clamp_x(tx)
        self.speed = speed
        self.arrive = arrive
        self.arrive_face = face
        self.face(self.target)
        self.set_state("walk")

    def busy(self):
        """True for states the user/world must not interrupt."""
        return self.state in ("drag", "fall", "land", "getup")

    def asleep(self):
        return self.state in ("sleep", "lying", "liedown")

    # -- external commands
    def click(self):
        if self.fighting:
            self.say("!")
        elif self.asleep():
            self.wake()
        elif self.state in ("idle", "walk") and self.rng.random() < REACT_STRETCH_CHANCE:
            self.set_state("stretch")
        elif not self.busy():
            self.say(BUBBLE_TEXT)

    def wake(self):
        if self.asleep():
            self.set_state("wake", reverse=True)

    def sleep_now(self):
        if self.fighting:
            return
        if self.state in ("idle", "walk", "stretch", "wake", "groom", "scratch", "meet_wait"):
            self.forced_sleep = True
            self.partner = None
            self.set_state("liedown")

    def come_here(self):
        """Run to where the mouse is COME_DELAY seconds from now."""
        if not self.busy() and not self.fighting:
            self.come_timer = int(COME_DELAY * FPS)
            self.say("?", COME_DELAY)

    def play_now(self):
        b = self.ball
        if b is None or self.busy() or self.fighting:
            return False
        if b.owner not in (None, self) or b.held:
            return False
        if not b.active:
            lo, hi = self.left + 100, self.right - 100
            b.spawn(self.rng.uniform(lo, hi), self.bottom_floor - 250)
        b.owner = self
        self.play_left = self.rng.randint(*self.cfg.get("play_bats", PLAY_BATS))
        self.set_state("play_go")
        return True

    def groom_now(self):
        self.set_state("groom")

    def scratch_now(self):
        edge_left = (self.x - self.left) <= (self.right - self.x)
        inset = SCRATCH_INSET * self.sp.w
        tx = self.left + inset if edge_left else self.right - inset
        self.walk_to(tx, WALK_SPEED, "scratch", -1 if edge_left else 1)

    def can_pounce(self):
        if not self.mouse:
            return False
        mx, my = self.mouse
        return (self.bottom_floor - my) <= MOUSE_NEAR and \
            POUNCE_MIN < abs(mx - self.x) <= POUNCE_RANGE

    def pounce_now(self):
        self.start_leap(self.mouse[0] if self.mouse else self.x + 100 * self.facing, POUNCE_RANGE)

    def start_leap(self, tx, max_dist):
        """Leap (pounce animation) towards tx, at most max_dist px."""
        self.face(tx)
        n = self.sp.count("pounce")
        ls, le = (2, n - 2) if n >= 5 else (0, n - 1)
        self.leap = (ls, le)
        dist = min(abs(tx - self.x), max_dist)
        self.pstep = dist / ((le - ls + 1) * FRAME_TICKS["pounce"])
        self.set_state("pounce")

    def fight_pose(self, anim, frame):
        """World-driven pose during a fight: anim 'hiss' or 'box', clamped to existing frames."""
        if self.state != "fight_pose":
            self.set_state("fight_pose")
        self.anim = anim
        self.frame = max(0, min(frame, self.sp.count(anim) - 1))

    def start_drag(self):
        self.partner = None
        self.set_state("drag")
        self.vy = 0.0

    def drop(self):
        self.vy = 0.0
        self.set_state("fall")

    def hide(self):
        self.hidden = True
        self.cloud = False
        self.partner = None
        self.set_state("idle")

    def show(self):
        self.hidden = False
        self.x = self.rng.uniform(self.left + 200, self.right - 200)
        self.y = float(self.bottom_floor)
        self.set_state("idle")

    # -- partner checks (cats together)
    def partner_ready(self):
        p = self.partner
        return p is not None and p.state in ("meet_wait", "meet_love")

    def partner_coming(self):
        p = self.partner
        return p is not None and p.partner is self and p.state == "walk" and p.arrive == "meet_wait"

    # -- per tick
    def update(self):
        self.t += 1
        if self.bubble:
            self.bubble -= 1
        if self.come_timer:
            self.come_timer -= 1
            if self.come_timer == 0 and self.mouse and not self.busy() and not self.fighting                     and not self.asleep():
                self.walk_to(self.mouse[0], COME_SPEED)
        s = self.state
        if s == "idle":
            self._advance(True)
            if self.t >= self.until:
                self.choose()
        elif s == "walk":
            self._advance(True)
            d = self.target - self.x
            if abs(d) <= self.speed:
                self.x = self.target
                if self.arrive_face:
                    self.facing = self.arrive_face
                elif self.arrive == "meet_wait" and self.partner:
                    self.face(self.partner.x)
                nxt, self.arrive = self.arrive, "idle"
                self.set_state(nxt)
            else:
                self.x += self.speed if d > 0 else -self.speed
        elif s in ("stretch", "groom"):
            if self._advance(False):
                self.set_state("idle")
        elif s == "liedown":
            if self._advance(False):
                self.set_state("lying")
        elif s == "lying":
            if self.t >= self.until:
                if self.forced_sleep or self.rng.random() < SLEEP_AFTER_LIE:
                    self.forced_sleep = False
                    self.set_state("sleep")
                else:
                    self.set_state("wake", reverse=True)
        elif s == "sleep":
            self._advance(True)
            if self.t >= self.until:
                self.set_state("wake", reverse=True)
        elif s == "wake":
            if self._advance(False):
                self.set_state("idle")
        elif s == "drag":
            if self.sp.count("dragged") > 1:
                self.frame = (self.t // FRAME_TICKS["dragged"]) % 2
        elif s == "fall":
            self.vy += GRAVITY
            self.y += self.vy
            if self.y >= self.bottom_floor:
                self.y = float(self.bottom_floor)
                self.set_state("land")
        elif s == "land":
            if self.t >= LAND_TICKS:
                self.set_state("getup")
        elif s == "getup":
            if self.t >= GETUP_TICKS:
                self.set_state("idle")
        elif s == "pounce":
            ls, le = self.leap
            if ls <= self.frame <= le:
                self.x = self.clamp_x(self.x + self.pstep * self.facing)
            if self._advance(False):
                self.set_state(self.pounce_end)
        elif s == "stalk":
            self._update_stalk()
        elif s == "scratch":
            self.sub += 1
            if self.sub >= FRAME_TICKS["scratch"]:
                self.sub = 0
                self.si += 1
                if self.si >= len(self.seq):
                    self.set_state("idle")
                else:
                    self.frame = self.seq[self.si]
        elif s == "meet_wait":
            self._advance(True)
            if self.partner_ready():
                self.set_state("meet_love")
                if self.partner.state == "meet_wait":
                    self.partner.set_state("meet_love")
            elif self.t >= self.until or not self.partner_coming():
                self.partner = None
                self.set_state("idle")
        elif s == "meet_love":
            self._advance(True)
            if self.t >= self.until:
                self.partner = None
                self.set_state("idle")
        elif s == "fight_wait":
            self._advance(True)
            if self.t >= FIGHT_FAILSAFE * FPS:
                self.set_state("idle")
        elif s in ("fight_pose", "fight_cloud"):
            if self.t >= FIGHT_FAILSAFE * FPS:
                self.cloud = False
                self.set_state("idle")
        elif s == "fight_smug":
            self._advance(True)
            if self.t >= self.until:
                self.set_state("groom")
        elif s == "play_go":
            self._update_play_go()
        elif s == "play_bat":
            self._update_play_bat()

    def _update_stalk(self):
        """Ambush stalking: creep towards the victim, then crouch (pounce frames 0-1) until the world lets her leap."""
        m = self.world.ambush
        if m is None or m["a"] is not self or self.t >= AMBUSH_TIMEOUT * FPS:
            self.set_state("idle")
            return
        v = m["v"]
        self.face(v.x)
        if self.stalk_phase == "creep":
            self._advance(True)
            d = v.x - self.x
            if abs(d) > AMBUSH_LEAP:
                self.x = self.clamp_x(self.x + (STALK_SPEED if d > 0 else -STALK_SPEED))
            else:
                self.stalk_phase = "crouch"
                self.anim, self.frame, self.sub, self.pt = "pounce", 0, 0, 0
        else:
            self.pt += 1
            self.frame = min((self.pt // FRAME_TICKS["pounce"]) % 2, self.sp.count("pounce") - 1)
            if self.pt >= AMBUSH_HOLD * FPS:
                self.world.ambush_leap()

    def _update_play_go(self):
        b = self.ball
        self._advance(True)
        if not b.active or self.t >= self.until:
            self.set_state("idle")
            return
        dx = b.x - self.x
        self.face(b.x)
        reach = PLAY_REACH * self.sp.w
        if abs(dx) > reach + 1:   # +1: float rounding must not leave it a hair too far, forever
            step = min(RUN_SPEED, abs(dx) - reach)
            self.x = self.clamp_x(self.x + step * self.facing)
        elif b.settled:
            self.set_state("play_bat")

    def _update_play_bat(self):
        b = self.ball
        n = self.sp.count("play")
        if not self.kicked and self.frame >= min(KICK_FRAME, n - 1):
            self.kicked = True
            if b.active and not b.held and abs(b.x - self.x) <= PLAY_REACH * self.sp.w * 2:
                b.kick(self.facing * self.rng.uniform(*KICK_SPEED), self.rng.uniform(*KICK_HOP))
        if self._advance(False):
            self.play_left -= 1
            if self.play_left <= 0 or not b.active:
                self.say(BUBBLE_TEXT)
                self.set_state("idle")
            else:
                self.set_state("play_go")

    def choose(self):
        opts = dict(WEIGHTS)
        opts.update(self.cfg.get("weights", {}))
        near = False
        if self.mouse:
            mx, my = self.mouse
            near = (self.bottom_floor - my) <= MOUSE_NEAR and self.left <= mx <= self.right \
                and abs(mx - self.x) > 80
        if not near:
            opts.pop("come")
        if not self.can_pounce():
            opts.pop("pounce")
        b = self.ball
        if b is None or b.owner not in (None, self) or b.held:
            opts.pop("play")
        pick = self.rng.choices(list(opts), weights=list(opts.values()))[0]
        if pick == "walk":
            self.walk_to(self.rng.uniform(self.left, self.right))
        elif pick == "come":
            self.walk_to(self.mouse[0], COME_SPEED)
        elif pick == "pounce":
            self.pounce_now()
        elif pick == "play":
            self.play_now()
        elif pick == "scratch":
            self.scratch_now()
        elif pick == "groom":
            self.groom_now()
        elif pick == "idle":
            self.set_state("idle")
        else:
            self.set_state(pick)

    @property
    def dy(self):
        """Vertical draw offset (negative = up) for bobbing the still walk pose."""
        if self.state in ("walk", "play_go") and self.sp.bob.get(self.anim):
            return -BOB_PX * ((self.t // FRAME_TICKS[self.anim]) % 2)
        return 0


# ----------------------------------------------------------------- world
class Fight:
    """One fight, driven by World: approach > faceoff > box > cloud > result."""

    def __init__(self, a, b):
        self.a, self.b = a, b       # a = initiator
        self.phase = "approach"
        self.t = 0                  # ticks in this phase
        self.age = 0                # ticks since the start
        self.rounds = 0
        self.last_frame = -1
        self.both = False
        self.cloud_len = 0


class World:
    """The cats, the ball, the dust cloud and the interactions between them."""

    FREE_FOR_FIGHT = ("idle", "walk", "stretch", "groom", "scratch")

    def __init__(self, work_area_rect, cat_sprites, ball_sprites, rng=random, cloud_sprites=None):
        self.wa = work_area_rect
        self.rng = rng
        self.ball = Ball(ball_sprites, work_area_rect) if ball_sprites else None
        self.cloud = Cloud(cloud_sprites, work_area_rect) if cloud_sprites else None
        self.fight = None
        self.fight_cd = int(rng.uniform(*FIGHT_COOLDOWN) * FPS) // 2   # first fight a bit sooner
        self.social_cd = 0
        self.steal_cd = 0
        self.ambush = None          # {"a": ambusher, "v": victim, "phase": "stalk" | "leap", "t": ticks}
        self.stats = {"fights": 0, "cancelled": 0, "avoid": 0, "meets": 0, "ambushes": 0, "steals": 0}
        self.cats = [Brain(k, CATS[k], sp, self) for k, sp in cat_sprites]

    def live(self):
        return [c for c in self.cats if not c.hidden]

    def update(self):
        live = self.live()
        for c in live:
            c.update()
        if self.ball:
            if self.ball.owner and self.ball.owner.state not in PLAY_STATES:
                self.ball.owner = None
            self.ball.update()
        if self.cloud:
            self.cloud.update()
        if self.fight_cd:
            self.fight_cd -= 1
        if self.social_cd:
            self.social_cd -= 1
        if self.steal_cd:
            self.steal_cd -= 1
        if self.ambush and len(live) != 2:
            self.ambush = None
        if self.fight:
            self._update_fight()
        elif len(live) == 2:
            a, b = live
            if self.ambush:
                self._update_ambush()
                return
            if self._try_ambush(a, b) or self._try_steal_ball(a, b):
                return
            if not self.social_cd and a.state == "idle" and b.state == "idle" \
                    and abs(a.x - b.x) <= MEET_MAX_DIST:
                if not self.fight_cd and abs(a.x - b.x) <= FIGHT_MAX_DIST:
                    for c, o in ((a, b), (b, a)):
                        if c.cfg.get("fight_start", 0) and self.rng.random() < c.cfg["fight_start"]:
                            self.start_fight(c, o)
                            return
                if self.rng.random() < MEET_CHANCE:
                    ini = self.rng.choices([a, b], weights=[a.cfg["meet_start"], b.cfg["meet_start"]])[0]
                    self.start_meet(ini, b if ini is a else a)
            elif self.rng.random() < JOIN_CHANCE:
                self.join_sleeper(a, b)
                self.join_sleeper(b, a)

    # -- ambush (a cat with "ambush_every") and ball steal ("steals"): not fights, only Tor starts those
    def _try_ambush(self, a, b):
        if self.social_cd:
            return False
        dist = abs(a.x - b.x)
        if dist < AMBUSH_MIN_DIST or dist > AMBUSH_MAX_DIST:
            return False
        for c, o in ((a, b), (b, a)):
            every = c.cfg.get("ambush_every", 0)
            if every and self.rng.random() < 1.0 / (every * FPS) and self.start_ambush(c, o):
                return True
        return False

    def start_ambush(self, a, v):
        if self.fight or self.ambush:
            return False
        if a.state not in self.FREE_FOR_FIGHT or v.state not in self.FREE_FOR_FIGHT or a.partner or v.partner:
            return False
        a.come_timer = 0
        self.ambush = {"a": a, "v": v, "phase": "stalk", "t": 0}
        a.set_state("stalk")
        return True

    def ambush_leap(self):
        """Called by the stalking cat when the crouch is over: leap to a spot next to the victim, who yelps."""
        a, v = self.ambush["a"], self.ambush["v"]
        side = 1 if v.x >= a.x else -1
        gap = (a.sp.w + v.sp.w) * AMBUSH_GAP
        spot = a.x if abs(v.x - a.x) <= gap else v.x - side * gap
        if v.state == "walk":
            v.arrive = "idle"
            v.set_state("idle")
        v.facing = -side
        v.say(AMBUSH_TEXT, 2.0)
        a.start_leap(spot, AMBUSH_LEAP_MAX)
        a.pounce_end = "groom" if self.rng.random() < AMBUSH_GROOM else "idle"
        self.ambush["phase"] = "leap"

    def _update_ambush(self):
        m = self.ambush
        a, v = m["a"], m["v"]
        m["t"] += 1
        if m["phase"] == "stalk":
            if a.state != "stalk" or v.state not in self.FREE_FOR_FIGHT or m["t"] > AMBUSH_TIMEOUT * FPS:
                self._end_ambush()
        elif a.state == "pounce":
            if m["t"] > AMBUSH_TIMEOUT * FPS:
                self._end_ambush()
        else:
            if a.state in ("idle", "groom"):
                self._ambush_landed()
            self._end_ambush()

    def _ambush_landed(self):
        a, v = self.ambush["a"], self.ambush["v"]
        side = 1 if v.x >= a.x else -1
        min_gap = (a.sp.w + v.sp.w) * AMBUSH_GAP * 0.8
        if abs(v.x - a.x) < min_gap:
            a.x = a.clamp_x(v.x - side * min_gap)
        a.facing = side
        self.stats["ambushes"] += 1
        if v.state in self.FREE_FOR_FIGHT:
            v.say(AMBUSH_TEXT, 2.0)
            v.walk_to(v.x + side * AMBUSH_RUN_DIST, COME_SPEED, "idle")

    def _end_ambush(self):
        m = self.ambush
        if not m:
            return
        if m["a"].state == "stalk":
            m["a"].set_state("idle")
        self.ambush = None
        self.social_cd = int(SOCIAL_COOLDOWN * FPS)

    def _try_steal_ball(self, a, b):
        ball = self.ball
        if self.steal_cd or ball is None or not ball.active or ball.held:
            return False
        for c, o in ((a, b), (b, a)):
            steals = c.cfg.get("steals", 0)
            if steals and ball.owner is o and o.state in PLAY_STATES and c.state in ("idle", "walk") \
                    and not c.partner and self.rng.random() < steals / FPS and self.steal_ball(c, o):
                return True
        return False

    def steal_ball(self, c, o):
        """`c` takes the ball from `o` (who was playing): o sits and grumbles; c runs to the ball and plays."""
        ball = self.ball
        if ball is None or not ball.active or ball.owner is not o or c.state not in ("idle", "walk") or c.partner:
            return False
        o.set_state("idle")
        o.face(c.x)
        o.say(STEAL_TEXT, 1.5)
        if not c.play_now():
            return False
        self.steal_cd = int(STEAL_COOLDOWN * FPS)
        self.stats["steals"] += 1
        return True

    # -- meeting
    def start_meet(self, ini, target):
        """`ini` wants a nose-meeting; the target may ignore it (aloof)."""
        if ini.partner or target.partner:
            return
        if self.rng.random() < target.cfg.get("avoid", 0) or \
                self.rng.random() > target.cfg.get("meet_accept", 1.0):
            self.avoid(target, ini)
            return
        self.stats["meets"] += 1
        self._meet(ini, target)

    def _meet(self, a, b):
        l, r = (a, b) if a.x <= b.x else (b, a)
        gap = (a.sp.w + b.sp.w) * MEET_GAP
        mid = (a.x + b.x) / 2
        l.partner, r.partner = r, l
        l.walk_to(mid - gap / 2, WALK_SPEED, "meet_wait", 1)
        r.walk_to(mid + gap / 2, WALK_SPEED, "meet_wait", -1)

    def avoid(self, target, ini):
        """The target ignores `ini`: turns its back and grooms, or leaves. `ini` walks up anyway."""
        self.stats["avoid"] += 1
        self.social_cd = int(SOCIAL_COOLDOWN * FPS)
        side = 1 if target.x >= ini.x else -1          # ini is on the -side of the target
        if target.state not in ("idle", "walk", "stretch", "groom", "scratch"):
            return
        gap = (ini.sp.w + target.sp.w) * MEET_GAP
        spot = target.x - side * gap
        if abs(ini.x - spot) > WALK_SPEED:
            ini.walk_to(spot, WALK_SPEED, "idle", side)
        if self.rng.random() < 0.5:
            target.facing = side                        # back to him
            target.groom_now()
        else:
            far = target.x + side * AVOID_RUN_DIST
            target.walk_to(far, COME_SPEED, "idle")

    def join_sleeper(self, sleeper, other):
        """`other` lies down next to the sleeping `sleeper` (if both fit the situation)."""
        if sleeper.state in ("sleep", "lying") and other.state == "idle" \
                and abs(sleeper.x - other.x) <= JOIN_MAX_DIST:
            side = 1 if other.x >= sleeper.x else -1
            gap = (sleeper.sp.w + other.sp.w) * MEET_GAP
            other.walk_to(sleeper.x + side * gap, WALK_SPEED, "liedown", -side)
            return True
        return False

    # -- fighting
    def other(self, cat):
        for c in self.live():
            if c is not cat:
                return c
        return None

    def fight_from_menu(self, ini):
        """Menu: `ini` picks a fight at once (the other may still ignore it)."""
        o = self.other(ini)
        if self.fight or o is None or ini.state not in self.FREE_FOR_FIGHT \
                or o.state not in self.FREE_FOR_FIGHT or ini.fighting:
            ini.say("?")
            return False
        self.start_fight(ini, o)
        return True

    def start_fight(self, ini, tgt):
        if self.fight:
            return
        if self.rng.random() < tgt.cfg.get("avoid", 0):
            self.avoid(tgt, ini)
            self.fight_cd = int(FIGHT_COOLDOWN_CANCEL * FPS)
            return
        for c in (ini, tgt):
            c.partner = None
            c.come_timer = 0
        self.fight = f = Fight(ini, tgt)
        self.stats["fights"] += 1
        side = 1 if tgt.x >= ini.x else -1
        gap = (ini.sp.w + tgt.sp.w) * FIGHT_GAP
        spot = tgt.x - side * gap
        tgt.facing = -side
        tgt.set_state("fight_wait")
        if abs(ini.x - spot) <= WALK_SPEED or abs(tgt.x - ini.x) <= gap:
            ini.facing = side
            ini.set_state("fight_wait")
        else:
            ini.walk_to(spot, WALK_SPEED, "fight_wait", side)

    def cancel_fight(self, reason=""):
        f = self.fight
        if not f:
            return
        self.stats["cancelled"] += 1
        for c in (f.a, f.b):
            c.cloud = False
            if c.state in FIGHT_STATES or (c.state == "walk" and c.arrive == "fight_wait"):
                c.arrive = "idle"
                c.set_state("idle")
        if self.cloud:
            self.cloud.stop()
        self.fight = None
        self.fight_cd = int(FIGHT_COOLDOWN_CANCEL * FPS)

    def _set_phase(self, f, phase):
        f.phase, f.t, f.last_frame = phase, 0, -1

    def _update_fight(self):
        f = self.fight
        a, b = f.a, f.b
        f.t += 1
        f.age += 1
        if f.age > FIGHT_TOTAL_LIMIT * FPS or a.hidden or b.hidden:
            self.cancel_fight("timeout/hidden")
            return
        ph = f.phase
        if ph in ("approach", "faceoff", "box"):
            ok_a = a.state == "fight_wait" or (ph == "approach" and a.state == "walk"
                                               and a.arrive == "fight_wait") \
                or (ph != "approach" and a.state == "fight_pose")
            ok_b = b.state == "fight_wait" if ph == "approach" else b.state == "fight_pose" \
                or b.state == "fight_wait"
            if not (ok_a and ok_b):
                self.cancel_fight("interrupted")
                return
        gap = (a.sp.w + b.sp.w) * FIGHT_GAP
        if ph == "approach":
            if a.state == "fight_wait" and b.state == "fight_wait":
                self._set_phase(f, "faceoff")
            elif f.t > FIGHT_APPROACH_TIMEOUT * FPS:
                self.cancel_fight("approach timeout")
        elif ph == "faceoff":
            fr = min(f.t // HISS_TICKS, 3)
            a.fight_pose("hiss", fr)
            b.fight_pose("hiss", fr)
            if f.t == HISS_TICKS * 2:
                a.say("Hsss!", 1.2)
            if f.t == HISS_TICKS * 2 + 9:
                b.say("Hsss!", 1.2)
            if f.t >= HISS_TICKS * 4 + FACEOFF_HOLD * FPS:
                f.rounds = self.rng.randint(*BOX_ROUNDS)
                self._set_phase(f, "box")
                f.round = 0
                f.both = self.rng.random() < BOX_BOTH
        elif ph == "box":
            rl = 4 * BOX_TICKS + BOX_PAUSE
            rnd = f.t // rl
            if rnd >= f.rounds:
                self._start_cloud(f)
                return
            if rnd != f.round:
                f.round = rnd
                f.both = self.rng.random() < BOX_BOTH
            p, o = (a, b) if rnd % 2 == 0 else (b, a)
            tr = f.t - rnd * rl
            i = tr // (BOX_TICKS)
            if i < 4:
                p.fight_pose("box", i)
                if f.both:
                    o.fight_pose("box", (i + 2) % 4)
                else:
                    o.fight_pose("hiss", 3)
                key = (rnd, i)
                if key != f.last_frame and i in (1, 2, 3):
                    f.last_frame = key
                    movers = [(p, o)] + ([(o, p)] if f.both else [])
                    for m, tgt in movers:
                        room = abs(m.x - tgt.x) - FIGHT_MIN_GAP * (a.sp.w + b.sp.w)
                        step = min(BOX_STEP, room)
                        if step > 0:
                            m.x += step if tgt.x > m.x else -step
            else:
                p.fight_pose("hiss", 3)
                o.fight_pose("hiss", 3)
        elif ph == "cloud":
            if self.cloud:
                a.cloud = b.cloud = True
            if f.t >= f.cloud_len:
                self._finish_fight(f)

    def _start_cloud(self, f):
        a, b = f.a, f.b
        for c in (a, b):
            c.set_state("fight_cloud")
            c.cloud = True
        f.cloud_len = int(self.rng.uniform(*CLOUD_TIME) * FPS)
        if self.cloud:
            self.cloud.start((a.x + b.x) / 2)
        self._set_phase(f, "cloud")

    def _finish_fight(self, f):
        a, b = f.a, f.b
        if self.cloud:
            self.cloud.stop()
        a.cloud = b.cloud = False
        pa = a.cfg.get("win", 0.5) / max(1e-6, a.cfg.get("win", 0.5) + b.cfg.get("win", 0.5))
        win, lose = (a, b) if self.rng.random() < pa else (b, a)
        side = 1 if lose.x >= win.x else -1
        far = self.wa[2] - EDGE_MARGIN if side > 0 else self.wa[0] + EDGE_MARGIN
        lose.say("!", 2.0)
        lose.walk_to(far, RUN_SPEED, "idle", side)
        win.facing = side
        win.set_state("fight_smug")
        self.fight = None
        self.fight_cd = int(self.rng.uniform(*FIGHT_COOLDOWN) * FPS)


# ----------------------------------------------------------------- app
def work_area(root=None):
    """(left, top, right, bottom) of the desktop minus the taskbar / menu bar and Dock."""
    if IS_WIN:
        try:
            import ctypes
            from ctypes import wintypes
            rect = wintypes.RECT()
            ctypes.windll.user32.SystemParametersInfoW(48, 0, ctypes.byref(rect), 0)  # SPI_GETWORKAREA
            return rect.left, rect.top, rect.right, rect.bottom
        except Exception:
            pass
    if IS_MAC:
        try:  # exact, if pyobjc is installed (pip install pyobjc-framework-Cocoa)
            from AppKit import NSScreen
            s = NSScreen.mainScreen()
            full, vis = s.frame(), s.visibleFrame()  # Cocoa: origin bottom-left
            top = full.size.height - (vis.origin.y + vis.size.height)
            return (int(vis.origin.x), int(top), int(vis.origin.x + vis.size.width),
                    int(top + vis.size.height))
        except Exception:
            pass
    if root is not None:
        w, h = root.winfo_screenwidth(), root.winfo_screenheight()
        return 0, 25 if IS_MAC else 0, w, h - (MAC_DOCK_MARGIN if IS_MAC else 40)
    return 0, 0, 1280, 720


def load_cats(selftest=False):
    """[(key, Sprites)] for every cat that has art. In selftest, a cat without art borrows Tor's."""
    out = []
    for key, cfg in CATS.items():
        if cat_has_art(key):
            out.append((key, Sprites(key, cfg)))
        elif selftest and cat_has_art("tor"):
            print(f"  (selftest: {key} has no sprites, borrowing tor's art)")
            out.append((key, Sprites(key, cfg, art_key="tor")))
        else:
            print(f"cat '{key}' has no sprites in assets/sprites/{key}, skipped")
    return out


FREE_STATES = ("idle", "walk", "stretch", "groom", "scratch", "sleep", "lying", "liedown", "wake",
               "pounce", "stalk", "meet_wait", "meet_love", "play_go", "play_bat", "fight_smug")
NO_PROGRESS_OK = ("sleep", "lying", "drag", "fight_cloud")


class Watch:
    """Stuck detector: identical (state,x,y,frame) > 10 s, or walking/chasing without moving > 5 s."""

    def __init__(self, world):
        self.world = world
        self.last = {}

    def check(self, tick):
        w = self.world
        for c in w.cats:
            if c.hidden:
                self.last.pop(c.key, None)
                continue
            sig = (c.state, round(c.x, 3), round(c.y, 3), c.frame)
            rec = self.last.get(c.key)
            if rec is None or rec[0] != sig:
                self.last[c.key] = [sig, tick, c.x, tick]
                continue
            same = (tick - rec[1]) / FPS
            single = c.sp.count(c.anim) == 1
            if same > 10 and c.state not in NO_PROGRESS_OK and not single:
                raise AssertionError(f"{c.key} stuck {same:.0f}s in {sig}")
            moving_state = c.state == "walk" or (c.state == "play_go" and w.ball and w.ball.settled)
            if moving_state and same > 5:
                raise AssertionError(f"{c.key} not moving {same:.0f}s in {sig} target={c.target}")
        if w.fight and w.fight.age > (FIGHT_TOTAL_LIMIT + 2) * FPS:
            raise AssertionError("fight never ended")


def make_world(seed, selftest_art=True):
    cats = load_cats(selftest=selftest_art)
    return World((0, 0, 1920, 1040), cats, BallSprites(), random.Random(seed),
                 cloud_sprites=CloudSprites())


def run_until_free(world, watch, tick, limit, extra=None, rec=None):
    """Step until no fight is running and both cats are in free states; returns ticks used."""
    for i in range(limit):
        if extra:
            extra(i)
        world.update()
        tick[0] += 1
        if rec:
            rec()
        watch.check(tick[0])
        if world.fight is None and all(c.state in FREE_STATES for c in world.live()):
            return i
    raise AssertionError("cats not free after %d ticks: %s fight=%s" % (
        limit, [(c.key, c.state) for c in world.cats], world.fight and world.fight.phase))


def selftest():
    world = make_world(1)
    cats = [(c.key, c.sp) for c in world.cats]
    assert cats, "no cat has sprites"
    for key, sp in cats:
        print(f"{key}: scale={sp.scale:.3f} window={sp.w}x{sp.h}")
        print("  " + ", ".join(f"{a}={sp.count(a)}" for a in sp.frames))
    bs, cs = world.ball.sp, world.cloud.sp
    wa = world.wa
    print(f"ball {bs.w}x{bs.h}, {bs.count()} frames; cloud {cs.w}x{cs.h}, {cs.count()} frames")
    floor = wa[3]
    seen = {c.key: {} for c in world.cats}
    seq = {c.key: [] for c in world.cats}
    c0, c1 = world.cats[0], world.cats[-1]
    two = len(world.cats) == 2
    watch = Watch(world)
    tick = [0]
    for c in world.cats:
        c.mouse = (900, floor - 30)

    def record():
        for c in world.cats:
            if c.hidden:
                continue
            n = c.sp.count(c.anim)
            assert 0 <= c.frame < n, (c.key, c.state, c.anim, c.frame, n)
            assert c.left <= c.x <= c.right, (c.key, c.state, c.x)
            seen[c.key][c.state] = seen[c.key].get(c.state, 0) + 1
            if not seq[c.key] or seq[c.key][-1] != c.state:
                seq[c.key].append(c.state)
        b = world.ball
        assert 0 <= b.frame < bs.count() and wa[0] <= b.x <= wa[2]

    def settle(c):
        c.set_state("idle")

    def step(n):
        for _ in range(n):
            for c in world.cats:   # the mouse stays near the first cat so pounce is possible
                c.mouse = (c0.x + 150, floor - 30)
            world.update()
            tick[0] += 1
            record()
            watch.check(tick[0])

    # ---- basic behaviours
    c0.play_now(); step(1000)
    c1.start_drag(); c1.y = floor - 300; step(20); c1.drop(); step(400)
    if two:
        settle(c0); settle(c1); world._meet(c0, c1); step(500)
    c1.sleep_now(); step(500)
    if two:
        settle(c0); world.join_sleeper(c1, c0); step(600)
    c0.wake(); c1.wake(); step(100)
    settle(c0); c0.pounce_now(); step(200)
    settle(c0); c0.scratch_now(); step(400)
    settle(c0); c0.groom_now(); step(300)
    settle(c1); c1.play_now(); step(500)
    world.ball.grab(); world.ball.x, world.ball.y = 400, 600; step(10); world.ball.release(); step(300)
    c0.click(); c0.come_here(); step(300)
    assert world.ball.kicks > 0, "ball never kicked"

    # ---- fights
    if two:
        tor = next(c for c in world.cats if c.key == "tor")
        hela = next(c for c in world.cats if c.key == "hela")
        for c in (tor, hela):
            settle(c)
        step(2)
        world.fight_cd = world.social_cd = 10 ** 9    # no natural fights / ambushes until test 6 asks for them
        base = world.stats["fights"]                  # natural events during the basic run above also count
        cloud_seen = [False]

        def watch_cloud(i):
            cloud_seen[0] |= world.cloud.active
            for c in world.cats:
                assert not (c.cloud and not world.cloud.active), "cats hidden without a cloud"

        # 1) from the menu path (Hela never ignores in this forced run)
        hela.cfg = dict(hela.cfg, avoid=0.0)
        tor.x, hela.x = 600.0, 1100.0
        assert world.fight_from_menu(tor)
        n = run_until_free(world, watch, tick, 3000, watch_cloud, record)
        assert cloud_seen[0] and not world.cloud.active and not any(c.cloud for c in world.cats)
        assert world.stats["fights"] == base + 1, world.stats
        print(f"menu fight (Tor picks): finished after {n} ticks, cloud shown={cloud_seen[0]}")
        # 2) Hela starts it from her menu; Tor always accepts
        for c in (tor, hela):
            settle(c)
        tor.x, hela.x = 1400.0, 800.0
        cloud_seen[0] = False
        assert world.fight_from_menu(hela)
        n = run_until_free(world, watch, tick, 3000, watch_cloud, record)
        assert cloud_seen[0] and world.stats["fights"] == base + 2
        print(f"menu fight (Hela starts): finished after {n} ticks")
        # 3) avoid: Hela always ignores Tor
        for c in (tor, hela):
            settle(c)
        hela.cfg = dict(hela.cfg, avoid=1.0)
        tor.x, hela.x = 500.0, 1000.0
        before = world.stats["fights"]
        assert world.fight_from_menu(tor) is True and world.fight is None
        assert world.stats["avoid"] >= 1 and world.stats["fights"] == before
        run_until_free(world, watch, tick, 3000, None, record)
        print("avoid: Hela ignored Tor, no fight started")
        hela.cfg = dict(hela.cfg, avoid=0.0)
        # 4) cancelled: drag Hela during the face-off
        for c in (tor, hela):
            settle(c)
        tor.x, hela.x = 700.0, 1100.0
        assert world.fight_from_menu(tor)
        for _ in range(2000):
            world.update(); tick[0] += 1; watch.check(tick[0])
            if world.fight and world.fight.phase == "faceoff":
                break
        assert world.fight and world.fight.phase == "faceoff"
        step(8)
        hela.start_drag(); hela.y = floor - 200
        step(3)
        assert world.fight is None and tor.state not in FIGHT_STATES
        hela.drop()
        n = run_until_free(world, watch, tick, 1500, None, record)
        assert not world.cloud.active
        print(f"cancelled fight (drag during face-off): both free after {n} ticks")
        # 5) hide cancels
        for c in (tor, hela):
            settle(c)
        world.fight_cd = 0
        tor.x, hela.x = 700.0, 1000.0
        assert world.fight_from_menu(tor)
        step(40)
        hela.hide(); step(3)
        assert world.fight is None and tor.state == "idle"
        hela.show()
        run_until_free(world, watch, tick, 500, None, record)
        print("hide during a fight cancels it")
        # 6) a natural fight: Tor starts one on his own
        for c in (tor, hela):
            settle(c)
        hela.cfg = dict(hela.cfg, avoid=0.0)
        world.fight_cd = 0
        world.social_cd = 0
        started = 0
        for _ in range(40000):
            step(1)
            if world.fight:
                started += 1
                break
        assert started, "no natural fight in 40000 ticks"
        run_until_free(world, watch, tick, 3000, None, record)
        print(f"natural fight started and finished (stats {world.stats})")

        # 7) ambush: Hela stalks Tor, leaps next to him, he yelps and runs; the shared cooldown starts
        for c in (tor, hela):
            settle(c)
        world.social_cd = 0
        tor.x, hela.x = 1300.0, 800.0
        tor.until = 10 ** 9              # Tor stays put (an ambush is dropped when the victim starts doing something else)
        before = world.stats["ambushes"]
        assert world.start_ambush(hela, tor)
        assert world.start_ambush(tor, hela) is False, "a second ambush must be refused"
        startled, min_gap, ticks = False, 1e9, 0
        leaped = False
        while world.ambush and ticks < 3000:
            step(1)
            ticks += 1
            startled |= tor.bubble_text == AMBUSH_TEXT and tor.bubble > 0
            if hela.state == "pounce":
                leaped = True
            if leaped:
                min_gap = min(min_gap, abs(hela.x - tor.x))
        assert world.ambush is None and leaped, "ambush never finished"
        assert world.stats["ambushes"] == before + 1 and startled
        assert min_gap >= 0.5 * (hela.sp.w + tor.sp.w) * AMBUSH_GAP, f"landed on top of Tor (gap {min_gap:.0f})"
        assert world.social_cd > 0
        assert hela.state in ("idle", "groom") and hela.pounce_end == "idle"
        step(400)
        assert hela.state != "stalk" and world.fight is None
        print(f"ambush: finished after {ticks} ticks, min gap {min_gap:.0f}px, Tor startled")
        # an ambush on a sleeping victim is refused, an interrupted stalk is dropped cleanly
        for c in (tor, hela):
            settle(c)
        tor.sleep_now()
        assert not world.start_ambush(hela, tor)
        tor.wake()
        step(200)
        for c in (tor, hela):
            settle(c)
        tor.until = 10 ** 9
        tor.x, hela.x = 1300.0, 700.0
        assert world.start_ambush(hela, tor)
        step(30)
        hela.start_drag()
        hela.y = floor - 100
        step(3)
        assert world.ambush is None and hela.state == "drag"
        hela.drop()
        step(200)
        assert hela.state != "stalk"
        # 8) ball steal: Hela takes the ball from Tor, Tor sits; ownership is cleared afterwards
        for c in (tor, hela):
            settle(c)
        world.steal_cd = 0
        assert tor.play_now() and world.ball.owner is tor
        step(5)
        before = world.stats["steals"]
        assert world.steal_ball(hela, tor)
        assert world.ball.owner is hela and tor.state == "idle" and hela.state == "play_go"
        assert world.stats["steals"] == before + 1 and world.steal_cd > 0
        for _ in range(3000):
            step(1)
            if hela.state not in PLAY_STATES:
                break
        assert hela.state not in PLAY_STATES, "Hela never finished playing"
        step(2)
        assert world.ball.owner is None, "ball ownership not cleared"
        print("steal: Hela took the ball from Tor, played, ownership cleared")

    for key in seen:
        print(f"{key} states (ticks): {seen[key]}")
        print(f"{key} sequence: " + " > ".join(seq[key][:40]))
    allseen = set().union(*[set(v) for v in seen.values()])
    need = {"play_go", "play_bat", "pounce", "scratch", "groom", "sleep", "drag", "land"}
    if two:
        need |= {"meet_love", "fight_pose", "fight_cloud", "fight_smug", "stalk"}
    assert need <= allseen, f"never visited: {need - allseen}"
    print(f"ball kicks: {world.ball.kicks}")
    print("SELFTEST OK")


def selftest_long(seeds=10, ticks=20000):
    """Randomised stress run: clicks, drags, play, sleep, hide, fights; the stuck detector watches."""
    total = {"fights": 0, "cancelled": 0, "avoid": 0, "meets": 0, "ambushes": 0, "steals": 0}
    for seed in range(seeds):
        world = make_world(seed, True)
        rng = random.Random(1000 + seed)
        watch = Watch(world)
        wa = world.wa
        floor = wa[3]
        drag = {}
        two = len(world.cats) == 2
        for i in range(ticks):
            for c in world.cats:
                c.mouse = (rng.uniform(0, 1920), rng.uniform(600, 1040)) if i % 50 == 0 else \
                    (c.mouse or (900, floor - 20))
            for c in world.cats:
                vis = not c.invisible
                if c.key in drag:   # an ongoing drag follows a wandering mouse
                    left, tx, ty = drag[c.key]
                    c.x = max(wa[0], min(wa[2], c.x + rng.uniform(-20, 20)))
                    c.y = max(200.0, min(floor - 1, c.y + rng.uniform(-15, 15)))
                    drag[c.key][0] -= 1
                    if c.cloud or c.hidden or left <= 0:
                        if not (c.cloud or c.hidden) and c.state == "drag":
                            c.drop()
                        del drag[c.key]
                    continue
                if not vis:
                    continue
                r = rng.random()
                if r < 1 / 500:
                    c.click()
                elif r < 1 / 500 + 1 / 1500:
                    c.start_drag()
                    drag[c.key] = [rng.randint(3, 60), 0, 0]
                elif r < 1 / 500 + 2 / 1500:
                    c.play_now()
                elif r < 1 / 500 + 2 / 1500 + 1 / 1200:
                    c.sleep_now()
                elif r < 1 / 500 + 2 / 1500 + 2 / 1200:
                    c.wake()
                elif r < 1 / 500 + 2 / 1500 + 2 / 1200 + 1 / 1500:
                    c.come_here()
                elif two and r < 1 / 500 + 2 / 1500 + 2 / 1200 + 2 / 1500:
                    world.fight_from_menu(c)
                elif two and r < 1 / 500 + 2 / 1500 + 2 / 1200 + 2 / 1500 + 1 / 6000:
                    o = world.other(c)
                    if o is not None:
                        c.hide()
                        if not drag.get(c.key):
                            pass
                        world.cancel_fight() if world.fight else None
                        c.show() if rng.random() < 0.5 else None
                        if c.hidden:
                            c.show()
            if world.ball and rng.random() < 1 / 900:
                world.ball.grab(); world.ball.x, world.ball.y = rng.uniform(100, 1800), rng.uniform(300, floor)
                world.ball.release()
            world.update()
            for c in world.cats:
                if not c.hidden:
                    assert 0 <= c.frame < c.sp.count(c.anim), (seed, i, c.key, c.state, c.anim, c.frame)
                    assert wa[0] <= c.x <= wa[2], (seed, i, c.key, c.state, c.x)
                    assert not c.cloud or (world.fight and world.fight.phase == "cloud"), (seed, i, "cloud leak")
            if not world.fight:
                assert not world.cloud.active, (seed, i, "cloud left on")
            b = world.ball
            assert b.owner is None or b.owner.state in PLAY_STATES, (seed, i, "ball owner not playing")
            assert not world.ambush or world.ambush["a"].state in ("stalk", "pounce", "idle", "groom", "drag", "fall", "land"),                 (seed, i, "ambush with a cat in", world.ambush["a"].state)
            for c in world.cats:
                assert c.state != "stalk" or (world.ambush and world.ambush["a"] is c), (seed, i, "stalk without ambush")
            try:
                watch.check(i)
            except AssertionError as e:
                raise AssertionError(f"seed {seed} tick {i}: {e}")
        for k, v in world.stats.items():
            total[k] += v
        print(f"seed {seed}: ok  {world.stats}")
    print("LONG OK", total)


# ---- tk windows
class Pet:
    """Borderless transparent window for one cat (or the ball)."""

    def __init__(self, app, W, H, anchor_bottom=True):
        import tkinter as tk
        self.app = app
        self.W, self.H = W, H
        self.top = tk.Toplevel(app.root)
        self.top.withdraw()
        self.top.overrideredirect(True)
        self.top.attributes("-topmost", True)
        if IS_MAC:
            bg = "systemTransparent"
            self.top.wm_attributes("-transparent", True)
        else:
            bg = KEY_COLOR
            self.top.wm_attributes("-transparentcolor", KEY_COLOR)
        self.top.configure(bg=bg)
        self.cv = tk.Canvas(self.top, width=W, height=H, bg=bg, highlightthickness=0, bd=0)
        self.cv.pack()
        self.photos = {}
        self.last = {"key": None, "pos": None}
        self.shown = False
        self.drag = {"on": False, "pressed": False, "ox": 0, "oy": 0, "sx": 0, "sy": 0}
        self.top.bind("<Escape>", lambda e: app.quit())

    def photo(self, im, flip):
        from PIL import ImageTk
        k = (id(im), flip)
        if k not in self.photos:
            self.photos[k] = ImageTk.PhotoImage(im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im)
        return self.photos[k]

    def set_visible(self, on):
        if on and not self.shown:
            self.top.deiconify()
        elif not on and self.shown:
            self.top.withdraw()
        self.shown = on

    def place(self, x, y):
        pos = (int(x - self.W / 2), int(y - self.H))
        if pos != self.last["pos"]:
            self.top.geometry(f"{self.W}x{self.H}+{pos[0]}+{pos[1]}")
            self.last["pos"] = pos

    def bind_mouse(self, press, motion, release, menu):
        cv = self.cv
        cv.bind("<ButtonPress-1>", press)
        cv.bind("<B1-Motion>", motion)
        cv.bind("<ButtonRelease-1>", release)
        if menu:
            cv.bind("<Double-Button-1>", menu)
            cv.bind("<Button-3>", menu)
            if IS_MAC:  # Tk on macOS reports the right button as 2; also allow Ctrl-click
                cv.bind("<Button-2>", menu)
                cv.bind("<Control-Button-1>", menu)


class CatWindow(Pet):
    def __init__(self, app, brain):
        sp = brain.sp
        super().__init__(app, sp.w, sp.h + BUBBLE_H)
        self.brain = brain
        font = ("Helvetica" if IS_MAC else "Segoe UI", 12 if IS_MAC else 10, "bold")
        self.img = self.cv.create_image(self.W // 2, self.H, anchor="s")
        self.box = self.cv.create_rectangle(0, 0, 0, 0, fill="white", outline="#553322", state="hidden")
        self.txt = self.cv.create_text(0, 0, text="", fill="#553322", font=font, state="hidden")
        self.bind_mouse(self.on_press, self.on_motion, self.on_release, self.show_menu)

    def on_press(self, e):
        d, b = self.drag, self.brain
        self.top.focus_force()
        d.update(pressed=True, on=False, sx=e.x_root, sy=e.y_root, ox=e.x_root - b.x, oy=e.y_root - b.y)

    def on_motion(self, e):
        d = self.drag
        if d["pressed"] and not d["on"] and \
                abs(e.x_root - d["sx"]) + abs(e.y_root - d["sy"]) > DRAG_THRESHOLD:
            d["on"] = True
            self.brain.start_drag()

    def on_release(self, e):
        d = self.drag
        if d["on"]:
            d["on"] = False
            self.brain.drop()
        elif d["pressed"]:
            self.brain.click()
        d["pressed"] = False

    def show_menu(self, e):
        import tkinter as tk
        b, app = self.brain, self.app
        m = tk.Menu(self.top, tearoff=0)
        m.add_command(label=b.name, state="disabled")
        m.add_separator()
        m.add_command(label="Sleep", command=b.sleep_now)
        m.add_command(label="Wake up", command=b.wake)
        m.add_command(label="Come here", command=b.come_here)
        if app.world.ball:
            m.add_command(label="Play with the ball", command=b.play_now)
        if len(app.world.live()) == 2:
            m.add_command(label=b.cfg.get("fight_label", "Fight"),
                          command=lambda: app.world.fight_from_menu(b))
        m.add_command(label=f"Hide {b.name}", command=lambda: app.hide(b))
        for o in app.world.cats:
            if o is not b and o.hidden:
                m.add_command(label=f"Show {o.name}", command=lambda o=o: app.show(o))
        m.add_separator()
        m.add_command(label="Quit", command=app.quit)
        try:
            m.tk_popup(e.x_root, e.y_root)
        finally:
            m.grab_release()

    def pre_tick(self):
        d, b = self.drag, self.brain
        if d["on"]:
            mx, my = b.mouse
            b.x, b.y = mx - d["ox"], my - d["oy"]

    def draw(self):
        b, cv = self.brain, self.cv
        self.set_visible(not b.invisible)
        if b.invisible:
            return
        key = (b.anim, b.frame, b.facing, b.dy)
        if key != self.last["key"]:
            im = b.sp.frames[b.anim][b.frame]
            cv.itemconfigure(self.img, image=self.photo(im, b.facing < 0))
            cv.coords(self.img, self.W // 2, self.H + b.dy)
            self.last["key"] = key
        if b.bubble:
            cv.itemconfigure(self.txt, text=b.bubble_text, state="normal")
            cv.coords(self.txt, self.W // 2, 14)
            x0, y0, x1, y1 = cv.bbox(self.txt)
            cv.coords(self.box, x0 - 5, y0 - 2, x1 + 5, y1 + 2)
            cv.itemconfigure(self.box, state="normal")
        else:
            cv.itemconfigure(self.box, state="hidden")
            cv.itemconfigure(self.txt, state="hidden")
        self.place(b.x, b.y)


class BallWindow(Pet):
    def __init__(self, app, ball):
        super().__init__(app, ball.sp.w, ball.sp.h)
        self.ball = ball
        self.img = self.cv.create_image(self.W // 2, self.H, anchor="s")
        self.bind_mouse(self.on_press, self.on_motion, self.on_release, None)

    def on_press(self, e):
        b = self.ball
        self.drag.update(pressed=True, ox=e.x_root - b.x, oy=e.y_root - b.y)
        b.grab()

    def on_motion(self, e):
        pass

    def on_release(self, e):
        if self.drag["pressed"]:
            self.drag["pressed"] = False
            self.ball.release()

    def pre_tick(self):
        b = self.ball
        if self.drag["pressed"] and b.held:
            mx, my = self.app.mouse
            b.x, b.y = mx - self.drag["ox"], my - self.drag["oy"]
            b.x = max(b.left + b.radius, min(b.right - b.radius, b.x))
            b.y = min(b.y, b.floor)

    def draw(self):
        b = self.ball
        self.set_visible(b.active)
        if not b.active:
            return
        key = b.frame
        if key != self.last["key"]:
            self.cv.itemconfigure(self.img, image=self.photo(b.sp.frames[b.frame], False))
            self.last["key"] = key
        self.place(b.x, b.y)


class CloudWindow(Pet):
    """The fight dust cloud: shown between the cats while they scuffle."""

    def __init__(self, app, cloud):
        super().__init__(app, cloud.sp.w, cloud.sp.h)
        self.cloud = cloud
        self.img = self.cv.create_image(self.W // 2, self.H, anchor="s")

    def pre_tick(self):
        pass

    def draw(self):
        c = self.cloud
        self.set_visible(c.active)
        if not c.active:
            return
        key = c.frame
        if key != self.last["key"]:
            self.cv.itemconfigure(self.img, image=self.photo(c.sp.frames[c.frame], False))
            self.last["key"] = key
        self.place(c.x + c.jitter, c.floor)


class App:
    def __init__(self, autoquit=None):
        import tkinter as tk
        if IS_WIN:
            try:
                import ctypes
                ctypes.windll.shcore.SetProcessDpiAwareness(1)
            except Exception:
                pass
        self.root = tk.Tk()
        self.root.withdraw()
        cats = load_cats()
        if not cats:
            print("No cat sprites found in assets/sprites/<cat>/. Run tools/cut_sprites.py --all")
            self.root.destroy()
            raise SystemExit(1)
        self.world = World(work_area(self.root), cats, BallSprites(), cloud_sprites=CloudSprites())
        self.mouse = (0, 0)
        self.windows = [CatWindow(self, c) for c in self.world.cats]
        self.ball_win = BallWindow(self, self.world.ball) if self.world.ball else None
        if self.ball_win:
            self.windows.append(self.ball_win)
        if self.world.cloud:
            self.windows.append(CloudWindow(self, self.world.cloud))
        if autoquit:
            self.root.after(int(autoquit * 1000), self.quit)
        for w in self.windows:
            w.draw()
        self.root.after(int(1000 / FPS), self.tick)

    def tick(self):
        self.mouse = self.root.winfo_pointerxy()
        for c in self.world.cats:
            c.mouse = self.mouse
        for w in self.windows:
            w.pre_tick()
        self.world.update()
        for w in self.windows:
            w.draw()
        self.root.after(int(1000 / FPS), self.tick)

    def hide(self, brain):
        brain.hide()
        if all(c.hidden for c in self.world.cats):
            self.quit()

    def show(self, brain):
        brain.show()

    def quit(self):
        try:
            self.root.destroy()
        except Exception:
            pass

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        if "--long" in sys.argv:
            selftest_long()
        else:
            selftest()
    else:
        aq = None
        if "--autoquit" in sys.argv:
            aq = float(sys.argv[sys.argv.index("--autoquit") + 1])
        App(aq).run()
