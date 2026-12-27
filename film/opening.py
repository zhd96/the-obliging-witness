"""The opening film, shot by shot, in Blender.

    blender -b --python film/opening.py -- SHOT [--frames 1,50,90] [--scale 1.0] [--samples 24] [--out DIR] [--save]

Bars are 34 frames; the score (score.py) is written on the same bars. Spoken lines are shown as subtitles.
"""
import sys, os, math, random, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from mathutils import Vector as V, Matrix as M, Quaternion as Q, noise
from mocap import Move, Arms, fold
from kit import *
from sets import *
from people import Person, PEOPLE, NEAR, HAIR
from cues import BAR, SHOTS, LINES

A = sys.argv[sys.argv.index('--') + 1:]
opt = lambda k, d=None: A[A.index(k) + 1] if k in A else d
SHOT = A[0]; MOUTH.update({tuple(map(int, k.split()[:2])): v for k, v in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'mouth.json'))).items() if k.split()[2] == SHOT}); NEAR[0] = SHOT not in ('s4a', 's4c', 's5', 's7a'); W, H = 1920, 804
HAIR.update(dict(s2={'': .8}, s7b={'': .25}, s7c={'': .15, 'hol': .6}).get(SHOT, {'': .4}))


def start(world=(.01, .02, .02), strength=1):
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    s = bpy.context.scene; s.render.engine = 'BLENDER_EEVEE'; e = s.eevee
    s.render.resolution_x, s.render.resolution_y = W, H; s.render.fps = FPS; s.render.resolution_percentage = int(100 * float(opt('--scale', 1)))
    e.taa_render_samples = int(opt('--samples', 24)); e.use_raytracing = True; e.ray_tracing_method = 'SCREEN'
    e.volumetric_tile_size = '8'; e.volumetric_samples = 48; e.volumetric_end = 45; e.use_volumetric_shadows = False
    for k, v in dict(use_shadows=True, shadow_ray_count=1, shadow_step_count=6, shadow_resolution_scale=.45).items():
        if hasattr(e, k): setattr(e, k, v)
    s.render.use_motion_blur = True; s.render.motion_blur_shutter = .5; s.render.motion_blur_position = 'CENTER'; e.motion_blur_steps = 1  # without it walking people strobe at 24 frames
    s.view_settings.exposure = dict(s1=.3, s2=.25, s3=.2, s4a=.5, s4b=.55, s4c=.45, s5=.45, s6=.5).get(SHOT, 0)
    w = bpy.data.worlds.new('w'); s.world = w; b = w.node_tree.nodes.get('Background') if w.node_tree else None
    if not b: w.use_nodes = True; b = w.node_tree.nodes['Background']
    b.inputs[0].default_value = (*world, 1); b.inputs[1].default_value = strength
    s.view_settings.look = 'AgX - Medium High Contrast' if 'AgX - Medium High Contrast' in s.view_settings.bl_rna.properties['look'].enum_items.keys() else s.view_settings.look
    # glow round the lights
    g = bpy.data.node_groups.new('grade', 'CompositorNodeTree'); g.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    rl = g.nodes.new('CompositorNodeRLayers'); gl = g.nodes.new('CompositorNodeGlare'); out = g.nodes.new('NodeGroupOutput')
    gl.inputs['Type'].default_value = 'Bloom'; gl.inputs['Threshold'].default_value = 1.0; gl.inputs['Strength'].default_value = .35; gl.inputs['Size'].default_value = .6
    g.links.new(rl.outputs[0], gl.inputs[0]); g.links.new(gl.outputs[0], out.inputs[0]); s.compositing_node_group = g
    return s


def camera(frames, pos, look, lens, fstop=None, focus=None, shake=0, roll=0):
    """pos, look and lens are Tracks (or values). A little hand-held life is added with shake."""
    c = bpy.data.cameras.new('cam'); o = bpy.data.objects.new('cam', c); s = bpy.context.scene; s.collection.objects.link(o); s.camera = o; c.sensor_width = 36; c.clip_start = .03; c.clip_end = 200
    f_ = lambda t: t if callable(t) else (lambda f: np.array(t, float)); pos, look, lens = f_(pos), f_(look), f_(lens); mats = []
    for f in frames:
        p = V(pos(f)); l = V(look(f)); d = (l - p).length
        l += V((wob(f, 1, 38), wob(f, 2, 45), wob(f, 3, 33))) * shake * d; q = (l - p).to_track_quat('-Z', 'Y') @ Q((0, 0, 1), roll)
        mats.append(M.Translation(p) @ q.to_matrix().to_4x4())
    follow(o, frames, mats); bulk(c, 'lens', frames, [float(np.ravel(lens(f))[0]) for f in frames])
    if fstop:
        c.dof.use_dof = True; c.dof.aperture_fstop = fstop; fo = f_(focus if focus is not None else look); bulk(c, 'dof.focus_distance', frames, [(V(fo(f)) - V(pos(f))).length for f in frames])
    return o


def spans(key):
    """When each speaker talks in this shot, in frames of the shot."""
    return [(int((a - SHOTS[SHOT][0]) * BAR), int((b - SHOTS[SHOT][0]) * BAR)) for sh, who, a, b, _ in LINES if sh == SHOT and who == key]


def bend(tr, seed):
    """Small living movements added to a head."""
    return lambda f: tr(f) + np.array([wob(f, seed, 26, .035), wob(f, seed + 1, 21, .025), wob(f, seed + 2, 34, .02)])


def talk_arms(F, spans, name='19_08', amp=1):
    """Hands of a real talker: spans = [(first frame, last frame, second in the recording)]; returns the arms and how much they lead."""
    out = []
    for a, b, t in spans:
        A_ = Arms(name, [t + (f - a) / FPS for f in F]); out.append((A_, lambda f, a=a, b=b: amp * float(sm(a - 9, a + 9, f) * (1 - sm(b - 12, b + 12, f)))))
    return lambda f: [(A_, w(f)) for A_, w in out]


def mouths(todo, out):
    """Render only the lower faces of those who speak (a file: shot, frame, who), one patch for each frame. patch.py lays them over the frames already there."""
    from bpy_extras.object_utils import world_to_camera_view as see
    s = bpy.context.scene; s.render.use_border = True; s.render.use_crop_to_border = False; faces = []; t0 = time.time(); boxes = {}
    for o in bpy.data.objects:
        k = o.type == 'MESH' and o.data.shape_keys and o.data.shape_keys.key_blocks.get('jawOpen')
        if k and len(o.data.vertices) > 3000:
            a = np.empty(len(k.data) * 3); b = a.copy(); k.data.foreach_get('co', a); o.data.shape_keys.key_blocks[0].data.foreach_get('co', b); d = np.linalg.norm((a - b).reshape(-1, 3), axis=1); faces.append((o, np.where(d > .25 * d.max())[0][::7]))
    who = json.load(open(opt('--mouths')))[SHOT]; todo = [f for f in todo if str(f) in who]
    for f in todo:
        p = f'{out}/{f:04d}.png'; js = p[:-4] + '.json'
        if os.path.exists(p) and os.path.exists(js): continue
        s.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); B = []
        for o, ids in faces:
            if o.name not in who[str(f)]: continue
            e = o.evaluated_get(dg); v = e.data.vertices; q = np.array([see(s, s.camera, e.matrix_world @ v[i].co)[:3] for i in ids])
            if q[:, 2].min() > 0 and q[:, 0].max() > 0 and q[:, 0].min() < 1 and q[:, 1].max() > 0 and q[:, 1].min() < 1:
                lo, hi = q.min(0), q.max(0); w = max(hi[0] - lo[0], .02) * .45; h = (hi[1] - lo[1]) * .4; B.append([float(max(0, lo[0] - w)), float(max(0, lo[1] - h)), float(min(1, hi[0] + w)), float(min(1, hi[1] + h))])
        if not B: continue
        x0, y0, x1, y1 = min(b[0] for b in B), min(b[1] for b in B), max(b[2] for b in B), max(b[3] for b in B)
        s.render.border_min_x, s.render.border_min_y, s.render.border_max_x, s.render.border_max_y = x0, y0, x1, y1
        s.render.filepath = p; bpy.ops.render.render(write_still=True); json.dump(B, open(js, 'w'))
    print(f'DONE {SHOT} {time.time() - t0:.1f}s for {len(todo)}', flush=True)


