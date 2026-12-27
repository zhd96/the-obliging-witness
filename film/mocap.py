"""Puts motion capture on the cast. A Move is a stretch of one recording, laid along a path or on a spot, sampled at the film's frames:
hips, chest, head and feet, with planted feet held still and steps climbed. Arms gives the arms of a recording on their own."""
import math, numpy as np
from mathutils import Vector as V, Matrix as M, Quaternion as Q
from bvh import Clip

CLIPS = {}


def clip(n):
    if n not in CLIPS:
        c = CLIPS[n] = Clip(n.rstrip('~'))
        if n.endswith('~'):  # the same recording seen in a mirror, so that two men need not walk alike
            m = np.array([1., -1, 1]); w = [c.ix[k.replace('Left', '#').replace('Right', 'Left').replace('#', 'Right') if k[:4] in ('Left', 'Righ') else {'L': 'R', 'R': 'L'}[k[0]] + k[1:] if k in ('LHipJoint', 'RHipJoint', 'LThumb', 'RThumb') else k] for k in c.names]
            c.pos = c.pos[:, w] * m; c.rot = c.rot[:, w] * m[:, None] * m; c.rest = c.rest[0][w] * m, c.rest[1][w] * m[:, None] * m
    return CLIPS[n]


def gauss(a, s, axis=0):
    """Smooth along time, holding the ends."""
    if s <= 0: return a
    r = int(3 * s) + 1; k = np.exp(-.5 * (np.arange(-r, r + 1) / s) ** 2); k /= k.sum(); a = np.moveaxis(np.asarray(a, float), axis, 0); p = np.concatenate([np.repeat(a[:1], r, 0), a, np.repeat(a[-1:], r, 0)])
    return np.moveaxis(np.apply_along_axis(lambda x: np.convolve(x, k, 'valid'), 0, p), 0, axis)


def ortho(R):
    u, _, v = np.linalg.svd(R); return u @ v


def rzm(a):
    a = np.asarray(a, float); c, s, o, i = np.cos(a), np.sin(a), np.zeros_like(a), np.ones_like(a); return np.stack([np.stack([c, -s, o], -1), np.stack([s, c, o], -1), np.stack([o, o, i], -1)], -2)


def quat(R): return M(R.tolist()).to_quaternion()


class Sample:
    """The recording at given times (seconds): places, and turnings away from the T-pose."""

    def __init__(s, name, t):
        c = s.c = clip(name); x = np.clip(np.asarray(t) * c.fps, 0, c.n - 1.001); i = x.astype(int); w = (x - i)
        P = getattr(c, 'sp', None)
        if P is None: P = c.sp = gauss(c.pos, 2.2); D = c.rot @ np.swapaxes(c.rest[1], -1, -2)[None]; G_ = gauss(D, 4); G_[:, c.ix['Head']] = gauss(D[:, c.ix['Head']], 10); c.sd = ortho(G_)
        s.P = P[i] * (1 - w)[:, None, None] + P[i + 1] * w[:, None, None]; s.D = ortho(c.sd[i] * (1 - w)[:, None, None, None] + c.sd[i + 1] * w[:, None, None, None])

    def p(s, k): return s.P[:, s.c.ix[k]]
    def d(s, k): return s.D[:, s.c.ix[k]]


LR = {'L': 'Left', 'R': 'Right'}


def fold(t, tmin=0, idle=None):
    """Hold the start; past the end of idle=(a, b), drift to and fro inside it, so nobody freezes."""
    t = np.maximum(t, tmin)
    if idle: a, b = idle; t = np.where(t > b, b - (b - a) / 2 * (1 - np.cos(math.pi * (t - b) / (b - a) * .7)), t)
    return t


