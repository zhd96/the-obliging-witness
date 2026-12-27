"""The score for the opening film. Original music: the game's own theme (js/music.js), arranged for harpsichord,
strings, music box, clarinet, pizzicato bass, timpani and a clock. Every sound is computed here, no samples.

    python film/score.py out.wav
"""
import sys, wave
import numpy as np

SR = 44100
BAR = 34 / 24            # one bar is 34 frames of film, so cuts land on the bar line
BEAT = BAR / 6
BARS = 74
rng = np.random.default_rng(9)
N = int((BARS * BAR + 4) * SR)
dry = np.zeros((N, 2)); wet = np.zeros((N, 2))
hz = lambda n: 440 * 2 ** ((n - 69) / 12)

BASS = [38, 38, 34, 33, 38, 43, 34, 33]
RUN = [[62, 69, 65, 74, 69, 65], [62, 69, 65, 73, 69, 65], [58, 65, 62, 70, 65, 62], [57, 64, 61, 69, 64, 61],
       [62, 69, 65, 77, 74, 69], [55, 62, 58, 70, 67, 62], [58, 65, 62, 74, 70, 65], [57, 64, 61, 67, 64, 57]]
TUNE = [(2, 0, 77, 2), (2, 2, 76, 1), (2, 3, 74, 3), (3, 0, 73, 4), (3, 4, 76, 2), (4, 0, 81, 3), (4, 3, 77, 2), (4, 5, 76, 1),
        (5, 0, 74, 3), (5, 3, 79, 3), (6, 0, 77, 2), (6, 2, 74, 2), (6, 4, 70, 2), (7, 0, 73, 5)]


def put(x, t, g=1, pan=0, send=.3):
    i = int(t * SR)
    if i < 0 or i >= N: return
    x = x[:N - i]; a = (pan + 1) * np.pi / 4
    s = np.outer(x * g, (np.cos(a) * 1.414, np.sin(a) * 1.414))
    dry[i:i + len(x)] += s; wet[i:i + len(x)] += s * send


def lowpass(x, fc):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(X / np.sqrt(1 + (f / fc) ** 4), len(x))


CACHE = {}


def pluck(n, dur, bright=.5, kind='h'):
    """A plucked string: noise going round a loop that loses its top."""
    k = (n, round(dur, 2), bright, kind)
    if k in CACHE: return CACHE[k]
    f = hz(n); L = int(dur * SR); t = np.arange(L) / SR; x = np.zeros(L); H = min(40, int(9000 / f)); pos = .13 if kind == 'h' else .28
    for h in range(1, H + 1):
        fh = f * h * np.sqrt(1 + (2e-4 if kind == 'h' else 5e-5) * h * h)
        a = np.sin(np.pi * h * pos) / h ** (.75 if kind == 'h' else 1.5) * np.exp(-h * (1 - bright) * .12)
        d = (1.1 if kind == 'h' else .5) * (220 / f) ** .4 / (1 + h * (.10 if kind == 'h' else .35))
        x += a * np.exp(-t / d) * np.sin(2 * np.pi * fh * t + rng.uniform(0, .6))
    c = int(.004 * SR); x[:c] *= np.linspace(0, 1, c)
    q = rng.normal(0, 1, L) * np.exp(-t / .006); x += lowpass(q, 5000) * (.5 if kind == 'h' else .25)
    e = int(.05 * SR); x[-e:] *= np.linspace(1, 0, e)
    x /= np.abs(x).max(); CACHE[k] = x; return x