def finish(frames):
    s = bpy.context.scene; s.frame_start, s.frame_end = frames[0], frames[-1]
    out = opt('--out', '/tmp/film'); os.makedirs(f'{out}/{SHOT}', exist_ok=True)
    if '--save' in A: bpy.ops.wm.save_as_mainfile(filepath=f'{out}/{SHOT}.blend', compress=True)
    todo = [int(x) for x in opt('--frames').split(',')] if '--frames' in A else frames
    s.render.image_settings.file_format = 'PNG'; s.render.image_settings.compression = 15; s.render.use_overwrite = True; t0 = time.time(); n = 0
    if '--mouths' in A: return mouths(todo, f'{out}/{SHOT}')
    for f in todo:
        p = f'{out}/{SHOT}/{f:04d}.png'
        if '--frames' not in A and os.path.exists(p) and os.path.getsize(p) > 1000: continue
        s.frame_set(f); s.render.filepath = p + '.part.png'; bpy.ops.render.render(write_still=True); os.replace(p + '.part.png', p); n += 1
    print(f'DONE {SHOT} {n} frames {time.time() - t0:.1f}s', flush=True)


NIGHT = '#9fc0c4'; GAS = '#ffc067'


# ---------------------------------------------------------------- 1  London, the lit window
def london(F):
    n = len(F); start((.012, .026, .028), 1)
    terrace('harlow', lit=[(3, 3.2), (6, 1.3)], fan=1.4); ground(); far = Mesh('far'); houses(far, [-34, -28, -21, -14.6, -7.3], .1, 3); houses(far, [7.3, 14, 21, 28, 35], .1, 5); far.build()
    lamp(-3.1, -2.9, 240); lamp(9.4, -2.9, 240); lamp(-13.5, -2.9, 200)
    # the study window is the lit one on the ground floor, right; its light goes out
    out = 5.9 * BAR
    g = MATS['room glow 3.20']; b = next(x for x in g.node_tree.nodes if x.type == 'BSDF_PRINCIPLED').inputs['Emission Strength']
    flick = lambda f: (1 + .10 * wob(f, 4, 5) + .06 * wob(f, 9, 2)) * (1 if f < out else max(0, 1 - (f - out) / 5))
    for f in F: b.default_value = 3.2 * flick(f); b.keyframe_insert('default_value', frame=f)
    L = light('AREA', (5.0, -.15, 2.2), 60, '#ffb45c', 1.1, rot=(5.0, -4, .2)); 
    for f in F: L.data.energy = 60 * flick(f); L.data.keyframe_insert('energy', frame=f)
    light('SUN', (0, 0, 10), .35, NIGHT, .3, rot=(3, 6, 0)); light('AREA', (0, -16, 12), 900, NIGHT, 12, rot=(0, 0, 3))
    rain(F, x=(-10, 12), y=(-13, -.4), H=10, n=2600); fog(.030)
    camera(F, Track({0: (-5.6, -14.6, 1.25), n: (3.5, -6.6, 1.95)}), Track({0: (1.2, 0, 4.2), n * .62: (4.4, 0, 2.6), n: (4.9, 0, 2.3)}), Track({0: 27, n: 46}), shake=.0016)


