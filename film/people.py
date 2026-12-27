"""The cast: MakeHuman people (CC0) made through the MPFB extension, wearing CC0 suits with Victorian coats, capes, hats and
strand hair added here, and moved by the bones and the walking code in kit.py."""
import bpy, os, glob, math, random
import numpy as np
from mathutils import Vector as V, Matrix as M, Quaternion as Q, noise
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
from kit import *
import kit
try:
    from bl_ext.user_default.mpfb.services.humanservice import HumanService as HS
except ModuleNotFoundError:
    bpy.ops.preferences.addon_enable(module='bl_ext.user_default.mpfb'); from bl_ext.user_default.mpfb.services.humanservice import HumanService as HS
from bl_ext.user_default.mpfb.services.targetservice import TargetService as TS
import bl_ext.user_default.mpfb as mpfb

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets')
TG = os.path.join(os.path.dirname(mpfb.__file__), 'data', 'targets')
UNITS = ['eyeBlinkLeft', 'eyeBlinkRight', 'jawOpen', 'mouthSmileLeft', 'mouthSmileRight', 'browInnerUp', 'browOuterUpLeft', 'browOuterUpRight',
         'browDownLeft', 'browDownRight', 'mouthFunnel', 'mouthClose', 'mouthFrownLeft', 'mouthFrownRight', 'eyeWideLeft', 'eyeWideRight', 'eyeSquintLeft', 'eyeSquintRight', 'mouthRollLower', 'mouthShrugLower']

# Ages run 0 to 1: 0.5 is twenty-five, 1 is ninety. `t` are face-shape controls.
CAST = {
    # Lean and tall: high forehead, thin hawk-like nose, square chin, hollow cheeks.
    'hol': dict(eye=1.70, age=.62, muscle=.46, weight=.28, height=.62, prop=.6, skin='middleage_caucasian_male', eyes='grey', hair='back', haircol=(.020, .013, .010), brow='eyebrow010',
        suit='tie', coat='#6f5c3c', trousers='#35332a', tie='#4a1019', long=.50, flare=.075, cape=1, hat='deer', hatc='#6f5c3c', cloth='tweed', buttons=0, close=.55,
        t={'head/head-scale-vert-incr': .25, 'head/head-rectangular': .4, 'nose/nose-hump-incr': .5, 'nose/nose-scale-vert-incr': .3, 'nose/nose-scale-depth-incr': .3, 'nose/nose-width2-decr': .35,
           'nose/nose-width3-decr': .3, 'chin/chin-prominent-incr': .3, 'chin/chin-width-incr': .25, 'cheek/*-cheek-bones-incr': .55, 'cheek/*-cheek-volume-decr': .5,
           'forehead/forehead-scale-vert-incr': .3, 'mouth/mouth-lowerlip-volume-decr': .4, 'mouth/mouth-upperlip-volume-decr': .4}),
    # Solid and kind: square jaw, thick neck, brown moustache.
    'wat': dict(eye=1.62, age=.66, muscle=.6, weight=.64, height=.5, prop=.5, skin='middleage_caucasian_male', eyes='blue', hair='side', haircol=(.085, .042, .018), brow='eyebrow001',
        suit='double', coat='#20364b', trousers='#1c2326', tie='#5a1620', long=.50, flare=.07, over=1, hat='bowler', hatc='#141917', tache=1.15, close=.5,
        t={'head/head-square': .4, 'head/head-fat-incr': .3, 'chin/chin-width-incr': .3, 'nose/nose-volume-incr': .15, 'neck/neck-scale-horiz-incr': .3}),
    # The old servant: bald crown, white side hair, tired eyes.
    'hob': dict(eye=1.60, age=.90, muscle=.40, weight=.42, height=.5, prop=.4, skin='old_caucasian_male', eyes='lightblue', hair='bald', haircol=(.50, .48, .44), brow='eyebrow009', browcol=(.6, .58, .53),
        suit='bow', coat='#14191a', trousers='#14191a', tie='#d9d8cc', long=0, whisk=1, close=.55,
        t={'head/head-oval': .3, 'nose/nose-volume-incr': .25, 'nose/nose-point-down': .25, 'eyes/*-eye-bag-incr': .45, 'ears/*-ear-scale-incr': .35, 'cheek/*-cheek-volume-decr': .35}),
    # Lestrade: small, sallow, rat-faced and dark-eyed.
    'les': dict(eye=1.565, age=.64, muscle=.45, weight=.36, height=.45, prop=.5, skin='middleage_caucasian_male', eyes='brown', hair='side', haircol=(.022, .015, .010), brow='eyebrow008',
        suit='tie', coat='#4c3f2f', trousers='#24221d', tie='#241c22', long=.36, flare=.05, hat='bowler', hatc='#33271c', tache=.75, close=.5,
        t={'head/head-invertedtriangular': .3, 'nose/nose-point-up': .15, 'nose/nose-scale-depth-incr': .35, 'nose/nose-width2-decr': .3, 'cheek/*-cheek-volume-decr': .3, 'chin/chin-width-decr': .2}),
    'con': dict(eye=1.68, age=.55, muscle=.66, weight=.58, height=.55, prop=.55, skin='young_caucasian_male', eyes='bluegreen', hair='side', haircol=(.16, .062, .020), brow='eyebrow002',
        suit='double', coat='#131f33', trousers='#131f33', tie='#131f33', shirt='#131f33', long=.18, flare=.02, hat='helmet', hatc='#101a22', tache=.95, close=.5, brass=1, t={'head/head-square': .3}),
    'cab': dict(eye=1.62, age=.76, muscle=.5, weight=.68, height=.5, prop=.5, skin='old_caucasian_male', eyes='brown', hair='side', haircol=(.26, .24, .21), brow='eyebrow004',
        suit='tie', coat='#1e211f', trousers='#161614', tie='#3f1018', long=.45, flare=.06, cape=1, hat='top', hatc='#121513', whisk=1, close=.5, t={'head/head-round': .3, 'nose/nose-volume-incr': .4}),
}
SUIT = dict(tie='toigo_male_suit_tie_and_jacket', double='toigo_male_double-breasted_suit', bow='toigo_suit_with_jacket_and_bowtie')
PEOPLE = {k: k for k in CAST}
NEAR = [True]  # close shots get a finer face and all the hair
HAIR = {}     # by name, how full the hair is; '' for everyone else
FACE = {'jaw', 'mouth', 'lidL', 'lidR', 'browL', 'browR'}


def tpath(n):
    f = glob.glob(os.path.join(TG, n + '.target*')) + glob.glob(os.path.join(DATA, 'targets', n + '.target*'))
    if not f: raise KeyError(n)
    return f[0]


def to_bone(g):
    """Which of our bones carries a MakeHuman weight group."""
    s = 'L' if g.endswith('.L') else 'R' if g.endswith('.R') else ''; n = g.split('.')[0]
    if n.startswith(('helper', 'joint', 'body', 'Mid', 'Left', 'Right', 'scalp', 'delete')) or n in ('nipple', 'lips', 'fingernails', 'toenails', 'ears', 'genitals'): return None
    if n.startswith(('root', 'pelvis', 'spine05')): return 'pelvis'
    if n.startswith(('spine', 'breast', 'clavicle')): return 'chest'
    if n.startswith('shoulder'): return 'ch_ua' + s
    if n.startswith('neck'): return 'neck'
    if n.startswith('upperarm'): return 'ua' + s
    if n.startswith('lowerarm'): return 'fa' + s
    if n.startswith(('wrist', 'metacarpal')): return 'hand' + s
    if n.startswith('finger'): return 'f' + n[6] + n[8] + s
    if n.startswith('upperleg'): return 'th' + s
    if n.startswith('lowerleg'): return 'sh' + s
    if n.startswith(('foot', 'toe')): return 'ft' + s
    return 'head' if s or n[:4] in ('head', 'jaw', 'oris', 'spec', 'tong', 'eye') else None


