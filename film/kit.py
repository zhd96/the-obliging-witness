"""Building blocks for the opening film: materials, mesh builder, animated puppets. Runs inside Blender."""
import bpy, math, random
import numpy as np
from mathutils import Vector as V, Matrix as M, Quaternion as Q, noise

FPS = 24
TAU = math.tau


def hexc(h, k=1):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4) * k for x in c)


def rot3(r):
    return r.to_matrix() if isinstance(r, Q) else r.to_3x3()


def sm(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return a + (b - a) * t


# ---------------------------------------------------------------- materials
MATS = {}


def mat(name, col, rough=.7, metal=0, bump=0, scale=40, vary=0, emit=0, sheen=0, sss=0, coat=0, pattern=None, vcol=True, stretch=None, alpha=1):
    """A principled material with soft colour variation and bump. The mesh colour attribute tints it."""
    if name in MATS:
        return MATS[name]
    m = bpy.data.materials.new(name); m.use_fake_user = True
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = next(x for x in n if x.type == 'BSDF_PRINCIPLED')
    c = hexc(col) if isinstance(col, str) else col
    I = b.inputs
    I['Roughness'].default_value = rough
    I['Metallic'].default_value = metal
    if 'Coat Weight' in I: I['Coat Weight'].default_value = coat
    if 'Sheen Weight' in I: I['Sheen Weight'].default_value = sheen
    if sss:
        I['Subsurface Weight'].default_value = sss
        I['Subsurface Radius'].default_value = (.012, .005, .003)
        I['Subsurface Scale'].default_value = 1
    src = n.new('ShaderNodeRGB'); src.outputs[0].default_value = (*c, 1)
    out = src.outputs[0]
    uv = n.new('ShaderNodeTexCoord')
    co = uv.outputs['UV'] if pattern in ('tweed', 'hair') else uv.outputs['Object']
    if stretch:
        mp = n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = stretch
        l.new(co, mp.inputs[0]); co = mp.outputs[0]

    def mul(a, fac, node=None):
        x = n.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1
        cs = [i for i in x.inputs if i.type == 'RGBA']
        l.new(a, cs[0]); l.new(fac, cs[1])
        return next(o for o in x.outputs if o.type == 'RGBA')
    nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = 3
    l.new(co, nz.inputs['Vector'])
    if vary:
        r = n.new('ShaderNodeMapRange'); r.inputs[3].default_value = 1 - vary; r.inputs[4].default_value = 1 + vary
        r.inputs[1].default_value = .3; r.inputs[2].default_value = .7
        l.new(nz.outputs[0], r.inputs[0]); out = mul(out, r.outputs[0])
    if pattern == 'tweed':  # a woven check in the cloth's own coordinates
        sep = n.new('ShaderNodeSeparateXYZ'); l.new(uv.outputs['UV'], sep.inputs[0])
        for ax in (0, 1):
            for per, wid, dk in ((.075, .1, .62), (.0375, .06, .84)):
                q = n.new('ShaderNodeMath'); q.operation = 'DIVIDE'; q.inputs[1].default_value = per; l.new(sep.outputs[ax], q.inputs[0])
                f = n.new('ShaderNodeMath'); f.operation = 'FRACT'; l.new(q.outputs[0], f.inputs[0])
                g = n.new('ShaderNodeMath'); g.operation = 'LESS_THAN'; g.inputs[1].default_value = wid; l.new(f.outputs[0], g.inputs[0])
                r = n.new('ShaderNodeMapRange'); r.inputs[3].default_value = 1; r.inputs[4].default_value = dk; l.new(g.outputs[0], r.inputs[0])
                out = mul(out, r.outputs[0])
    if vcol:
        at = n.new('ShaderNodeAttribute'); at.attribute_name = 'tint'; out = mul(out, at.outputs['Color'])
    l.new(out, I['Base Color'])
    if emit:
        l.new(out, I['Emission Color']); I['Emission Strength'].default_value = emit
    if bump:
        bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .004
        l.new(nz.outputs[0], bp.inputs['Height']); l.new(bp.outputs[0], I['Normal'])
    if alpha < 1:
        I['Alpha'].default_value = alpha
        m.surface_render_method = 'BLENDED'
    MATS[name] = m
    return m


# ---------------------------------------------------------------- mesh builder
class Mesh:
    """Collects pieces into one object: vertices, faces, materials, bone weights, tint and cloth coordinates."""

    def __init__(s, name):
        s.name, s.v, s.f, s.fm, s.w, s.c, s.uv, s.mats, s.flat = name, [], [], [], [], [], [], [], []

    def add(s, vs, fs, m, w=None, c=(1, 1, 1), uv=None, flat=False):
        o = len(s.v)
        if m not in s.mats: s.mats.append(m)
        k = s.mats.index(m)
        s.v += [tuple(p) for p in vs]
        s.f += [tuple(i + o for i in f) for f in fs]
        s.fm += [k] * len(fs); s.flat += [flat] * len(fs)
        s.w += list(w) if isinstance(w, list) else [w] * len(vs)
        s.c += list(c) if isinstance(c, list) else [c] * len(vs)
        s.uv += list(uv) if uv is not None else [(p[0] + p[1], p[2]) for p in vs]

    def grid(s, P, m, w=None, c=None, uv=None, wrap=True, caps=True, keep=None):
        """P is rows x columns x 3."""
        R, C = P.shape[:2]
        fs = []
        for i in range(R - 1):
            for j in range(C if wrap else C - 1):
                q = (i * C + j, i * C + (j + 1) % C, (i + 1) * C + (j + 1) % C, (i + 1) * C + j)
                if keep is None or all(keep[a // C, a % C] for a in q): fs.append(q)
        if caps and wrap and keep is None:
            fs.append(tuple(range(C))[::-1]); fs.append(tuple((R - 1) * C + j for j in range(C)))
        vs = P.reshape(-1, 3)
        s.add(vs, fs, m, w, (1, 1, 1) if c is None else [tuple(x) for x in c.reshape(-1, 3)], None if uv is None else [tuple(x) for x in uv.reshape(-1, 2)])

    def tube(s, pts, rad, m, w=None, seg=14, sub=4, power=2, front=(1, 0, 0), wave=None, tint=None, caps=True):
        """A rounded tube through pts. rad is (a, b) at each point: a along `front`, b across it."""
        pts = np.array(pts, float); rad = np.array([r if hasattr(r, '__len__') else (r, r) for r in rad], float)
        T = np.linspace(0, len(pts) - 1, (len(pts) - 1) * sub + 1)
        P = catmull(pts, T); R = np.maximum(catmull(rad, T), 1e-4)
        d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9
        cloth = seg >= 50
        th = np.linspace(-math.pi, math.pi, seg, endpoint=cloth) if cloth else np.linspace(0, TAU, seg, endpoint=False)
        fr = np.array(front, float)
        G = np.zeros((len(T), seg, 3)); W = []; UV = np.zeros((len(T), seg, 2)); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        C = np.ones((len(T), seg, 3))
        for i, t in enumerate(T):
            a = fr - d[i] * fr.dot(d[i])
            if np.linalg.norm(a) < 1e-3: a = np.array([0, 0, 1.]) - d[i] * d[i][2]
            a /= np.linalg.norm(a); b = np.cross(d[i], a)
            ct, st = np.cos(th), np.sin(th)
            k = (np.abs(ct) ** power + np.abs(st) ** power) ** (-1 / power)
            if wave: k = k * np.array([wave(t / (len(pts) - 1), x) for x in th])
            G[i] = P[i] + np.outer(ct * k * R[i, 0], a) + np.outer(st * k * R[i, 1], b)
            UV[i, :, 0] = th / TAU * 2 * math.pi * R[i].mean(); UV[i, :, 1] = L[i]
            if tint: C[i] = [tint(t / (len(pts) - 1), x) for x in th]
            if callable(w): W += [w(t / (len(pts) - 1), x, G[i, j]) for j, x in enumerate(th)]
        s.grid(G, m, W if callable(w) else w, C, UV, caps=caps and not cloth, wrap=not cloth)

    def ball(s, c, r, m, w=None, seg=20, rot=None, tint=(1, 1, 1), fn=None):
        r = r if hasattr(r, '__len__') else (r, r, r)
        la = np.linspace(0, math.pi, seg // 2 + 1); lo = np.linspace(0, TAU, seg, endpoint=False)
        n = np.stack([np.outer(np.sin(la), np.cos(lo)), np.outer(np.sin(la), np.sin(lo)), np.outer(np.cos(la), np.ones(seg))], -1)
        p = n * np.array(r)
        if fn: p = p * np.array([[fn(V(q)) for q in row] for row in n])[..., None]
        if rot is not None: p = p @ np.array(rot3(rot)).T
        s.grid(p + np.array(c), m, w, np.tile(np.array(tint, float), (*p.shape[:2], 1)), caps=False)

    def box(s, c, d, m, w=None, rot=None, bev=0, tint=(1, 1, 1)):
        c, d = V(c), V(d) / 2
        if bev:
            b = min(bev, min(d) * .9); vs = []; idx = {}
            sg = (-1, 1); fs = []
            for x in sg:
                for y in sg:
                    for z in sg:
                        for ax in range(3):
                            q = [x * d[0], y * d[1], z * d[2]]; e = [x, y, z]
                            for k in range(3):
                                if k != ax: q[k] -= e[k] * b
                            idx[x, y, z, ax] = len(vs); vs.append(V(q))
            for ax in range(3):
                u, v = [(1, 2), (2, 0), (0, 1)][ax]
                for sg1 in sg:
                    f = []
                    for a_, b_ in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                        k = [0, 0, 0]; k[ax] = sg1; k[u] = a_; k[v] = b_; f.append(idx[(*k, ax)])
                    fs.append(f if sg1 > 0 else f[::-1])
            for ax in range(3):  # edges
                u, v = [(1, 2), (2, 0), (0, 1)][ax]
                for a_ in sg:
                    for b_ in sg:
                        def K(e, side):
                            k = [0, 0, 0]; k[ax] = e; k[u] = a_; k[v] = b_; return idx[(*k, side)]
                        f = [K(-1, u), K(1, u), K(1, v), K(-1, v)]
                        fs.append(f[::-1] if a_ * b_ > 0 else f)
            for x in sg:
                for y in sg:
                    for z in sg:
                        f = [idx[x, y, z, k] for k in range(3)]; fs.append(f if x * y * z > 0 else f[::-1])
        else:
            vs = [V((x * d[0], y * d[1], z * d[2])) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
            fs = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
        if rot is not None: vs = [rot @ p for p in vs]
        s.add([p + c for p in vs], fs, m, w, tint, flat=True)

    def lathe(s, prof, m, c=(0, 0, 0), w=None, seg=32, rot=None, sx=1, tint=(1, 1, 1)):
        th = np.linspace(0, TAU, seg, endpoint=False)
        P = np.array([[(r * math.cos(t) * sx, r * math.sin(t), z) for t in th] for r, z in prof])
        if rot is not None: P = P @ np.array(rot3(rot)).T
        s.grid(P + np.array(c), m, w, np.tile(np.array(tint, float), (len(prof), seg, 1)), caps=False)

    def poly(s, pts, m, w=None, tint=(1, 1, 1)):
        s.add(pts, [tuple(range(len(pts)))], m, w, tint, flat=True)

    def build(s, arm=None, smooth=True, coll=None):
        me = bpy.data.meshes.new(s.name)
        me.from_pydata(s.v, [], s.f)
        for m in s.mats: me.materials.append(m)
        me.polygons.foreach_set('material_index', s.fm)
        me.polygons.foreach_set('use_smooth', [smooth and not x for x in s.flat])
        at = me.color_attributes.new('tint', 'FLOAT_COLOR', 'POINT')
        at.data.foreach_set('color', np.c_[np.array(s.c, float), np.ones(len(s.c))].ravel())
        uv = me.uv_layers.new(name='uv')
        li = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', li)
        uv.data.foreach_set('uv', np.array(s.uv, float)[li].ravel())
        me.validate(); me.update()
        ob = bpy.data.objects.new(s.name, me)
        (coll or bpy.context.scene.collection).objects.link(ob)
        if arm:
            g = {}
            for i, w in enumerate(s.w):
                for b, x in (w or {}).items():
                    if x > .002: g.setdefault(b, {}).setdefault(round(x, 3), []).append(i)
            for b, d in g.items():
                vg = ob.vertex_groups.new(name=b)
                for x, ii in d.items(): vg.add(ii, x, 'REPLACE')
            md = ob.modifiers.new('arm', 'ARMATURE'); md.object = arm
        return ob


def catmull(P, T):
    P = np.array(P, float); n = len(P) - 1
    out = []
    for t in T:
        i = min(int(t), n - 1); u = t - i
        a, b, c, d = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, n)]
        out.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
    return np.array(out)


# ---------------------------------------------------------------- animation helpers
def bulk(ob, path, frames, vals, interp='LINEAR', group=None):
    """Write many keys at once."""
    from bpy_extras import anim_utils
    vals = np.asarray(vals, float)
    if vals.ndim == 1: vals = vals[:, None]
    ad = ob.animation_data_create()
    if not ad.action:
        ad.action = bpy.data.actions.new(ob.name)
        ad.action_slot = ad.action.slots.new(ob.id_type, ob.name)
    bag = anim_utils.action_ensure_channelbag_for_slot(ad.action, ad.action_slot)
    for k in range(vals.shape[1]):
        fc = bag.fcurves.find(path, index=k) or bag.fcurves.new(path, index=k)
        fc.keyframe_points.clear(); fc.keyframe_points.add(len(frames))
        fc.keyframe_points.foreach_set('co', np.c_[frames, vals[:, k]].ravel().astype(float))
        e = {'CONSTANT': 0, 'LINEAR': 1}[interp]
        fc.keyframe_points.foreach_set('interpolation', [e] * len(frames))
        fc.update()


class Track:
    """A value that eases between keys: Track({0: a, 30: b})."""

    def __init__(s, keys, lag=0):
        s.k = sorted(keys.items()); s.lag = lag
        s.v = [np.array(v, float) for _, v in s.k]

    def __call__(s, f):
        f -= s.lag; k = s.k
        if f <= k[0][0]: return s.v[0]
        if f >= k[-1][0]: return s.v[-1]
        for i in range(len(k) - 1):
            if f < k[i + 1][0]:
                t = (f - k[i][0]) / (k[i + 1][0] - k[i][0])
                t = t * t * t * (t * (6 * t - 15) + 10)
                return s.v[i] + (s.v[i + 1] - s.v[i]) * t


def wob(f, seed, per=40, amp=1):
    """Small, slow, living movement."""
    return amp * noise.noise(V((f / per, seed * 7.13, 1.7)))


def rx(a): return Q((1, 0, 0), a)
def ry(a): return Q((0, 1, 0), a)
def rz(a): return Q((0, 0, 1), a)


def slp(a, b, t, mem=None, key=None):
    """Turn part of the way, always by the short road, and keep to that road through a shot (mem) even if the two drift apart."""
    if mem is not None and key in mem and mem[key][0].dot(a) < 0: a = -a
    if mem is not None and key in mem: b = -b if mem[key][1].dot(b) < 0 else b
    elif a.dot(b) < 0: b = -b
    if mem is not None: mem[key] = (a.copy(), b.copy())
    c = max(-1, min(1, a.dot(b))); o = math.acos(c)
    if o < 1e-4 or math.pi - o < 1e-4: return a.copy()
    return (a * (math.sin((1 - t) * o) / math.sin(o)) + b * (math.sin(t * o) / math.sin(o))).normalized()


def frame3(d, p):
    d = d.normalized(); e = (p - d * p.dot(d)).normalized(); f = d.cross(e)
    return M((d, e, f)).transposed()


def ik(a, c, l1, l2, pole):
    d = c - a; L = max(min(d.length, (l1 + l2) * .998), abs(l1 - l2) * 1.05); u = d.normalized()
    x = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = math.sqrt(max(l1 * l1 - x * x, 0))
    p = (pole - u * pole.dot(u)).normalized()
    return a + u * x + p * h, a + u * L


# ---------------------------------------------------------------- people
class Walk:
    """Moves along a straight line or bent path with feet that stay where they are planted."""

    def __init__(s, pts, f0, f1, step=.62, ground=None, face=None):
        s.p = [V((*p, 0)) for p in pts]; s.f0, s.f1, s.L = f0, f1, step
        s.d = [0]
        for a, b in zip(s.p, s.p[1:]): s.d.append(s.d[-1] + (b - a).length)
        n = max(1, round(s.d[-1] / step)) if s.d[-1] else 1; s.L = s.d[-1] / n if s.d[-1] else step
        s.g = ground or (lambda x, y: 0); s.face = face

    def s_at(s, f):
        T = s.f1 - s.f0; t = np.clip((f - s.f0) / max(T, 1), 0, 1); a = min(.35, 14 / max(T, 1))
        # trapezoid speed: smooth start and stop
        v = 1 / (1 - a)
        if t < a: r = v * t * t / (2 * a)
        elif t > 1 - a: r = 1 - v * (1 - t) ** 2 / (2 * a)
        else: r = v * (t - a / 2)
        return r * s.d[-1]

    def at(s, d):
        d = min(max(d, 0), s.d[-1])
        for i in range(len(s.p) - 1):
            if d <= s.d[i + 1] + 1e-6:
                q = (d - s.d[i]) / max(s.d[i + 1] - s.d[i], 1e-6)
                return s.p[i].lerp(s.p[i + 1], q), (s.p[i + 1] - s.p[i]).normalized()
        return s.p[-1], V((1, 0, 0))

    def yaw(s, d):
        a = V((0, 0, 0))
        for o in (-.45, -.25, 0, .25, .45): a += s.at(d + o)[1]
        return math.atan2(a.y, a.x)

    def foot(s, d, side, wid):
        """Foot position, lift, pitch for body distance d."""
        L = s.L; f = (d - side * L) / (2 * L) + .3; n = math.floor(f); u = f - n
        pl = lambda k: min(max(2 * L * k + side * L, 0), s.d[-1])
        def pt(k):
            q = pl(k); p, _ = s.at(q); y = s.yaw(q); p = p + V((-math.sin(y), math.cos(y), 0)) * wid * (1 if side else -1)
            return V((p.x, p.y, s.g(p.x, p.y))), y
        a, ya = pt(n); b, yb = pt(n + 1); go = (b - a).length
        k = min(1, go / (1.6 * L)) if L else 0
        if u < .6:
            e = u / .6; return a, 0, k * (max(0, 1 - e * 5) * -.32 + max(0, (e - .72) / .28) ** 1.5 * .62), ya, k
        e = (u - .6) / .4; q = e * e * (3 - 2 * e); p = a.lerp(b, q); p.z = max(p.z, lerp(a.z, b.z, sm(0, .5, e)))
        lift = k * (.075 * math.sin(math.pi * e ** .8)) + abs(b.z - a.z) * .35 * math.sin(math.pi * e)
        return p, lift, k * lerp(.62, -.32, sm(.05, .85, e)), lerp(ya, yb, q), k


class Person:
    B = 'pelvis chest neck head jaw mouth lidL lidR browL browR eyeL eyeR uaL uaR faL faR handL handR thL thR shL shR ftL ftR skFL skFR skBL skBR'.split()

    def __init__(s, name, look):
        s.name, s.o = name, look; o = look
        h = s.h = o.get('h', 1); w = s.w = o.get('w', 1)
        s.hip, s.waist, s.sh, s.nk = .90 * h, 1.08 * h, 1.44 * h, 1.5 * h
        s.hd = V((.02, 0, 1.655 * h)); s.lt, s.ls = .43 * h, .42 * h; s.la, s.lf = .285 * h, .25 * h
        s.sw = .168 * w
        a = V((0, .2, -1)).normalized()
        J = s.J = dict(pelvis=V((0, 0, s.hip)), chest=V((0, 0, s.waist)), neck=V((-.005, 0, s.nk)), head=V((-.005, 0, s.nk + .05 * h)))
        for S, y in (('L', 1), ('R', -1)):
            d = V((0, a.y * y, a.z)); J['ua' + S] = V((-.012, s.sw * y, s.sh - .03)); J['fa' + S] = J['ua' + S] + d * s.la; J['hand' + S] = J['fa' + S] + d * s.lf
            J['th' + S] = V((0, .085 * y * w, s.hip)); J['sh' + S] = J['th' + S] - V((0, 0, s.lt)); J['ft' + S] = J['sh' + S] - V((0, 0, s.ls))
            J['skF' + S] = J['skB' + S] = V((0, .05 * y, s.hip))
        s.face(o)
        ar = bpy.data.armatures.new(name); s.arm = bpy.data.objects.new(name, ar); bpy.context.scene.collection.objects.link(s.arm)
        bpy.context.view_layer.objects.active = s.arm; bpy.ops.object.mode_set(mode='EDIT')
        for b in s.B:
            e = ar.edit_bones.new(b); e.head = J[b]; e.tail = J[b] + V((0, .06, 0)); e.roll = 0
        bpy.ops.object.mode_set(mode='OBJECT')
        for pb in s.arm.pose.bones: pb.rotation_mode = 'QUATERNION'
        s.arm.hide_render = True
        s.dress(o); s.ob = s.m.build(s.arm)
        s.keys = {b: [] for b in s.B}; s.fr = []; s.hand = {'L': {}, 'R': {}}; s.mem = {}

    # ---- head
    def surf(s, n, out=0):
        o = s.o; x, y, z = n; N = o.get('nose', 1); front = max(x, 0)
        g = lambda a, b, c, d: math.exp(-((y - a) / c) ** 2 - ((z - b) / d) ** 2)
        r = V((.1, .08 * o.get('fw', 1), .128))
        p = V((x * r.x, y * r.y, z * r.z))
        if z < 0: p.y *= 1 - .3 * o.get('jaw', 1) * sm(0, 1, -z); p.x += .012 * sm(.3, .95, -z) * front
        if x < 0: p.x *= 1.08 if z > -.1 else 1.08 - .35 * sm(.1, .9, -z)
        k = 0
        if x > 0:
            k += .007 * g(0, .24, .55, .1) - .019 * (g(.42, .08, .2, .13) + g(-.42, .08, .2, .13))
            k += .006 * (g(.62, -.14, .2, .16) + g(-.62, -.14, .2, .16)) - .007 * (g(.55, -.45, .2, .2) + g(-.55, -.45, .2, .2)) * o.get('gaunt', 0)
            zz = np.clip((.2 - z) / .43, 0, 1.0); w = .085 + .05 * zz
            pr = (zz ** .9) if z > -.23 else max(0, 1 - ((-.23 - z) / .07) ** 1.6)
            k += .040 * N * pr * math.exp(-(y / w) ** 2) + (.007 * math.exp(-((zz - .42) / .2) ** 2 - (y / .1) ** 2) * o.get('hook', 0))
            k += .009 * (g(.17, -.2, .07, .06) + g(-.17, -.2, .07, .06))
            k += .008 * g(0, -.5, .35, .13) + .010 * g(0, -.84, .3, .13)
            k *= sm(0, .35, x)
        p.x += k
        return s.hd + p * (1 + out)

    def face(s, o):
        J = s.J
        for S, y in (('L', 1), ('R', -1)):
            n = V((1, .40 * y, .085)).normalized(); p = s.surf(n); e = V((p.x - .0075, p.y, p.z)); s.hd_eye = p.z
            J['eye' + S] = e; J['lid' + S] = e.copy(); J['brow' + S] = V((p.x, p.y, p.z + .022))
        s.mz = -.5; q = s.surf(V((.87, 0, s.mz)).normalized()); J['mouth'] = q.copy(); J['jaw'] = V((s.hd.x - .02, 0, s.hd.z - .04))

    def headmesh(s, out, m, keep=None, w=None, tint=None, la=88, lo=112, wave=0):
        A = np.linspace(.02, math.pi - .02, la); B = np.linspace(-math.pi, math.pi, lo, endpoint=False)
        P = np.zeros((la, lo, 3)); C = np.ones((la, lo, 3)); W = []; K = np.ones((la, lo), bool); UV = np.zeros((la, lo, 2))
        for i, a in enumerate(A):
            for j, b in enumerate(B):
                b2 = b - .28 * math.sin(b) if abs(b) < math.pi else b
                n = V((math.sin(a) * math.cos(b2), math.sin(a) * math.sin(b2), math.cos(a)))
                ot = out(n) if callable(out) else out
                P[i, j] = s.surf(n, ot + (wave * noise.noise(V((b2 * 9, a * 2.2, 3))) if wave else 0)); UV[i, j] = b2 * .1, a * .1
                if keep: K[i, j] = keep(n)
                if tint: C[i, j] = tint(n)
                W.append(w(n) if callable(w) else (w or {'head': 1}))
        s.m.grid(P, m, W, C, UV, caps=False, keep=K if keep else None)

    def curve(s, pts, rad, m, w, lift=.002, **k):
        """A soft tube lying on the face; pts are (y, z) directions."""
        P = [s.surf(V((math.sqrt(max(0, 1 - y * y - z * z)), y, z))) + V((lift, 0, 0)) for y, z in pts]
        s.m.tube(P, rad, m, w, seg=10, sub=5, **k)

    def dress(s, o):
        m = s.m = Mesh(s.name); J = s.J; h, w = s.h, s.w; H = {'head': 1}
        skin = mat('skin ' + s.name, o['skin'], .52, sss=.25, bump=.12, scale=260, vary=.05)
        coat = mat('coat ' + s.name, o['coat'], .86, bump=.5, scale=260, vary=.12, sheen=.25, pattern=o.get('cloth'))
        coat2 = mat('trim ' + s.name, o.get('trim', o['coat']), .75, bump=.3, scale=200, vary=.1, sheen=.3)
        trou = mat('trousers ' + s.name, o['trousers'], .85, bump=.4, scale=240, vary=.12)
        boot = mat('boot', '#15110e', .28, coat=.5, bump=.1, scale=60)
        linen = mat('linen', '#e6e4d4', .8, bump=.2, scale=300); brass = mat('brass', '#c0913c', .28, 1)
        hair = mat('hair ' + s.name, o['hair'], .55, bump=.8, scale=60, vary=.35, pattern='hair', stretch=(60, 6, 1), sheen=.2)
        # skin, with colour in the cheeks and shade round the eyes
        old = o.get('old', 0)

        def tint(n):
            y, z = n.y, n.z; f = max(n.x, 0)
            ch = f * (math.exp(-((abs(y) - .55) / .2) ** 2 - ((z + .22) / .2) ** 2) + 1.1 * math.exp(-(y / .14) ** 2 - ((z + .2) / .1) ** 2))
            so = f * math.exp(-((abs(y) - .4) / .2) ** 2 - ((z - .06) / .13) ** 2)
            st = o.get('stubble', 0) * sm(.3, .55, -z) * (n.x > -.3)
            ln = old * .16 * f * max(0, math.sin(z * 60)) * sm(.35, .45, z)
            return (1 - .22 * so - .22 * st - ln, 1 - .27 * ch - .36 * so - .2 * st - ln, 1 - .3 * ch - .36 * so - .16 * st - ln)
        jw = lambda n: (lambda k: {'head': 1 - k, 'jaw': k})(float(sm(.48, .68, -n.z) * sm(-.1, .45, n.x)))
        s.headmesh(0, skin, w=jw, tint=tint)
        m.tube([(-.012, 0, s.nk - .07), (-.012, 0, s.nk + .03), (.0, 0, s.nk + .1)], [(.056, .054), (.052, .05), (.055, .05)], skin, lambda t, x, p: {'neck': 1 - t * .5, 'head': t * .5}, seg=20)
        for S, y in (('L', 1), ('R', -1)):
            e = J['eye' + S]; r = .0148
            # eyeball: rings round the line of sight, coloured pupil, iris, white
            an = np.r_[0, .16, .17, .3, .47, .49, .8, 1.2, 1.7, 2.4, 3.1]; th = np.linspace(0, TAU, 24, endpoint=False)
            P = np.array([[(math.cos(a) * r, math.sin(a) * math.cos(t) * r, math.sin(a) * math.sin(t) * r) for t in th] for a in an]) + np.array(e)
            ir = np.array(hexc(o.get('eye', '#5b6d70')))
            cc = np.array([[.004] * 3 if a < .165 else ir * (1.1 if a < .4 else .55) if a < .48 else [.62, .6, .55] for a in an])
            m.grid(P, mat('eye', (1, 1, 1), .08, coat=1), {'eye' + S: 1}, np.repeat(cc[:, None], 24, 1), caps=False)
            for nm, a0, a1, bn in (('u', .30, 2.9, 'lid' + S), ('d', -.40, -2.6, 'head')):
                la = np.linspace(a0, a1, 12); q = np.linspace(-1.45, 1.45, 18); R = r * 1.13
                P = np.array([[(math.cos(a) * math.cos(b) * R, math.sin(b) * R * 1.05, math.sin(a) * math.cos(b) * R) for b in q] for a in la]) + np.array(e)
                c = np.ones((12, 18, 3)) * np.array([.86, .72, .68]); c[0] *= .45
                m.grid(P, skin, {bn: 1}, c, wrap=False)
            b = o.get('brow', 1); z0 = .27 + .02 * b
            s.curve([(y * .14, z0 - .03), (y * .3, z0 + .02), (y * .46, z0 + .03), (y * .62, z0 - .05)], [(.003, .004 * b), (.0045, .0056 * b), (.004, .0045 * b), (.001, .001)], hair, {'brow' + S: 1}, lift=.001)
            c = s.surf(V((-.12, y, -.02)).normalized())
            m.ball(c + V((0, y * .004, 0)), (.019, .008, .033), skin, H, rot=(rz(y * .35) @ rx(y * -.1)).to_matrix(), tint=(1, .82, .78))
            m.ball(c + V((.004, y * .010, .001)), (.010, .004, .02), skin, H, tint=(.6, .42, .38))
        # mouth: dark inside, two lips
        q = J['mouth']; m.ball(q + V((-.0105, 0, -.002)), (.012, .0195, .0085), mat('mouth', '#2a0b0a', .4), {'mouth': 1})
        lip = mat('lip ' + s.name, o.get('lip', '#b97a62'), .42, sss=.2); z = s.mz
        s.curve([(-.27, z + .005), (-.12, z + .037), (0, z + .028), (.12, z + .037), (.27, z + .005)], [.0006, (.0022, .0021), (.0026, .0024), (.0022, .0021), .0006], lip, H, lift=-.0006)
        s.curve([(-.25, z), (-.12, z - .032), (0, z - .040), (.12, z - .032), (.25, z)], [.0006, (.0026, .0026), (.0031, .0032), (.0026, .0026), .0006], lip, {'jaw': 1}, lift=-.0006)
        # hair and whiskers
        hl = o.get('hairline', .5)
        s.headmesh(lambda n: .035 + .02 * sm(-.2, -.8, n.x), hair, keep=(lambda n: n.x < .12 and n.z > -.45 and n.z < .62 - .5 * max(n.x, -.2) and (abs(n.y) < .93 or n.x < -.2 or n.z > .1)) if o.get('bald') else (lambda n: (n.x < .2 and n.z > -.42 - .3 * (n.x < -.4) and (abs(n.y) < .93 or n.z > .12 or n.x < -.25)) or n.z > hl), wave=.05)
        if o.get('side'):  # side whiskers
            for y in (1, -1):
                for i in range(7):
                    t = i / 6; n = V((lerp(.15, .5, t), y * lerp(.98, .84, t), lerp(-.02, -.62, t))).normalized(); p = s.surf(n)
                    m.ball(p + V((0, y * .004, 0)), (.021 + .006 * t, .013, .024), hair, H, seg=14, rot=rz(y * .5).to_matrix(), fn=lambda v: 1 + .16 * noise.noise(v * 4 + p * 60))
        if o.get('tache'):
            k = o['tache']; zt = z + .115
            for y in (1, -1):
                s.curve([(0, zt), (y * .1, zt - .015), (y * .24, zt - .04), (y * .36, zt - .085 + .1 * o.get('curl', 0)), (y * .45, zt - .10 + .24 * o.get('curl', 0))], [(.006 * k, .007 * k), (.0085 * k, .0095 * k), (.008 * k, .0085 * k), (.005 * k, .005 * k), .0008], hair, H, lift=.001)
        s.hat(o)
        # ---- body
        lg = o.get('long', .5) * h; fl = o.get('flare', .05)

        def bw(t, th, p):
            z = p[2]; c, sn = math.cos(th), math.sin(th)
            up = float(sm(s.waist - .1, s.waist + .08, z)); dn = float(sm(s.hip + .02, s.hip - .2 * h, z))
            f = float(sm(-.45, .45, c)); l = float(sm(-.4, .4, sn)); q = 1 - up - dn if up + dn < 1 else 0
            r = {'chest': up, 'pelvis': q}
            for n, x in (('skFL', f * l), ('skFR', f * (1 - l)), ('skBL', (1 - f) * l), ('skBR', (1 - f) * (1 - l))): r[n] = dn * x
            return r
        g = o.get('belly', 0)
        fold = lambda t, th: 1 + (.0 if t < .55 else (t - .55) * .2) * (math.sin(th * 5 + .6) * .6 + math.sin(th * 9 + 2) * .3)
        Z = [s.nk - .012, s.sh + .018, s.sh - .085, 1.2 * h, s.waist, s.hip + .02, s.hip - .5 * lg, s.hip - lg]
        Rr = [(.058, .062), (.09, .165 * w), (.122 + g * .3, .190 * w), (.128 + g, .168 * w), (.118 + g, .148 * w), (.134 + g * .7, .165 * w), (.15 + g * .4 + fl * .5, .18 * w + fl * .5), (.16 + g * .3 + fl, .195 * w + fl)]
        Xo = [-.012, -.008, .004, .008 + g * .3, .004 + g * .4, 0, 0, 0]
        dark = lambda t, th: (lambda k: (k, k, k))(1 - .3 * sm(.75, 1, t) - .55 * math.exp(-(((th + math.pi) % TAU - math.pi) / .035) ** 2) * (t > .2))
        m.tube([(x, 0, z) for x, z in zip(Xo, Z)], Rr, coat, bw, seg=56, sub=6, power=2.25, wave=fold, tint=dark, caps=False)
        ch = {'chest': 1}
        TT = np.linspace(0, len(Z) - 1, 400); tz_ = catmull([(z, r[0] + x, r[1]) for z, r, x in zip(Z, Rr, Xo)], TT); od = np.argsort(tz_[:, 0])
        fx = lambda z, y, k=.004: (np.interp(z, tz_[od, 0], tz_[od, 1]), np.interp(z, tz_[od, 0], tz_[od, 2]))

        def on(z, y, k=.004):
            a, b = fx(z, y); u = min(abs(y) / b, .98); return V((a * (1 - u ** 2.25) ** (1 / 2.25) + k, y, z))
        # shirt front, tie, lapels, collar, buttons
        vz = o.get('vee', 1.27) * h
        def patch(edge0, edge1, k, mt, rows=14, cols=7, thick=0):
            P = np.array([[on(lerp(s.nk - .004, vz, t), lerp(edge0(t), edge1(t), c), k + thick * math.sin(math.pi * min(1, c * 1.15)) ** .5) for c in np.linspace(0, 1, cols)] for t in np.linspace(0, 1, rows)])
            m.grid(P, mt, ch, wrap=False)
        patch(lambda t: -.066 * (1 - t) - .002, lambda t: .066 * (1 - t) + .002, .007, linen)
        m.tube([(-.004, 0, s.nk - .005), (-.004, 0, s.nk + .035)], [(.066, .064), (.06, .058)], linen, {'neck': .6, 'chest': .4}, seg=24, caps=False)
        tie = mat('tie ' + s.name, o.get('tie', '#6c1a28'), .5, sheen=.4)
        if o.get('bow'):
            for y in (1, -1): m.ball(on(s.nk - .005, 0, .012) + V((.004, y * .022, .004)), (.008, .022, .013), tie, ch, fn=lambda v: .55 + .5 * abs(v.y))
            m.ball(on(s.nk - .005, 0, .02) + V((0, 0, .004)), (.007, .007, .008), tie, ch)
        else:
            m.ball(on(s.nk - .008, 0, .013) + V((0, 0, .006)), (.011, .014, .014), tie, ch)
            m.tube([on(s.nk - .02, 0, .014), on(s.nk - .09, 0, .014), on(vz + .012, 0, .010)], [(.007, .011), (.008, .019), (.005, .012)], tie, ch, front=(1, 0, 0))
        if o.get('lapel', 1):
            for y in (1, -1):
                out = lambda t: .062 * (1 - t) + .004 + (.05 + .035 * t / .4 if t < .4 else .012 + .06 * (1 - (t - .4) / .6))
                patch(lambda t: y * (.060 * (1 - t) + .001), lambda t: y * out(t), .009, coat2, rows=26, thick=.009)
        m.tube([on(s.nk - .015, .06 * math.sin(a), 0) * 0 + V((-.01 + .078 * math.cos(a), .075 * math.sin(a), s.nk + .012 - .022 * math.cos(a))) for a in np.linspace(.75, TAU - .75, 14)], [(.012, .026)] * 14, coat2, ch, seg=10, sub=2, front=(0, 0, 1))
        for i in range(o.get('buttons', 3)):
            for y in ((.052, -.052) if o.get('double') else (0.012,)): m.ball(on(vz - .05 - i * .105, y, .004), (.005, .0105, .0105), brass if o.get('brass') else mat('button', '#1a1310', .3), {'chest': 1} if vz - .05 - i * .105 > s.waist else {'pelvis': 1}, seg=12)
        if o.get('waistcoat'):
            wc = mat('waistcoat ' + s.name, o['waistcoat'], .6, bump=.3, scale=200)
            P = np.array([[on(z, y * wd, .010) for y in np.linspace(-1, 1, 7)] for z, wd in ((vz + .06, .012), (vz + .03, .026), (s.waist + .10, .05), (s.waist + .04, .058), (s.waist, .03), (s.waist - .02, .004))]); m.grid(P, wc, ch, wrap=False)
        if o.get('chain'): m.tube([on(s.waist + .11, .012, .012), on(s.waist + .075, -.03, .017), on(s.waist + .10, -.075, .012)], [.0022] * 3, brass, ch, seg=8, sub=6)
        if o.get('cape'):  # the ulster's shoulder cape
            cz = [s.nk + .0, s.sh + .035, s.sh - .05, s.sh - .19, s.sh - .33]
            cr = [(.066, .07), (.118, .215 * w), (.165, .272 * w), (.196, .305 * w), (.212, .322 * w)]

            def cw(t, th, p):
                k = float(sm(.3, 1, t) * sm(.35, .95, abs(math.sin(th)))) * .55; S = 'L' if math.sin(th) > 0 else 'R'
                return {'chest': 1 - k, 'ua' + S: k}
            m.tube([(-.008, 0, z) for z in cz], cr, coat, cw, seg=64, sub=6, power=2.3, wave=lambda t, th: 1 + .05 * t * t * (math.sin(th * 7) + .5 * math.sin(th * 11 + 1)), tint=lambda t, th: (lambda k: (k, k, k))(1 - .22 * sm(.85, 1, t) - .5 * math.exp(-(((th + math.pi) % TAU - math.pi) / .03) ** 2)), caps=False)
        # ---- limbs
        cf = o.get('sleeve', 1)
        for S, y in (('L', 1), ('R', -1)):
            a, b, c = J['ua' + S], J['fa' + S], J['hand' + S]; d = (b - a).normalized()
            aw = lambda t, th, p, S=S, a=a, d=d: (lambda x: {'ua' + S: float(1 - sm(s.la - .05, s.la + .05, x)) * float(1 - .35 * sm(.02, -.06, x)), 'fa' + S: float(sm(s.la - .05, s.la + .05, x)), 'chest': .35 * float(sm(.02, -.06, x))})((V(p) - a).dot(d))
            m.tube([a - d * .035 - V((0, y * .05, 0)), a - d * .004 - V((0, y * .006, 0)), a + d * .08, b, b + d * .12, c - d * .012], [(.036, .03), (.058, .042), (.059, .048), (.053 * cf, .049 * cf), (.049 * cf, .045 * cf), (.044 * cf, .042 * cf)], coat, aw, seg=24, sub=5, wave=lambda t, th: 1 + .035 * math.sin(t * 34 + math.sin(th) * 2) * sm(.2, .5, t) * (1 - sm(.85, 1, t)), tint=lambda t, th: (1, 1, 1) if t < .93 else (.6, .6, .6))
            m.tube([c - d * .03, c + d * .012], [(.034, .032), (.034, .032)], linen, {'fa' + S: 1}, seg=18, caps=False)
            gl = mat('glove ' + s.name, o['glove'], .7, bump=.2, scale=300) if o.get('glove') else skin
            hw = {'hand' + S: 1}; m.tube([c - d * .02, c + d * .02, c + d * .055, c + d * .092], [(.024, .018), (.032, .016), (.041, .016), (.039, .0125)], gl, hw, seg=18, sub=4, power=2.4)
            crl = o.get('curl' + S, .35)
            for i, (px, ln) in enumerate(((.029, .064), (.010, .072), (-.010, .068), (-.028, .053))):
                p = c + d * .088 + V((px, 0, 0)); P = [p]; an = 0; inw = V((0, -y, 0))
                for q in range(3): an += crl * (.75 + .25 * q); P.append(P[-1] + (d * math.cos(an) + inw * math.sin(an)) * ln / 3 * (1.15 - .12 * q))
                m.tube(P, [.0098, .0096, .0088, .0066], gl, hw, seg=10, sub=3)
            p = c + d * .03 + V((.028, 0, 0)); m.tube([p, p + d * .028 + V((.022, -y * .012, 0)), p + d * .058 + V((.024, -y * .03, 0))], [.0125, .0112, .0078], gl, hw, seg=10, sub=3)
            # leg and boot
            a, b, c = J['th' + S], J['sh' + S], J['ft' + S]
            lw = lambda t, th, p, S=S, b=b: (lambda k: {'sh' + S: k, 'th' + S: 1 - k})(float(sm(.06, -.06, p[2] - b.z)))
            m.tube([a + V((0, 0, .02)), a - V((0, 0, .16)), b, b - V((.008, 0, .16)), c + V((-.004, 0, .035))], [(.083, .08), (.076, .07), (.058, .055), (.058, .054), (.055, .052)], trou, lw, seg=22, sub=5, wave=lambda t, th: 1 + .03 * math.sin(t * 40 + th) * sm(.6, .95, t))
            f = {'ft' + S: 1}
            m.tube([c + V((-.045, 0, -.022)), c + V((0, 0, -.018)), c + V((.075, y * .004, -.036)), c + V((.14, y * .008, -.047)), c + V((.185, y * .008, -.052))], [(.026, .028), (.036, .037), (.026, .041), (.018, .043), (.007, .022)], boot, f, seg=18, sub=4, front=(0, 0, 1))
            m.tube([c + V((-.01, 0, -.03)), c + V((-.004, 0, .05))], [(.042, .036), (.042, .038)], boot, f, seg=16)
            m.box(c + V((-.035, 0, -.062)), (.05, .056, .022), boot, f)

    def hat(s, o):
        m, H = s.m, {'head': 1}; k = o.get('hat')
        if not k: return
        ht = mat('hat ' + s.name, o['hatc'], .8 if k == 'deer' else .42, bump=.10, scale=700, vary=.08, sheen=.25)
        band = mat('band ' + s.name, o.get('band', '#0c0b0a'), .4); c = s.hd + V((-.006, 0, .052)); tl = ry(-.10)
        R = tl.to_matrix()
        if k in ('bowler', 'top', 'soft'):
            hh = {'bowler': .108, 'top': .165, 'soft': .1}[k]; A, Bb = .112, .094
            n = 14
            if k == 'top': pr = [(A + .042, .010), (A + .044, .014), (A + .036, .006), (A + .004, .000), (A, .012), (A - .004, hh * .5), (A + .002, hh * .96), (A - .004, hh), (.001, hh + .002)]
            else: pr = [(A + .036, .018), (A + .038, .021), (A + .033, .012), (A + .018, .002), (A + .002, .0), (A, .010)] + [(A * math.cos(t) ** .72 + .0005, .012 + (hh - .012) * math.sin(t) ** .85) for t in np.linspace(.12, math.pi / 2, n)]
            P = [(r, z) for r, z in pr]; m2 = len(m.v); m.lathe(P, ht, c, H, seg=48, rot=R)
            m.v[m2:] = [(p[0], (p[1]) * Bb / A, p[2]) for p in m.v[m2:]]
            m2 = len(m.v); m.lathe([(A + .0025, .006), (A + .003, .036)], band, c, H, seg=48, rot=R); m.v[m2:] = [(p[0], p[1] * Bb / A, p[2]) for p in m.v[m2:]]
        if k == 'helmet':
            m2 = len(m.v); m.lathe([(.152, -.012), (.154, -.008), (.12, .006)] + [(.118 * math.cos(t) ** .7 + .001, .006 + .16 * math.sin(t)) for t in np.linspace(.05, 1.57, 14)], ht, c, H, seg=48, rot=R); m.v[m2:] = [(p[0], p[1] * .86, p[2]) for p in m.v[m2:]]
            m.ball(c + V((.112, 0, .07)), (.006, .02, .024), mat('silver', '#c9ced0', .25, 1), H)
        if k == 'deer':
            A = .114; m2 = len(m.v)
            m.lathe([(A - .004, -.022), (A + .001, -.02)] + [(A * math.cos(t) ** .62 + .0005, -.02 + .112 * math.sin(t) ** .9) for t in np.linspace(.02, 1.57, 14)], ht, c, H, seg=48, rot=R); m.v[m2:] = [(p[0], p[1] * .86, p[2]) for p in m.v[m2:]]
            for sg in (1, -1):  # peaks before and behind
                a = np.linspace(-1.05, 1.05, 22); r = np.linspace(0, 1, 7); P = np.zeros((14, 22, 3))
                for i in range(7):
                    for j, t in enumerate(a):
                        q = .070 * math.cos(t / 1.05 * 1.5) ** .5 * r[i] if abs(t) < 1.05 else 0
                        x = (A - .003 + q) * math.cos(t) * sg; y = (A - .003 + q) * math.sin(t) * .86; z = -.017 - .30 * q * (1 + q * 4) - .012 * abs(t) * r[i]
                        for ii, dz in ((i, .004), (13 - i, -.002)): P[ii, j] = tl @ V((x, y, z + dz)) + c
                m.grid(P, ht, H, wrap=False)
            for y in (1, -1):  # ear flaps tied over the crown
                P = [tl @ V((.005, y * .097, -.014)) + c, tl @ V((.0, y * .0925, .032)) + c, tl @ V((-.0, y * .066, .073)) + c, tl @ V((0, y * .02, .092)) + c]
                m.tube(P, [(.052, .006), (.05, .007), (.036, .007), (.012, .005)], ht, H, seg=16, sub=5)
                m.ball(tl @ V((0, y * .017, .098)) + c, (.007, .017, .009), mat('ribbon', '#5e1522', .5), H, rot=rx(y * .3).to_matrix())
            m.ball(tl @ V((0, 0, .096)) + c, .007, mat('ribbon', '#5e1522', .5), H)

    # ---- pose for one frame
    def pose(s, f, x, y, yaw, feet=None, lean=0, twist=0, tip=0, head=(0, 0, 0), hands=None, look=(0, 0), brow=(0, 0), lid=0, mouth=0, sit=None, drop=0, ground=0, swing=0, sway=0, smile=0, mo=None, arms=None, hold=''):
        """mo = a mocap.Move for hips, chest and feet; arms = {'L': [(Arms, weight), ...]} recorded arms over the hands given; hold = hands that carry something level.
        head = (turn, nod, tilt); hands = {'L': (x, y, z) from the chest, or None}; lean forward; sit = seat height."""
        J = s.J; K = {}; up = V((0, 0, 1)); i_ = mo.i(f) if mo else 0
        if mo: yaw = float(mo.yaw[i_])
        Rz = rz(yaw); w = lambda v: Rz @ V(v)
        base = V((x, y, ground)); pz = s.hip - .012 - drop if sit is None else sit
        fpos = {}
        for i, S in enumerate(('R', 'L')):
            if feet: p, lift, pit, fy, _ = feet[S]; p = V(p)
            else: p = base + w((.02 if S == 'L' else -.02, (.09 if S == 'L' else -.09) * s.w, 0)) if sit is None else base + w((.42, (.1 if S == 'L' else -.1), 0)); lift, pit, fy = 0, 0, yaw + (.18 if S == 'L' else -.18)
            fr = rz(fy) @ ry(pit); an = p + V((0, 0, .05 * s.h + lift))
            tz = s.ank; an = p + V((0, 0, lift)) + rz(fy) @ (V((.12, 0, .02)) + ry(pit) @ V((-.12, 0, tz - .02))) if pit > 0 else p + V((0, 0, lift)) + rz(fy) @ (V((-.045, 0, 0)) + ry(pit) @ V((.045, 0, tz)))
            fpos[S] = (an, fr)
        hp = base + V((0, 0, pz)) + w((0, sway, 0))
        if sit is None:  # keep both legs in reach
            for S in 'LR':
                h0 = hp + w(J['th' + S] - J['pelvis']); q = fpos[S][0]; lm = (s.lt + s.ls) * .994
                hz = (V((h0.x, h0.y, 0)) - V((q.x, q.y, 0))).length
                hp.z = min(hp.z, q.z + math.sqrt(max(lm * lm - hz * hz, .1)))
        Rp = Rz @ rz(swing) @ rx(sway * .9); Rc = Rz @ rz(twist - swing * 1.1) @ ry(lean) @ rx(tip - sway * .5)
        if mo and sit is None:
            hp = mo.hp[i_].copy(); Rp = mo.Rp[i_]; fpos = {S: mo.feet[S][i_] for S in 'LR'}; Rc = Rz @ rz(twist) @ ry(lean) @ rx(tip) @ Rz.inverted() @ mo.Rc[i_]
        elif mo:  # seated: the recording moves the back, softly
            Rc = Rc @ slp(Q(), Rz.inverted() @ mo.Rp[i_].inverted() @ mo.Rc[i_] @ Rz, .6)
        K['pelvis'] = (hp, Rp)
        cp = hp + Rp @ (J['chest'] - J['pelvis']); K['chest'] = (cp, Rc)
        T = lambda p: cp + Rc @ (V(p) - J['chest'])
        if mo: head = [head[j] + float(mo.hd[i_][q]) * .8 for j, q in ((0, 0), (1, 1), (2, 2))]
        Rh = Rz @ rz(twist * .8 + head[0]) @ ry(lean * .35 + head[1]) @ rx(head[2]); np_ = T(J['neck']); Rn = slp(Rc, Rh, .5)
        K['neck'] = (np_, Rn); hh = np_ + Rn @ (J['head'] - J['neck']); K['head'] = (hh, Rh)
        hd = lambda p: hh + Rh @ (V(p) - J['head'])
        a = max(0, mouth); K['jaw'] = (hd(J['jaw'] + V((-.002 * a, 0, -.0085 * a))), Rh)
        K['mouth'] = (hd(J['mouth'] + V((0, 0, -.004 * a))), Rh, (1, 1 - .15 * a, .18 + .95 * a))
        gz = Q((0, 0, 1), look[0]) @ Q((0, 1, 0), look[1])
        for S, sg in (('L', 1), ('R', -1)):
            K['eye' + S] = (hd(J['eye' + S]), Rh @ gz); K['lid' + S] = (hd(J['lid' + S]), Rh @ ry(np.clip(lid + look[1] * .7, -.12, 1.05)))
            K['brow' + S] = (hd(J['brow' + S] + V((0, 0, .007 * brow[0]))), Rh @ rx(sg * .22 * brow[1]))
        # legs
        ph = {}
        for S, sg in (('L', 1), ('R', -1)):
            a0 = hp + Rp @ (J['th' + S] - J['pelvis']); an, fr = fpos[S]; pole = fr @ V((1, sg * .12, .0)) if sit is None else w((.3, sg * .1, 1))
            kn, an = ik(a0, an, s.lt, s.ls, pole); K['th' + S] = (a0, limb(kn - a0, pole, s.dir['th' + S], V((1, 0, 0)))); K['sh' + S] = (kn, limb(an - kn, pole if sit is None else w((1, 0, .3)), s.dir['sh' + S], V((1, 0, 0)))); K['ft' + S] = (an, fr)
            iv = Rp.inverted(); t = iv @ (kn - a0); u = iv @ (an - a0); ph[S] = (math.atan2(t.x, -t.z), math.atan2(u.x, -u.z))
        for S in 'LR':
            fa = max(ph[S][0], ph[S][1], .0) * .95; ba = min(ph[S][1], ph[S][0], 0) * .9
            if sit is not None: fa, ba = 1.3, .25
            m0 = s.mem.get(S, (fa, ba, 0, 0)); vf = m0[2] * .55 + (fa - m0[0]) * .42; vb = m0[3] * .55 + (ba - m0[1]) * .42
            fa2 = max(m0[0] + vf, fa); ba2 = min(m0[1] + vb, ba); s.mem[S] = (fa2, ba2, vf, vb)
            K['skF' + S] = (hp + Rp @ (J['skF' + S] - J['pelvis']), Rp @ ry(-fa2)); K['skB' + S] = (hp + Rp @ (J['skB' + S] - J['pelvis']), Rp @ ry(-ba2))
        # arms
        for S, sg in (('L', 1), ('R', -1)):
            a0 = T(J['ua' + S] + V((0, -sg * .012, -.004))); tg = (hands or {}).get(S); rot = None; pole = Rc @ V((-1, sg * (.26 if sit is None else .10), -.25))
            if tg is None: tg = (.03, sg * (s.sw + .075), s.sh - .5 * s.h)
            if len(tg) > 3: rot = tg[3:]
            t = cp + Rc @ (V(tg[:3]) - J['chest']); RwM = None; wm = 0
            if mo and S in hold: t = mo.calm[i_] + Rz @ (V(tg[:3]) - V((J['pelvis'].x, 0, s.hip)))
            for A, w_ in (arms or {}).get(S, []) if arms is not None else ([(mo.arms, 1)] if mo and (hands or {}).get(S) is None else []):
                if w_ <= 0: continue
                a0 = a0 + Rc @ V(A.up[S][i_]) * (.7 * w_ * s.sh / 1.42); tm = a0 + Rc @ (V(A.u[S][i_]) * s.la + V(A.f[S][i_]) * s.lf); pm = Rc @ V(A.pole[S][i_])
                b = Rc.inverted() @ (tm - cp) + J['chest']; near = float(sm(s.waist + .30, s.waist + .05, b.z) * sm(.38, .12, abs(b.x))); b.y += sg * near * max(0, s.sw + .085 - sg * b.y); tm = cp + Rc @ (b - J['chest'])
                rm = (Rc.to_matrix() @ frame3(V(A.hd[S][i_]), V(A.hp[S][i_])) @ frame3(*s.fd[S]).transposed()).to_quaternion(); t = t.lerp(tm, w_); pole = pole.normalized().lerp(pm, w_); RwM = rm if RwM is None else slp(RwM, rm, w_, s.mem, (S, id(A))); wm = w_ if w_ >= wm else wm
            el, wr = ik(a0, t, s.la, s.lf, pole); u_ = (wr - a0).normalized(); pole = pole - u_ * pole.dot(u_); a_ = V((0, .2 * sg, -1)).normalized(); r0 = V((-1, 0, 0))
            K['ua' + S] = (a0, limb(el - a0, pole, s.dir['ua' + S], s.pol['a' + S])); K['fa' + S] = (el, limb(wr - el, pole, s.dir['fa' + S], s.pol['a' + S])); Rf = limb(wr - el, pole, a_, r0)
            Rw = Rf if rot is None else Rf @ Q(a_, rot[0] * sg) @ Q((1, 0, 0), (rot[1] if len(rot) > 1 else 0) * sg) @ Q((0, 1, 0), rot[2] if len(rot) > 2 else 0)
            Rn_ = Rw @ s.C[S].to_quaternion()
            if RwM is not None: Rn_ = slp(Rn_, RwM, wm * .75, s.mem, 'w' + S)  # wrists in the recordings are a little loose
            K['hand' + S] = (wr, Rn_); s.hand[S][f] = (wr + K['hand' + S][1] @ s.grip[S], Rw)
        s.fr.append(f)
        for b in s.keys:
            k = K[b]; q = k[1] if isinstance(k[1], Q) else k[1].to_quaternion()
            if s.keys[b] and s.keys[b][-1][1].dot(q) < 0: q = -q
            s.keys[b].append((k[0] - J[b], q, k[2] if len(k) > 2 else (1, 1, 1)))
        s.K = K
        return K

    def bake(s):
        for b, k in s.keys.items():
            p = f'pose.bones["{b}"].'
            bulk(s.arm, p + 'location', s.fr, [x[0] for x in k]); bulk(s.arm, p + 'rotation_quaternion', s.fr, [tuple(x[1]) for x in k])
            if b == 'mouth': bulk(s.arm, p + 'scale', s.fr, [x[2] for x in k])


def limb(d, pole, d0, p0):
    return (frame3(d, pole) @ frame3(d0, p0).transposed()).to_quaternion()


def pin(ob):
    """Fix the patterns of a bending mesh to its surface, so that cloth and hide do not swim as it moves."""
    me = ob.data; c = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', c); me.attributes.new('rest', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', c)
    for i, m in enumerate(me.materials):
        if not m or not m.node_tree or m.name.endswith(' pin'): continue
        n = m.name + ' pin'; q = MATS.get(n)
        if not q:
            q = m.copy(); q.name = n; q.use_fake_user = True; MATS[n] = q; nd, l = q.node_tree.nodes, q.node_tree.links; at = nd.new('ShaderNodeAttribute'); at.attribute_name = 'rest'
            for k in list(l):
                if k.from_node.type == 'TEX_COORD' and k.from_socket.name == 'Object': t = k.to_socket; l.new(at.outputs['Vector'], t)
        me.materials[i] = q


def follow(ob, frames, mats):
    """Key an object to a list of matrices."""
    ob.rotation_mode = 'QUATERNION'; L, R = [], []
    for m in mats:
        q = m.to_quaternion()
        if R and R[-1].dot(q) < 0: q = -q
        L.append(m.to_translation()); R.append(q)
    bulk(ob, 'location', frames, L); bulk(ob, 'rotation_quaternion', frames, [tuple(q) for q in R])


def blink(f, times):
    r = 0
    for t in times:
        d = f - t
        if 0 <= d < 7: r = max(r, [.35, .9, 1, .85, .5, .25, .08][int(d)])
    return r * .98


MOUTH = {}  # by a line's first and last frame: how far the mouth is open, frame by frame, from the recorded voice (voices.py)


def talk(f, spans, seed=0):
    """Mouth opening while a line is spoken."""
    for a, b in spans:
        m = MOUTH.get((a, b), ())
        if a <= f < a + len(m) - 1:
            i = int(f - a); w = f - a - i; return m[i] * (1 - w) + m[i + 1] * w
    return 0


# ---------------------------------------------------------------- who they are, after js/figures.js
PEOPLE = dict(
    hol=dict(h=1.03, w=.94, skin='#e0b795', coat='#a08355', trim='#8c7148', cloth='tweed', trousers='#4a4636', hair='#2b1813', eye='#7d929a', long=.52, flare=.05, cape=1, nose=1.18, hook=1, gaunt=1, jaw=1.1, fw=.93, hat='deer', hatc='#a08355', tie='#6c1a28', brow=1, stubble=.15, lip='#ba7f66', lapel=0, buttons=3, vee=1.36),
    wat=dict(h=.985, w=1.07, skin='#dfae8a', coat='#3a5a78', trim='#2b4660', trousers='#26323a', hair='#6b3a1c', eye='#5c6b46', long=.4, flare=.035, belly=.02, nose=.88, jaw=.7, fw=1.05, hat='bowler', hatc='#1b2522', tie='#8a2433', tache=1.2, brow=.95, double=1),
    hob=dict(h=.99, w=.95, skin='#dab091', coat='#1b2421', trim='#0c1210', trousers='#1a2320', hair='#cfd3c6', eye='#6d7f84', long=.16, flare=0, nose=1.05, jaw=.9, gaunt=.8, bald=1, hairline=.62, side=1, brow=1.35, bow=1, tie='#efefe4', waistcoat='#d9ddcb', glove='#e8e8dc', old=1, vee=1.2, buttons=0, curlL=.75, curlR=1.05),
    les=dict(h=.955, w=1.0, skin='#cfa67e', coat='#75634c', trim='#5c4d3a', trousers='#2c2a26', hair='#33261c', eye='#4a3c2c', long=.36, flare=.03, nose=.95, hook=.3, jaw=1, fw=.95, gaunt=.5, hat='bowler', hatc='#4a3a2c', band='#1c140d', tie='#33262a', tache=.85, brow=1),
    con=dict(h=1.03, w=1.08, skin='#dfae8a', coat='#1f3350', trim='#142339', trousers='#142339', hair='#8a4a22', long=.24, flare=.01, nose=1, hat='helmet', hatc='#14231f', tie='#142339', tache=1, brass=1, lapel=0, vee=1.42, buttons=5),
    cab=dict(h=1.0, w=1.1, skin='#cf9a78', coat='#2c2f2c', trim='#1c1f1c', trousers='#1d1d1a', hair='#7a746a', long=.4, flare=.04, belly=.03, cape=1, nose=1.1, hat='top', hatc='#171a18', side=1, tie='#5e1522', lapel=0, vee=1.4))
