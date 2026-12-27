"""Places and things for the opening film: streets, study, clock, hansom cab and horse."""
import bpy, math, random
import numpy as np
from mathutils import Vector as V, Matrix as M, Quaternion as Q, noise
from kit import *


# ---------------------------------------------------------------- special surfaces
def surface(name, make):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links; b = next(x for x in n if x.type == 'BSDF_PRINCIPLED')
    make(n, l, b); MATS[name] = m; return m


def ramp(n, l, src, lo, hi, a, b):
    r = n.new('ShaderNodeMapRange'); r.inputs[1].default_value, r.inputs[2].default_value, r.inputs[3].default_value, r.inputs[4].default_value = lo, hi, a, b
    l.new(src, r.inputs[0]); return r.outputs[0]


def mixc(n, l, fac, a, b, mode='MIX'):
    x = n.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = mode; c = [i for i in x.inputs if i.type == 'RGBA']
    if isinstance(fac, (int, float)): x.inputs[0].default_value = fac
    else: l.new(fac, x.inputs[0])
    for i, v in zip(c, (a, b)):
        if isinstance(v, tuple): i.default_value = (*v[:3], 1)
        else: l.new(v, i)
    return next(o for o in x.outputs if o.type == 'RGBA')


def brick(name, col, mortar='#2c2622', wet=.55):
    def f(n, l, b):
        t = n.new('ShaderNodeTexCoord'); s = n.new('ShaderNodeSeparateXYZ'); l.new(t.outputs['Object'], s.inputs[0])
        c = n.new('ShaderNodeCombineXYZ'); ad = n.new('ShaderNodeMath'); l.new(s.outputs[0], ad.inputs[0]); l.new(s.outputs[1], ad.inputs[1]); l.new(ad.outputs[0], c.inputs[0]); l.new(s.outputs[2], c.inputs[1])
        k = n.new('ShaderNodeTexBrick'); k.inputs['Scale'].default_value = 1; k.inputs['Brick Width'].default_value = .235; k.inputs['Row Height'].default_value = .078; k.inputs['Mortar Size'].default_value = .006; k.inputs['Mortar Smooth'].default_value = .3; k.inputs['Bias'].default_value = -.2
        a = hexc(col); k.inputs['Color1'].default_value = (*a, 1); k.inputs['Color2'].default_value = (*[x * .55 for x in a], 1); k.inputs['Mortar'].default_value = (*hexc(mortar), 1); l.new(c.outputs[0], k.inputs[0])
        z = n.new('ShaderNodeTexNoise'); z.inputs['Scale'].default_value = .9; z.inputs['Detail'].default_value = 5; l.new(t.outputs['Object'], z.inputs['Vector'])
        l.new(mixc(n, l, 1, k.outputs[0], ramp(n, l, z.outputs[0], .3, .7, .55, 1.15), 'MULTIPLY'), b.inputs['Base Color'])
        b.inputs['Roughness'].default_value = wet
        p = n.new('ShaderNodeBump'); p.inputs['Strength'].default_value = .7; p.inputs['Distance'].default_value = .01; p.invert = True; l.new(k.outputs['Fac'], p.inputs['Height']); l.new(p.outputs[0], b.inputs['Normal'])
    return surface(name, f)


def cobbles(wet=1.0):
    def f(n, l, b):
        t = n.new('ShaderNodeTexCoord'); mp = n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, 1); l.new(t.outputs['Object'], mp.inputs[0])
        k = n.new('ShaderNodeTexBrick'); k.inputs['Scale'].default_value = 1; k.inputs['Brick Width'].default_value = .19; k.inputs['Row Height'].default_value = .125; k.inputs['Mortar Size'].default_value = .014; k.inputs['Mortar Smooth'].default_value = 1
        w = n.new('ShaderNodeTexNoise'); w.inputs['Scale'].default_value = 2.5; l.new(t.outputs['Object'], w.inputs['Vector'])
        ad = n.new('ShaderNodeVectorMath'); ad.operation = 'MULTIPLY_ADD'; l.new(w.outputs[1], ad.inputs[0]); ad.inputs[1].default_value = (.05, .05, 0); l.new(mp.outputs[0], ad.inputs[2]); l.new(ad.outputs[0], k.inputs[0])
        k.inputs['Color1'].default_value = (.040, .046, .044, 1); k.inputs['Color2'].default_value = (.022, .026, .026, 1); k.inputs['Mortar'].default_value = (.007, .008, .008, 1); l.new(k.outputs[0], b.inputs['Base Color'])
        z = n.new('ShaderNodeTexNoise'); z.inputs['Scale'].default_value = .55; z.inputs['Detail'].default_value = 4; l.new(t.outputs['Object'], z.inputs['Vector'])
        pud = ramp(n, l, z.outputs[0], .46, .58, 0, 1)
        l.new(ramp(n, l, pud, 0, 1, .34, .06), b.inputs['Roughness'])
        fi = n.new('ShaderNodeTexNoise'); fi.inputs['Scale'].default_value = 30; l.new(t.outputs['Object'], fi.inputs['Vector'])
        p = n.new('ShaderNodeBump'); p.inputs['Distance'].default_value = .02; p.invert = True; l.new(k.outputs['Fac'], p.inputs['Height']); l.new(ramp(n, l, pud, 0, 1, .8, .10), p.inputs['Strength'])
        p2 = n.new('ShaderNodeBump'); p2.inputs['Distance'].default_value = .004; l.new(fi.outputs[0], p2.inputs['Height']); l.new(p.outputs[0], p2.inputs['Normal']); l.new(ramp(n, l, pud, 0, 1, .5, .08), p2.inputs['Strength']); l.new(p2.outputs[0], b.inputs['Normal'])
    return surface('cobbles', f)


def flags():
    def f(n, l, b):
        t = n.new('ShaderNodeTexCoord'); k = n.new('ShaderNodeTexBrick'); k.inputs['Scale'].default_value = 1; k.inputs['Brick Width'].default_value = .95; k.inputs['Row Height'].default_value = .62; k.inputs['Mortar Size'].default_value = .009; l.new(t.outputs['Object'], k.inputs[0])
        k.inputs['Color1'].default_value = (.085, .09, .08, 1); k.inputs['Color2'].default_value = (.055, .06, .055, 1); k.inputs['Mortar'].default_value = (.012, .013, .012, 1)
        z = n.new('ShaderNodeTexNoise'); z.inputs['Scale'].default_value = 1.1; z.inputs['Detail'].default_value = 5; l.new(t.outputs['Object'], z.inputs['Vector'])
        l.new(mixc(n, l, 1, k.outputs[0], ramp(n, l, z.outputs[0], .3, .7, .6, 1.2), 'MULTIPLY'), b.inputs['Base Color']); l.new(ramp(n, l, z.outputs[0], .42, .6, .42, .1), b.inputs['Roughness'])
        p = n.new('ShaderNodeBump'); p.inputs['Strength'].default_value = .5; p.inputs['Distance'].default_value = .01; p.invert = True; l.new(k.outputs['Fac'], p.inputs['Height']); l.new(p.outputs[0], b.inputs['Normal'])
    return surface('flags', f)