# ---------------------------------------------------------------- the study
def study_room():
    r = Mesh('room'); wp = damask('paper', '#0f3a30', '#1a5243'); wd = wood('panel', '#4a2718', .35, (6, 6, .8)); fl = wood('floor', '#4a2a18', .25, (.6, 8, 1), .5); tr = mat('ceiling', '#7d8270', .9); br = mat('brass', '#c0913c', .28, 1)
    x0, x1, y1, h = -4.2, 4.4, 2.6, 3.3
    r.add([(x0, -5, 0), (x1, -5, 0), (x1, y1, 0), (x0, y1, 0)], [(0, 1, 2, 3)], fl, flat=True); r.add([(x0, -5, h), (x0, y1, h), (x1, y1, h), (x1, -5, h)], [(0, 1, 2, 3)], tr, flat=True)
    r.add([(x0, y1, 0), (x1, y1, 0), (x1, y1, h), (x0, y1, h)], [(0, 1, 2, 3)], wp, flat=True); r.add([(x0, -5, 0), (x0, y1, 0), (x0, y1, h), (x0, -5, h)], [(0, 1, 2, 3)], wp, flat=True)
    # right wall with the garden window
    for a, b, c, d in ((-5, -.6, 0, h), (1.0, y1, 0, h), (-.6, 1.0, 0, .35), (-.6, 1.0, 2.75, h)): r.add([(x1, a, c), (x1, a, d), (x1, b, d), (x1, b, c)], [(0, 1, 2, 3)], wp, flat=True)
    for i in range(3): r.box((x1, -.6 + .8 * i, 1.55), (.07, .05, 2.4), wd)
    for z in (.37, 1.2, 1.95, 2.73): r.box((x1, .2, z), (.07, 1.6, .04), wd)
    cu = mat('study curtain', '#4a1119', .85, sheen=.5)
    for s, y in ((1, -.95), (-1, 1.35)):
        P = np.array([[(x1 - .16 + .05 * math.sin(j * 1.35), y + s * .5 * j / 24, z) for j in range(25)] for z in (0.02, 1, 2, 2.95)]); r.grid(P, cu, None, wrap=False)
    # dado, picture rail, skirting
    for (cx, cy, lx, ly) in ((.1, y1 - .015, x1 - x0, .03), (x0 + .015, -1.2, .03, 7.6)):
        r.box((cx, cy, .45), (lx, ly, .9), wd); r.box((cx, cy, .92), (lx + .02, ly + .05, .05), wd, bev=.01); r.box((cx, cy, .09), (lx, ly + .04, .18), wd, bev=.01); r.box((cx, cy, 2.75), (lx, ly + .03, .05), wd, bev=.01); r.box((cx, cy, h - .08), (lx, ly + .12, .16), tr, bev=.04)
    for i in range(11):
        x = x0 + .4 + i * .8
        if abs(x + .35) > 1.0: r.box((x, y1 - .035, .47), (.62, .02, .56), wd, bev=.008)
    # chimney piece
    c = -.35; st = mat('marble', '#c9c6b4', .25, bump=.05, scale=6, vary=.12, coat=.3); dk = mat('soot', '#0c0a08', .95)
    r.box((c, y1 - .28, 1.6), (1.9, .5, 3.2), wp)
    for s in (-1, 1): r.box((c + s * .72, y1 - .58, .58), (.24, .14, 1.16), st, bev=.015); r.box((c + s * .72, y1 - .62, .1), (.3, .2, .2), st, bev=.015); r.box((c + s * .72, y1 - .63, 1.1), (.27, .2, .1), st, bev=.02)
    r.box((c, y1 - .58, 1.02), (1.68, .14, .28), st, bev=.015); r.box((c, y1 - .62, 1.19), (1.95, .42, .06), st, bev=.015); r.box((c, y1 - .54, .45), (1.2, .05, .9), dk); r.box((c, y1 - .75, .02), (1.9, .5, .04), st, bev=.01)
    em = glow('embers', '#ff4a12', 5); rr = random.Random(1)
    for i in range(26): r.ball((c + rr.uniform(-.24, .24), y1 - .64 + rr.uniform(-.06, .05), .16 + rr.uniform(0, .07)), rr.uniform(.018, .04), em if rr.random() < .4 else dk, seg=8)
    for s in range(7): r.box((c - .27 + s * .09, y1 - .73, .19), (.014, .014, .22), mat('iron', '#0b0e0d', .35, .3))
    r.box((c, y1 - .73, .09), (.62, .02, .02), mat('iron', '#0b0e0d', .35, .3)); r.box((c, y1 - .73, .30), (.62, .02, .02), mat('iron', '#0b0e0d', .35, .3))
    # portrait of a lady over the mantel is in another room; here a dark landscape
    r.box((c, y1 - .56, 2.15), (.95, .05, .72), mat('gilt', '#a5772f', .35, .9), bev=.02); r.box((c, y1 - .59, 2.15), (.78, .02, .55), mat('canvas', '#2a2a1c', .5, vary=.5, scale=5))
    # carpet, desk, chair with its back to us, shelves
    r.box((.6, -.2, .008), (5.0, 3.6, .016), damask('carpet', '#3a0d16', '#5e2a20'))
    dx, dy = 1.75, .75; w2 = wood('desk', '#4a2012', .22, (1, 8, 8), .7)
    r.box((dx, dy, .765), (1.75, .85, .05), w2, bev=.012); r.box((dx, dy, .795), (1.5, .62, .008), mat('desk leather', '#123a2c', .45, bump=.2, scale=80))
    for s in (-1, 1):
        r.box((dx + s * .62, dy, .38), (.44, .76, .72), w2, bev=.01)
        for z in (.17, .4, .62): r.box((dx + s * .62, dy - .385, z), (.36, .02, .18), w2, bev=.006); r.ball((dx + s * .62, dy - .405, z), .014, br)
    r.box((dx - .5, dy + .1, .815), (.32, .22, .035), mat('book a', '#5e1522', .5), rot=rz(.2), bev=.005); r.box((dx - .49, dy + .1, .85), (.28, .2, .035), mat('book b', '#1f3a50', .5), rot=rz(-.1), bev=.005); r.box((dx + .1, dy - .08, .80), (.3, .22, .004), mat('paper sheet', '#d8d4bd', .8), rot=rz(.15))
    r.lathe([(.05, 0), (.052, .008), (.018, .02), (.014, .10), (.024, .115), (.024, .12)], br, (dx + .42, dy + .06, .80)); r.lathe([(.011, 0), (.011, .055), (.004, .058)], mat('wax', '#efe6c8', .3, sss=.4), (dx + .42, dy + .06, .915))
    le = mat('chair leather', '#3a120f', .32, bump=.4, scale=40, coat=.3)
    q = rz(2.45); cx, cy = 1.15, -.35
    def at(p): return q @ V(p) + V((cx, cy, 0))
    P = np.zeros((14, 26, 3))
    for i, t in enumerate(np.linspace(0, 1, 14)):
        for j, u in enumerate(np.linspace(-1, 1, 26)): P[i, j] = at((-.34 - .07 * t - .10 * (1 - u * u) + .02 * math.sin(u * 11) * math.sin(t * 12), u * (.36 + .03 * math.sin(t * 3)), .42 + .86 * t * (1 - .10 * u ** 4)))
    r.grid(P, le, None, wrap=False); r.grid(P + np.array(q @ V((.10, 0, 0))), le, None, wrap=False)
    r.tube([V(p) + (q @ V((.05, 0, 0))) for p in P[-1][::3]] , [(.06, .06)] * len(P[-1][::3]), le, seg=12)
    for s in (-1, 1): r.tube([at((-.38, s * .38, .45)), at((-.40, s * .39, .85)), at((-.42, s * .37, 1.24))], [(.06, .05)] * 3, le, seg=12); r.tube([at((-.35, s * .38, .66)), at((.1, s * .42, .66)), at((.28, s * .42, .62))], [(.07, .06)] * 3, le, seg=12); r.box(at((-.03, s * .4, .42)), (.6, .1, .44), le, rot=q, bev=.03)
    r.box(at((0, 0, .38)), (.7, .74, .2), le, rot=q, bev=.05)
    for a in (-.3, .3):
        for b in (-.33, .33): r.lathe([(.02, 0), (.03, .12), (.03, .28)], w2, at((a, b, 0)))
    sh = wood('shelf', '#3a1d10', .4, (6, 6, 1)); xx = -2.6; r.box((xx, y1 - .17, 1.3), (1.5, .3, 2.6), sh); rr = random.Random(8)
    for z in (.25, .70, 1.14, 1.56, 1.97):
        r.box((xx, y1 - .335, z + .19), (1.36, .02, .38), dk); r.box((xx, y1 - .34, z), (1.44, .08, .03), sh); x = xx - .66
        while x < xx + .62:
            w_ = rr.uniform(.025, .055); hh = rr.uniform(.22, .33); k = rr.choice(['#5e1522', '#1f3a50', '#24483a', '#6b4a1c', '#2b2430', '#7a5a30']); r.box((x + w_ / 2, y1 - .37, z + .015 + hh / 2), (w_ * .94, .1, hh), mat('spine ' + k, k, .5, bump=.2, scale=60), bev=.004); r.box((x + w_ / 2, y1 - .4215, z + .015 + hh * .8), (w_ * .9, .002, .008), br); x += w_ + .002
    r.build()
    # four old clocks on the wall
    for i, (x, z, s, col, hr, mn) in enumerate(((1.15, 1.95, .17, '#4a2012', 7, 0), (1.78, 2.05, .15, '#6b4a1c', 4, 0), (2.42, 1.95, .16, '#3a1d10', 8, 30), (3.05, 2.05, .15, '#5a2414', 2, 0))):
        k = Mesh('wall clock'); w3 = wood('case%d' % i, col, .3, (3, 3, 12), .5); f = rx(math.pi / 2); y = y1 - .06
        k.box((x, y, z - .05), (s * 2.3, .12, s * 2.9), w3, bev=.015); k.box((x, y, z - s * 2.3), (s * 1.5, .1, s * 1.7), w3, bev=.012); k.box((x, y - .055, z - s * 2.3), (s * 1.0, .01, s * 1.2), glass()); k.lathe([(.001, 0), (.028, .004), (.001, .01)], br, (x + .01, y - .05, z - s * 2.55), rot=f)
        k.poly([(x - s * 1.25, y - .06, z + s * 1.35), (x + s * 1.25, y - .06, z + s * 1.35), (x, y - .06, z + s * 2)], w3); k.lathe([(.001, 0), (s * .9, 0)], mat('dial', '#e4dfc6', .4, bump=.05, scale=80, vary=.06), (x, y - .064, z), rot=f, seg=40); k.lathe([(s * .9, 0), (s * .98, .012), (s * 1.02, 0)], br, (x, y - .064, z), rot=f, seg=40)
        ink = mat('ink', '#0b0f0d', .5)
        for q in range(12): a = q * TAU / 12; k.box((x + s * .75 * math.sin(a), y - .066, z + s * .75 * math.cos(a)), (.008, .002, s * .17), ink, rot=ry(a))
        for ln, wd_, a in ((s * .45, .010, (hr + mn / 60) * TAU / 12), (s * .7, .007, mn * TAU / 60)): k.box((x + ln / 2 * math.sin(a), y - .069, z + ln / 2 * math.cos(a)), (wd_, .002, ln), ink, rot=ry(a))
        k.build()
    # the clock on its left side, on the folded cloth
    ck = clock(); ck.rotation_mode = 'QUATERNION'; ck.rotation_quaternion = rz(.10) @ ry(-math.pi / 2); ck.location = (c + .42, y1 - .70, 1.22 + .018 + .16); folded_cloth((c + .27, y1 - .705, 1.2205), .06)
    return c, y1


