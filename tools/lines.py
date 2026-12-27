"""Write js/lines.js, the list of recorded lines, from the files in voice/. Run it after adding or removing a recording."""
import pathlib
R = pathlib.Path(__file__).parents[1]
who = sorted(d for d in (R / 'voice').iterdir() if d.is_dir())
(R / 'js/lines.js').write_text('/* The recorded lines in voice/, by who speaks and the name lineId() gives them. Made by tools/lines.py */\nconst REC={\n' + ',\n'.join(f"{d.name}:'{' '.join(sorted(f.stem for f in d.glob('*.mp3')))}'.split(' ')" for d in who) + '};\n')
print({d.name: len(list(d.glob('*.mp3'))) for d in who})
