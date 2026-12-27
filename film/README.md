# The opening film

A 3D opening made in Blender 5.3 from `docs/SCRIPT.md`. The lines are spoken by the game's recordings (`voice/`) and shown as subtitles, over the game's own music.

1. `film/people.py` needs the MPFB extension (2.0.18, GPL, used only as a tool) and `film/assets/`, which git ignores.
   Unpack into it, from the MakeHuman asset packs (all CC0): from *system assets* the skins, eyes, teeth, tongue, eyelashes, eyebrows and
   `clothes/shoes01`; from *suits 01* the three `toigo_…` men's suits; and the *faceunits 01* targets, for which the site states no licence, so ask before sharing that folder.
   The movement comes from recordings of real people: put the BVH files (cgspeed conversion of the CMU Graphics Lab Motion Capture Database,
   mocap.cs.cmu.edu, free to use in research and commercial work) in `film/assets/mocap/`. The film uses 18_08, 19_08, 77_02, 104_19, 113_21 and 138_24.
2. `python film/voices.py film/out/voices.wav` lays the recorded lines along the cues and writes `film/mouth.json`, which moves the mouths. Run it before rendering.
   With `--keep-mouths` it fits new recordings to the mouths already drawn instead, so nothing need be rendered again.
   `film/voice/` holds Holmes's lines at their own pace; the game plays them faster.
3. `film/render.sh [shot …]` renders the frames to `film/out/frames`. It can be stopped and started again.
4. `python film/score.py film/out/score.wav` writes the music, `python film/cut.py film/out/score.wav film/out/opening.mp4 --voices film/out/voices.wav` puts it all together.

`cues.py` holds the timing (one bar is 34 frames at 24 a second), `opening.py` the shots, `sets.py` the streets, rooms, cab and horse,
`kit.py` the figures' joints, `bvh.py` and `mocap.py` the recorded movement, `people.py` the cast. Holmes, Watson and the rest are original faces made with sliders, not anybody's likeness.
