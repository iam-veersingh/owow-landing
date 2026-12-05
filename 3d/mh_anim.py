"""Keyframed character animation for the O'WOW scenes.

Everything is baked frame by frame (one key per frame), so the loop is exact and nothing depends on
Blender's interpolation:
  * Curve      cyclic monotone cubic through key poses (holds stay still, no overshoot)
  * Hand       a wrist driven by IK whose grip point is solved onto a world point, with the hand turned
               to a wanted direction (fingers / palm) and finger curl
  * Gaze       head (damped track) and eyes look at moving targets, with nods layered on top
  * bake()     runs a per-frame function and keys every registered channel
"""
import bpy, math
from mathutils import Vector, Matrix, Quaternion, Euler

FPS = 24
_OBJ = {}    # obj -> set(channels)
_BONE = {}   # id -> pose bone


def update():
    bpy.context.view_layer.update()


def smooth(x):
    x = 0.0 if x < 0 else 1.0 if x > 1 else x
    return x * x * x * (x * (6 * x - 15) + 10)


def ramp(t, t0, t1):
    """0 before t0, 1 after t1, smooth in between."""
    if t1 <= t0:
        return 1.0 if t >= t0 else 0.0
    return smooth((t - t0) / (t1 - t0))


def window(t, a0, a1, b0, b1):
    """Smoothly 0 -> 1 over [a0, a1], holds, back to 0 over [b0, b1]."""
    return min(ramp(t, a0, a1), 1.0 - ramp(t, b0, b1))


# ------------------------------------------------------------------ curves
class Curve:
    """Cyclic monotone cubic (Fritsch-Carlson) through keys [(t, value)], t in [0, T)."""

    def __init__(self, T, keys):
        keys = dedupe(keys)
        ks = sorted([(float(t), v) for t, v in keys if t < T - 1e-9], key=lambda k: k[0])
        self.T = T
        self.scalar = not isinstance(ks[0][1], (tuple, list, Vector))
        vals = [(v,) if self.scalar else tuple(v) for _, v in ks]
        ts = [t for t, _ in ks]
        n = len(ts)
        if n == 1:
            ts, vals, n = ts + [ts[0] + T / 2], vals + vals, 2
        et = [ts[-2] - T, ts[-1] - T] + ts + [ts[0] + T, ts[1] + T]
        ev = [vals[-2], vals[-1]] + vals + [vals[0], vals[1]]
        dim = len(vals[0])
        m = [[0.0] * dim for _ in et]
        for c in range(dim):
            for k in range(1, len(et) - 1):
                h0, h1 = et[k] - et[k - 1], et[k + 1] - et[k]
                d0 = (ev[k][c] - ev[k - 1][c]) / h0 if h0 > 0 else 0.0
                d1 = (ev[k + 1][c] - ev[k][c]) / h1 if h1 > 0 else 0.0
                if d0 == 0 or d1 == 0 or (d0 > 0) != (d1 > 0):
                    m[k][c] = 0.0
                else:
                    w1, w2 = 2 * h1 + h0, h1 + 2 * h0
                    m[k][c] = (w1 + w2) / (w1 / d0 + w2 / d1)
        self.et, self.ev, self.m, self.dim = et, ev, m, dim

    def __call__(self, t):
        t = t % self.T
        et = self.et
        i = 1
        while i < len(et) - 2 and not (et[i] <= t < et[i + 1]):
            i += 1
        h = et[i + 1] - et[i]
        s = (t - et[i]) / h if h > 0 else 0.0
        h00 = 2 * s ** 3 - 3 * s ** 2 + 1; h10 = s ** 3 - 2 * s ** 2 + s
        h01 = -2 * s ** 3 + 3 * s ** 2; h11 = s ** 3 - s ** 2
        out = [h00 * self.ev[i][c] + h10 * h * self.m[i][c] + h01 * self.ev[i + 1][c] + h11 * h * self.m[i + 1][c]
               for c in range(self.dim)]
        return out[0] if self.scalar else Vector(out)


def const(v):
    return lambda t: v


def sine(T, amp, cycles=1, phase=0.0):
    return lambda t: amp * math.sin(2 * math.pi * (cycles * t / T + phase))


# ------------------------------------------------------------------ registry + keying
def reg_obj(o, *channels):
    _OBJ.setdefault(o, set()).update(channels)
    return o


def reg_bone(pb):
    pb.rotation_mode = "XYZ"
    _BONE[id(pb)] = pb
    return pb