def strings(n, dur, att=.12, players=5, bright=1., vib=1.):
    """A small section: several players, each a little out of tune and out of step."""
    L = int((dur + .35) * SR); t = np.arange(L) / SR; f = hz(n); out = np.zeros(L); H = min(24, int(7500 / f))
    amp = np.array([1 / h ** (1.15 / bright) for h in range(1, H + 1)])
    fr = f * np.arange(1, H + 1)  # body of the instrument
    amp *= 1 + .9 * np.exp(-((fr - 480) / 160) ** 2) + .7 * np.exp(-((fr - 1150) / 300) ** 2) + .6 * np.exp(-((fr - 2700) / 600) ** 2)
    for _ in range(players):
        r = rng.uniform(4.7, 5.8); d = 2 ** (rng.normal(0, 4.5) / 1200); on = rng.uniform(0, .025)
        v = 1 + vib * .0032 * np.sin(2 * np.pi * r * t + rng.uniform(0, 6)) * np.clip((t - .15) / .35, 0, 1)
        ph = 2 * np.pi * np.cumsum(f * d * v) / SR
        for h in range(1, H + 1): out += amp[h - 1] * np.sin(h * ph + rng.uniform(0, 6))
    env = np.clip(t / att, 0, 1) ** 1.3 * np.clip((dur + .3 - t) / .3, 0, 1); env *= .82 + .18 * np.sin(np.pi * np.clip(t / dur, 0, 1))
    out += lowpass(rng.normal(0, 1, L), 3500) * .5
    return out * env / (players * 2.2)


def box(n, dur=2.2):
    """Music box tooth."""
    t = np.arange(int(dur * SR)) / SR; f = hz(n); x = 0
    for r, a, d in ((1, 1, .9), (2.001, .28, .5), (5.4, .25, .16), (8.9, .10, .06)): x = x + a * np.exp(-t / d) * np.sin(2 * np.pi * f * r * t)
    x[:60] *= np.linspace(0, 1, 60); return x * np.clip((dur - t) / .2, 0, 1)


def clar(n, dur):
    L = int((dur + .12) * SR); t = np.arange(L) / SR; f = hz(n); v = 1 + .0018 * np.sin(2 * np.pi * 4.8 * t) * np.clip(t - .2, 0, 1)
    ph = 2 * np.pi * np.cumsum(f * v) / SR; x = 0
    for h, a in ((1, 1), (2, .05), (3, .42), (4, .05), (5, .2), (7, .11), (9, .05)): x = x + a * np.sin(h * ph)
    return x * np.clip(t / .06, 0, 1) * np.clip((dur + .1 - t) / .1, 0, 1) * (1 + .02 * lowpass(rng.normal(0, 1, L), 300))


def timp(n, g=1):
    t = np.arange(int(2 * SR)) / SR; f = hz(n); x = 0
    for r, a, d in ((1, 1, .8), (1.5, .6, .5), (1.99, .4, .35), (2.44, .25, .2)): x = x + a * np.exp(-t / d) * np.sin(2 * np.pi * f * r * t * (1 + .02 * np.exp(-t / .03)))
    return (x + lowpass(rng.normal(0, 1, len(t)), 900) * np.exp(-t / .02) * 2) * g


def tock(hi):
    t = np.arange(int(.12 * SR)) / SR; f = 2100 if hi else 1500
    return (np.sin(2 * np.pi * f * t) * np.exp(-t / .006) + .6 * np.sin(2 * np.pi * f * 1.62 * t) * np.exp(-t / .004) + .5 * np.sin(2 * np.pi * 310 * t) * np.exp(-t / .018))


def bell(n, dur=5):
    t = np.arange(int(dur * SR)) / SR; f = hz(n); x = 0
    for r, a, d in ((.5, .5, 3), (1, 1, 2.2), (1.19, .5, 1.6), (1.5, .3, 1.2), (2, .5, 1), (2.74, .25, .6), (4.1, .12, .3)): x = x + a * np.exp(-t / d) * np.sin(2 * np.pi * f * r * t)
    return x * np.clip((dur - t) / .5, 0, 1)


