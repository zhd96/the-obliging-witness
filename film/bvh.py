"""Reads motion-capture files (BVH) with numpy alone: joint places and turnings, in metres, x forward, y left, z up."""
import os, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); DIR = os.path.join(HERE, 'assets', 'mocap')
UNIT = .056444  # the CMU files count in 1/.45 inches
P = np.array([[0, 0, 1], [1, 0, 0], [0, 1, 0]], float)  # y up, z forward -> z up, x forward


def rot(ax, a):
    c, s = np.cos(a), np.sin(a); R = np.zeros((len(a), 3, 3)); i, j, k = {'X': (0, 1, 2), 'Y': (1, 2, 0), 'Z': (2, 0, 1)}[ax]
    R[:, i, i] = 1; R[:, j, j] = c; R[:, k, k] = c; R[:, j, k] = -s; R[:, k, j] = s; return R


class Clip:
    """names, pos[frame, joint, 3], rot[frame, joint, 3, 3]; frame 0 of the file (the T-pose) is kept apart as rest."""

    def __init__(s, name, fps=120):
        L = open(os.path.join(DIR, name + '.bvh')).read().split('\n'); s.name = name; N, Pa, O, C = [], [], [], []; st = []; end = False; i = 0
        for i, l in enumerate(L):
            t = l.split()
            if not t: continue
            if t[0] in ('ROOT', 'JOINT'): N.append(t[1]); Pa.append(st[-1] if st else -1); C.append([]); O.append(None); cur = len(N) - 1
            elif t[0] == 'End': end = True
            elif t[0] == '{': st.append(-9 if end else cur)
            elif t[0] == '}':
                if st.pop() == -9: end = False
            elif t[0] == 'OFFSET' and not end: O[cur] = [float(x) for x in t[1:]]
            elif t[0] == 'CHANNELS': C[cur] = t[2:]
            elif t[0] == 'MOTION': break
        D = np.array([[float(x) for x in l.split()] for l in L[i + 3:] if l.strip()]); n = len(D); s.names = N; s.ix = {k: j for j, k in enumerate(N)}
        R = np.zeros((n, len(N), 3, 3)); X = np.zeros((n, len(N), 3)); q = 0
        for j in range(len(N)):
            m = np.tile(np.eye(3), (n, 1, 1)); o = np.tile(np.array(O[j]), (n, 1))
            for c in C[j]:
                if c.endswith('position'): o[:, 'XYZ'.index(c[0])] = D[:, q]
                else: m = m @ rot(c[0], np.radians(D[:, q]))
                q += 1
            if Pa[j] < 0: R[:, j], X[:, j] = m, o
            else: R[:, j] = R[:, Pa[j]] @ m; X[:, j] = X[:, Pa[j]] + np.einsum('nij,nj->ni', R[:, Pa[j]], o)
        X = X @ P.T * UNIT; R = P @ R @ P.T; s.rest = X[0], R[0]; s.pos, s.rot = X[1:], R[1:]; s.fps = fps; s.n = n - 1

    def __getitem__(s, k): return s.pos[:, s.ix[k]]


if __name__ == '__main__':  # a sheet of stick figures: python bvh.py out.png clip clip ...
    import sys, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    names = sys.argv[2:]; fig, ax = plt.subplots(len(names), 1, figsize=(22, 2.3 * len(names)))
    CH = [('Hips', 'Spine', 'Neck', 'Head'), ('LeftArm', 'LeftForeArm', 'LeftHand'), ('RightArm', 'RightForeArm', 'RightHand'), ('LeftUpLeg', 'LeftLeg', 'LeftFoot', 'LeftToeBase'), ('RightUpLeg', 'RightLeg', 'RightFoot', 'RightToeBase')]
    for a, nm in zip(np.atleast_1d(ax), names):
        c = Clip(nm); K = np.linspace(0, c.n - 1, 24).astype(int); h = c['Hips']; f = c['LeftUpLeg'] - c['RightUpLeg']; yaw = np.arctan2(-f[:, 0], f[:, 1])
        for i, k in enumerate(K):
            for ch, col in zip(CH, 'krbrb'):
                p = np.array([c[x][k] for x in ch]) - h[k] * [1, 1, 0]; y = yaw[k] - .9; u = p[:, 0] * np.cos(y) + p[:, 1] * np.sin(y); a.plot(-u + i * 1.0, p[:, 2], col, lw=1.6)
            a.text(i - .3, -.25, f'{k / 120:.1f}s', fontsize=8)
        v = np.linalg.norm(np.diff(h[::12, :2], axis=0), axis=1) * 10; a.set_title(f'{nm}  {c.n / 120:.1f}s  path {v.sum() / 10:.1f} m  top speed {v.max():.2f}  turn {np.degrees(np.unwrap(yaw)[-1] - yaw[0]):.0f}', fontsize=10, loc='left'); a.set_aspect('equal'); a.axis('off')
    plt.tight_layout(); plt.savefig(sys.argv[1], dpi=80)