def hobbs(F):
    n = len(F); start((.006, .012, .016), 1); c, y1 = study_room()
    light('AREA', (4.7, .2, 2.0), 38, '#8fb4c8', 1.5, rot=(0, -.4, .3)); light('AREA', (-1.0, -5.0, 2.8), 170, '#7f9aa0', 2.0, rot=(0, -.8, 1.3)); em = light('POINT', (c, y1 - .85, .3), 5, '#ff6a2a', .12)
    p = Person('hob', PEOPLE['hob']); p.curl('R', .85); p.curl('L', .14, -.75); mo = Move(p, F, '104_19', 2.2, 14, .72, [(-3.6, -1.35), (-1.6, -1.2), (.05, -.72)], reach=(2.2, 6.2), idle=(6.5, 7.6))
    can = Mesh('candle'); br = mat('brass', '#c0913c', .28, 1); can.lathe([(.075, .006), (.08, .016), (.074, .010), (.02, .004), (.016, .05), (.02, .06), (.001, .06)], br); can.tube([(.05, 0, .01), (.095, 0, .025), (.09, 0, .05), (.045, 0, .03)], [.005] * 4, br, seg=8); can.lathe([(.0115, .05), (.0115, .165), (.007, .168), (.001, .166)], mat('wax', '#efe6c8', .3, sss=.4)); can.tube([(0, 0, .165), (.001, 0, .178)], [.0014] * 2, mat('ink', '#0b0f0d', .5), seg=6); can = can.build()
    fl = Mesh('flame'); fl.lathe([(.001, 0), (.006, .006), (.0075, .015), (.005, .028), (.0022, .040), (.0005, .048)], glow('flame', '#ffd078', 45), seg=14); fl = fl.build(); fl.visible_shadow = False
    tr = Mesh('tray'); sv = mat('silver', '#c9ced0', .25, 1); m2 = [(.001, 0), (.15, 0), (.165, .006), (.17, .016), (.162, .010), (.15, .004), (.001, .004)]; tr.lathe(m2, sv, seg=40); ch = mat('china', '#e6e6dc', .15, coat=1); tr.lathe([(.022, .005), (.034, .02), (.04, .055), (.038, .056), (.03, .02), (.001, .012)], ch, (.02, .02, 0), seg=28); tr.lathe([(.001, .048), (.037, .048)], mat('milk', '#e9e2d0', .3), (.02, .02, 0), seg=24); tr.lathe([(.05, .005), (.062, .012), (.001, .007)], ch, (.02, .02, 0), seg=28); tr = tr.build()
    L = light('POINT', (0, 0, 0), 26, '#ffb35a', .025)
    stop = 4.55 * BAR; see = 6.85 * BAR; gasp = 7.25 * BAR
    hR = Track({0: (.34, -.13, 1.16), stop: (.34, -.13, 1.16), stop + 26: (.34, -.13, 1.16), 5.6 * BAR: (.44, -.16, 1.22), 6.5 * BAR: (.47, -.13, 1.31), gasp: (.47, -.13, 1.31), gasp + 7: (.36, -.17, 1.34)}); hL = Track({0: (.31, .15, 1.005), gasp: (.31, .15, 1.0), gasp + 6: (.25, .22, .95)})
    hd = bend(Track({0: (.0, .06, 0), stop - 20: (.12, .06, 0), stop + 8: (.35, .02, .02), 5.6 * BAR: (.30, .05, .05), 6.4 * BAR: (.22, .10, .03), see: (.16, .14, .0), gasp: (.16, .12, 0), gasp + 5: (.12, -.06, 0)}), 11)
    ln = Track({0: .10, stop: .10, stop + 20: .06, 6.4 * BAR: .16, gasp: .17, gasp + 6: -.04}); br_ = Track({0: (.1, .2), stop: (.3, .4), 6.4 * BAR: (.4, .7), gasp: (.5, .8), gasp + 4: (1.6, 1.2)}); ld = Track({0: .12, 6.4 * BAR: .02, gasp: .0, gasp + 3: -.12}); sp = spans('hob')
    mc, mf, mt, lp = [], [], [], []
    for f in F:
        y = float(mo.yaw[f]); go = float(1 - sm(stop - 30, stop, f)); back = Track({gasp: 0, gasp + 9: 1})(f)
        p.pose(f, 0, 0, y, mo=mo, hold='LR', twist=float(Track({stop: 0, stop + 30: .08})(f)), lean=float(ln(f)) + .06 - .02 * float(back), head=hd(f), hands={'R': (*hR(f), 0, .0), 'L': (*hL(f), -1.45, -.5)}, look=(wob(f, 3, 30, .12), .05), brow=br_(f), lid=max(float(ld(f)), blink(f, (30, 84, 130, 176, 205))), mouth=talk(f, sp) + (.75 * float(Track({gasp: 0, gasp + 4: 1})(f))))
        g, R = p.hand['R'][f]; u = V((g.x, g.y, 0)); face = rz(y); pc = g + face @ V((.055, .03, -.035)); mc.append(M.Translation(pc) @ (face @ rz(math.pi) @ rx(.03 * math.sin(f * .3))).to_matrix().to_4x4()); fk = V((.006 * wob(f, 5, 4) - .004 * go, .005 * wob(f, 6, 3), 0)); tip = pc + V((0, 0, .172))
        mf.append(M.Translation(tip) @ (ry(fk.x * 40) @ rx(fk.y * 40)).to_matrix().to_4x4()); lp.append(tip + V((0, 0, .03)) + fk)
        g, R = p.hand['L'][f]; drop = max(0, f - gasp - 5); mt.append(M.Translation(g + face @ V((.075, -.03, .036)) + V((0, 0, -.5 * 9.8 * (drop / FPS) ** 2))) @ (face @ ry(.35 * drop / 5) @ rx(.3 * drop / 5)).to_matrix().to_4x4())
    p.bake(); follow(can, F, mc); follow(fl, F, mf); follow(tr, F, mt); bulk(L, 'location', F, lp); bulk(fl, 'scale', F, [(1, 1, 1 + .16 * wob(f, 7, 3)) for f in F])
    for f in F: L.data.energy = 24 * (1 + .16 * wob(f, 8, 5) + .1 * wob(f, 12, 2)); L.data.keyframe_insert('energy', frame=f); em.data.energy = 5 * (1 + .4 * wob(f, 14, 9)); em.data.keyframe_insert('energy', frame=f)
    camera(F, Track({0: (-1.9, -4.2, 1.35), stop: (.35, -3.5, 1.45), 6.4 * BAR: (1.45, -2.75, 1.52), n: (1.40, -2.45, 1.53)}), Track({0: (-2.7, -1.1, 1.25), stop: (.25, -.4, 1.32), 6.4 * BAR: (.35, -.65, 1.44), n: (.27, -.68, 1.47)}), Track({0: 32, stop: 38, 6.4 * BAR: 52, n: 58}), fstop=2.4, focus=Track({0: (-3.4, -1.2, 1.5), stop: (.1, -.7, 1.5), n: (.15, -.7, 1.5)}), shake=.003)


def lying_clock(F):
    n = len(F); start((.010, .018, .022), 1); c, y1 = study_room(); K = V((c + .17, y1 - .70, 1.37))
    light('AREA', (3.4, -.6, 2.4), 60, '#a9c6d0', .8, rot=K); light('AREA', (-2.0, .1, 1.5), 9, '#ffb060', .5, rot=K); k = light('SPOT', (c + 1.1, y1 - 2.2, 2.3), 55, '#ffd9a0', .10, rot=K, spot=.5); light('POINT', (c, y1 - .85, .3), 4, '#ff6a2a', .12)
    camera(F, Track({0: (c - .42, y1 - 1.75, 1.60), n: (c - .06, y1 - 1.50, 1.54)}), Track({0: (c + .20, y1 - .72, 1.345), n: (c + .165, y1 - .74, 1.345)}), Track({0: 58, n: 62}), fstop=3.2, focus=(c + .17, y1 - .79, 1.37), shake=.002)


# ---------------------------------------------------------------- Baker Street, before dawn
def baker_set(F, dens=.032, hall=(0, 1.2, 2.5)):
    start((.012, .025, .030), 1); ob, dl, z0 = terrace('baker', lit=[(5, 2.2), (6, 2.0)], fan=3.4); ground(); far = Mesh('far'); houses(far, [-35, -28, -21, -14, -7.3], .1, 13, lit=.12); houses(far, [7.3, 14, 21, 28, 35], .1, 15, lit=.12); far.build()
    lamp(3.0, -2.85, 330); lamp(-8.5, -2.85, 240); lamp(14, -2.85, 240)
    light('AREA', (-3, -15, 11), 420, NIGHT, 12, rot=(0, 0, 2)); light('SUN', (0, 0, 10), .3, NIGHT, .3, rot=(-3, 6, 0)); light('POINT', hall, 30, '#ffb45c', .2); fog(dens)
    return dl, z0


def umbrella():
    m = Mesh('umbrella'); c = mat('umbrella silk', '#12181a', .42, sheen=.4); ir = mat('iron', '#0b0e0d', .35, .3); n = 8; R = .58; P = np.zeros((9, n * 8, 3))
    for i, t in enumerate(np.linspace(.02, 1, 9)):
        for j in range(n * 8):
            a = j * TAU / (n * 8); s = abs(math.cos(a * n / 2)); q = 1 - .10 * (1 - s) * t ** 2; P[i, j] = (R * math.sin(t * 1.35) / math.sin(1.35) * q * math.cos(a), R * math.sin(t * 1.35) / math.sin(1.35) * q * math.sin(a), .86 - .27 * (1 - math.cos(t * 1.35)) * 1.25 + .012 * (1 - s) * t)
    m.grid(P, c, None, caps=False)
    for j in range(n): a = j * TAU / n; m.tube([P[i, j * 8] + np.array([0, 0, -.004]) for i in (0, 3, 6, 8)], [.0022] * 4, ir, seg=5); m.tube([(0, 0, .52), (.30 * math.cos(a), .30 * math.sin(a), .765)], [.002] * 2, ir, seg=5)
    m.tube([(0, 0, -.12), (0, 0, .93)], [.0065] * 2, wood('cane', '#4a2414', .3), seg=8); m.tube([(0, 0, -.11), (0, 0, -.17), (.035, 0, -.205), (.07, 0, -.17), (.068, 0, -.14)], [.0105] * 5, wood('cane', '#4a2414', .3), seg=8); return m.build()


def stairs(z0, n, first=-.28):
    def g(x, y):
        if abs(x) > 1.08: return 0
        for i in range(n):  # top step first
            if y > -(.28 + .30 * (i + .5)) + .0 : return z0 * (n - i) / n
        return 0
    return g