def coords(me):
    a = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', a); return a.reshape(-1, 3)


def cloth(name, col, tweed=False, rough=.88):
    """Wool: fine weave, soft large folds, and a broad check for the travelling coat."""
    if name in kit.MATS: return kit.MATS[name]
    m = mat(name, col, rough, vary=.10, scale=230, sheen=.12, vcol=False); n, l = m.node_tree.nodes, m.node_tree.links; b = next(x for x in n if x.type == 'BSDF_PRINCIPLED')
    co = n.new('ShaderNodeTexCoord').outputs['Object']; hs = []
    for sc, st, det in (((260, 260, 260), .16, 1), ((5, 5, 1.8), 1.0, 3)):
        mp = n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = sc; l.new(co, mp.inputs[0])
        z = n.new('ShaderNodeTexNoise'); z.inputs['Scale'].default_value = 1; z.inputs['Detail'].default_value = det; l.new(mp.outputs[0], z.inputs['Vector']); hs.append((z.outputs[0], st))
    b1 = n.new('ShaderNodeBump'); b1.inputs['Distance'].default_value = .035; b1.inputs['Strength'].default_value = .55; l.new(hs[1][0], b1.inputs['Height'])
    b2 = n.new('ShaderNodeBump'); b2.inputs['Distance'].default_value = .0016; b2.inputs['Strength'].default_value = .6; l.new(hs[0][0], b2.inputs['Height']); l.new(b1.outputs[0], b2.inputs['Normal']); l.new(b2.outputs[0], b.inputs['Normal'])
    if tweed:
        src = b.inputs['Base Color'].links[0].from_socket; sp = n.new('ShaderNodeSeparateXYZ'); l.new(co, sp.inputs[0]); out = src
        an = n.new('ShaderNodeMath'); an.operation = 'ARCTAN2'; l.new(sp.outputs[1], an.inputs[0]); l.new(sp.outputs[0], an.inputs[1]); ad = n.new('ShaderNodeMath'); ad.operation = 'MULTIPLY'; ad.inputs[1].default_value = .18; l.new(an.outputs[0], ad.inputs[0])
        for so in (ad.outputs[0], sp.outputs[2]):
            for per, wd, dk in ((.06, .16, .66), (.02, .3, .88)):
                q = n.new('ShaderNodeMath'); q.operation = 'DIVIDE'; q.inputs[1].default_value = per; l.new(so, q.inputs[0])
                f = n.new('ShaderNodeMath'); f.operation = 'FRACT'; l.new(q.outputs[0], f.inputs[0])
                g = n.new('ShaderNodeMath'); g.operation = 'LESS_THAN'; g.inputs[1].default_value = wd; l.new(f.outputs[0], g.inputs[0])
                r = n.new('ShaderNodeMapRange'); r.inputs[3].default_value = 1; r.inputs[4].default_value = dk; l.new(g.outputs[0], r.inputs[0])
                x = n.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; cs = [i for i in x.inputs if i.type == 'RGBA']
                l.new(out, cs[0]); l.new(r.outputs[0], cs[1]); out = next(o for o in x.outputs if o.type == 'RGBA')
        l.new(out, b.inputs['Base Color'])
    return m