class Arms:
    """Arms alone, told from the chest: which way the upper arm, forearm and hand point."""

    def __init__(s, name, t, amp=1):
        a = Sample(name, t); s.build(a, a.d('Spine1'))

    def damp(s, k):
        """Keep only k of the arms' movement about their usual place: people on film should not wave their hands about."""
        for d in (s.u, s.f, s.pole, s.hd, s.hp):
            for S in d: m = d[S].mean(0); v = m + (d[S] - m) * k; d[S] = v / np.linalg.norm(v, axis=-1, keepdims=True)
        return s

    def build(s, a, Rc):
        Ri = np.swapaxes(Rc, -1, -2); loc = lambda v: np.einsum('nij,nj->ni', Ri, v); un = lambda v: v / np.linalg.norm(v, axis=-1, keepdims=True); s.u, s.f, s.pole, s.hd, s.hp, s.up = {}, {}, {}, {}, {}, {}
        rs = a.c.rest[0]; ix = a.c.ix
        for S, n in LR.items():
            sg = 1 if S == 'L' else -1; A, E, W = a.p(n + 'Arm'), a.p(n + 'ForeArm'), a.p(n + 'Hand'); s.u[S], s.f[S] = loc(un(E - A)), loc(un(W - E))
            q = un(W - A); b = (E - A) - q * np.sum((E - A) * q, -1, keepdims=True); bk = np.einsum('nij,j->ni', a.d(n + 'Arm'), np.array([-1., 0, 0])); s.pole[S] = loc(un(b * 9 + bk * .35))
            s.hd[S] = loc(np.einsum('nij,j->ni', a.d(n + 'Hand'), np.array([0., sg, 0]))); s.hp[S] = loc(np.einsum('nij,j->ni', a.d(n + 'Hand'), np.array([0., 0, -1])))
            s.up[S] = loc(A - a.p('Spine1')) - (rs[ix[n + 'Arm']] - rs[ix['Spine1']])