def hold_umbrella(p, u, F, tilt=.06):
    ms = []
    for f in F: g, R = p.hand['R'][f]; ms.append(M.Translation(g + V((0, 0, .06))) @ (rz(0) @ ry(tilt + .02 * wob(f, 21, 22)) @ rx(-.05 + .02 * wob(f, 22, 25))).to_matrix().to_4x4())
    follow(u, F, ms)


def walk_pose(p, f, w, k=None, wid=.085, bounce=1, **o):
    d = w.s_at(f); q, _ = w.at(d); go = float(sm(w.f0, w.f0 + 8, f) * (1 - sm(w.f1 - 10, w.f1, f))); ph = d / w.L * math.pi
    y = w.yaw(d) if k is None else k; hands = o.pop('hands', {}) or {}; sw = math.cos(ph) * go
    for S, sg in (('L', 1), ('R', -1)):
        if hands.get(S) is None: a = -sg * sw; hands[S] = (.05 + .21 * a, sg * (p.sw + .085 - .02 * abs(a)), p.sh - .50 * p.h + .055 * max(0, a) + .02 * abs(a))
    g = w.g(q.x, q.y); g = np.mean([w.g(q.x + e * math.cos(y), q.y + e * math.sin(y)) for e in (-.25, -.12, 0, .12, .25)])
    p.pose(f, q.x, q.y, y, {'R': w.foot(d, 0, wid), 'L': w.foot(d, 1, wid)}, hands=hands, swing=.09 * sw * -1, sway=.016 * math.sin(ph) * go, twist=o.pop('twist', 0), lean=o.pop('lean', .03) + .02 * go, drop=.012 * go * (1 + math.cos(2 * ph)) * bounce, ground=float(g), **o)
    return q, y


def baker_door(F):
    n = len(F); dl, z0 = baker_set(F, hall=(0, 1.9, 3.3)); g = stairs(z0, 2)  # the hall lamps hang above their heads: nobody may walk through a light
    op = Track({12: 0, 40: -1.25}); bulk(dl, 'rotation_euler', F, [(0, 0, -float(op(f))) for f in F]); L = light('AREA', (0, 1.5, 3.15), 1, '#ffb45c', .6, rot=(0, -2, .3))
    for f in F: L.data.energy = 90 * abs(float(op(f))) / 1.25; L.data.keyframe_insert('energy', frame=f)
    h = Person('hol', PEOPLE['hol']); w = Person('wat', PEOPLE['wat']); w.curl('R', 1.15); u = umbrella()
    mh = Move(h, F, '104_19', 1.2, 26, 1, [(0, 1.3), (-.05, -1.5), (-.95, -2.25), (-1.35, -2.4)], ground=g, reach=(1.2, 6.2), tmin=1.2, idle=(6.5, 7.6)); mw = Move(w, F, '104_19~', 2, 46, .95, [(.12, 1.9), (.12, -1.35), (-.15, -1.95), (-.35, -2.1)], ground=g, reach=(2, 6.2), tmin=1.2, idle=(6.5, 7.6))
    for f in F:
        h.pose(f, 0, 0, 0, mo=mh, head=bend(Track({0: (0, .05, 0), 70: (0, .02, 0), 105: (.35, -.06, 0), 150: (-.2, .02, 0)}), 31)(f), lid=blink(f, (60, 118, 160)), brow=(-.2, -.3))
        w.pose(f, 0, 0, 0, mo=mw, hold='R', head=bend(Track({0: (0, .1, 0), 90: (-.1, .12, 0), 140: (-.25, -.10, 0)}), 41)(f), hands={'R': (.23, -.13, 1.20, .4, 0)}, lid=blink(f, (75, 131)), brow=(.3, .3))
    h.bake(); w.bake(); hold_umbrella(w, u, F); rain(F, x=(-8, 7), y=(-11, -.35), H=9, n=2300, seed=3)
    camera(F, Track({0: (-4.6, -10.8, 1.15), n: (-3.1, -8.3, 1.35)}), Track({0: (.3, -.4, 2.7), n * .6: (-.1, -1.0, 1.75), n: (-.6, -1.6, 1.45)}), Track({0: 30, n: 40}), shake=.0016)


def baker_talk(F):
    n = len(F); dl, z0 = baker_set(F, .03); h = Person('hol', PEOPLE['hol']); w = Person('wat', PEOPLE['wat']); w.curl('R', 1.15); u = umbrella(); sh, sw_ = spans('hol'), spans('wat'); cab_ = sh[-1][0]
    hh = bend(Track({0: (.25, .02, 0), 34: (.20, .03, 0), 58: (-.55, .02, .03), 95: (-.60, .06, .02), 118: (-.2, .02, 0), 140: (-.62, .04, .03), cab_ - 12: (-.5, 0, 0), cab_ - 2: (.55, -.06, 0), n: (.6, -.05, 0)}), 31)
    wh = bend(Track({0: (.40, -.05, 0), 22: (.62, -.02, .04), 50: (.66, .04, -.05), 80: (.72, -.03, .03), 130: (.60, .03, 0), 165: (.70, -.04, .05), n: (.35, 0, 0)}), 41)
    arm = Track({cab_ - 12: (.16, -.20, 1.15), cab_ - 2: (.32, -.20, 1.55), cab_ + 6: (.34, -.21, 1.66), n: (.34, -.20, 1.64)}); up = lambda f: float(sm(cab_ - 15, cab_ + 1, f))
    mh = Move(h, F, '77_02', .2, at=(-1.35, -2.45, -2.25), idle=(5.5, 7.6)); mw = Move(w, F, '18_08', 2.5, at=(-.55, -2.25, -2.35), idle=(5, 9.4)); hail = Arms('138_24', [1.5 - .75 * math.exp(-max(0, f - cab_ + 12) / 9) + .03 * wob(f, 9, 30) for f in F])  # they talk with their hands still; the one gesture is the hail
    h.fingers('R', F, lambda f: .5 - .38 * float(sm(cab_ - 8, cab_ + 4, f))); h.fingers('L', F, lambda f: .5 + .05 * wob(f, 3, 40)); w.fingers('L', F, lambda f: .5 + .05 * wob(f, 4, 40))
    for f in F:
        e = f / BAR
        h.pose(f, 0, 0, 0, mo=mh, arms={'L': [(mh.arms, 1)], 'R': [(mh.arms, 1 - up(f)), (hail, .35 * up(f))]}, hands={'R': (*arm(f), 1.2 * up(f), 0)}, twist=float(Track({40: 0, 66: -.12, cab_ - 10: -.1, cab_: .25})(f)), head=hh(f), look=(float(Track({0: .1, 52: .1, 56: -.25, 116: 0, 138: -.25, cab_ - 8: .3})(f)), .02), brow=Track({0: (-.3, -.5), 90: (.5, -.3), 120: (-.4, -.6), cab_: (.8, -.2)})(f), lid=max(.08, blink(f, (24, 57, 101, 139, 171, cab_ - 6))), mouth=talk(f, sh, 1))
        w.pose(f, 0, 0, 0, mo=mw, hold='R', arms={'L': [(mw.arms, 1)]}, twist=.18, head=wh(f), hands={'R': (.24, -.10, 1.24, .4, 0)}, look=(.12, float(Track({0: 0, 20: -.25, 40: 0})(f))), brow=Track({0: (.2, .3), 20: (1.0, .6), 60: (.5, .5), 100: (1.1, .4), 150: (.8, .7)})(f), lid=blink(f, (18, 66, 93, 128, 160, 190)), mouth=talk(f, sw_, 2))
    h.bake(); w.bake(); hold_umbrella(w, u, F, -.10); rain(F, x=(-6, 5), y=(-7.5, -1.0), H=6, n=1700, seed=4)
    light('AREA', (-4.2, -5.2, 2.7), 45, '#a9cdd2', 1.4, rot=(-1, -2.3, 1.5)); light('AREA', (1.2, -4.6, 2.2), 40, GAS, .7, rot=(-1, -2.3, 1.5))
    camera(F, Track({0: (-2.75, -5.1, 1.50), n: (-2.45, -4.75, 1.52)}), Track({0: (-.95, -2.35, 1.50), n: (-1.0, -2.35, 1.53)}), Track({0: 48, n: 52}), fstop=2.8, focus=(-1.15, -2.45, 1.6), shake=.0022)


# ---------------------------------------------------------------- the cab
def driver(rig):
    d = Person('cab', PEOPLE['cab']); d.curl('L', 1.2); d.curl('R', 1.2); d.arm.parent = rig; d.ob.parent = rig; return d