def wood(name, col, rough=.35, scale=(1, 9, 9), coat=.3):
    def f(n, l, b):
        t = n.new('ShaderNodeTexCoord'); mp = n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = scale; l.new(t.outputs['Object'], mp.inputs[0])
        z = n.new('ShaderNodeTexNoise'); z.inputs['Scale'].default_value = 3; z.inputs['Detail'].default_value = 6; z.inputs['Distortion'].default_value = 1.2; l.new(mp.outputs[0], z.inputs['Vector'])
        a = hexc(col); l.new(mixc(n, l, ramp(n, l, z.outputs[0], .35, .65, 0, 1), tuple(x * .35 for x in a), a), b.inputs['Base Color'])
        b.inputs['Roughness'].default_value = rough; b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .15
    return surface(name, f)


def damask(name, a, c):
    """Papered wall: a quiet repeating figure."""
    def f(n, l, b):
        t = n.new('ShaderNodeTexCoord'); s = n.new('ShaderNodeSeparateXYZ'); l.new(t.outputs['Object'], s.inputs[0])
        def mth(op, x, y=None):
            q = n.new('ShaderNodeMath'); q.operation = op
            for i, v in enumerate((x, y)):
                if v is None: continue
                if isinstance(v, (int, float)): q.inputs[i].default_value = v
                else: l.new(v, q.inputs[i])
            return q.outputs[0]
        h = mth('ADD', s.outputs[0], s.outputs[1]); u = mth('SINE', mth('MULTIPLY', h, TAU / .34)); v = mth('SINE', mth('MULTIPLY', s.outputs[2], TAU / .5)); v2 = mth('COSINE', mth('MULTIPLY', s.outputs[2], TAU / .25))
        g = mth('ADD', mth('MULTIPLY', u, v), mth('MULTIPLY', mth('ABSOLUTE', u), mth('MULTIPLY', v2, .5)))
        fac = ramp(n, l, g, .28, .36, 0, 1)
        l.new(mixc(n, l, fac, hexc(a), hexc(c)), b.inputs['Base Color']); l.new(ramp(n, l, fac, 0, 1, .75, .5), b.inputs['Roughness'])
    return surface(name, f)


def glow(name, col, power):
    def f(n, l, b):
        c = hexc(col); b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Emission Color'].default_value = (*c, 1); b.inputs['Emission Strength'].default_value = power
    return surface(name, f)


def glass(name='pane', col=(.006, .012, .012), rough=.06):
    def f(n, l, b): b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Coat Weight'].default_value = 1
    return surface(name, f)


def light(kind, loc, power, col, size=.1, rot=None, spot=None, shadow=True, parent=None):
    d = bpy.data.lights.new('light', kind); d.energy = power; d.color = hexc(col) if isinstance(col, str) else col
    if kind in ('POINT', 'SPOT'): d.shadow_soft_size = size
    if kind == 'AREA': d.size = size
    if kind == 'SPOT': d.spot_size = spot or 1; d.spot_blend = .6
    if kind == 'SUN': d.angle = size
    d.use_shadow = shadow
    o = bpy.data.objects.new('light', d); bpy.context.scene.collection.objects.link(o); o.location = loc
    if rot is not None: o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = rot if isinstance(rot, Q) else (V(rot) - V(loc)).to_track_quat('-Z', 'Y')
    if parent: o.parent = parent
    return o


# ---------------------------------------------------------------- streets (front of the houses at y=0, the road towards -y)
def facade(me, x0, x1, wall, holes, h, trim, y=0):
    """A wall with real openings."""
    xs = sorted({x0, x1, *[a for q in holes for a in (q[0], q[1])]}); zs = sorted({0, h, *[a for q in holes for a in (q[2], q[3])]})
    for a, b in zip(xs, xs[1:]):
        for c, d in zip(zs, zs[1:]):
            if any(q[0] <= a and b <= q[1] and q[2] <= c and d <= q[3] for q in holes): continue
            me.add([(a, y, c), (b, y, c), (b, y, d), (a, y, d)], [(0, 1, 2, 3)], wall, flat=True)
    for a, b, c, d, *_ in holes:
        for p in ([(a, y, c), (a, y + .22, c), (a, y + .22, d), (a, y, d)], [(b, y, c), (b, y, d), (b, y + .22, d), (b, y + .22, c)], [(a, y, d), (a, y + .22, d), (b, y + .22, d), (b, y, d)], [(a, y, c), (b, y, c), (b, y + .22, c), (a, y + .22, c)]):
            me.add(p, [(0, 1, 2, 3)], trim, flat=True)


def window(me, a, b, c, d, trim, lit=0, y=0, curtain='#6a1822', bars=(1, 1)):
    fr = mat('sash', '#cfcfbd', .45); w, h = b - a, d - c; cx, cz = (a + b) / 2, (c + d) / 2; yy = y + .15
    for z in (c + .025, d - .025): me.box((cx, yy, z), (w, .05, .05), fr)
    for x in (a + .025, b - .025): me.box((x, yy, cz), (.05, .05, h), fr)
    me.box((cx, yy - .02, cz), (w, .06, .045), fr)
    for i in range(bars[0]): me.box((a + w * (i + 1) / (bars[0] + 1), yy, cz), (.028, .035, h), fr)
    for zc in (c + h * .25, c + h * .75):
        for i in range(bars[1] - 1 if bars[1] > 1 else 0): me.box((cx, yy, zc), (w, .035, .025), fr)
    me.box((cx, y - .05, c - .04), (w + .24, .16, .075), trim, bev=.01)
    if lit:
        g = mat('room glow %.2f' % lit, (1.0, .62, .25), 1, emit=lit, vcol=True)
        Z = np.linspace(c, d, 6); X = np.linspace(a, b, 8); P = np.array([[(x, y + .75, z) for x in X] for z in Z]); C = np.array([[(lambda k: (k, k * .92, k * .8))(.35 + .75 * math.exp(-((x - cx) / (w * .4)) ** 2 - ((z - c - h * .35) / (h * .5)) ** 2)) for x in X] for z in Z])
        me.grid(P, g, None, C, wrap=False)
        cu = mat('curtain ' + curtain, curtain, .9, sheen=.3, emit=.05 * lit)
        for s, xx in ((1, a), (-1, b)):
            n = 26; P = np.zeros((9, n, 3))
            for i, z in enumerate(np.linspace(c, d, 9)):
                t = (z - c) / h; wd = w * (lerp(.15, .47, sm(.30, 1, t) ** 1.5) if t > .3 else lerp(.24, .15, sm(0, .3, t)))
                for j in range(n): P[i, j] = (xx + s * wd * j / (n - 1), y + .3 + .03 * math.sin(j * 1.5), z)
            me.grid(P, cu, None, wrap=False)
    else: me.box((cx, yy + .03, cz), (w, .01, h), glass())


def railing(me, a, b, y, z=0, h=1.05):
    ir = mat('iron', '#0b0e0d', .35, .3); n = int((b - a) / .13)
    for zz in (z + .12, z + h - .12): me.box(((a + b) / 2, y, zz), (b - a, .025, .03), ir)
    for i in range(n + 1):
        x = a + (b - a) * i / n; me.box((x, y, z + h / 2), (.016, .016, h), ir); me.lathe([(.001, h + .07), (.016, h + .025), (.001, h - .01)], ir, (x, y, z), seg=6)