def set_bone(rig, name, x=0.0, y=0.0, z=0.0, base=None):
    pb = reg_bone(rig.pose.bones[name])
    b = base if base is not None else (0, 0, 0)
    pb.rotation_euler = (b[0] + math.radians(x), b[1] + math.radians(y), b[2] + math.radians(z))


def base_rot(rig, name):
    pb = rig.pose.bones[name]; pb.rotation_mode = "XYZ"
    return tuple(pb.rotation_euler)


def key_all(frame):
    for o, chans in _OBJ.items():
        for c in chans:
            o.keyframe_insert(c, frame=frame)
    for pb in _BONE.values():
        pb.keyframe_insert("rotation_euler", frame=frame)


def dedupe(keys):
    d = {}
    for t, v in keys:
        d[round(t, 4)] = v
    return sorted(d.items())


def head_world(rig):
    pb = rig.pose.bones["head"]
    loc, rot, _ = (rig.matrix_world @ pb.matrix).decompose()
    return Matrix.LocRotScale(loc, rot, Vector((1, 1, 1)))


def rigrot(rig):
    return rig.matrix_world.to_3x3().normalized()


def mat_blend(a, b, w):
    """Blend two world matrices (location lerp, rotation slerp)."""
    la, ra, sa = a.decompose(); lb, rb, sb = b.decompose()
    return Matrix.LocRotScale(la.lerp(lb, w), ra.slerp(rb, w), sa.lerp(sb, w))


def pose_matrix(loc, rot_deg, base=None):
    r = Euler([math.radians(c) for c in rot_deg], "XYZ").to_matrix().to_4x4()
    b = base.to_3x3().to_4x4() if base is not None else Matrix.Identity(4)
    return Matrix.Translation(Vector(loc)) @ b @ r


def set_world(o, M):
    o.matrix_world = M
    reg_obj(o, "location", "rotation_euler")


# ------------------------------------------------------------------ hands
class Hand:
    """One hand of a rig, posed by an IK target (lowerarm02 chain) plus a wrist rotation."""

    def __init__(self, rig, side, target):
        self.rig, self.side, self.t = rig, side, target
        self.pb = reg_bone(rig.pose.bones[f"wrist.{side}"])
        reg_obj(target, "location")
        self.n_local = None
        self.s = 1.0
        self.goal = None
        sc = rig.matrix_world.to_scale().x
        self.rmax = sum(rig.data.bones[f"{b}.{side}"].length for b in ("upperarm01", "upperarm02", "lowerarm01", "lowerarm02")) * sc * 1.01
        self.calibrate()

    def shoulder(self):
        return self.rig.matrix_world @ self.rig.pose.bones[f"upperarm01.{self.side}"].head

    # finger pose ---------------------------------------------------
    def fingers(self, curl=25.0, thumb=12.0, index=None, spread=0.0):
        for f in range(2, 6):
            c = index if (f == 2 and index is not None) else curl
            for k in (1, 2, 3):
                b = f"finger{f}-{k}.{self.side}"
                if b in self.rig.pose.bones:
                    pb = reg_bone(self.rig.pose.bones[b])
                    pb.rotation_euler = (math.radians(c * (0.8 if k == 1 else 1.0)), 0, math.radians(spread * (f - 3.5) * (1 if k == 1 else 0)))
        for k in (1, 2, 3):
            b = f"finger1-{k}.{self.side}"
            if b in self.rig.pose.bones:
                pb = reg_bone(self.rig.pose.bones[b])
                pb.rotation_euler = (math.radians(thumb), 0, 0)

    # geometry --------------------------------------------------------
    def W(self):
        return self.rig.matrix_world @ self.pb.matrix

    def bw(self, name, at="head"):
        pb = self.rig.pose.bones[name]
        return self.rig.matrix_world @ (pb.head if at == "head" else pb.tail)

    def calibrate(self):
        """Palm normal in wrist space = the way the fingertips move when the fingers curl."""
        saved = {}
        for f in range(1, 6):
            for k in (1, 2, 3):
                b = f"finger{f}-{k}.{self.side}"
                if b in self.rig.pose.bones:
                    pb = self.rig.pose.bones[b]; pb.rotation_mode = "XYZ"; saved[b] = tuple(pb.rotation_euler)
        self.fingers(0, 0); update()
        Wi = self.W().inverted(); tip0 = Wi @ self.bw(f"finger3-3.{self.side}", "tail")
        self.fingers(70, 0); update()
        tip1 = Wi @ self.bw(f"finger3-3.{self.side}", "tail")
        d = tip1 - tip0; d.y = 0.0
        self.n_local = d.normalized()
        for b, r in saved.items():
            self.rig.pose.bones[b].rotation_euler = r
        update()
        # thumb side: index knuckle relative to pinky knuckle, against n x y
        W = self.W(); n = (W.to_3x3() @ self.n_local).normalized(); y = (W.to_3x3() @ Vector((0, 1, 0))).normalized()
        a = self.bw(f"finger2-1.{self.side}") - self.bw(f"finger5-1.{self.side}")
        self.s = 1.0 if a.dot(n.cross(y)) > 0 else -1.0

    def axes(self):
        W = self.W(); R = W.to_3x3()
        n = (R @ self.n_local).normalized(); y = (R @ Vector((0, 1, 0))).normalized()
        return W.translation, y, n

    def points(self):
        wr, y, n = self.axes()
        kn = sum((self.bw(f"finger{f}-1.{self.side}") for f in range(2, 6)), Vector()) / 4
        return {
            "palm": wr.lerp(kn, 0.55) + n * 0.014,       # palm surface (open hand resting on something)
            "grip": kn + n * 0.024 - y * 0.012,          # inside a closed fist (handle, strap)
            "pinch": kn + y * 0.03 + n * 0.02,           # between fingers and thumb, a little further out
            "wrist": wr,
        }

    def local_point(self, world):
        return self.W().inverted() @ world

    def world_point(self, local):
        return self.W() @ local

    # orientation -----------------------------------------------------
    def orient(self, d, p):
        """Turn the hand so the fingers point along d and the palm faces p (world vectors)."""
        if d is None:
            return
        d = Vector(d).normalized(); p = Vector(p)
        e1 = Vector((0, 1, 0)); e2 = (self.n_local - e1 * self.n_local.dot(e1)).normalized(); e3 = e1.cross(e2)
        E2 = (p - d * p.dot(d))
        if E2.length < 1e-6:
            return
        E2.normalize(); E3 = d.cross(E2)
        R = Matrix((d, E2, E3)).transposed() @ Matrix((e1, e2, e3))
        W = self.W()
        Ma = self.rig.matrix_world.inverted() @ (Matrix.Translation(W.translation) @ R.to_4x4())
        cur = self.pb.matrix
        self.pb.matrix = Matrix.LocRotScale(cur.translation, Ma.to_quaternion(), cur.to_scale())

    def tool_dir(self, along, palm):
        """Finger direction that makes a fist-held tool point `along` with the palm facing `palm`."""
        return (Vector(along).normalized().cross(Vector(palm).normalized())) * self.s


