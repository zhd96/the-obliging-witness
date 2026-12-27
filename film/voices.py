"""The spoken lines of the film: python film/voices.py film/out/voices.wav [--keep-mouths]
Lays the game's own recordings (voice/, or film/voice/ where the film needs a quicker reading) along the cues, and writes mouth.json, how far each speaker's mouth is open in every frame."""
import json, os, re, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cues import BAR, SHOTS, LINES
HERE = os.path.dirname(os.path.abspath(__file__)); FPS = 24; SR = 48000


def line_id(who, text):  # as lineId() in js/voice.js
    h = 0x811c9dc5
    for c in (who + '|' + re.sub(r'[^a-z0-9£]+', '', text.lower())).encode('latin-1'): h = ((h ^ c) * 0x01000193) & 0xffffffff
    return f'{h:08x}'


def load(f, tempo=1):
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-af', f'atempo={tempo:.4f}', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32)
    i = np.where(abs(x) > .01)[0]; return x[max(0, i[0] - 500):i[-1] + 2500]


def fit(x, m):
    """Stretch a line to the mouth that was already drawn for it: each run of speech goes to the matching run of an open mouth where their number is the same, else the whole line."""
    k = SR // FPS; on = np.array(m) > 0
    def runs(b, gap):
        o = []
        for i in np.where(b)[0]:
            if o and i - o[-1][1] <= gap: o[-1][1] = i
            else: o.append([i, i])
        return [(a, b + 1) for a, b in o if b - a >= 2] or [(0, len(b))]
    r = np.array([np.sqrt((x[i:i + k] ** 2).mean()) for i in range(0, len(x) - k, k)]); A = runs(on, 2); B = runs(r > .12 * np.percentile(r, 88), 3)
    if len(A) != len(B): A = [(A[0][0], A[-1][1])]; B = [(B[0][0], B[-1][1])]
    A = [(a + 2, b - 2) for a, b in A]  # the smoothing opens a mouth two frames early and shuts it two late
    out = np.zeros((len(m) + 12) * k, np.float32); tempos = []
    for (a, b), (c, d) in zip(A, B):
        part = x[max(0, (c - 1) * k):(d + 1) * k]; t = min(1.3, max(.85, (d - c) / max(1, b - a))); tempos.append(round(float(t), 2)); y = stretch(part, t); at = max(0, (a - 1) * k); y = y[:len(out) - at]; out[at:at + len(y)] += y
    return out, tempos


def stretch(x, tempo):
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', f'atempo={tempo:.4f}', '-f', 'f32le', '-'], input=x.astype(np.float32).tobytes(), capture_output=True, check=True).stdout, np.float32)


if __name__ == '__main__':
    out = np.zeros(int(106.5 * SR), np.float32); mouth = {}; g = np.exp(-.5 * (np.arange(-6, 7) / 2.1) ** 2); g /= g.sum()
    keep = json.load(open(HERE + '/mouth.json')) if '--keep-mouths' in sys.argv else None  # new recordings under the picture as it is
    for n, (shot, who, a, b, text) in enumerate(LINES):
        f = f"{HERE}/voice/{line_id(who or 'wat', text)}.mp3"  # a quicker reading for the film, if there is one
        if not os.path.exists(f): f = f"{HERE}/../voice/{who or 'wat'}/{line_id(who or 'wat', text)}.mp3"
        x = load(f); s = BAR / FPS
        end = min(b + .35, LINES[n + 1][2] - .1 if n + 1 < len(LINES) else 99, 73); room = (end - a) * s; t = min(1.16, max(1, len(x) / SR / room))
        if t > 1: x = load(f, t)
        if keep and who and who != 'hob':  # Hobbs has kept the voice his mouth was drawn for
            m = keep[f'{int((a - SHOTS[shot][0]) * BAR)} {int((b - SHOTS[shot][0]) * BAR)} {shot}']; x, tempos = fit(load(f), m); at = int(SHOTS[shot][0] * BAR + int((a - SHOTS[shot][0]) * BAR)) * SR // FPS; x = x[:len(out) - at]
            k = SR // FPS; r = np.array([np.sqrt((x[i * k:(i + 1) * k] ** 2).mean()) for i in range(len(m))]); on = r > .12 * np.percentile(r, 88); print(f'{shot:4} {who} tempo {tempos}  mouth and voice disagree in {np.mean(on != (np.array(m) > 0)):.0%} of the frames  {text[:40]}')
            out[at:at + len(x)] += x * (2.2 if len(text) < 6 else 1.8 if shot == 's7c' else 1); continue
        at = int(a * s * SR) + int(.06 * SR); out[at:at + len(x)] += x * (2.2 if len(text) < 6 else 2.2 if shot == "s5" else 1)  # these have the loudest music under them
        print(f'{shot:4} {who or "nar":4} room {room:.2f} s, spoken {len(x) / SR:.2f} s, tempo {t:.2f}{"  TOO LONG" if len(x) / SR > room + .08 else ""}  {text[:46]}')
        if who:  # the mouth follows how loud the voice is, slowly and not far
            k = SR // FPS; y = np.concatenate([np.zeros(int(.06 * SR)), x, np.zeros(8 * k)]); r = np.array([np.sqrt((y[max(0, i - k // 2):i + k + k // 2] ** 2).mean()) for i in range(0, len(y) - k, k)])
            r = np.clip(r / np.percentile(r, 88), 0, 1.15) ** .75; r = np.convolve(np.pad(r, 6), g, 'valid')
            mouth[f'{int((a - SHOTS[shot][0]) * BAR)} {int((b - SHOTS[shot][0]) * BAR)} {shot}'] = [round(float(v), 3) for v in np.where(r > .12, (r - .12) * .62, 0)]
    if not keep: json.dump(mouth, open(HERE + '/mouth.json', 'w'))
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', 'aecho=.9:.5:28|47:.10|.06', sys.argv[1]], input=out.tobytes(), check=True)
