"""Put the film together: frames in order, subtitles, the title, the score.

    python film/cut.py score.wav out.mp4 [--voices voices.wav] [--preview]     (--preview skips shots that are not rendered yet)
The music gives way under the voices.
"""
import os, sys, subprocess, shutil, tempfile, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cues import BAR, SHOTS, LINES
HERE = os.path.dirname(os.path.abspath(__file__)); FR = os.path.join(HERE, 'out', 'frames'); FPS = 24; W, H = 1920, 804
wav, out = sys.argv[1], sys.argv[2]; pv = '--preview' in sys.argv; END = int(105.8 * FPS)
one = next(os.path.join(d, f) for d, _, fs in os.walk(FR) for f in fs if f.endswith('.png') and 'part' not in f); fw, fh = struct.unpack('>II', open(one, 'rb').read(24)[16:24])
tmp = tempfile.mkdtemp(); black = os.path.join(tmp, 'black.png')
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'lavfi', '-i', f'color=black:s={fw}x{fh}', '-frames:v', '1', '-pix_fmt', 'rgb24', black], check=True)
src = [black] * END; miss = 0
for s, (a, b) in SHOTS.items():
    for i in range(int((b - a) * BAR)):
        p = os.path.join(FR, s, f'{i:04d}.png'); k = round(a * BAR) + i
        if os.path.exists(p): src[k] = p
        else: miss += 1
if miss and not pv: sys.exit(f'{miss} frames are missing')
os.makedirs(os.path.join(tmp, 'f'))
for i, p in enumerate(src): os.symlink(p, os.path.join(tmp, 'f', f'{i:05d}.png'))


def ts(bar): t = bar * BAR / FPS; return f'{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}'


ass = f"""[Script Info]
PlayResX: {W}
PlayResY: {H}
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: line,Baskerville,38,&H00DCEAF0,&H0,&H90000000,&H80000000,0,0,0,0,100,100,.6,0,1,1.6,1.2,2,200,200,38,1
Style: nar,Baskerville,38,&H00DCEAF0,&H0,&H90000000,&H80000000,0,1,0,0,100,100,.6,0,1,1.6,1.2,2,200,200,38,1
Style: title,Baskerville,104,&H00CFE6F2,&H0,&HA0000000,&H80000000,0,0,0,0,100,100,5,0,1,0,3,5,0,0,0,1
Style: sub,Baskerville,36,&H00A9C6D6,&H0,&HA0000000,&H80000000,0,1,0,0,100,100,3,0,1,0,2,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
for s, who, a, b, t in LINES: ass += f'Dialogue: 0,{ts(a)},{ts(b)},{"line" if who else "nar"},,0,0,0,,{{\\fad(160,180)}}{t}\n'
ass += f'Dialogue: 1,{ts(69.2)},{ts(74.3)},title,,0,0,0,,{{\\pos({W // 2},{H // 2 - 24})\\fad(1500,1300)}}The Obliging Witness\n'
ass += f'Dialogue: 1,{ts(70.2)},{ts(74.3)},sub,,0,0,0,,{{\\pos({W // 2},{H // 2 + 66})\\fad(1500,1300)}}A case for Mr Sherlock Holmes\n'
open(os.path.join(tmp, 's.ass'), 'w').write(ass)
t7 = 73 * BAR / FPS
vf = f"scale={W}:{H}:flags=lanczos,unsharp=5:5:.35,vignette=PI/5.5,noise=alls=2:allf=t,fade=t=in:st=0:d=1.6,fade=t=out:st={t7 - 1.6:.2f}:d=1.6,subtitles={tmp}/s.ass,format=yuv420p"
vo = sys.argv[sys.argv.index('--voices') + 1] if '--voices' in sys.argv else None
if vo:  # mixed on its own first: done together with the picture, ffmpeg cut the sound short
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', wav, '-i', vo, '-filter_complex', '[1:a]aformat=channel_layouts=stereo,volume=1.25,apad,asplit[s][k];[0:a][k]sidechaincompress=threshold=.015:ratio=9:attack=60:release=650[m];[m][s]amix=inputs=2:normalize=0:duration=first,alimiter=limit=.92:level=0[a]', '-map', '[a]', f'{tmp}/mix.wav'], check=True); wav = f'{tmp}/mix.wav'
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', f'{tmp}/f/%05d.png', '-i', wav, '-vf', vf, '-c:v', 'libx264', '-preset', 'fast', '-crf', '20', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', out], check=True)
shutil.rmtree(tmp); print('made', out, f'{os.path.getsize(out) / 1e6:.1f} MB', 'missing', miss)