def door(me, x, z, col, trim, num=None, w=1.05, h=2.25, y=0, fan=3.0, split=None):
    """Panelled door in its case. Returns the leaf as a separate object, hinged on its left."""
    st = trim
    for s in (-1, 1): me.box((x + s * (w / 2 + .14), y - .06, z + h / 2 + .2), (.2, .2, h + .42), st, bev=.015); me.box((x + s * (w / 2 + .14), y - .09, z + .12), (.26, .27, .24), st, bev=.015); me.box((x + s * (w / 2 + .14), y - .15, z + h + .5), (.2, .34, .3), st, bev=.03)
    me.box((x, y - .16, z + h + .72), (w + .95, .5, .13), st, bev=.02); me.box((x, y - .1, z + h + .6), (w + .7, .34, .12), st, bev=.02)
    me.box((x, y + .1, z + h + .02), (w, .12, .07), st)
    me.box((x, y + .19, z + h + .22), (w, .02, .34), glow('fanlight', '#f0b860', fan))
    if num:
        cu = bpy.data.curves.new('num', 'FONT'); cu.body = num; cu.size = .24; cu.align_x = 'CENTER'; cu.extrude = .004; t = bpy.data.objects.new('num', cu); bpy.context.scene.collection.objects.link(t)
        t.location = (x, y + .165, z + h + .13); t.rotation_euler = (math.pi / 2, 0, 0); cu.materials.append(mat('ink', '#0b0f0d', .5))
        try: cu.font = bpy.data.fonts.load('/System/Library/Fonts/Supplemental/Baskerville.ttc')
        except Exception: pass
    L = Mesh('door'); d = mat('door ' + col, col, .22, coat=.6); br = mat('brass', '#c0913c', .28, 1)
    L.box((w / 2, 0, h / 2), (w - .02, .05, h - .01), d, bev=.004)
    for cx in (.27, .73):
        for zc, hh in ((.25, .36), (.72, .42)):
            for sx, sz, dx, dz in ((0, .5, .36, .04), (0, -.5, .36, .04), (.5, 0, .04, 1), (-.5, 0, .04, 1)):
                ww = w * .34; H = h * hh; L.box((w * cx + sx * ww, -.03, h * zc + sz * H), (ww + .03 if dx > .1 else .035, .03, H + .03 if dz > .5 else .035), d, bev=.006)
    L.ball((w * .93, -.06, h * .37), .032, br); L.lathe([(.028, 0), (.05, .008), (.052, .02), (.03, .03)], br, (w / 2, -.035, h * .60), rot=rx(math.pi / 2)); L.box((w / 2, -.03, h * .47), (.24, .02, .05), br, bev=.004)
    ob = L.build(); ob.location = (x - w / 2, y + .12, z); return ob


def lamp(x, y, power=260, col='#ffc46b', parent=None, z=0, lit=True):
    m = Mesh('lamp'); ir = mat('iron', '#0b0e0d', .35, .3)
    m.lathe([(.17, 0), (.17, .1), (.12, .16), (.10, .55), (.075, .62), (.055, .8), (.045, 1.6), (.04, 2.7), (.06, 2.74), (.045, 2.8), (.035, 3.05)], ir, seg=16)
    m.tube([(-.36, 0, 2.86), (.36, 0, 2.86)], [.014, .014], ir, seg=8)
    a, b, z0, z1 = .10, .19, 3.08, 3.5
    for i in range(4):
        t = math.pi / 4 + i * math.pi / 2; u = t + math.pi / 2; p, q, r, s = [(k * math.cos(e), k * math.sin(e), zz) for k, e, zz in ((a, t, z0), (a, u, z0), (b, u, z1), (b, t, z1))]
        m.tube([p, s], [.011, .011], ir, seg=6); m.tube([s, r], [.012, .012], ir, seg=6); m.tube([p, q], [.012, .012], ir, seg=6)
    m.lathe([(b * 1.02, z1), (.12, z1 + .13), (.05, z1 + .2), (.05, z1 + .25), (.02, z1 + .29), (.001, z1 + .36)], ir, seg=4, rot=rz(math.pi / 4))
    if lit: m.ball((0, 0, 3.27), (.045, .045, .085), glow('mantle', '#ffcf80', 60))
    o = m.build(); o.location = (x, y, z)
    if parent: o.parent = parent
    if lit: light('POINT', (x, y - .02, z + 3.27), power, col, .06, parent=parent)
    return o


def ground(w=60, d=16, kerb=-3.2):
    m = Mesh('ground'); st = flags(); k = mat('kerb', '#5c6158', .3, bump=.3, scale=20)
    m.add([(-w, kerb, 0), (w, kerb, 0), (w, .3, 0), (-w, .3, 0)], [(0, 1, 2, 3)], st, flat=True)
    m.add([(-w, kerb - d, -.13), (w, kerb - d, -.13), (w, kerb, -.13), (-w, kerb, -.13)], [(0, 1, 2, 3)], cobbles(), flat=True)
    for i in range(int(2 * w / 1.2)): m.box((-w + 1.2 * i + .6, kerb - .07, -.06), (1.185, .16, .15), k, bev=.012)
    return m.build()


def houses(me, xs, y, seed, h=(8, 12), col='#1a2422', lit=.3):
    """Plain houses for the distance."""
    r = random.Random(seed); w = brick('far brick', col); dk = glass('far pane', (.01, .02, .02), .2); g = glow('far lit', '#c98a3c', .55)
    for a, b in zip(xs, xs[1:]):
        H = r.uniform(*h); me.box(((a + b) / 2, y + 3, H / 2), (b - a - .02, 6, H), w); me.box(((a + b) / 2, y - .1, H), (b - a, .4, .25), w)
        for i in range(r.randint(1, 3)):
            x = r.uniform(a + .5, b - .5); me.box((x, y + 2, H + .8), (.9, .6, 1.6), w)
            for q in (-.25, 0, .25): me.lathe([(.1, 0), (.08, .5), (.1, .52)], w, (x + q, y + 2, H + 1.6), seg=8)
        n = max(1, int((b - a) / 1.7))
        for f in range(int(H / 2.9)):
            for i in range(n):
                x = a + (b - a) * (i + .5) / n; me.box((x, y - .01, 1.9 + f * 2.9), (.85, .06, 1.6), g if r.random() < lit else dk); me.box((x, y - .05, 1.05 + f * 2.9), (1.1, .14, .1), mat('far sill', '#55594c', .7))