class Move:
    """clip name, seconds t0.. in the recording, starting at film frame f0. path: points to walk along, or at=(x, y, yaw) to stand."""

    def __init__(s, p, F, name, t0=0, f0=0, rate=1, path=None, at=None, ground=None, reach=None, still=1.0, tmin=0, idle=None, lock=True, swing=None):
        swing = (.6 if path is not None else .25) if swing is None else swing; F = np.asarray(F, float); s.F0 = int(F[0]); t = t0 + (F - f0) / 24 * rate
        t = fold(t, tmin, idle); a = Sample(name, t); c = a.c; rp = c.rest[0]; ix = c.ix; n = len(F); ank0 = np.mean([rp[ix['LeftFoot']][2], rp[ix['RightFoot']][2]]); hz0 = np.mean([rp[ix['LeftUpLeg']][2], rp[ix['RightUpLeg']][2]])
        k = s.k = (p.hip - p.ank) / (hz0 - ank0); low = np.percentile(np.r_[c['LeftFoot'][:, 2], c['RightFoot'][:, 2]], 12)
        hip = (a.p('LeftUpLeg') + a.p('RightUpLeg')) / 2; ft = {S: a.p(LR[S] + 'Foot') for S in 'LR'}
        if path is not None:
            # straighten the recording on its own line, then lay that line along the path
            w0 = Sample(name, [t0, reach[1]] if reach else [t0, c.n / c.fps]); hh = (w0.p('LeftUpLeg') + w0.p('RightUpLeg')) / 2; o = hh[0, :2]; u = hh[1, :2] - o; L = np.linalg.norm(u); u /= L; uy = math.atan2(u[1], u[0]); nn = np.array([-u[1], u[0]])
            Pp = np.array(path, float); seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Pp, axis=0), axis=1))]; q = np.linspace(-1.5, seg[-1] + 1.5, 600); ds = q[1] - q[0]
            e0, e1 = (Pp[1] - Pp[0]) / seg[1], (Pp[-1] - Pp[-2]) / (seg[-1] - seg[-2]); C = np.stack([np.interp(q, seg, Pp[:, i]) for i in (0, 1)], -1) + np.minimum(q, 0)[:, None] * e0 + np.maximum(q - seg[-1], 0)[:, None] * e1; C = gauss(C, .30 / ds)
            T = np.gradient(C, axis=0); Y = np.unwrap(np.arctan2(T[:, 1], T[:, 0])); s.stretch = seg[-1] / (L * k); fw = seg[-1] / L

            def lay(P):
                d = P[:, :2] - o; a_ = d @ u * fw; b = d @ nn * k; y = np.interp(a_, q, Y); return np.stack([np.interp(a_, q, C[:, 0]) - np.sin(y) * b, np.interp(a_, q, C[:, 1]) + np.cos(y) * b], -1), y
            hxy, hy = lay(hip); fxy = {S: lay(ft[S]) for S in 'LR'}; turn = hy - uy; fturn = {S: fxy[S][1] - uy for S in 'LR'}; fxy = {S: fxy[S][0] for S in 'LR'}; s.yaw = hy
        else:
            x, y, yw = at; f = a.p('LeftUpLeg') - a.p('RightUpLeg'); g = a.p('LeftArm') - a.p('RightArm'); f = f + g; face = math.atan2(-f[:, 0].mean(), f[:, 1].mean()); o = (ft['L'][:, :2] + ft['R'][:, :2]).mean(0) / 2; R = rzm(yw - face)[:2, :2]
            put = lambda P: (P[:, :2] - o) @ R.T * k * still + np.array([x, y]); hxy = put(hip); fxy = {S: put(ft[S]) for S in 'LR'}; turn = np.full(n, yw - face); fturn = {S: turn for S in 'LR'}; s.yaw = np.full(n, yw)
        # feet: found on the floor, held there, and raised by whatever they stand on
        gr = ground or (lambda x, y: 0); s.feet = {}; G = {}
        for S in 'LR':
            z = ft[S][:, 2] - low; sp = np.linalg.norm(np.gradient(ft[S][:, :2], axis=0), axis=1) * 24 * rate; on = (z < .085) & (sp < .55); xy = fxy[S].copy(); fix = np.full((n, 2), np.nan); gg = np.full(n, np.nan); i = 0
            while i < n:
                if on[i]:
                    j = i
                    while j + 1 < n and on[j + 1]: j += 1
                    if j - i >= 2 or i == 0 or j == n - 1: m = np.median(xy[i:j + 1], 0); fix[i:j + 1] = m - xy[i:j + 1]; gg[i:j + 1] = gr(*m)
                    i = j + 1
                else: i += 1
            I = np.arange(n); h = ~np.isnan(gg)
            if h.any():
                if lock: xy += np.stack([np.interp(I, I[h], fix[h, q_]) for q_ in (0, 1)], -1)
                g0 = np.interp(I, I[h], gg[h]); up = np.zeros(n)
                for i in np.where(~h)[0]:  # swing over an edge: clear the higher step early
                    a0 = np.where(h[:i])[0]; b0 = np.where(h[i:])[0]
                    if len(a0) and len(b0):
                        l, r = a0[-1], i + b0[0]; e = (i - l) / (r - l); d = gg[r] - gg[l]; g0[i] = gg[l] + d * (min(1, e * 2) if d > 0 else max(0, e * 2 - 1)) ; up[i] = abs(d) * .25 * math.sin(math.pi * e)
                g0 = gauss(g0, .8) + up
            else: g0 = np.zeros(n)
            G[S] = g0; R = rzm(fturn[S]) @ a.d(LR[S] + 'Foot'); pos = np.c_[xy, p.ank + np.maximum(z, 0) * k + g0]; L_ = []
            for i in range(n):
                r = quat(R[i]); q_ = V(pos[i]); toe = (q_ + r @ V((.17, 0, -p.ank))).z - g0[i]; heel = (q_ + r @ V((-.05, 0, -p.ank))).z - g0[i]; q_.z -= min(toe, heel, 0); L_.append((q_, r))
            s.feet[S] = L_
        g = gauss(np.minimum(G['L'], G['R']) * .7 + np.maximum(G['L'], G['R']) * .3, 3); T_ = rzm(turn); s.g = g
        mid = np.c_[hxy, p.ank + (hip[:, 2] - low) * k + g - .012]; Rp = T_ @ a.d('Hips'); s.Rp = [quat(r) for r in Rp]; off = (p.J['thL'] + p.J['thR']) / 2 - p.J['pelvis']; s.hp = [V(m) - q @ off for m, q in zip(mid, s.Rp)]
        dr = np.zeros(n)  # never pull a leg quite straight: sink a little, and ease into it
        for S in 'LR':
            for i in range(n): h0 = s.hp[i] + s.Rp[i] @ (p.J['th' + S] - p.J['pelvis']); q = s.feet[S][i][0]; lm = (p.lt + p.ls) * .996; hz = math.hypot(h0.x - q.x, h0.y - q.y); dr[i] = max(dr[i], h0.z - q.z - math.sqrt(max(lm * lm - hz * hz, .1)))
        dr = gauss(np.max([np.roll(np.pad(dr, 4, mode='edge'), j)[4:-4] for j in range(-3, 4)], 0), 1.6)
        for i in range(n): s.hp[i].z -= dr[i]
        Rc = T_ @ a.d('Spine1'); s.Rc = [quat(r) for r in Rc]; s.arms = Arms.__new__(Arms); s.arms.build(a, a.d('Spine1')); s.arms.damp(swing); s.k = k
        # a calm frame that hands carrying things can live in, and the head's own small movements
        sm = gauss(mid, 4); s.calm = [V(m) for m in sm]
        H = np.swapaxes(rzm(s.yaw), -1, -2) @ T_ @ a.d('Head'); e = np.array([quat(h).to_euler('ZYX')[:] for h in H]); e = np.unwrap(e, axis=0); s.hd = (e - gauss(e, 14))[:, ::-1]; s.hs = (e - np.median(e, 0))[:, ::-1]

    def i(s, f): return int(f) - s.F0