def drive(d, f, bob=0):
    d.pose(f, -.86, 0, 0, {S: (V((-.55, sg * .13, 1.12)), 0, 0, 0, 0) for S, sg in (('L', 1), ('R', -1))}, sit=1.90 + bob, lean=.06 + .02 * wob(f, 3, 12), head=(wob(f, 4, 40, .15), .08 + wob(f, 5, 20, .05), 0), hands={'L': (.27, .08, 1.28 + .008 * wob(f, 6, 8)), 'R': (.27, -.07, 1.29 + .008 * wob(f, 7, 8))}, lid=.1)


def reins(rig, d, F):
    """Two straps from the driver's hands over the roof to the bit."""
    m = Mesh('reins'); ln = mat('harness', '#0c0908', .3, coat=.4)
    for s in (-1, 1): m.tube([(-.50, s * .08, 2.24), (.1, s * .1, 2.255), (.6, s * .12, 2.12), (1.6, s * .13, 1.78), (2.7, s * .15, 1.72), (3.50, s * .07, 1.60)], [(.003, .009)] * 6, ln, seg=6)
    o = m.build(); o.parent = rig; return o


def SWAY(f, k=0):
    """A sprung cab on a smooth road: slow, gentle, never quite regular."""
    t = f / FPS; return .55 * math.sin(TAU * (.62 + .2 * k) * t + k) + .30 * math.sin(TAU * (.41 + .1 * k) * t + 1.3 + k) + .25 * wob(f, 77 + k, 16)


def passengers(F, sit=.99, act=None):
    """Holmes on the left of the seat, Watson on the right, facing the horse."""
    h = Person('hol', PEOPLE['hol']); w = Person('wat', PEOPLE['wat']); mh = Move(h, F, '77_02', 0, at=(-.13, .27, 0), idle=(4, 7.6)); mw = Move(w, F, '18_08', 2.5, at=(-.13, -.27, 0), idle=(5, 9.4))
    for f in F:
        a = (act or {}).get('hol', lambda f: {})(f); b = (act or {}).get('wat', lambda f: {})(f); j = .004 * SWAY(f, 1); r1, r2 = .026 * SWAY(f - 3), .030 * SWAY(f - 5)  # the springs rock the cab; the people follow a moment later, heads last
        fe = lambda y: {S: (V((.50, y + sg * .09, .74)), 0, 0, 0, 0) for S, sg in (('L', 1), ('R', -1))}
        o = dict(head=(.0, .02, 0), hands={'L': (.27, .10, 1.10, .6, 0), 'R': (.27, -.10, 1.10, .6, 0)}, lean=-.05); o.update(a); hd_ = o['head']; o['head'] = (hd_[0], hd_[1], hd_[2] + .4 * r1 - .5 * .026 * SWAY(f - 7)); h.pose(f, -.13, .27, 0, fe(.27), sit=sit + j, tip=r1, mo=mh, **{'arms': {'L': [], 'R': []}, **o})
        o = dict(head=(.0, .04, 0), hands={'L': (.25, .11, 1.05, .6, 0), 'R': (.25, -.11, 1.05, .6, 0)}, lean=-.03); o.update(b); hd_ = o['head']; o['head'] = (hd_[0], hd_[1], hd_[2] + .4 * r2 - .5 * .030 * SWAY(f - 9)); w.pose(f, -.13, -.27, 0, fe(-.27), sit=sit + .8 * j, tip=r2, mo=mw, **{'arms': {'L': [], 'R': []}, **o})
    h.bake(); w.bake(); return h, w


def cab_comes(F):
    n = len(F); baker_set(F, .036); rig = bpy.data.objects.new('rig', None); bpy.context.scene.collection.objects.link(rig); body, wh = cab(rig); hs = Horse(2.45, rig); d = driver(rig); reins(rig, d, F)
    T = .72 * FPS; v = 2.5; stop = n * .97
    def dist(f): t = min(f, stop); tb = stop - 40; return v * (t / FPS) if t < tb else v * (tb / FPS) + v / FPS * ((t - tb) - (t - tb) ** 2 / (2 * 40) * .75)
    ph = 0; last = 0; D = dist(n)
    for f in F:
        x = dist(f); ph += (x - last) / (v * T / FPS); last = x; go = float(1 - .55 * sm(stop - 30, stop, f)); hs.pose(f, ph, go, v); drive(d, f, .004 * SWAY(f, 1))
    hs.bake(); d.bake(); x0 = -3.4 - D
    bulk(rig, 'location', F, [(x0 + dist(f), -4.75, -.13 + .004 * SWAY(f, 1)) for f in F]); bulk(rig, 'rotation_euler', F, [(.011 * SWAY(f), .004 * SWAY(f, 2), 0) for f in F]); spin(wh, F, dist)
    for s in (-1, 1): light('POINT', (.72, s * .69, 1.5), 22, '#ffc870', .05, parent=rig)
    rain(F, x=(-11, 9), y=(-10, -.4), H=9, n=2300, seed=6)
    light('AREA', (3, -9.5, 2.5), 90, '#9fc4cc', 2, rot=(-2, -4.7, 1.2))
    camera(F, Track({0: (3.9, -7.0, 1.0), n: (3.1, -7.3, 1.15)}), Track({0: (-3.6, -4.4, 1.6), n * .5: (-3.0, -4.5, 1.55), n: (-1.7, -4.6, 1.45)}), Track({0: 38, n: 34}), shake=.002)


def ride(F):
    """The cab holds still and London goes by."""
    n = len(F); start((.012, .026, .030), 1); rig = bpy.data.objects.new('rig', None); bpy.context.scene.collection.objects.link(rig); town = bpy.data.objects.new('town', None); bpy.context.scene.collection.objects.link(town)
    body, wh = cab(rig); hs = Horse(2.45, rig); d = driver(rig); reins(rig, d, F); v = 2.9; T = .68 * FPS; go = v / FPS * 1.35
    for f in F: ph = f / T; hs.pose(f, ph, 1, v, .68); drive(d, f, .004 * SWAY(f, 1))
    hs.bake(); d.bake(); h, w = passengers(F, act=dict(hol=lambda f: dict(head=bend(Track({0: (-.1, .02, 0), n: (.05, .0, 0)}), 31)(f), brow=(-.3, -.5), lid=max(.1, blink(f, (40, 99))), hands={'L': (.27, .10, 1.10, .6, 0), 'R': (.27, -.10, 1.10, .6, 0)}), wat=lambda f: dict(head=bend(Track({0: (.35, .0, 0), 80: (.5, .02, 0), n: (.1, 0, 0)}), 41)(f), brow=(.4, .3), lid=blink(f, (22, 77, 131)))))
    for p in (h, w): p.arm.parent = rig; p.ob.parent = rig
    bulk(rig, 'location', F, [(0, 0, .005 * SWAY(f, 1)) for f in F]); bulk(rig, 'rotation_euler', F, [(.012 * SWAY(f), .004 * SWAY(f, 2), 0) for f in F]); spin(wh, F, lambda f: f * go)
    for s in (-1, 1): light('POINT', (.72, s * .69, 1.5), 22, '#ffc870', .05, parent=rig)
    light('POINT', (.05, 0, 2.05), 5, '#ffc890', .1, parent=rig)
    far = Mesh('far'); xs = [-22 + 6.5 * i + (i * 37 % 10) * .12 for i in range(13)]; houses(far, xs, 5.4, 21, (7, 11), lit=.32); far.build().parent = town
    pv = Mesh('pave'); pv.box((18, 4.4, .06), (90, 2.8, .14), flags()); pv.box((18, 2.95, .055), (90, .14, .16), mat('kerb', '#5c6158', .3, bump=.3, scale=20), bev=.01); rl = mat('iron', '#0b0e0d', .35, .3); railing(pv, -22, 40, 5.15, .13, 1.1); pv.build().parent = town
    rd = Mesh('road'); rd.add([(-30, -9, 0), (66, -9, 0), (66, 2.95, 0), (-30, 2.95, 0)], [(0, 1, 2, 3)], cobbles(), flat=True); rd.build().parent = town
    for i in range(6): lamp(-9 + i * 8.5, 3.4, 330, parent=town, z=.12)
    for i in range(3): lamp(-3 + i * 14.5, -3.6, 200, parent=town)
    bulk(town, 'location', F, [(-f * go, 0, 0) for f in F]); rain(F, x=(-8, 11), y=(-4.6, 5), H=8, n=2200, seed=8, slant=.22)
    light('AREA', (3, -9, 5), 260, '#93b8c2', 5, rot=(1, 0, 1)); light('SUN', (0, 0, 10), .25, NIGHT, .3, rot=(3, 5, 0)); fog(.034, loc=(3, 0, 7))
    camera(F, Track({0: (6.7, -5.4, 1.05), n: (3.2, -6.3, 1.35)}), Track({0: (1.5, 0, 1.30), n: (1.15, 0, 1.40)}), Track({0: 35, n: 36}), shake=.0022)