def terrace(style='harlow', lit=(), fan=3.0):
    """The house front: Harlow's (dark brick and pale stone) or 221B."""
    me = Mesh('house'); hr = style == 'harlow'
    wl = brick('brick ' + style, '#5a4636' if hr else '#6d3b2c'); tr = mat('stone ' + style, '#a9a892' if hr else '#b9b6a2', .6, bump=.4, scale=14, vary=.15); st = mat('stucco', '#a39f88', .55, bump=.35, scale=9, vary=.05)
    z0 = .42 if hr else .30; H = 11; X = (-7.2, 7.2); hs = []; Wn = [-5.6, -3.6, -1.6, 1.6, 3.6, 5.6] if hr else [-5.2, -2.6, 0, 2.6, 5.2]
    ws = []
    for x in ([-5.0, -2.7, 2.7, 5.0] if hr else [-4.6, -2.3, 2.6, 5.0]): ws.append((x - .62, x + .62, 1.15, 3.25))
    for zz, hh in ((4.75, 2.15), (8.05, 1.75)):
        for x in Wn + ([0] if hr else []): ws.append((x - .55, x + .55, zz, zz + hh))
    dw = 1.05; dh = 2.25; dr = (-dw / 2, dw / 2, z0, z0 + dh + .42)
    base = [q for q in ws if q[2] < 4]; upper = [q for q in ws if q[2] > 4]
    m2 = Mesh('up')
    facade(me, *X, st, base + [dr], 3.9, tr); n0 = len(me.v); facade(me, *X, wl, [(a, b, c - 3.9, d - 3.9) for a, b, c, d in upper], H - 3.9, tr); me.v[n0:] = [(x, y, z + 3.9) for x, y, z in me.v[n0:]]
    for i in range(1, 8): me.box((0, -.002, i * .5 - .1), (14.4, .02, .022), mat('joint', '#4b4a3e', .8)) if not any(True for _ in ()) and False else None
    me.box((0, -.10, 3.95), (14.4, .3, .22), tr, bev=.03); me.box((0, -.04, .3), (14.4, .14, .6), tr, bev=.02); me.box((0, -.2, H), (14.6, .6, .35), tr, bev=.05)
    for x in np.arange(-7, 7.01, .4): me.box((x, -.28, H - .24), (.13, .3, .14), tr)
    for i, q in enumerate(ws):
        k = next((v for j, v in lit if j == i), 0); window(me, *q, tr, lit=k)
        me.box(((q[0] + q[1]) / 2, -.04, q[3] + .12), (q[1] - q[0] + .3, .12, .2), tr, bev=.02)
        if 4 < q[2] < 6: railing(me, q[0] - .1, q[1] + .1, -.28, q[2] - .02, .5)
    # steps and area railings
    n = 3 if hr else 2
    for i in range(n): me.box((0, -.28 - .15 * (n - i) + .15, z0 * (i + .5) / n), (2.1, .3 * (n - i) + .3, z0 / n), tr, bev=.012)
    me.box((0, .3, z0 - .03), (dw + .1, 1.0, .06), tr)
    for s in (-1, 1): railing(me, *(sorted((s * 1.15, s * 7.1))), -.95)
    # dark hall behind the door
    dk = mat('hall dark', '#15100b', .9); hw = mat('hall wall', '#3d2a1a', .9)
    me.add([(-1.2, 2.6, z0), (1.2, 2.6, z0), (1.2, 2.6, 4), (-1.2, 2.6, 4)], [(0, 1, 2, 3)], hw, flat=True); me.box((0, 1.6, z0 - .05), (2.4, 2.2, .08), dk)
    for s in (-1, 1): me.box((s * 1.2, 1.5, 2.2), (.06, 2.4, 4), hw)
    ob = me.build(); dl = door(M_ := Mesh('case'), 0, z0, '#4a1119' if hr else '#0d2a22', tr, None if hr else '221B', fan=fan); M_.build()
    return ob, dl, z0


def rain(frames, x=(-9, 9), y=(-9, 1), H=9, n=1500, seed=1, speed=8.5, slant=.10, ln=.34, col=(.62, .72, .74), alpha=.2, width=.0035, parent=None, splash=60, zg=0):
    """Falling streaks: one sheet that drops and wraps round, so it never jumps."""
    r = random.Random(seed); m = Mesh('rain'); mt = mat('rain', col, .25, vcol=False, alpha=alpha, emit=.10)
    nd, l = mt.node_tree.nodes, mt.node_tree.links; cd = nd.new('ShaderNodeCameraData'); mr = nd.new('ShaderNodeMapRange'); mr.inputs[1].default_value = 1.1; mr.inputs[2].default_value = 3.2; mr.inputs[3].default_value = 0; mr.inputs[4].default_value = alpha  # drops by the lens fade out
    l.new(cd.outputs['View Distance'], mr.inputs[0]); l.new(mr.outputs[0], next(q for q in nd if q.type == 'BSDF_PRINCIPLED').inputs['Alpha'])
    for i in range(n):
        a, b, z = r.uniform(*x), r.uniform(*y), r.uniform(0, H); L = ln * r.uniform(.6, 1.2); w = width * r.uniform(.6, 1.3)
        for k in (0, H): m.add([(a - w + slant * L, b, z + k + L), (a + w + slant * L, b, z + k + L), (a + w, b, z + k), (a - w, b, z + k)], [(0, 1, 2, 3)], mt, flat=True)
    o = m.build(); o.visible_shadow = False
    if parent: o.parent = parent
    fz = [-(((f / FPS) * speed) % H) for f in frames]; bulk(o, 'location', [f - .5 for f in frames], [(slant * z, 0, z) for z in fz], 'CONSTANT')  # half a frame early: the streaks are blur already, and must not be blurred again
    if splash:
        sm_ = mat('splash', (.7, .8, .8), .15, vcol=False, alpha=.35, emit=.06)
        for g in range(6):
            q = Mesh('splash'); rr = random.Random(seed * 10 + g)
            for _ in range(splash):
                a, b = rr.uniform(*x), rr.uniform(*y); z = zg if b > -3.2 or zg else -.125; s = rr.uniform(.02, .045)
                P = np.array([[(a + s * k * math.cos(t), b + s * k * math.sin(t), z + zz) for t in np.linspace(0, TAU, 8, endpoint=False)] for k, zz in ((.6, .002), (1, s * .7))]); q.grid(P, sm_, None, caps=False)
            so = q.build(); so.visible_shadow = False
            if parent: so.parent = parent
            bulk(so, 'hide_render', [f - .5 for f in frames], [0 if (f + g) % 6 < 2 else 1 for f in frames], 'CONSTANT')
    return o


def fog(density, col=(.55, .68, .62), size=(70, 40, 16), loc=(0, -6, 7.5), aniso=.35):
    me = Mesh('fog'); m = bpy.data.materials.new('fog'); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links; n.remove(next(x for x in n if x.type == 'BSDF_PRINCIPLED'))
    v = n.new('ShaderNodeVolumePrincipled'); v.inputs['Density'].default_value = density; v.inputs['Color'].default_value = (*col, 1); v.inputs['Anisotropy'].default_value = aniso
    l.new(v.outputs[0], next(x for x in n if x.type == 'OUTPUT_MATERIAL').inputs['Volume']); me.box((0, 0, 0), size, m); o = me.build(); o.location = loc; return o