class Person(kit.Person):
    FN = [f'f{i}{j}{S}' for S in 'LR' for i in range(1, 6) for j in range(1, 4)]

    def __init__(s, name, look=None):
        s.name = name; o = s.o = CAST[name]
        for b in (bpy.context.view_layer.objects.active,):
            if b: b.select_set(False)
        # ---- the body, its face shape, and the suit fitted to it
        md = TS.get_default_macro_info_dict(); md.update(gender=1.0, age=o['age'], muscle=o['muscle'], weight=o['weight'], height=o['height'], proportions=o['prop'], race=dict(asian=0.0, caucasian=1.0, african=0.0))
        b = HS.create_human(macro_detail_dict=md); b.name = name
        for k, v in o['t'].items():
            for n in ([k.replace('*', 'l'), k.replace('*', 'r')] if '*' in k else [k]): TS.load_target(b, tpath(n), weight=v, name=n.split('/')[1])
        rig = HS.add_builtin_rig(b, 'default'); A = lambda p: os.path.join(DATA, p)
        HS.set_character_skin(A(f"skins/{o['skin']}/{o['skin']}.mhmat"), b, skin_type='MAKESKIN')
        add = lambda p, k: HS.add_mhclo_asset(A(p), b, asset_type=k, subdiv_levels=0)
        P = dict(eyes=add('eyes/high-poly/high-poly.mhclo', 'Eyes'), lash=add('eyelashes/eyelashes01/eyelashes01.mhclo', 'Eyelashes'), teeth=add('teeth/teeth_base/teeth_base.mhclo', 'Teeth'),
                 tongue=add('tongue/tongue01/tongue01.mhclo', 'Tongue'), brow=add(f"eyebrows/{o['brow']}/{o['brow']}.mhclo", 'Eyebrows'))
        sd = 'clothes/' + SUIT[o['suit']]; P['suit'] = add(sd + '/' + SUIT[o['suit']] + '.mhclo', 'Clothes'); P['shoes'] = add('clothes/shoes01/shoes01.mhclo', 'Clothes')
        TS.bake_targets(b)
        for u in UNITS: TS.load_target(b, tpath('faceunits/' + u), weight=0, name=u)
        # ---- into our own space: facing +x, eyes at the height the shots were framed for
        ez = np.mean(coords(P['eyes'].data)[:, 2]); k = o['eye'] / ez; T = M.Scale(k, 4) @ M.Rotation(math.pi / 2, 4, 'Z'); BJ = {x.name: (T @ x.head_local, T @ x.tail_local) for x in rig.data.bones}
        for ob in (b, *P.values()):
            ob.parent = None; ob.matrix_world = M.Identity(4)
            for mo in list(ob.modifiers): ob.modifiers.remove(mo)
            ob.data.transform(T, shape_keys=True)
        s.k = k; h = s.h = o['eye'] / 1.655; H = lambda n: BJ[n][0].copy(); J = s.J = {}
        s.hip, s.sh, s.nk = BJ['upperleg01.L'][0].z, BJ['upperarm01.L'][0].z, BJ['neck01'][0].z; s.waist = BJ['spine05'][1].z; s.w = 1
        J['pelvis'] = V((H('root').x, 0, s.hip)); J['chest'] = BJ['spine05'][1].copy(); J['neck'] = H('neck01'); J['head'] = H('head')
        s.hd = V((np.mean(coords(P['eyes'].data)[:, 0]) - .06, 0, o['eye'])); s.dir, s.pol = {}, {}; s.C = {}
        for S, y in (('L', 1), ('R', -1)):
            J['ua' + S], J['fa' + S], J['hand' + S] = H('upperarm01.' + S), H('lowerarm01.' + S), H('wrist.' + S); J['th' + S], J['sh' + S], J['ft' + S] = H('upperleg01.' + S), H('lowerleg01.' + S), H('foot.' + S)
            a, e, w = J['ua' + S], J['fa' + S], J['hand' + S]; s.dir['ua' + S], s.dir['fa' + S] = (e - a).normalized(), (w - e).normalized(); s.pol['a' + S] = e - (a + w) / 2
            a, e, w = J['th' + S], J['sh' + S], J['ft' + S]; s.dir['th' + S], s.dir['sh' + S] = (e - a).normalized(), (w - e).normalized()
            fd = (H('finger3-1.' + S) - w0(BJ, S)).normalized(); ac = (H('finger2-1.' + S) - H('finger5-1.' + S)).normalized(); pn = fd.cross(ac) * (-1 if S == 'R' else 1)  # out of the palm
            s.grip = getattr(s, 'grip', {}); s.grip[S] = (H('finger3-1.' + S) - J['hand' + S]) * .92 + (-pn if False else pn) * .030
            s.C[S] = frame3(V((0, .2 * y, -1)).normalized(), V((0, -y, 0))) @ frame3(fd, pn).transposed(); s.fd = getattr(s, 'fd', {}); s.fd[S] = (fd, pn)
            for i in range(1, 6):
                for j in range(1, 4): J[f'f{i}{j}{S}'] = H(f'finger{i}-{j}.{S}')
            c = coords(P['eyes'].data); J['eye' + S] = V(c[c[:, 1] * y > 0].mean(0)); J['skF' + S] = J['skB' + S] = V((J['pelvis'].x, .05 * y, s.hip))
        s.la = (J['faL'] - J['uaL']).length; s.lf = (J['handL'] - J['faL']).length; s.lt = (J['shL'] - J['thL']).length; s.ls = (J['ftL'] - J['shL']).length; s.sw = J['uaL'].y - .022
        s.ank = J['ftL'].z
        for q in ('jaw', 'mouth', 'lidL', 'lidR', 'browL', 'browR'): J[q] = J['head'].copy()
        for n in ('ui',): pass
        s.rig(name)
        # ---- weights, then everything to do with the face joined into one mesh so one set of shapes drives it
        for ob in (b, *P.values()): s.reweigh(ob)
        for q, ks in (('lash', ('body', 'helper-l-eyelashes-1', 'helper-l-eyelashes-2', 'helper-r-eyelashes-1', 'helper-r-eyelashes-2')), ('brow', ('body',)), ('teeth', ('helper-lower-teeth', 'helper-upper-teeth')), ('tongue', ('helper-tongue',))): s.carry(b, P[q], ks)
        s.trim(b); bpy.data.objects.remove(rig)
        em = P['eyes'].data; ey = coords(em); P['eyes'].vertex_groups.clear()
        for S, y in (('L', 1), ('R', -1)): P['eyes'].vertex_groups.new(name='eye' + S).add([int(i) for i in np.where(ey[:, 1] * y > 0)[0]], 1, 'REPLACE')
        s.colours(b, P, A)
        for ob in (b, *P.values()): ob.data.uv_layers[0].name = 'UVMap'
        for ob in bpy.context.selected_objects: ob.select_set(False)
        for ob in (b, P['lash'], P['brow'], P['teeth'], P['tongue']): ob.select_set(True)
        bpy.context.view_layer.objects.active = b; bpy.ops.object.join(); s.b = b
        s.surfn = BVHTree.FromPolygons([V(p) for p in coords(b.data)], [tuple(p.vertices) for p in b.data.polygons if b.data.materials[p.material_index].name.split('.')[0] == name])
        s.parts = [b, P['eyes'], P['suit'], P['shoes']]
        for ob in s.parts:
            for p in ob.data.polygons: p.use_smooth = True
            mo = ob.modifiers.new('arm', 'ARMATURE'); mo.object = s.arm; mo.use_deform_preserve_volume = False
            if ob is b and NEAR[0]: su = ob.modifiers.new('sub', 'SUBSURF'); su.levels = 0; su.render_levels = 1
        s.clothes(P['suit']); s.barber()
        for ob in s.parts: ob.parent = s.arm; pin(ob)
        s.ob = bpy.data.objects.new(name + ' parts', None)  # shots may parent this; the parts follow the bones
        bpy.context.scene.collection.objects.link(s.ob)
        s.keys = {b_: [] for b_ in s.B if b_ not in FACE}; s.fr = []; s.hand = {'L': {}, 'R': {}}; s.mem = {}; s.fk = {u: [] for u in UNITS}

    def rig(s, name):
        ar = bpy.data.armatures.new(name); s.arm = bpy.data.objects.new(name + ' rig', ar); bpy.context.scene.collection.objects.link(s.arm)
        bpy.context.view_layer.objects.active = s.arm; bpy.ops.object.mode_set(mode='EDIT')
        for q in [x for x in s.B if x not in FACE] + s.FN:
            e = ar.edit_bones.new(q); e.head = s.J[q]; e.tail = s.J[q] + V((0, .04, 0)); e.roll = 0
            if q in s.FN: e.parent = ar.edit_bones[f'f{q[1]}{int(q[2]) - 1}{q[3]}' if q[2] != '1' else 'hand' + q[3]]
        bpy.ops.object.mode_set(mode='OBJECT')
        for pb in s.arm.pose.bones: pb.rotation_mode = 'QUATERNION'
        s.arm.hide_render = True
        for S in 'LR': s.curl(S)

    def curl(s, S, amt=None, thumb=None):
        """Close the fingers round something: a relaxed, slightly uneven hand."""
        fd, pn = s.fd[S]; c = s.o.get('close', .5) if amt is None else amt
        for i in range(2, 6):
            for j in range(1, 4):
                q = f'f{i}{j}{S}'; ax = (s.J[f'f{i}2{S}'] - s.J[f'f{i}1{S}']).normalized().cross(pn).normalized(); s.arm.pose.bones[q].rotation_quaternion = s.local(q, Q(ax, c * (.75 + .1 * i) * (.8, 1.05, .7)[j - 1]))
        q = 'f11' + S; s.arm.pose.bones[q].rotation_quaternion = s.local(q, Q(fd, 0) @ Q((s.J['f12' + S] - s.J[q]).normalized().cross(pn).normalized(), c * .35 if thumb is None else thumb))

    def fingers(s, S, F, amt):
        """Fingers that open and close a little as the hand works."""
        q = {}
        for f in F:
            s.curl(S, float(amt(f)))
            for i in range(1, 6):
                for j in (1, 2, 3): n = f'f{i}{j}{S}'; q.setdefault(n, []).append(tuple(s.arm.pose.bones[n].rotation_quaternion))
        for n, v in q.items(): bulk(s.arm, f'pose.bones["{n}"].rotation_quaternion', F, v)

    def local(s, b, q):
        r = s.arm.data.bones[b].matrix_local.to_quaternion(); return r.inverted() @ q @ r

    def reweigh(s, ob):
        me = ob.data; ix = {g.index: to_bone(g.name) for g in ob.vertex_groups}; keep = {g.index: g.name for g in ob.vertex_groups}; W = []; s.groups = getattr(s, 'groups', {}); mark = {}
        for v in me.vertices:
            d = {}
            for g in v.groups:
                n = ix[g.group]
                if n is None: mark.setdefault(keep[g.group], []).append(v.index); continue
                if n.startswith('ch_'): d['chest'] = d.get('chest', 0) + g.weight * .78; d[n[3:]] = d.get(n[3:], 0) + g.weight * .22
                else: d[n] = d.get(n, 0) + g.weight
            t = sum(d.values()); W.append({k: x / t for k, x in d.items()} if t > 1e-6 else {'head': 1} if v.co.z > s.nk + .06 else {'chest': 1})
        s.groups[ob.name] = mark; ob.vertex_groups.clear(); s.put(ob, W); return W

    def put(s, ob, W):
        d = {}
        for i, w in enumerate(W):
            for q, x in w.items():
                if x > .003: d.setdefault(q, []).append((i, x))
        for q, L in d.items():
            g = ob.vertex_groups.get(q) or ob.vertex_groups.new(name=q)
            for i, x in L: g.add((i,), x, 'REPLACE')

    def carry(s, b, ob, groups):
        """Let brows, lashes and teeth move with the skin round them."""
        ids = sorted({i for g in groups for i in s.groups[b.name].get(g, [])}); c = coords(b.data); kd = KDTree(len(ids))
        for n, i in enumerate(ids): kd.insert(c[i], n)
        kd.balance(); q = coords(ob.data); near = [kd.find_n(p, 3) for p in q]; ob.shape_key_add(name='Basis')
        for u in UNITS:
            a = np.empty(len(c) * 3); b.data.shape_keys.key_blocks[u].data.foreach_get('co', a); d = (a.reshape(-1, 3) - c)[ids]
            if np.abs(d).max() < 1e-5: continue
            if u == 'jawOpen' and 'teeth' in ob.name or u == 'jawOpen' and 'tongue' in ob.name:  # the lower jaw carries its teeth
                cz = s.hd.z - .115; ch = np.array([i for i in s.groups[b.name]['body'] if abs(c[i, 1]) < .012 and abs(c[i, 2] - cz) < .012 and c[i, 0] > s.hd.x + .03]); mv = (a.reshape(-1, 3) - c)[ch].mean(0) * .85
                mid = np.median(q[:, 2]); low = np.ones(len(q)) if 'tongue' in ob.name else (q[:, 2] < mid) * 1.; kb = ob.shape_key_add(name=u); kb.data.foreach_set('co', (q + low[:, None] * mv).ravel()); continue
            o = np.array([sum(np.array(d[n]) / (r + 1e-4) for _, n, r in L) / sum(1 / (r + 1e-4) for _, n, r in L) for L in near]); kb = ob.shape_key_add(name=u); kb.data.foreach_set('co', (q + o).ravel())

    def trim(s, b):
        """Keep only the skin that shows: head, neck and hands."""
        import bmesh
        body = set(s.groups[b.name]['body']); nm = {g.index: g.name for g in b.vertex_groups}; kill = []
        for v in b.data.vertices:
            w = {nm[g.group]: g.weight for g in v.groups}; top = max(w, key=w.get) if w else ''
            ok = v.index in body and (top in ('head', 'neck') or top[:4] == 'hand' or top[:1] == 'f' and top[:2] not in ('ft', 'fa') or (top == 'chest' and v.co.z > s.nk - .03 and abs(v.co.y) < .10))
            if top[:2] == 'fa' and v.index in body: S = top[2]; ok = (v.co - s.J['hand' + S]).length < .05
            if not ok: kill.append(v.index)
        bm = bmesh.new(); bm.from_mesh(b.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[i] for i in kill], context='VERTS'); bm.to_mesh(b.data); bm.free()

    def colours(s, b, P, A):
        o = s.o; hc = o['haircol']
        for m in b.data.materials:
            p = next((x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'), None)
            if p: p.inputs['Subsurface Weight'].default_value = .18; p.inputs['Subsurface Radius'].default_value = (.012, .004, .002); p.inputs['Subsurface Scale'].default_value = 1; p.inputs['Roughness'].default_value = .52; s.pores(m, p)
            if p and o['hair'] == 'bald' and m.name.split('.')[-1] == 'body':
                nd, l = m.node_tree.nodes, m.node_tree.links; tc = nd.new('ShaderNodeTexCoord'); sp = nd.new('ShaderNodeSeparateXYZ'); l.new(tc.outputs['Object'], sp.inputs[0]); mr = nd.new('ShaderNodeMapRange'); mr.inputs[1].default_value = s.hd.z + .035; mr.inputs[2].default_value = s.hd.z + .075; mr.inputs[4].default_value = .72; l.new(sp.outputs[2], mr.inputs[0])
                x = nd.new('ShaderNodeMix'); x.data_type = 'RGBA'; cs = [i for i in x.inputs if i.type == 'RGBA']; l.new(mr.outputs[0], x.inputs[0]); l.new(p.inputs['Base Color'].links[0].from_socket, cs[0]); cs[1].default_value = (.50, .29, .20, 1); l.new(next(q for q in x.outputs if q.type == 'RGBA'), p.inputs['Base Color'])
            m.name = s.name + '.' + m.name.split('.')[-1] if m.name.split('.')[0] != s.name else m.name
        im = bpy.data.images.load(A(f"eyes/materials/{o['eyes']}_eye.png"), check_existing=True); m = P['eyes'].data.materials[0]; p = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED')
        for x in m.node_tree.nodes:
            if x.type == 'TEX_IMAGE': x.image = im
        ln = p.inputs['Base Color'].links[0]; hs = m.node_tree.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = .42; hs.inputs['Value'].default_value = .72; m.node_tree.links.new(ln.from_socket, hs.inputs['Color']); m.node_tree.links.new(hs.outputs[0], p.inputs['Base Color'])
        p.inputs['Roughness'].default_value = .08; p.inputs['Coat Weight'].default_value = 1; p.inputs['Coat Roughness'].default_value = .03
        for q, col in (('brow', o.get('browcol', hc)), ('lash', [c * .5 for c in hc])):
            m = P[q].data.materials[0]; p = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); i = p.inputs['Base Color']
            for l in list(i.links): m.node_tree.links.remove(l)
            i.default_value = (*col, 1); p.inputs['Roughness'].default_value = .7; p.inputs['Specular IOR Level'].default_value = .1
        for q in ('teeth', 'tongue'):
            m = P[q].data.materials[0]; p = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); ln = p.inputs['Base Color'].links[0]; hs = m.node_tree.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Value'].default_value = .85 if q == 'teeth' else .5; hs.inputs['Saturation'].default_value = .8; m.node_tree.links.new(ln.from_socket, hs.inputs['Color']); m.node_tree.links.new(hs.outputs[0], p.inputs['Base Color'])
            if q == 'teeth': m.node_tree.links.remove(p.inputs['Base Color'].links[0]); p.inputs['Base Color'].default_value = (.36, .30, .24, 1); p.inputs['Roughness'].default_value = .25
        m = P['shoes'].data.materials[0]; p = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); i = p.inputs['Base Color']
        for l in list(i.links): m.node_tree.links.remove(l)
        i.default_value = (.012, .009, .007, 1); p.inputs['Roughness'].default_value = .3

    def pores(s, m, p):
        n, l = m.node_tree.nodes, m.node_tree.links; z = n.new('ShaderNodeTexNoise'); z.inputs['Scale'].default_value = 900; c = n.new('ShaderNodeTexCoord'); l.new(c.outputs['Object'], z.inputs['Vector'])
        u = n.new('ShaderNodeBump'); u.inputs['Strength'].default_value = .25; u.inputs['Distance'].default_value = .0008; l.new(z.outputs[0], u.inputs['Height']); l.new(u.outputs[0], p.inputs['Normal'])

    # ---- clothes
    def clothes(s, suit):
        o = s.o; me = suit.data; n = len(me.vertices); uf = list(range(n)); c = coords(me); tw = o.get('cloth') == 'tweed'

        def f(x):
            while uf[x] != x: uf[x] = uf[uf[x]]; x = uf[x]
            return x
        for e in me.edges: uf[f(e.vertices[0])] = f(e.vertices[1])
        rt = np.array([f(i) for i in range(n)]); coat = cloth('coat ' + s.name, o['coat'], tw); trou = cloth('trousers ' + s.name, o['trousers']); linen = mat('linen', '#d8d5c6', .8, vcol=False, bump=.2, scale=300) if not o.get('shirt') else coat
        tie = mat('tie ' + s.name, o['tie'], .45, sheen=.3, vcol=False); but = mat('brass', '#c0913c', .28, 1) if o.get('brass') else mat('button', '#120d0a', .3, vcol=False)
        me.materials.clear(); [me.materials.append(m) for m in (coat, trou, linen, tie, but)]; mi = np.zeros(n, int); s.info = []
        for r in set(rt):
            q = c[rt == r]; lo, hi = q.min(0), q.max(0); num = len(q); w = hi[1] - lo[1]
            if lo[2] < .3: k = 1
            elif num > 1500: k = 0
            elif w > .15: k = 2                                   # shirt and collar
            elif abs(hi[1] + lo[1]) / 2 > .3: k = 2 if num > 80 else 4   # cuffs, sleeve buttons
            elif lo[2] > s.sh - .22 and num != 289 : k = 3        # tie
            else: k = 4
            mi[rt == r] = k; s.info.append((k, num, lo.round(2).tolist(), hi.round(2).tolist()))
        me.polygons.foreach_set('material_index', [int(mi[p.vertices[0]]) for p in me.polygons]); me.update()
        if o.get('over'):  # the suit's own buttons go: the overcoat brings its own
            import bmesh
            bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[i] for i in range(n) if mi[i] == 4 and abs(c[i, 1]) < .2], context='VERTS'); bm.to_mesh(me); bm.free(); keep = ~((mi == 4) & (np.abs(c[:, 1]) < .2)); mi, c = mi[keep], c[keep]
        jac = [p for p in me.polygons if mi[p.vertices[0]] == 0]; bv = s.jac = BVHTree.FromPolygons([V(x) for x in c], [tuple(p.vertices) for p in jac])
        jz = c[mi == 0]; hem = jz[:, 2].min(); X = Mesh(s.name + ' coat'); cx = float(np.mean(jz[(jz[:, 2] < s.waist + .05) & (np.abs(jz[:, 1]) < .1)][:, 0])); s.cx = cx

        def ring(z, th):
            d = V((math.cos(th), math.sin(th), 0)); h_ = bv.ray_cast(V((cx, 0, z)) + d * .6, -d); return (h_[0] - V((cx, 0, z))).length if h_[0] and abs(h_[0].y) < .30 else None
        N = 72; TH = [TAU * j / N for j in range(N)]

        def prof(z):
            r = [ring(z, t) for t in TH]; g = [x for x in r if x]; r = [x or sum(g) / len(g) for x in r]
            for _ in range(3): r = [(r[j - 1] + 2 * r[j] + r[(j + 1) % N]) / 4 for j in range(N)]
            return np.array(r)
        if o['long']:  # the coat runs on down from the waist
            lg, fl = o['long'] * s.h, o['flare']; z0 = s.waist + .015; R0 = [prof(z) for z in np.linspace(z0, hem + .03, 7)]; Z = list(np.linspace(z0, hem + .03, 7)); base = np.maximum(R0[-1], R0[-2]); rows = []
            for i, r in enumerate(R0): rows.append(r + (.004 + .006 * i / 6) * (2.2 if o.get('over') else 1))
            m_ = 14; z1 = s.hip - lg
            for i in range(1, m_ + 1): t = i / m_; Z.append(lerp(hem + .03, z1, t)); rows.append(base + (.022 if o.get('over') else .010) + fl * t ** .9)
            P_ = np.zeros((len(Z), N, 3))
            for i, (z, r) in enumerate(zip(Z, rows)):
                t = i / (len(Z) - 1); w_ = 1 + .055 * t * t * np.array([math.sin(5 * a + .8) * .6 + math.sin(8 * a + 2.1) * .5 + .3 * math.sin(13 * a) for a in TH]); P_[i] = np.c_[cx + r * w_ * np.cos(TH), r * w_ * np.sin(TH), np.full(N, z)]
            W = []
            for i in range(len(Z)):
                for j, a in enumerate(TH):
                    z = Z[i]; c_, sn = math.cos(a), math.sin(a); up = float(sm(s.waist - .06, s.waist + .04, z)); dn = float(sm(s.hip + .03, s.hip - .22, z)); F = float(sm(-.45, .45, c_)); L = float(sm(-.4, .4, sn)); W.append({'chest': up, 'pelvis': max(0, 1 - up - dn), 'skFL': dn * F * L, 'skFR': dn * F * (1 - L), 'skBL': dn * (1 - F) * L, 'skBR': dn * (1 - F) * (1 - L)})
            uv = np.array([[(j / N, i / 20) for j in range(N)] for i in range(len(Z))]); X.grid(P_, coat, W, uv=uv, caps=False)
            Pi = P_[::-1].copy(); ce = np.array([cx, 0, 0]); Pi[..., :2] = ce[:2] + (Pi[..., :2] - ce[:2]) * .975; X.grid(Pi[:12], coat, [W[(len(Z) - 1 - i) * N + j] for i in range(12) for j in range(N)], caps=False)
            for i in range(3):  # buttons down the front
                if o.get('cape') or o['suit'] == 'tie':
                    z = s.waist - .02 - i * .12; r = np.interp(-z, [-q for q in Z], [x[0] for x in rows]); X.ball(V((cx + r + .001, -.018, z)), (.005, .012, .012), but, {'pelvis': 1}, seg=12)
        if o.get('cape'): s.cape(X, coat)
        if o.get('over'): s.overcoat(X, coat, Z, rows, P_, W, N)
        # white cuffs where the suit has none
        if o['suit'] != 'double':
            for S in 'LR': a, d = s.J['hand' + S], s.dir['fa' + S]; X.tube([a - d * .035, a + d * .010], [(.029, .029)] * 2, linen, {'fa' + S: 1}, seg=20, caps=False)
        if o['suit'] == 'double':  # a high collar inside the coat
            P = []
            for z, ex in ((s.nk - .045, .020), (s.nk - .030, .014), (s.nk - .020, .010), (s.nk - .012, .008)):
                row = []
                for t in np.linspace(0, TAU, 40, endpoint=False):
                    d = V((math.cos(t), math.sin(t), 0)); bk = max(0, -math.cos(t)); zz = lerp(z, max(z, s.nk - .004), min(1, bk * 1.6)); c0 = V((s.J['neck'].x + (z - s.nk) * .25, 0, zz - .012 * math.cos(t))); hh = s.surfn.ray_cast(c0 + d * .2, -d); row.append(tuple((hh[0] if hh[0] and (hh[0] - c0).length < .10 else c0 + d * .062) + d * ex * (1 - .6 * bk)))
                P.append(row)
            P = np.array(P)
            for _ in range(4): P = (P * 2 + np.roll(P, 1, 1) + np.roll(P, -1, 1)) / 4
            X.grid(P, linen, {'neck': .5, 'chest': .5}, caps=False)
        if X.v: ob = X.build(s.arm); s.parts.append(ob)
        if o.get('hat'): s.tophat()

    def overcoat(s, X, coat, Z, rows, P_, W, N):
        """A gentleman's double-breasted overcoat: velvet collar, broad peaked lapels, two rows of horn buttons, a lapped front."""
        bv, cx = s.jac, s.cx; vel = mat('velvet ' + s.name, '#0b1016', .95, vcol=False, sheen=.6, bump=.15, scale=300); horn = mat('horn', '#6a4a2c', .25, vcol=False, coat=.5); top = Z[0] - .01

        def at(y, z):
            """A place on the front of the coat, and which way is out."""
            if z > top:
                h = bv.ray_cast(V((cx + .6, y, z)), V((-1, 0, 0))); return (h[0], h[1]) if h[0] and h[0].x > cx - .01 else (None, None)
            r = lambda th: np.interp(-z, [-q for q in Z], [float(np.hypot(P_[i, j, 0] - cx, P_[i, j, 1])) for i, j in ((i, int(round(th / TAU * N)) % N) for i in range(len(Z)))]); th = 0
            for _ in range(6): R = r(th); th = math.asin(np.clip(y / R, -.95, .95))
            return V((cx + R * math.cos(th), y, z)), V((math.cos(th), math.sin(th), 0))

        def wt(y, z):
            if z > top: return {'chest': 1}
            i = int(np.argmin([abs(q - z) for q in Z])); return W[i * N + int(round(math.atan2(y, .16) / TAU * N)) % N]
        zt = s.nk - .012; zb = s.waist + .115
        for sg in (1, -1):
            def edge(z):
                for y in np.arange(.0, .14, .003):
                    if at(sg * y, z)[0]: return float(y)
                return .08
            zs = np.linspace(zt, zb, 34); e = np.array([edge(z) for z in zs]); e = np.convolve(np.pad(e, 3, mode='edge'), np.ones(7) / 7, 'valid')
            t = np.linspace(0, 1, 34); wd = np.where(t < .20, .040 + .06 * t, np.where(t < .26, .034, .088 * (1 - ((t - .26) / .74) ** 1.5) + .012)); lift = np.where((t >= .26) & (t < .48), .030 * (1 - (t - .26) / .22), 0)
            P = np.zeros((34, 9, 3)); Bk = np.zeros((34, 9, 3))
            for i, z in enumerate(zs):
                last = None
                for j, u in enumerate(np.linspace(0, 1, 9)):
                    y = e[i] - .003 + wd[i] * u; zz = z + lift[i] * u * u; p, n_ = at(sg * y, min(zz, s.sh + .03)); p = p or last or V((cx + .10, sg * y, zz)); p = V((p.x, sg * y, zz)); last = p; q = p + V((.0085 + .007 * math.sin(math.pi * min(1, u * 1.3)) * (1 - u), 0, 0)); P[i, j] = q; Bk[i, j] = p + V((-.002, 0, 0))
            for _ in range(2): P[1:-1, :, 0] = (P[1:-1, :, 0] * 2 + P[:-2, :, 0] + P[2:, :, 0]) / 4
            loop = np.concatenate([P, Bk[:, ::-1]], 1)  # front, edge and back in one closed strip
            if sg < 0: loop = loop[:, ::-1]
            for a, b, m in ((0, 9, vel), (8, 34, coat)): X.grid(loop[a:b], m, {'chest': 1}, caps=True)
            for z in (zb - .015, zb - .125, zb - .235, zb - .345):  # buttons
                y = sg * (.072 if z > zb - .1 else .066); p, n_ = at(y, z)
                if p: X.ball(p + n_ * .006, (.0055, .0145, .0145), horn, wt(y, z), seg=16); X.ball(p + n_ * .0105, (.003, .008, .008), mat('button', '#120d0a', .3, vcol=False), wt(y, z), seg=10)
        # the lapped front edge, from the lapel to the hem
        L = [(p[0] + p[1] * .004, z) for z in np.linspace(zb - .005, Z[-1] + .01, 26) for p in [at(-.112 + .02 * (z < zb - .3), z)] if p[0]]
        G = np.array([tuple(p) for p, _ in L]); K_ = np.pad(G, ((3, 3), (0, 0)), mode='edge'); G[:, :2] = np.stack([np.convolve(K_[:, i], np.ones(7) / 7, 'valid') for i in (0, 1)], 1); L = [(V(g) + V((.002, 0, 0)), 0) for g in G]
        X.tube([p for p, _ in L], [(.0045, .0030)] * len(L), coat, lambda t, x, p: wt(p[1], p[2]), seg=8, caps=False)
        # velvet collar round the back of the neck
        A_ = np.linspace(.95, TAU - .95, 44); c0 = s.J['neck'].x - .004; r = [(.063, s.nk - .004), (.066, s.nk + .024), (.073, s.nk + .024), (.092, s.nk - .014), (.088, s.nk - .018)]
        X.grid(np.array([[(c0 + rr * math.cos(a), rr * 1.06 * math.sin(a), z - .030 * max(0, math.cos(a))) for a in A_] for rr, z in r]), vel, {'chest': .75, 'neck': .25}, wrap=False)

    def cape(s, X, coat):
        """Shoulder cape: a cloth cone laid over the shoulders, following the coat beneath, falling free at the elbows."""
        N = 84; z0 = s.nk + .018; rows, Wt = [], []; bv = s.jac; c0 = V((s.J['neck'].x - .006, 0, 0)); half = s.sw + .050; R = 16
        for i in range(R):
            t = i / (R - 1); row = []
            for j in range(N):
                a = TAU * j / N; ca, sa = math.cos(a), math.sin(a); u = t ** .8
                rx_ = lerp(.066, .172, u ** .75); ry_ = lerp(.070, half + .034, u ** .62); w_ = 1 + .045 * u * u * (math.sin(7 * a) + .6 * math.sin(11 * a + 1)); y = ry_ * sa * w_; x = c0.x + .012 * (1 - u) + rx_ * ca * w_
                slope = lerp(0, .055, min(1, abs(y) / half)); zz = z0 - slope - .36 * u ** 1.75 - .012 * u; p = V((x, y, zz)); q = bv.find_nearest(p)
                if q[0] and i:
                    d = p - q[0]; side = d.dot(q[1])
                    if side < .012: p = q[0] + q[1] * .012
                row.append(p); k = float(sm(.35, 1, u) * sm(.35, .95, abs(sa))) * .5; Wt.append({'chest': 1 - k, ('uaL' if sa > 0 else 'uaR'): k})
            rows.append(row)
        P = np.array([[tuple(p) for p in r] for r in rows])
        for _ in range(3):
            P[1:-1] = (P[1:-1] * 2 + P[:-2] + P[2:]) / 4; P[1:] = (P[1:] * 2 + np.roll(P[1:], 1, 1) + np.roll(P[1:], -1, 1)) / 4
        X.grid(P, coat, Wt, uv=np.array([[(j / N * 3, i / 20) for j in range(N)] for i in range(R)]), caps=False)
        Q_ = P[::-1].copy(); Q_[..., :2] = (Q_[..., :2] - [c0.x, 0]) * .975 + [c0.x, 0]; X.grid(Q_[:9], coat, [Wt[(R - 1 - i) * N + j] for i in range(9) for j in range(N)], caps=False)
        # stand-and-fall collar
        A_ = np.linspace(.5, TAU - .5, 40); r = [(.064, s.nk + .010, 0), (.068, s.nk + .045, 0), (.076, s.nk + .040, 0), (.092, s.nk + .004, 0), (.088, s.nk + .001, 0)]
        P = np.array([[(c0.x + .002 + (rr + .006 * math.cos(a)) * math.cos(a), rr * 1.05 * math.sin(a), z - .016 * math.cos(a) - (.02 if i > 2 else 0) * max(0, math.cos(a))) for a in A_] for i, (rr, z, _) in enumerate(r)]); X.grid(P, coat, {'chest': .75, 'neck': .25}, wrap=False)

    def tophat(s):
        """The hats from kit.py, sized to this head."""
        o = dict(s.o); tmp = Mesh(s.name + ' hat'); hold = getattr(s, 'm', None); s.m = tmp; hd = s.hd; s.hd = V((.006, 0, -.052)); s.hat(o); s.hd = hd; s.m = hold
        c = coords(s.b.data); q = c[(c[:, 2] > hd.z + .045) & (c[:, 2] < hd.z + .075)]; L, W_ = (q[:, 0].max() - q[:, 0].min()) / 2, (q[:, 1].max() - q[:, 1].min()) / 2; cx = (q[:, 0].max() + q[:, 0].min()) / 2; top = c[:, 2].max()
        fx, fy = (L + .009) / .112, (W_ + .009) / .094; fz = max(1, (top + .012 - hd.z - .05) / .105) if o['hat'] != 'top' else 1.05; b0 = hd.z + (.052 if o['hat'] == 'deer' else .043); s.hatz = b0 - .010
        tmp.v = [(p[0] * fx + cx, p[1] * fy, p[2] * fz + b0) for p in tmp.v]; ob = tmp.build(s.arm); s.parts.append(ob)
        for m in tmp.mats:
            if m.name.startswith('hat') and o.get('cloth') == 'tweed':
                i = tmp.mats.index(m); ob.data.materials[i] = cloth('coat ' + s.name, o['coat'], True)

    # ---- hair, strand by strand
    def barber(s):
        o = s.o; bv = s.surfn; rnd = random.Random(7); hd = s.hd; c = coords(s.b.data); fr = c[:, 0].max(); top = c[(np.abs(c[:, 1]) < .05)][:, 2].max(); q = c[np.abs(c[:, 2] - hd.z) < .02]; bk = q[:, 0].min(); wd = q[:, 1].max(); s.st = []; ear = hd.x - .02
        dens = (HAIR.get(s.name, HAIR.get('', .45))) if NEAR[0] else .15  # how many of the hairs are really made; fewer are drawn thicker
        L, z0 = (hd.x + .06) - bk, hd.z; style = o['hair']; hz = getattr(s, 'hatz', 9)
        ctr = V((hd.x - .035, 0, z0 + .02)); eyeT = z0

        def scalp(p):
            """1 inside the hairline."""
            x, y, z = p.x - hd.x, abs(p.y), p.z - z0
            back = -.085 if x < -.09 else lerp(-.085, .005, sm(-.09, -.055, x))   # nape rising to the ear
            line = lerp(back, .070, sm(-.004, .046, x)) + .004 * noise.noise(p * 90)  # temple rising to the forehead
            side = -.022 < x < .004 and z < .012
            if -.024 < x < .004: line = lerp(-.030, -.012, sm(-.008, .002, x))        # a short sideburn
            fr_ = .072 + (.016 if style == 'back' else .0) * math.exp(-((y - .045) / .02) ** 2)
            if x > .030: line = fr_
            if style == 'bald' and z > .050 - .02 * sm(-.09, -.02, x): return False
            return z > line

        def grow(p, n, d, ln, seg=7, lift=.004, w=.00005, wave=0, stiff=.0, droop=0):
            pts = [p - n * .001]; q = p + n * .0006; st = ln / seg
            for i in range(seg):
                hit = bv.find_nearest(q); nn = hit[1] if hit[0] else n; dd = (d - nn * d.dot(nn)).normalized() if stiff < 1 else d
                dd = (dd + nn * stiff).normalized(); q = q + dd * st; h2 = bv.find_nearest(q)
                t = (i + 1) / seg; tgt = lift * math.sin(math.pi * min(1, .15 + t * .8)) ** .7
                if h2[0] and stiff == 0: q = h2[0] + h2[1] * tgt
                q = q + V((0, 0, -droop * t * st)); pts.append(q.copy())
            s.st.append((pts, w / math.sqrt(dens)))
        # every skin triangle on the scalp gives strands in proportion to its size
        tri = []; ar = []; me = s.b.data; me.calc_loop_triangles(); body = {i for i, m in enumerate(me.materials) if m.name.startswith(s.name + '.body')} or {0}
        for t in me.loop_triangles:
            if t.material_index in body:
                a, b, d = (V(c[i]) for i in t.vertices); m_ = (a + b + d) / 3
                if m_.z > z0 - .16: tri.append((a, b, d, t.normal.copy())); ar.append(t.area)
        cum = np.cumsum(ar); nr = lambda k: [tri[i] for i in np.searchsorted(cum, np.random.default_rng(3).random(k) * cum[-1])]

        def pt(T): 
            u, v = rnd.random(), rnd.random()
            if u + v > 1: u, v = 1 - u, 1 - v
            return T[0] + (T[1] - T[0]) * u + (T[2] - T[0]) * v
        for T in nr(int((95000 if style != 'bald' else 42000) * dens)):
            p, n = pt(T), T[3]
            if p.z > hz + .008 + .16 * min(0, p.x - hd.x + .02) or not scalp(p): continue
            x, y, z = p.x - hd.x, p.y, p.z - z0; sg = 1 if y > 0 else -1; j = V((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))) * .13
            if style == 'back': d = V((-1, sg * .10, -.30 if z < .05 else -.02)) + j; ln = rnd.uniform(.03, .055); lf = .006
            elif style == 'side': pr = .032; d = V((-.55, (1 if y > pr else -1) * 1.0, -.35)) + j if z > .055 else V((-.55, 0, -.9)) + j; ln = rnd.uniform(.022, .042); lf = .008
            else: d = V((-.65, 0, -.75)) + j; ln = rnd.uniform(.02, .036); lf = .008
            if -.026 < x < .012 and z < .022: d = V((.05, 0, -1)) + j * .8; ln = min(ln, .020); lf = .004
            edge = 1 if z > .02 else .75; grow(p, n, d, ln * edge, lift=lf)
        # moustache, whiskers
        if o.get('tache'):
            k = o['tache']; ml = c[(np.abs(c[:, 1]) < .004) & (c[:, 2] < z0 - .03) & (c[:, 2] > z0 - .075)]; nz = ml[np.argmax(ml[:, 0])]
            seq = ml[np.argsort(-ml[:, 2])]; lipz = s.lipline(); s.lz = lipz
            for i in range(int(3600 * max(dens, .3))):
                y = rnd.uniform(-1, 1); y = math.copysign(abs(y) ** .8, y) * .030 * k; t = abs(y) / (.030 * k); zz = lipz + .0045 + rnd.random() ** 1.1 * .0115 * (1 - .75 * t) - .006 * t * t; h_ = bv.ray_cast(V((fr + .05, y, zz)), V((-1, 0, 0)))
                if not h_[0]: continue
                sg = 1 if y > 0 else -1; grow(h_[0], h_[1], V((.25, sg * (.35 + 1.2 * t), -.75 + .55 * t)) + V((rnd.uniform(-.1, .1), rnd.uniform(-.12, .12), rnd.uniform(-.1, .1))), rnd.uniform(.009, .015) * k, seg=5, lift=.0045, w=.00007)
        if o.get('whisk'):
            for T in nr(int(60000 * dens)):
                p, n = pt(T), T[3]; x, y, z = p.x - hd.x, abs(p.y), p.z - z0
                u = sm(.04, -.07, z); fe = rnd.uniform(-1, 1) * .006
                if lerp(-.034, -.026, u) + fe < x < lerp(-.004, .016, u) + fe and -.088 + 1.4 * abs(x + .004) + fe < z < .04 and y > .045:
                    if rnd.random() < .75: grow(p, n, V((-.25, 0, -1)) + V((rnd.uniform(-.25, .25), 0, 0)), rnd.uniform(.012, .022), seg=5, lift=.007, w=.00007)
        if o.get('browcol') or s.name in ('wat',):
            pass
        s.strands()

    def lipline(s):
        """Height of the parting of the lips, from the shapes: where opening the jaw first bites."""
        k = s.b.data.shape_keys.key_blocks; a = np.empty(len(s.b.data.vertices) * 3); k['jawOpen'].data.foreach_get('co', a); a = a.reshape(-1, 3); c = np.empty(a.size); k[0].data.foreach_get('co', c); c = c.reshape(-1, 3)
        q = (np.abs(c[:, 1]) < .006) & (c[:, 0] > s.hd.x + .055) & (c[:, 2] < s.hd.z - .04) & (c[:, 2] > s.hd.z - .11); d = (c - a)[q][:, 2]; z = c[q][:, 2]; mv = d > .35 * d.max(); return float(z[mv].max())

    def strands(s):
        if not s.st: return
        n = len(s.st[0][0]); cu = bpy.data.hair_curves.new(s.name + ' hair'); sizes = [len(p) for p, _ in s.st]; cu.add_curves(sizes); cu.attributes['position'].data.foreach_set('vector', np.array([tuple(q) for p, _ in s.st for q in p]).ravel())
        r = cu.attributes.get('radius') or cu.attributes.new('radius', 'FLOAT', 'POINT'); r.data.foreach_set('value', [w * (1 - .7 * (i / (len(p) - 1)) ** 2) for p, w in s.st for i in range(len(p))])
        ob = bpy.data.objects.new(s.name + ' hair', cu); bpy.context.scene.collection.objects.link(ob); m = bpy.data.materials.new('hair ' + s.name); m.use_nodes = True; nd, l = m.node_tree.nodes, m.node_tree.links; p = next(x for x in nd if x.type == 'BSDF_PRINCIPLED')
        hi = nd.new('ShaderNodeHairInfo'); mr = nd.new('ShaderNodeMapRange'); mr.inputs[3].default_value = .55; mr.inputs[4].default_value = 1.5; l.new(hi.outputs['Random'], mr.inputs[0]); x = nd.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1
        cs = [i for i in x.inputs if i.type == 'RGBA']; cs[0].default_value = (*s.o['haircol'], 1); l.new(mr.outputs[0], cs[1]); l.new(next(q for q in x.outputs if q.type == 'RGBA'), p.inputs['Base Color']); p.inputs['Roughness'].default_value = .42; p.inputs['Specular IOR Level'].default_value = .35; cu.materials.append(m)
        ob.parent = s.arm; ob.parent_type = 'BONE'; ob.parent_bone = 'head'; bn = s.arm.data.bones['head']; ob.matrix_parent_inverse = (bn.matrix_local @ M.Translation((0, bn.length, 0))).inverted(); s.hairob = ob

    # ---- posing: the old figure's sums with this body's own joints
    def limbq(s, b, d, pole, p0):
        return (frame3(d, pole) @ frame3(s.dir[b], p0).transposed()).to_quaternion()

    def pose(s, f, *a, mouth=0, lid=0, brow=(0, 0), smile=0, **k):
        K = super().pose(f, *a, mouth=mouth, lid=lid, brow=brow, smile=smile, **k)
        lk = k.get('look', (0, 0)); L = float(np.clip(lid * 1.0 + max(0, lk[1]) * .5, 0, 1)); v = dict.fromkeys(UNITS, 0.); m = float(np.clip(mouth, 0, 1.2))
        v['eyeBlinkLeft'] = v['eyeBlinkRight'] = L; w = max(0, -lid * 4); v['eyeWideLeft'] = v['eyeWideRight'] = min(1, w + .5 * max(0, brow[0] - .4)); v['jawOpen'] = .36 * m; v['mouthFunnel'] = .06 * m; v['mouthClose'] = .0
        v['mouthSmileLeft'], v['mouthSmileRight'] = .55 * smile, .45 * smile; v['mouthRollLower'] = 0.12 * (1 - min(1, m * 3)); up, an = brow
        v['browInnerUp'] = float(np.clip(up * .6 + max(0, an) * .7, 0, 1)); v['browOuterUpLeft'] = v['browOuterUpRight'] = float(np.clip(up * .6, 0, 1)); v['browDownLeft'] = v['browDownRight'] = float(np.clip(max(0, -up) * .7 + max(0, -an) * .7, 0, 1)); v['eyeSquintLeft'] = v['eyeSquintRight'] = .35 * v['browDownLeft'] + .3 * smile
        for u in UNITS: s.fk[u].append(v[u])
        return K

    def bake(s):
        g = np.exp(-.5 * (np.arange(-3, 4) / 1.0) ** 2); g /= g.sum()  # the last small roughness, taken off everything above the hips
        sm_ = lambda a: np.stack([np.convolve(np.pad(a[:, i], 3, mode='edge'), g, 'valid') for i in range(a.shape[1])], 1)
        for b, k in s.keys.items():
            if len(k) > 6 and b[:2] in ('pe', 'ch', 'ne', 'he', 'ua', 'fa', 'ha', 'th', 'sh'): L, R = sm_(np.array([tuple(x[0]) for x in k])), sm_(np.array([tuple(x[1]) for x in k])); s.keys[b] = [(V(l), Q(r).normalized(), x[2]) for l, r, x in zip(L, R, k)]
        for b, k in s.keys.items():
            p = f'pose.bones["{b}"].'; bulk(s.arm, p + 'location', s.fr, [s.arm.data.bones[b].matrix_local.to_3x3().inverted() @ x[0] for x in k]); r = s.arm.data.bones[b].matrix_local.to_quaternion(); bulk(s.arm, p + 'rotation_quaternion', s.fr, [tuple(r.inverted() @ x[1] @ r) for x in k])
        sk = s.b.data.shape_keys
        for u in UNITS:
            if u in sk.key_blocks and max(s.fk[u]) > 0: bulk(sk, f'key_blocks["{u}"].value', s.fr, [(x,) for x in s.fk[u]])


def w0(BJ, S): return BJ['wrist.' + S][0]