def bar(b, c, harp=0, low=0, tune=0, high=0, mbox=0, cl=0, pad=0, bs=0, tk=0, dr=0, half=False, oct=0):
    """One bar: b is where it starts, c is which bar of the theme."""
    c %= 8; t0 = b * BAR; T = lambda q: t0 + q * BEAT + rng.normal(0, .004)
    r = RUN[c]
    if harp:
        for i in range(0, 6, 2 if half else 1):
            put(pluck(r[i], 1.1, .62), T(i), .115 * harp * (1.25 if i % 3 == 0 else .85), -.25 + .05 * i, .35)
        if harp > .8: put(pluck(r[0] - 12, 1.4, .55), T(0), .09 * harp, -.2, .35)
    if low: put(strings(BASS[c], BAR * .97, .14, 5, .95), T(0), .15 * low, .25, .4); put(strings(BASS[c] + 12, BAR * .97, .16, 4, .8), T(0), .06 * low, .1, .4)
    if bs:
        for q in (0, 3): put(pluck(BASS[c] + (0 if q == 0 else 7 if c not in (3, 7) else 12), 1.0, .3, 'b'), T(q), .3 * bs * (1 if q == 0 else .7), .3, .25)
    if pad:
        for n, p in ((r[0], -.4), (r[2], 0), (r[1], .35)): put(strings(n, BAR * .98, .35, 4, .8), T(0), .045 * pad, p, .55)
    if tune or high or cl or mbox < 0:
        for B, q, n, l in TUNE:
            if B == c:
                d = l * BEAT * .97
                if tune: put(strings(n + oct, d, .07, 5, 1.05), T(q), .105 * tune, -.35, .45)
                if high: put(strings(n + 12, d, .08, 4, 1), T(q), .05 * high, -.5, .5)
                if cl: put(clar(n - 12, d), T(q), .085 * cl, .15, .45)
    if mbox:
        for i in range(0, 6, 2 if half else 1): put(box(r[i] + 12), T(i), .06 * mbox * (1.2 if i % 3 == 0 else .8), .3 - .1 * i, .6)
    if tk: put(tock(1), t0, .16 * tk, .05, .25); put(tock(0), t0 + 3 * BEAT, .13 * tk, -.05, .25)
    if dr: put(timp(BASS[c] + (12 if BASS[c] < 36 else 0)), T(0), .13 * dr, .1, .4)


# ---- the film, bar by bar
for i in range(0, 7): bar(i, i, mbox=.95, tk=.55, low=.28 + .06 * i if i > 1 else 0, half=i < 2)                       # London, the window
put(box(86), 6.2 * BAR, .05, 0, .8)
for i in range(7, 14): bar(i, i - 7 + 4, low=.6 + .05 * (i - 7), pad=.35, harp=.28 if i > 9 else 0, half=True, tk=.4, cl=.55 if i in (9, 10, 11) else 0)  # Hobbs in the dark
for q in range(6): put(strings([61, 64, 67, 70, 73, 76][q], BAR * 1.0 - q * BEAT * .9, .3, 4, 1.1), 14 * BAR + q * BEAT * .75, .05 + .008 * q, -.5 + .2 * q, .5)  # a chord piles up
put(strings(33, BAR * .9, .2, 6), 14 * BAR, .2, .2, .4)
H = 14.75 * BAR                                                                                                      # he drops the tray
put(timp(38), H, .34, 0, .7); put(timp(26), H, .3, 0, .7)
for n in (38, 50, 53, 56, 59): put(pluck(n, 2.4, .8), H, .11, 0, .7)
for i in range(16, 21):                                                                                              # the clock
    put(tock(1), i * BAR, .3, .05, .4); put(tock(0), (i + .5) * BAR, .25, -.05, .4)