def inside(F):
    n = len(F); start((.010, .020, .024), 1); body, wh = cab(); sh, sw_ = spans('hol'), spans('wat'); B = BAR
    kk = lambda d: Track({k * B: v for k, v in d.items()})
    hhd = kk({0: (-.35, .04, .02), 2.4: (-.32, .05, .02), 2.9: (-.02, .01, 0), 3.6: (.02, .0, 0), 4.7: (-.30, -.02, .03), 5.4: (-.28, .02, .03), 6.4: (-.1, .02, .0), 7.0: (-.42, .02, .05), 8.4: (-.46, .0, .05), 9.0: (-.05, .03, 0), 10: (.12, .02, 0)})
    whd = kk({0: (.42, .02, .03), .9: (.50, .04, .05), 2.3: (.46, .03, .02), 3.2: (.40, .0, .03), 4.8: (.52, -.02, .06), 5.2: (.58, .0, .10), 6.4: (.50, .02, .02), 7.4: (.45, .03, .05), 8.8: (.40, .10, -.02), 9.3: (.05, .08, 0), 10: (.0, .06, 0)})
    act = dict(hol=lambda f: dict(head=bend(hhd, 31)(f), lean=-.04, look=(float(kk({0: .1, 2.4: .1, 2.8: .15, 4.4: -.25, 6.3: 0, 6.9: -.28, 8.8: 0})(f)), .02), brow=kk({0: (-.6, -.7), 2.8: (.1, -.4), 4.0: (.6, -.4), 5.6: (-.1, -.4), 7.2: (.9, -.3), 8.6: (.2, -.2)})(f), lid=max(.10, blink(f, [x * B for x in (.8, 2.45, 3.9, 5.3, 6.6, 7.9, 9.1)])), mouth=talk(f, sh, 1)),
               wat=lambda f: dict(head=bend(whd, 41)(f), look=(.22, .0), brow=kk({0: (.3, .4), 1.0: (.8, .6), 3: (.5, .3), 4.9: (1.3, .3), 6.5: (.8, .4), 8.4: (1.1, .5), 9.2: (.2, .3)})(f), lid=blink(f, [x * B for x in (.4, 1.9, 3.3, 4.6, 6.1, 7.6, 8.9)]), mouth=talk(f, sw_, 2) , lean=-.02 + float(kk({4.7: 0, 5.3: .05, 6.4: 0})(f))))
    passengers(F, act=act)
    light('AREA', (1.9, -.9, 1.9), 9, '#a9cbd6', .9, rot=(-.1, 0, 1.5)); light('POINT', (.45, .0, 1.98), 3.2, '#ffc890', .08); light('AREA', (1.7, 1.0, 1.2), 3.5, '#ffb866', .6, rot=(-.1, 0, 1.5))
    L = light('SPOT', (0, 0, 0), 0, '#ffc067', .15, rot=(0, 0, 0), spot=1.2)  # street lamps sweep over them
    P, E = [], []
    for f in F: u = (f / 62 + .3) % 1; x = lerp(4.2, -1.8, u); P.append((x, 2.9 if int(f / 62 + .3) % 2 else -2.9, 3.3)); E.append(230 * math.sin(math.pi * u) ** 2)
    L.rotation_mode = 'QUATERNION'; bulk(L, 'location', F, P); bulk(L, 'rotation_quaternion', F, [tuple((V((-.05, 0, 1.55)) - V(p)).to_track_quat('-Z', 'Y')) for p in P])
    for f, e in zip(F, E): L.data.energy = e; L.data.keyframe_insert('energy', frame=f)
    # the street seen through the little side windows
    st = Mesh('bg'); houses(st, [-9 + 5 * i for i in range(9)], 6.0, 31, (6, 9), lit=.4); a = st.build(); bulk(a, 'location', F, [(10 - f * .12, 0, 0) for f in F]); st = Mesh('bg2'); houses(st, [-9 + 5 * i for i in range(9)], 6.0, 32, (6, 9), lit=.4); b = st.build(); b.rotation_euler = (0, 0, math.pi); bulk(b, 'location', F, [(25 - f * .12, 0, 0) for f in F])
    rain(F, x=(.95, 1.35), y=(-1.2, 1.2), H=3, n=170, seed=12, splash=0, width=.0016, ln=.24, alpha=.16)
    # wide two-shot, then towards whoever speaks
    camera(F, kk({0: (2.45, -.10, 1.62), 2.2: (2.35, -.14, 1.62), 3.0: (1.95, .05, 1.62), 4.5: (1.88, .12, 1.61), 5.2: (1.98, -.12, 1.62), 6.5: (1.98, -.12, 1.62), 7.2: (1.86, .10, 1.62), 8.7: (1.80, .14, 1.61), 10: (1.95, .06, 1.62)}), kk({0: (-.05, .0, 1.56), 2.2: (-.05, -.02, 1.56), 3.0: (-.05, .10, 1.58), 4.5: (-.05, .13, 1.58), 5.2: (-.05, -.08, 1.56), 6.5: (-.05, -.08, 1.56), 7.2: (-.05, .10, 1.58), 8.7: (-.05, .13, 1.58), 10: (-.05, .05, 1.57)}), kk({0: 50, 2.2: 50, 3: 54, 10: 54}), fstop=3.5, focus=(.02, .05, 1.6), shake=.0035)


# ---------------------------------------------------------------- first light
def dawn_set(F, dens=.022, wet=True):
    start((.20, .26, .30), .42); ob, dl, z0 = terrace('harlow', lit=[(3, 0.0)] if False else [], fan=1.2); ground(); far = Mesh('far'); houses(far, [-35, -28, -21, -14, -7.3], .1, 3, col='#3c4640', lit=.05); houses(far, [7.3, 14, 21, 28, 35], .1, 5, col='#3c4640', lit=.05); far.build()
    lamp(-3.1, -2.9, 60); lamp(9.4, -2.9, 60); light('SUN', (0, 0, 9), 2.7, '#ffcf9c', .10, rot=(4.2, 4.0, 5.6)); light('AREA', (-6, -14, 9), 650, '#aac8d2', 12, rot=(0, 0, 2)); fog(dens, (.78, .86, .88)); return dl, z0


def cast_door(F, z0):
    return Person('les', PEOPLE['les']), Person('con', PEOPLE['con'])


def arrive(F):
    n = len(F); dl, z0 = dawn_set(F); rig = bpy.data.objects.new('rig', None); bpy.context.scene.collection.objects.link(rig); body, wh = cab(rig); hs = Horse(2.45, rig); d = driver(rig); reins(rig, d, F); rig.location = (-7.6, -4.75, -.13)
    for f in F: hs.pose(f, .12, .06 + .05 * wob(f, 2, 30)); drive(d, f)
    hs.bake(); d.bake(); h, w, l, c = Person('hol', PEOPLE['hol']), Person('wat', PEOPLE['wat']), *cast_door(F, z0); g = stairs(z0, 3)
    mh = Move(h, F, '104_19', 1.2, 10, .88, [(-5.3, -3.1), (-3.2, -2.35), (-.72, -1.95)], reach=(1.2, 6.2), tmin=1.2, idle=(6.5, 7.6)); mw = Move(w, F, '104_19~', 1.2, 6, .80, [(-6.4, -3.05), (-4.2, -2.55), (-1.62, -2.2)], reach=(1.2, 6.2), tmin=1.2, idle=(6.5, 7.6))
    ml = Move(l, F, '113_21', .5, at=(.52, -1.62, 2.95)); mc = Move(c, F, '18_08', 3, at=(1.45, -1.32, -1.75), idle=(5.5, 9.4)); tl = talk_arms(F, [(40, 100, 1.2)], amp=.35)
    for f in F:
        h.pose(f, 0, 0, 0, mo=mh, head=bend(Track({0: (0, .02, 0), 90: (.1, -.08, 0), 150: (.1, .02, 0)}), 31)(f), lid=blink(f, (44, 120)), brow=(-.2, -.4))
        w.pose(f, 0, 0, 0, mo=mw, head=bend(Track({0: (.2, -.15, 0), 60: (.3, -.18, 0), 120: (0, .02, 0)}), 41)(f), lid=blink(f, (30, 101)), brow=(.4, .2))
        l.pose(f, 0, 0, 0, mo=ml, arms={'L': [], 'R': [(ml.arms, 1)] + tl(f)}, lean=-.02, head=bend(Track({0: (.35, 0, 0), 60: (.15, .02, 0), n: (0, .0, 0)}), 51)(f), hands={'L': (.02, .235, 1.02, .6, 0)}, lid=blink(f, (25, 88, 140)))
        c.pose(f, 0, 0, 0, mo=mc, head=bend(Track({0: (-.3, 0, 0), 100: (-.5, 0, 0)}), 61)(f), hands={'L': (-.14, .10, .98), 'R': (-.14, -.10, .98)}, lid=blink(f, (50, 111)), lean=-.03)
    for p in (h, w, l, c): p.bake()
    rain(F, x=(-9, 6), y=(-10, -.4), H=9, n=700, seed=9, alpha=.12, splash=24)
    camera(F, Track({0: (-9.4, -9.4, 1.5), n: (-1.9, -7.9, 1.50)}), Track({0: (-4.6, -1.6, 2.2), n: (-.35, -1.4, 1.65)}), Track({0: 30, n: 40}), shake=.0015)