def solve(tasks, iters=4):
    """tasks: list of (hand, goal_world, d, p, measure) where measure is a point key ('grip', 'palm', 'pinch')
    or a function(hand) -> current world point to bring onto goal."""
    tasks = [t for t in tasks if t is not None]
    for it in range(iters):
        update()
        for h, goal, d, p, meas in tasks:
            h.orient(d, p)
        update()
        for h, goal, d, p, meas in tasks:
            cur = _pt(h, meas)
            err = Vector(goal) - cur
            if err.length > 0.25:
                err = err.normalized() * 0.25
            loc = h.t.location + err
            v = loc - h.shoulder()          # anti wind-up: never park the IK target beyond the arm's length
            if v.length > h.rmax:
                loc = h.shoulder() + v.normalized() * h.rmax
            h.t.location = loc
    update()
    for h, goal, d, p, meas in tasks:
        h.orient(d, p)
    update()


def _pt(h, m):
    return m(h) if callable(m) else h.points()[m]


class Plan:
    """Where one hand goes: items (t0, t1, fn, arc). From t0 to t1 the hand travels from the previous item's
    target to fn's target (lifted by `arc` in the middle), then follows fn. fn(t) -> (goal, d, p, measure)."""

    def __init__(self, T):
        self.T = T; self.items = []

    def add(self, t0, t1, fn, arc=0.04):
        self.items.append((t0, t1, fn, arc)); self.items.sort(key=lambda i: i[0])
        return self

    def __call__(self, t):
        its = self.items
        cur = None
        for i, it in enumerate(its):
            if it[0] <= t:
                cur = i
        if cur is None:
            cur = len(its) - 1; t0, t1 = its[cur][0] - self.T, its[cur][1] - self.T
        else:
            t0, t1 = its[cur][0], its[cur][1]
        fnB, arc = its[cur][2], its[cur][3]
        w = 1.0 if t1 <= t0 else smooth((t - t0) / (t1 - t0))
        if w >= 1.0 or len(its) == 1:
            return fnB(t)
        fnA = its[(cur - 1) % len(its)][2]
        gA, dA, pA, mA = fnA(t); gB, dB, pB, mB = fnB(t)
        goal = Vector(gA).lerp(Vector(gB), w) + Vector((0, 0, arc * math.sin(math.pi * w)))
        d = blend_dir(dA, dB, w); p = blend_dir(pA, pB, w)
        meas = mB if mA == mB else (lambda h, a=mA, b=mB, w=w: _pt(h, a).lerp(_pt(h, b), w))
        return goal, d, p, meas