for q, n, l in ((1, 77, 2), (3, 76, 1), (4, 74, 4), (8, 73, 4), (12, 76, 2), (14, 74, 7)): put(strings(n, l * BEAT * 1.45, .16, 2, .9, 1.4), 16.4 * BAR + q * BEAT * 1.25, .11, -.2, .7)
for i, n in ((16, 38), (18, 34), (20, 33)): put(strings(n, BAR * (1.9 if n != 33 else .95), .5, 5, .8), i * BAR, .15, .2, .5)
for i in range(21, 32): bar(i, i - 21, harp=.75 if i < 26 else .5, bs=.7, low=.35, tk=.3, cl=.7 if i < 26 else .42, pad=.25 if i >= 26 else .1)                # Baker Street
for i in range(32, 41): bar(i, i - 32, harp=1.05, bs=1, low=.85, tune=1 if i > 33 else 0, high=.8 if i > 35 else 0, dr=1 if i % 2 == 0 or i > 37 else 0, pad=.4, tk=.3)  # the cab
put(timp(33), 40.5 * BAR, .16, 0, .5); put(timp(33), 40.75 * BAR, .18, 0, .5)
for i in range(41, 51): bar(i, i - 41, harp=.42, bs=.65, pad=.3, tk=.35, cl=.4 if i in (43, 44, 47, 48, 49) else 0, half=i % 4 == 3)                             # talk in the cab
for i in range(51, 56): bar(i, i - 51 + 2, pad=.95, low=.6, tune=.6, mbox=.35, bs=.4, half=True)                                                                 # first light
for i in range(56, 64): bar(i, i - 56, harp=.4, bs=.6, pad=.32, tk=.4, half=i % 2 == 1)                                                                         # the doorstep
for i in range(64, 67): bar(i, i - 64 + 5, harp=.5, bs=.7, pad=.5 + .15 * (i - 64), low=.4 + .15 * (i - 64), tk=.4)
for i in range(67, 71): bar(i, i - 67 + 4, harp=.95, bs=1, low=.9, tune=1, high=.8, pad=.5, dr=1, tk=.35)                                                        # the title
E = 71 * BAR
put(timp(38), E, .3, 0, .6)
for n in (38, 50, 57, 62, 65, 69): put(strings(n, BAR * 1.9, .1, 5), E, .075, (n - 55) / 40, .6)
for i, n in enumerate((62, 65, 69, 74, 77, 81)): put(pluck(n, 2.5, .6), E + i * .045, .11, -.2, .6)
put(bell(62), E + .02, .10, .1, .8)
for q in range(5): put(tock(q % 2 == 0), E + (q + 1) * BAR / 2, .24 * (1 - q * .12), 0, .5)

# ---- a small hall
L = int(2.6 * SR); t = np.arange(L) / SR
ir = np.stack([lowpass(rng.normal(0, 1, L), 4200) for _ in 'lr'], 1) * (np.exp(-t / .55) * np.clip(t / .012, 0, 1))[:, None]
for d, g in ((.013, .5), (.021, .4), (.033, .33), (.047, .25)): ir[int(d * SR), rng.integers(2)] += g * 12
ir /= np.sqrt((ir ** 2).sum(0))
M = 2 ** int(np.ceil(np.log2(N + L)))
rev = np.fft.irfft(np.fft.rfft(wet, M, axis=0) * np.fft.rfft(ir, M, axis=0), M, axis=0)[:N]
# silence after the crash means silence
g = np.ones(N); a, b = int(15.55 * BAR * SR), int(15.95 * BAR * SR); g[a:b] = np.linspace(1, .12, b - a); g[b:b + 3000] = np.linspace(.12, 1, 3000)
x = (dry + rev * .55) * g[:, None]
x = np.tanh(x / np.percentile(np.abs(x), 99.95) * .85) * .82
end = int((BARS * BAR + 1) * SR); x = x[:end]; f = int(1.2 * SR); x[-f:] *= np.linspace(1, 0, f)[:, None]
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype('<i2').tobytes())
r = [np.sqrt((x[int(i * BAR * SR):int((i + 1) * BAR * SR)] ** 2).mean()) for i in range(BARS)]
print('seconds', len(x) / SR, 'peak', np.abs(x).max()); print('loudness by bar', ' '.join(f'{20 * np.log10(v + 1e-9):.0f}' for v in r))