# ---------------------------------------------------------------- the clock
def clock(hour=9, minute=20, broken=True):
    """Harlow's mantel clock, standing: base at z=0, face towards -y."""
    m = Mesh('clock'); w = wood('mahogany', '#5a2414', .25, (3, 3, 14), .6); br = mat('brass', '#c0913c', .28, 1); W, D, H = .27, .15, .40
    m.box((0, 0, .02), (W + .05, D + .05, .04), w, bev=.008); m.box((0, 0, .05), (W + .02, D + .02, .02), br, bev=.004)
    n = 40; R = W / 2; hh = .25; pr = [(-R, .06)] + [(-R * math.cos(t), hh + R * math.sin(t)) for t in np.linspace(0, math.pi, n)] + [(R, .06)]
    for y0, y1, k, mt in ((-D / 2, D / 2, 1, w), (-D / 2 - .006, -D / 2, .985, w)):
        P = np.array([[(x * k, y, (z - hh) * k + hh) for x, z in pr] for y in (y0, y1)]); m.grid(P, mt, wrap=True)
    m.tube([(-R * math.cos(t) * .97, -D / 2 - .008, hh + R * math.sin(t) * .97) for t in np.linspace(0, math.pi, 24)], [.0035] * 24, br, seg=8, sub=1)
    for s in (-1, 1): m.tube([(s * R * .97, -D / 2 - .008, .07), (s * R * .97, -D / 2 - .008, hh)], [.0035] * 2, br, seg=8)
    cy, r = -D / 2 - .012, .098
    f = rx(math.pi / 2)
    m.lathe([(.001, 0), (r, 0)], mat('dial', '#e4dfc6', .4, bump=.05, scale=80, vary=.06), (0, cy, hh), rot=f, seg=64)
    m.lathe([(r + .012, -.004), (r + .012, .006), (r + .006, .014), (r - .001, .010), (r - .003, .002)], br, (0, cy, hh), rot=f, seg=64)
    ink = mat('ink', '#0b0f0d', .5); rm = ['XII', 'I', 'II', 'III', 'IIII', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI']
    for i in range(60):
        t = i * TAU / 60; q = r * .955; m.box((q * math.sin(t), cy - .0012, hh + q * math.cos(t)), (.0011 if i % 5 else .0026, .0006, .0045 if i % 5 else .006), ink, rot=ry(t))
    m.lathe([(r * .905, 0), (r * .915, 0)], ink, (0, cy - .0012, hh), rot=f, seg=64)
    ob = m.build(); kids = []
    for i, tx in enumerate(rm):
        cu = bpy.data.curves.new('n', 'FONT'); cu.body = tx; cu.size = .024; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = .0003; cu.space_character = .85; t = bpy.data.objects.new('n', cu); bpy.context.scene.collection.objects.link(t)
        try: cu.font = bpy.data.fonts.load('/System/Library/Fonts/Supplemental/Baskerville.ttc', check_existing=True)
        except Exception: pass
        a = i * TAU / 12; t.matrix_world = M.Translation((r * .765 * math.sin(a), cy - .0014, hh + r * .765 * math.cos(a))) @ (ry(a) @ rx(math.pi / 2)).to_matrix().to_4x4(); cu.materials.append(ink); t.parent = ob; kids.append(t)
    h = Mesh('hands'); bl = mat('blued', '#0a1230', .22, .8)
    for ln, wd, a, dy in ((r * .56, .0052, (hour % 12 + minute / 60) * TAU / 12, .004), (r * .84, .0036, minute * TAU / 60, .0065)):
        R_ = ry(a); P = [(-wd * .35, -.014), (wd * .35, -.014), (wd * .45, ln * .55), (wd * 1.5, ln * .66), (wd * .4, ln * .8), (0, ln), (-wd * .4, ln * .8), (-wd * 1.5, ln * .66), (-wd * .45, ln * .55)]
        for d2 in (0, .0012): h.poly([R_ @ V((x, -dy - d2, z)) + V((0, cy, hh)) for x, z in P], bl)
    h.ball((0, cy - .007, hh), (.006, .003, .006), br); ho = h.build(); ho.parent = ob
    if broken:  # cracks run out from a hole in front of the hands
        g = Mesh('cracks'); r_ = random.Random(4); gm = mat('crack', '#dfeef0', .12, emit=.12); y = cy - .012; o = V((-.028, y, hh - .018))
        for i in range(13):
            a = i * TAU / 13 + r_.uniform(-.2, .2); p = o + V((math.cos(a), 0, math.sin(a))) * r_.uniform(.016, .026); L = [p]
            for _ in range(5):
                a += r_.uniform(-.28, .28); p = p + V((math.cos(a), 0, math.sin(a))) * .024
                if (V((p.x, 0, p.z)) - V((0, 0, hh))).length > r * .98: break
                L.append(p)
            if len(L) > 1: g.tube(L, [.0007] * len(L), gm, seg=5, sub=1)
        go = g.build(); go.parent = ob
        gl = Mesh('glass'); th = np.linspace(0, TAU, 48, endpoint=False); rr = np.random.default_rng(3); hole = rr.uniform(.017, .029, 16)
        P = np.array([[(o.x + np.interp(t, np.linspace(0, TAU, 17), np.r_[hole, hole[0]]) * math.cos(t), y, o.z + np.interp(t, np.linspace(0, TAU, 17), np.r_[hole, hole[0]]) * math.sin(t)) for t in th], [(r * math.cos(t), y, hh + r * math.sin(t)) for t in th]])
        gl.grid(P, mat('glass sheet', (.75, .85, .85), .03, alpha=.09, coat=1), None, caps=False); q = gl.build(); q.parent = ob; q.visible_shadow = False
        wx = Mesh('wax'); wm = mat('wax', '#efe6c8', .3, sss=.4)  # spattered when the candle blew out
        for x, z, q in ((.041, .292, .0045), (-.036, .226, .0036), (.062, .218, .003), (.012, .328, .0028), (-.066, .282, .0032), (.022, .190, .0038), (.081, .262, .0024)): wx.ball((x, y - .0008, z), (q, q * .38, q * r_.uniform(1, 1.35)), wm, seg=12)
        k = wx.build(); k.parent = ob
    return ob


def folded_cloth(loc, turn=0):
    """A silver cloth folded in four, with one corner turned in to a small triangle."""
    m = Mesh('cloth'); c = mat('silver cloth', '#c9c4ae', .9, bump=.6, scale=420, sheen=.4); w, d = .30, .19
    for i in range(4):
        n1, n2 = 24, 18; P = np.zeros((n1, n2, 3)); z0 = .0045 * i
        for a in range(n1):
            for b in range(n2):
                x, y = w * (a / (n1 - 1) - .5), d * (b / (n2 - 1) - .5); k = .0016 * noise.noise(V((x * 18, y * 18, i * 3))); P[a, b] = (x * (1 - .006 * i), y * (1 - .01 * i) - .001 * i, z0 + k)
        cut = .055; keep = np.array([[(w * (a / (n1 - 1) - .5) - w / 2) - (d * (b / (n2 - 1) - .5) + d / 2) > -10 for b in range(n2)] for a in range(n1)]); m.grid(P, c, None, wrap=False, caps=False)
    e = .062; x, y, z = w / 2, -d / 2, .0165  # the turned corner
    m.add([(x - e, y - .001, z), (x + .001, y + e, z), (x - e * .98, y + e * .98, z + .003), (x - e, y - .001, z + .004), (x + .001, y + e, z + .004)], [(0, 1, 2), (3, 2, 4), (0, 2, 3), (1, 4, 2), (0, 3, 4, 1)], c, flat=True)
    m.lathe([(.001, .0002), (.0045, .0002), (.0065, .0009)], mat('dent', '#8d8873', .9), (x - e * .66, y + e * .66, z + .0032), seg=16)
    for s_ in (-1,): m.tube([(-w / 2, d / 2 * k, .009) for k in (-1, 0, 1)], [(.008, .008)] * 3, c, seg=10)
    o = m.build(); o.location = loc; o.rotation_euler = (0, 0, turn); return o


# ---------------------------------------------------------------- the hansom cab: x forward, wheels touch z=0
def cab(rig=None):
    m = Mesh('cab'); bk = mat('cab lacquer', '#0a1613', .16, coat=1); rd = mat('cab line', '#7a1b28', .3, coat=.6); lt = mat('leather', '#3a1712', .42, bump=.16, scale=70, coat=.05); br = mat('brass', '#c0913c', .28, 1); w = .56
    side = [(-.55, .62), (.42, .62), (.62, .72), (.78, .72), (.78, 1.06), (.44, 1.06), (.40, 1.20), (.40, 2.12), (-.42, 2.18), (-.55, 1.35)]
    win = [(-.24, 1.38), (.26, 1.38), (.26, 1.92), (-.22, 1.94)]
    for s in (-1, 1):
        y = s * w
        def strip(P): m.add([(x, y - .015, z) for x, z in P] + [(x, y + .015, z) for x, z in P], [tuple(range(len(P)))[::-1], tuple(range(len(P), 2 * len(P)))] + [(i, (i + 1) % len(P), len(P) + (i + 1) % len(P), len(P) + i) for i in range(len(P))], bk, flat=True)
        strip([(-.55, .62), (.42, .62), (.62, .72), (.78, .72), (.78, 1.06), (.44, 1.06), (.40, 1.38), (-.54, 1.38)]); strip([(-.55, 1.38), (-.24, 1.38), (-.22, 1.94), (-.42, 2.18), (-.48, 1.8)]); strip([(-.22, 1.94), (.26, 1.92), (.40, 2.12), (-.42, 2.18)]); strip([(.26, 1.38), (.40, 1.38), (.40, 2.12), (.26, 1.92)])
        m.tube([(-.50, y + s * .02, 1.32), (.38, y + s * .02, 1.32)], [.009, .009], rd, seg=6); m.tube([(-.50, y + s * .02, .72), (.42, y + s * .02, .72)], [.009, .009], rd, seg=6)
        m.tube([(*a[:1], y + s * .02, a[1]) for a in win + win[:1]], [.012] * 5, br, seg=6, sub=1)
        # lamp
        m.box((.52, y + s * .11, 1.5), (.13, .13, .19), bk, bev=.01); m.box((.592, y + s * .11, 1.5), (.01, .09, .13), glow('cab lamp', '#ffc870', 28)); m.box((.52, y + s * .178, 1.5), (.08, .008, .12), glow('cab lamp', '#ffc870', 28)); m.lathe([(.075, 0), (.03, .06), (.03, .1), (.001, .12)], bk, (.52, y + s * .11, 1.6), seg=8); m.tube([(.40, y + s * .02, 1.45), (.50, y + s * .08, 1.45)], [.012] * 2, br, seg=6)
    m.box((-.03, 0, .62), (1.05, 1.1, .05), bk); m.box((.5, 0, .72), (.55, 1.1, .04), bk)
    m.tube([(-.50, 0, 1.90), (-.44, 0, 2.17), (-.1, 0, 2.215), (.2, 0, 2.19), (.46, 0, 2.12)], [(.02, .58)] * 5, bk, seg=20, power=8, front=(0, 0, 1))  # roof
    m.box((-.52, 0, 1.55), (.05, 1.1, 1.25), bk)
    # inside: buttoned leather
    n1, n2 = 26, 40; P = np.zeros((n1, n2, 3))
    for i, z in enumerate(np.linspace(.98, 1.92, n1)):
        for j, y in enumerate(np.linspace(-.53, .53, n2)): P[i, j] = (-.44 + .035 * abs(math.sin(z * 14 + y * 14) * math.sin(z * 14 - y * 14)) ** .5 - .06 * sm(1.4, 1.95, z), y, z)
    m.grid(P, lt, None, wrap=False); m.box((-.16, 0, .90), (.56, 1.06, .16), lt, bev=.05)
    for s in (-1, 1): m.box((-.1, s * .53, 1.18), (.6, .03, .38), lt, bev=.01)
    # folding doors across the knees
    for s in (-1, 1): m.box((.80, s * .27, .92), (.04, .53, .62), bk, bev=.01); m.box((.825, s * .27, .92), (.01, .42, .48), rd, bev=.004); m.box((.83, s * .27, .92), (.01, .40, .46), bk, bev=.004)
    m.tube([(.80, -.55, 1.24), (.80, .55, 1.24)], [.02] * 2, lt, seg=8)
    # driver's seat, springs, shafts
    m.box((-.86, 0, 1.80), (.40, .56, .08), lt, bev=.03); m.box((-1.03, 0, 2.0), (.05, .54, .34), bk, bev=.02); m.box((-.72, 0, 1.12), (.34, .5, .04), bk)
    for s in (-1, 1):
        m.tube([(-.55, s * .2, .75), (-.85, s * .22, .98), (-.95, s * .22, 1.4), (-.92, s * .22, 1.78)], [.018] * 4, mat('iron', '#0b0e0d', .35, .3), seg=8)
        m.tube([(-.62, s * .34, .72), (-.2, s * .35, .58), (0, s * .36, .55), (.3, s * .36, .60), (.62, s * .34, .70)], [(.02, .03)] * 5, mat('iron', '#0b0e0d', .35, .3), seg=8)
        m.tube([(.35, s * .46, .66), (.95, s * .47, .80), (1.5, s * .44, 1.02), (2.3, s * .40, 1.13), (3.05, s * .36, 1.16)], [(.028, .024)] * 4 + [(.02, .018)], rd, seg=10)
    body = m.build(); wh = []
    for s in (-1, 1):
        k = Mesh('wheel'); R = .70; n = 14
        for r, a, b, mt in ((R, .022, .026, rd), (R + .02, .008, .024, mat('iron', '#0b0e0d', .35, .3))):
            P = [(r * math.cos(t), 0, r * math.sin(t)) for t in np.linspace(0, TAU, 49)]; G = np.array([[((r + a * math.cos(q)) * math.cos(t), b * math.sin(q), (r + a * math.cos(q)) * math.sin(t)) for q in np.linspace(0, TAU, 8, endpoint=False)] for t in np.linspace(0, TAU, 49)]); k.grid(G, mt, None, caps=False)
        for i in range(n): t = i * TAU / n; k.tube([(.05 * math.cos(t), 0, .05 * math.sin(t)), (R * .98 * math.cos(t), 0, R * .98 * math.sin(t))], [(.013, .018), (.009, .012)], rd, seg=6, sub=2, front=(0, 1, 0))
        k.lathe([(.001, -.10), (.05, -.09), (.075, -.03), (.075, .04), (.045, .09), (.035, .13), (.001, .13)], bk, rot=rx(-s * math.pi / 2), seg=20); k.lathe([(.036, .12), (.036, .15), (.001, .152)], br, rot=rx(-s * math.pi / 2), seg=16)
        o = k.build(); o.location = (0, s * .70, .72); wh.append(o)
    ax = Mesh('axle'); ax.tube([(0, -.7, .72), (0, -.45, .72), (0, -.4, .55), (0, .4, .55), (0, .45, .72), (0, .7, .72)], [.025] * 6, mat('iron', '#0b0e0d', .35, .3), seg=8, sub=2); a = ax.build()
    if rig:
        for o in [body, a, *wh]: o.parent = rig
    return body, wh


def spin(wh, frames, dist, r=.72):
    for w in wh: bulk(w, 'rotation_euler', frames, [(0, dist(f) / r, 0) for f in frames])


class Horse:
    """A cab horse that trots in diagonal pairs."""
    L = ('FL', 'FR', 'HL', 'HR')

    def __init__(s, x=2.15, rig=None, coat='#3a2115'):
        s.x = x; B = ['body', 'neck', 'head', 'tail1', 'tail2']; J = s.J = dict(body=V((x, 0, 1.25)), neck=V((x + .52, 0, 1.42)), head=V((x + 1.02, 0, 1.98)), tail1=V((x - .80, 0, 1.44)), tail2=V((x - .92, 0, 1.1)))
        s.up, s.lo = {}, {}
        for q in s.L:
            y = .17 if q[1] == 'L' else -.17
            if q[0] == 'F': a, b, c = V((x + .50, y, 1.06)), V((x + .53, y, .60)), V((x + .50, y, .17))
            else: a, b, c = V((x - .50, y, 1.10)), V((x - .74, y, .62)), V((x - .68, y, .18))
            J['u' + q], J['l' + q], J['h' + q] = a, b, c; B += ['u' + q, 'l' + q, 'h' + q]
        s.B = B; ar = bpy.data.armatures.new('horse'); s.arm = bpy.data.objects.new('horse', ar); bpy.context.scene.collection.objects.link(s.arm); bpy.context.view_layer.objects.active = s.arm; bpy.ops.object.mode_set(mode='EDIT')
        for b in B: e = ar.edit_bones.new(b); e.head = J[b]; e.tail = J[b] + V((0, .1, 0)); e.roll = 0
        bpy.ops.object.mode_set(mode='OBJECT'); s.arm.hide_render = True
        for p in s.arm.pose.bones: p.rotation_mode = 'QUATERNION'
        m = Mesh('horse'); h = mat('horse', coat, .38, bump=.25, scale=120, vary=.15, sheen=.3); dk = mat('horse dark', '#120b08', .5, bump=.5, scale=90, vary=.3); ln = mat('harness', '#0c0908', .3, coat=.4); br = mat('brass', '#c0913c', .28, 1); bd = {'body': 1}
        X = lambda *a: [(x + p, 0, z) for p, z in a]
        def bw(t, th, p): k = float(sm(.38, .72, p[0] - x) * sm(1.12, 1.4, p[2])); return {'body': 1 - k, 'neck': k}
        m.tube(X((-.84, 1.30), (-.76, 1.30), (-.52, 1.29), (-.2, 1.25), (.12, 1.21), (.42, 1.22), (.62, 1.25), (.74, 1.27)), [(.06, .06), (.21, .19), (.29, .27), (.285, .285), (.315, .29), (.33, .255), (.25, .20), (.05, .06)], h, bw, seg=32, sub=6, front=(0, 0, 1), power=2.1)
        def nw(t, th, p): k = float(sm(.72, .98, t)); g = float(sm(.22, 0, t)) * .7; return {'neck': (1 - k) * (1 - g), 'head': k, 'body': g * (1 - k)}
        m.tube(X((.42, 1.34), (.62, 1.52), (.82, 1.76), (.98, 1.97), (1.06, 2.05)), [(.27, .17), (.215, .125), (.16, .095), (.125, .085), (.08, .07)], h, nw, seg=26, sub=6, front=(1, 0, 0))
        hd = {'head': 1}
        m.tube(X((.96, 2.05), (1.04, 2.01), (1.14, 1.90), (1.27, 1.73), (1.38, 1.58), (1.43, 1.50), (1.45, 1.47)), [(.07, .06), (.125, .092), (.125, .088), (.088, .066), (.07, .055), (.058, .05), (.02, .02)], h, hd, seg=24, sub=6, front=(1, 0, 1))
        for y in (1, -1):
            m.tube([(x + .99, y * .05, 2.09), (x + .985, y * .065, 2.17), (x + .995, y * .06, 2.27)], [(.02, .034), (.018, .034), (.004, .005)], h, hd, seg=10, sub=4)
            m.ball((x + 1.12, y * .083, 1.945), (.024, .014, .024), mat('horse eye', '#0a0605', .06, coat=1), hd); m.box((x + 1.10, y * .102, 1.95), (.13, .012, .12), ln, hd, rot=ry(.9) @ rz(y * .25), bev=.004)
            m.ball((x + 1.405, y * .042, 1.545), (.014, .008, .018), dk, hd)
            for P in ([(1.02, 2.12), (1.10, 1.86), (1.17, 1.74)], [(1.17, 1.74), (1.36, 1.62)], [(1.02, 2.10), (.98, 1.90), (1.08, 1.82)]): m.tube([(x + a, y * (.095 if a < 1.3 else .062), b) for a, b in P], [(.005, .012)] * len(P), ln, hd, seg=8)
        for P, r in (([(1.20, .0, 1.86), (1.21, .078, 1.80), (1.12, .08, 1.72), (1.06, 0, 1.68), (1.12, -.08, 1.72), (1.21, -.078, 1.80), (1.20, .0, 1.86)], .012),): m.tube([(x + a, b, c) for a, b, c in P], [(.006, r)] * len(P), ln, hd, seg=8)
        # mane, forelock, tail
        rr = random.Random(2)
        for i in range(46):
            t = i / 45; p = V((x + lerp(.42, 1.0, t), 0, lerp(1.66, 2.13, t ** .95))) + V((-.035, 0, 0)); L = lerp(.26, .17, t) * rr.uniform(.8, 1.15); sd = -1
            m.tube([p, p + V((-.02, sd * .055, -.02)), p + V((-.03 + rr.uniform(-.02, .02), sd * .11, -L * .5)), p + V((.0 + rr.uniform(-.03, .03), sd * .125, -L))], [(.02, .014), (.022, .016), (.018, .012), .001], dk, {'neck': 1} if t < .85 else hd, seg=6, sub=3)
        for i in range(5): m.tube([(x + 1.0, 0, 2.13), (x + 1.10, .02 * (i - 2), 2.06), (x + 1.16, .022 * (i - 2), 1.93)], [.016, .014, .001], dk, hd, seg=6)
        tw = lambda t, th, p: (lambda k: {'tail1': 1 - k, 'tail2': k})(float(sm(.25, .6, t)))
        for i in range(16):
            a = i * 2.4; o = V((.02 * math.cos(a), .03 * math.sin(a), 0)); m.tube([V((x - .78, 0, 1.46)) + o * .4, V((x - .88, 0, 1.42)) + o, V((x - .95, 0, 1.15)) + o * 1.8, V((x - .93, 0, .85)) + o * 2, V((x - .9, 0, .62 + .1 * rr.random())) + o * 1.4], [.02, .026, .028, .02, .001], dk, tw, seg=6, sub=4)
        # harness: collar, saddle, girth, breeching, traces
        m.tube([(x + .52 + .16 * math.cos(a) * -1 * 0 + (.12 * math.sin(a)), .205 * math.cos(a), 1.36 + .30 * math.sin(a)) for a in np.linspace(0, TAU, 25)], [(.045, .045)] * 25, ln, {'body': .6, 'neck': .4}, seg=10, sub=1, caps=False); m.tube([(x + .54 + .12 * math.sin(a), .225 * math.cos(a), 1.37 + .33 * math.sin(a)) for a in np.linspace(-.9, math.pi + .9, 20)], [.012] * 20, br, {'body': .6, 'neck': .4}, seg=8, sub=1)
        for xx, zz, rz_, ry_, wd in ((.10, 1.21, .323, .298, .05), (-.55, 1.29, .294, .272, .025)): m.tube([(x + xx, ry_ * math.cos(a), zz + rz_ * math.sin(a)) for a in np.linspace(0, TAU, 33)], [(wd, .007)] * 33, ln, bd, seg=8, sub=1, front=(1, 0, 0), caps=False)
        m.box((x + .10, 0, 1.55), (.16, .22, .07), ln, bd, bev=.03)
        for y in (1, -1): m.tube([(x - .86, y * .1, 1.20), (x - .70, y * .27, 1.18), (x - .3, y * .30, 1.16), (x + .1, y * .305, 1.15), (x + .55, y * .23, 1.2)], [(.007, .022)] * 5, ln, bd, seg=8); m.ball((x + .10, y * .16, 1.575), .022, br, bd)
        # legs
        for q in s.L:
            a, b, c = J['u' + q], J['l' + q], J['h' + q]; F = q[0] == 'F'; y = a.y
            wu = lambda t, th, p, q=q, b=b: (lambda k, g: {'l' + q: k, 'u' + q: (1 - k) * (1 - g), 'body': (1 - k) * g})(float(sm(.07, -.07, p[2] - b.z)), float(sm(1.0, 1.25, p[2])) * .8)
            P = [a + V((0, -y * .3, .20)), a + V((0, 0, .02)), a.lerp(b, .55), b, b.lerp(c, .3), b.lerp(c, .75), c + V((0, 0, .01))]
            Rr = [(.12, .06), (.135, .085), (.08, .062), (.062, .052), (.040, .036), (.036, .034), (.046, .04)] if F else [(.2, .07), (.2, .11), (.10, .075), (.066, .05), (.045, .036), (.038, .034), (.047, .041)]
            m.tube(P, Rr, h, wu, seg=16, sub=5, tint=lambda t, th: (lambda k: (k, k, k))(1 - .75 * sm(.55, .75, t)))
            k = {'h' + q: 1}; m.tube([c + V((0, 0, .03)), c + V((.02, 0, -.04)), c + V((.045, 0, -.095))], [(.043, .039), (.036, .034), (.044, .042)], h, k, seg=14, tint=(lambda t, th: (.25, .25, .25))); g = J['h' + q].z; m.lathe([(.05, 0), (.061, .003), (.046, .075), (.02, .08)], mat('hoof', '#17120e', .35), (c.x + .05, y, 0), k, seg=16)
        s.ob = m.build(s.arm); pin(s.ob); s.keys = {b: [] for b in B}; s.fr = []; s.mem = [0, 0]
        if rig: s.arm.parent = rig; s.ob.parent = rig

    def pose(s, f, ph, go=1, v=2.5, T=.72):
        """ph counts strides; go fades the gait in and out."""
        J, K = s.J, {}; bob = go * .032 * math.cos(ph * 2 * TAU + .6); pit = go * .014 * math.sin(ph * 2 * TAU)
        bp = J['body'] + V((0, 0, bob - .01 * go)); Rb = ry(pit); K['body'] = (bp, Rb); T_ = lambda p: bp + Rb @ (p - J['body'])
        n = go * .035 * math.sin(ph * 2 * TAU + 1.2) + .03 * noise.noise(V((f / 50, 1, 1))); K['neck'] = (T_(J['neck']), Rb @ ry(n)); R = Rb @ ry(n); hp = K['neck'][0] + R @ (J['head'] - J['neck']); K['head'] = (hp, R @ ry(-n * .5 + .05 * noise.noise(V((f / 30, 5, 1)))))
        w = .10 * math.sin(ph * TAU) * go + .07 * noise.noise(V((f / 35, 9, 1))); K['tail1'] = (T_(J['tail1']), rz(w) @ ry(go * .30)); K['tail2'] = (K['tail1'][0] + K['tail1'][1] @ (J['tail2'] - J['tail1']), rz(w * 2.2) @ ry(go * .42 + .06 * math.sin(ph * 2 * TAU)))
        reach = v * T * .45 / 2
        for q in s.L:
            F = q[0] == 'F'; u = (ph + (0 if q in ('FL', 'HR') else .5)) % 1; a, b, c = J['u' + q], J['l' + q], J['h' + q]; foot = V((c.x + .05, c.y, 0))
            if u < .45: e = u / .45; dx = lerp(reach, -reach, e); dz = 0; hr = lerp(-.12, .25, e ** 2)
            else: e = (u - .45) / .55; k = e * e * (3 - 2 * e); dx = lerp(-reach, reach, k); dz = (.20 if F else .15) * math.sin(math.pi * e) ** 1.1; hr = (1.35 if F else .95) * math.sin(math.pi * min(1, e * 1.15)) ** 1 * (1 - e ** 3) + lerp(.25, -.12, e)
            dx, dz, hr = dx * go, dz * go, hr * go
            hoof = foot + V((dx, 0, dz)); hq = ry(hr); fet = hoof + hq @ (c - foot); a0 = T_(a); l1, l2 = (b - a).length, (c - b).length
            kn, fe = ik(a0, fet, l1 * 1.0, l2 * 1.0, V((1 if F else -1, 0, 0))); K['u' + q] = (a0, limb(kn - a0, V((1, 0, 0)), b - a, V((1, 0, 0)))); K['l' + q] = (kn, limb(fe - kn, V((1, 0, 0)), c - b, V((1, 0, 0)))); K['h' + q] = (fe, hq)
        s.fr.append(f)
        for b in s.B: s.keys[b].append((K[b][0] - J[b], K[b][1] if isinstance(K[b][1], Q) else K[b][1].to_quaternion()))

    def bake(s):
        for b, k in s.keys.items(): p = f'pose.bones["{b}"].'; bulk(s.arm, p + 'location', s.fr, [x[0] for x in k]); bulk(s.arm, p + 'rotation_quaternion', s.fr, [tuple(x[1]) for x in k])