def lerpv(a, b, w):
    return Vector(a).lerp(Vector(b), w)


def blend_dir(a, b, w):
    v = Vector(a).normalized().lerp(Vector(b).normalized(), w)
    return v.normalized() if v.length > 1e-6 else Vector(b)


# ------------------------------------------------------------------ gaze
class Gaze:
    """Eyes and head look at targets that can move; switching blends (eyes fast, head slower)."""

    def __init__(self, rig, T, head=0.7, eye_blend=0.22, head_blend=0.55):
        self.rig, self.T = rig, T
        self.eye_t = bpy.data.objects.new(rig.name + "_eyeT", None); bpy.context.scene.collection.objects.link(self.eye_t)
        self.head_t = bpy.data.objects.new(rig.name + "_headT", None); bpy.context.scene.collection.objects.link(self.head_t)
        reg_obj(self.eye_t, "location"); reg_obj(self.head_t, "location")
        update()
        ahead = head_world(rig) @ Vector((0, 0.05, 1.5))     # start by looking where the head already points
        self.eye_t.location = ahead; self.head_t.location = ahead
        c = rig.pose.bones["head"].constraints.new("DAMPED_TRACK"); c.target = self.head_t; c.track_axis = "TRACK_Z"; c.influence = head
        for e in ("eye.L", "eye.R"):
            if e in rig.pose.bones:
                c = rig.pose.bones[e].constraints.new("DAMPED_TRACK"); c.target = self.eye_t; c.track_axis = "TRACK_Y"; c.influence = 1.0
        self.keys = []
        self.nod = const(0.0)
        self.eb, self.hb = eye_blend, head_blend

    def at(self, t, fn):
        self.keys.append((t, fn if callable(fn) else (lambda v=Vector(fn): v)))
        self.keys.sort(key=lambda k: k[0])

    def _pos(self, t, blend):
        ks = self.keys
        cur = None
        for i, (kt, fn) in enumerate(ks):
            if kt <= t:
                cur = i
        if cur is None:
            cur = len(ks) - 1; kt = ks[cur][0] - self.T
        else:
            kt = ks[cur][0]
        prev = (cur - 1) % len(ks)
        w = smooth((t - kt) / blend)
        return ks[prev][1]().lerp(ks[cur][1](), w)

    def head_point(self):
        pb = self.rig.pose.bones["head"]
        return self.rig.matrix_world @ pb.head.lerp(pb.tail, 0.35)

    def apply(self, t):
        e = self._pos(t, self.eb); h = self._pos(t, self.hb)
        self.eye_t.location = e
        hp = self.head_point(); dist = max((h - hp).length, 0.2)
        self.head_t.location = h + Vector((0, 0, -dist * math.tan(math.radians(self.nod(t)))))


def face_point(rig):
    """A point between the eyes (for other people to look at)."""
    pb = rig.pose.bones["head"]
    m = rig.matrix_world @ pb.matrix
    return m @ Vector((0, 0.04, 0.09))


# ------------------------------------------------------------------ bake
def mute_heavy(on=True):
    """Hide meshes in the viewport depsgraph while baking (only bones and empties are read)."""
    for o in bpy.data.objects:
        if o.type in ("MESH", "CURVE"):
            if on:
                o["_hv"] = o.hide_viewport; o.hide_viewport = True
            elif "_hv" in o:
                o.hide_viewport = bool(o["_hv"]); del o["_hv"]


def bake(frames, step):
    """step(t_seconds, frame) poses everything for that frame; then every registered channel is keyed."""
    sc = bpy.context.scene
    sc.render.fps = FPS
    mute_heavy(True)
    for f in range(1, frames + 1):
        t = (f - 1) / FPS
        step(t, f)
        update()
        key_all(f)
    mute_heavy(False)
    sc.frame_start = 1; sc.frame_end = frames
    sc.frame_set(1)