DOOR = dict(hol=(-.42, -1.98, .28), wat=(-1.22, -2.30, .42), les=(.55, -1.62, 3.02))


def doorstep(F, close=False):
    n = len(F); dl, z0 = dawn_set(F, .018); h, w, l, c = Person('hol', PEOPLE['hol']), Person('wat', PEOPLE['wat']), *cast_door(F, z0); B = BAR; kk = lambda d: Track({k * B: v for k, v in d.items()}); sh, sl = spans('hol'), spans('les')
    if not close:
        lh = kk({0: (.0, .0, 0), .5: (.05, .06, .03), 2.4: (-.04, .0, -.03), 2.8: (0, .02, 0), 4.6: (.0, -.03, 0), 5.0: (.08, .05, .05), 5.9: (.30, .02, .02), 6.4: (.05, .05, 0), 8: (0, .0, .0)}); lR = kk({0: (.05, -.26, .95), .4: (.05, -.26, .95), .9: (.34, -.14, 1.18), 1.5: (.30, -.20, 1.12), 2.6: (.05, -.26, .95), 4.8: (.05, -.26, .95), 5.2: (.26, -.02, 1.22), 6.2: (.33, -.10, 1.16), 6.8: (.26, -.03, 1.20), 7.6: (.05, -.26, .95)})
        hh = kk({0: (.0, .02, 0), 1.6: (.05, .03, .04), 3.0: (.02, -.02, .07), 4.4: (.02, .02, .05), 5.5: (.12, -.04, 0), 6.6: (.30, -.12, 0), 8: (.35, -.12, 0)}); hR = (.10, -.16, 1.09); lb = kk({0: (.2, -.3), .8: (.8, -.2), 2.6: (.2, -.4), 5: (.9, -.3), 7.6: (.4, -.4)}); hb = kk({0: (-.3, -.4), 2.9: (.7, -.4), 4.5: (.0, -.5), 6.5: (-.6, -.7)})
    else:
        lh = kk({0: (0, 0, 0), 1.6: (.1, .03, .05)}); lR = kk({0: (.05, -.26, .95)}); hh = kk({0: (.25, -.10, 0), .5: (.12, .0, .0), 1.0: (.02, .02, .03), 2.0: (.0, .03, .03), 2.4: (.30, -.04, 0), 3: (.42, -.08, 0)}); lb = kk({0: (.3, -.3), 1.8: (1.1, .2)}); hb = kk({0: (-.6, -.7), .8: (.4, -.6), 2.3: (.7, -.3)})
    mh = Move(h, F, '77_02', .1 if not close else 3, at=DOOR['hol'], idle=(5.5, 7.6)); mw = Move(w, F, '18_08', 2.5 if not close else 4.5, at=DOOR['wat'], idle=(5, 9.4)); ml = Move(l, F, '113_21', .3 if not close else 6, at=DOOR['les'], idle=(9, 11)); mc = Move(c, F, '18_08', 3, at=(1.45, -1.32, -1.75), idle=(5.5, 9.4))
    tl = talk_arms(F, [(.6 * B, 2.3 * B, 1.1)], amp=.4) if not close else (lambda f: []); l.fingers('R', F, lambda f: .5 + .1 * wob(f, 3, 22) - .25 * sum(w_ for _, w_ in tl(f)))
    for f in F:
        h.pose(f, 0, 0, 0, mo=mh,  head=bend(hh, 31)(f), hands={'L': (-.12, .12, .99), 'R': (-.13, -.09, .97)}, look=(float(kk({0: .08, 5.6: .08, 6.5: .2})(f)) if not close else .06, 0), brow=hb(f), lid=max(.10, blink(f, [k * B for k in ((.7, 2.2, 3.6, 5.1, 6.45, 7.5) if not close else (.45, 1.7, 2.35))])), mouth=talk(f, sh, 1))
        w.pose(f, 0, 0, 0, mo=mw, head=bend(kk({0: (.05, .0, 0), 2.6: (-.25, .02, .02), 4.6: (.05, .0, 0), 6.6: (-.2, .02, 0)}), 41)(f), brow=(.6, .4), lid=blink(f, [k * B for k in (.3, 1.9, 3.3, 4.8, 6.9)]))
        l.pose(f, 0, 0, 0, mo=ml, arms={'L': [], 'R': [(ml.arms, 1)] + tl(f)}, lean=-.02, head=bend(lh, 51)(f), hands={'L': (.02, .235, 1.02, .6, 0)}, brow=lb(f), lid=blink(f, [k * B for k in (.2, 1.4, 2.9, 4.3, 5.7, 7.2)]), mouth=talk(f, sl, 3))
        c.pose(f, 0, 0, 0, mo=mc, head=bend(kk({0: (-.5, 0, 0)}), 61)(f), hands={'L': (-.14, .10, .98), 'R': (-.14, -.10, .98)}, lean=-.03, lid=blink(f, (70, 160)))
    for p in (h, w, l, c): p.bake()
    light('AREA', (-.4, -5.2, 2.8), 60, '#ffe2b4', 1.6, rot=(0, -1.8, 1.5))
    if not close: camera(F, kk({0: (.35, -5.6, 1.52), 2.6: (.25, -5.3, 1.52), 8: (.05, -4.9, 1.54)}), kk({0: (.0, -1.7, 1.46), 8: (.05, -1.75, 1.50)}), kk({0: 50, 8: 54}), fstop=4, focus=(.05, -1.8, 1.55), shake=.002)
    else: camera(F, kk({0: (1.05, -3.35, 1.62), 3: (.82, -3.05, 1.64)}), kk({0: (-.42, -1.98, 1.63), 3: (-.40, -1.96, 1.65)}), kk({0: 62, 3: 68}), fstop=2.0, focus=(-.34, -2.0, 1.66), shake=.002)


def title(F):
    """Back to the clock: the face, very near. The name of the film is laid over it afterwards."""
    n = len(F); start((.006, .012, .015), 1); c, y1 = study_room(); K = V((c + .17, y1 - .76, 1.38))
    k = light('SPOT', (c - .9, y1 - 1.6, 2.2), 1, '#ffd9a0', .06, rot=K, spot=.4); light('AREA', (2.4, -.2, 2.4), 22, '#9fc0cc', .6, rot=K)
    for f in F: k.data.energy = 42 * float(Track({0: .25, 50: 1, 4.6 * BAR: 1, n - 10: .0})(f)); k.data.keyframe_insert('energy', frame=f)
    camera(F, Track({0: (c - .10, y1 - 1.28, 1.52), n: (c + .02, y1 - 1.36, 1.47)}), Track({0: (c + .14, y1 - .78, 1.40), n: (c - .02, y1 - .78, 1.40)}), Track({0: 85, n: 62}), fstop=3.5, focus=(c + .17, y1 - .79, 1.38), shake=.0015, roll=0)


SCENES = dict(s1=london, s2=hobbs, s3=lying_clock, s4a=baker_door, s4b=baker_talk, s4c=cab_comes, s5=ride, s6=inside, s7a=arrive, s7b=doorstep, s7c=lambda F: doorstep(F, True), s8=title)
F = list(range(0, int((SHOTS[SHOT][1] - SHOTS[SHOT][0]) * BAR)))
SCENES[SHOT](F); finish(F)
