# The Obliging Witness

Animated Sherlock Holmes puzzle game. Plain HTML, CSS and JavaScript: no framework, no build step, no image files. The exceptions are `video/opening.mp4`, the opening film made in Blender, `voice/`, the recorded lines, and `docs/poster.jpg`, which only the README uses. The owner writes in Chinese and English; reply in the language they use. All text inside the game is English (British spelling).

Read `docs/HISTORY.md` for what the owner asked for, what was decided and what is still untested. When a session changes the direction of the game, add a few lines there.

## Commands

- Run: open `index.html` in a browser.
- Test: `python tests/playthrough.py` (needs `pip install playwright && playwright install chromium`). `--video` watches the Blender opening, `--film` the drawn one that replaces it when a video cannot play, `--false` the false ending, `--replay` the true one, and `--bar` the playback bar; run them after changing any of these. All six are independent, so run them at the same time. Run the plain test before every commit.

## How the code fits together

- Classic `<script>` files share one global scope and load in the order listed in `index.html`. Do not turn them into ES modules: the game must still open by double-clicking the file.
- `S` (state.js) is the whole saved game, stored in localStorage under `holmes-920-v1`. Keep old saves loading: add fields to `fresh()`, never rename them.
- `S.scr` is the current screen: `cover`, `intro`, `study`, `hall`, `ask` (the drawing room), `notes`, `claim`.
- Scenes are 1200 x 700 SVG strings. Figures are drawn with their feet at 0,0 facing right, then moved by `pose()` every frame.
- `tick()` (actors.js) is the only animation loop. The film and the replay move figures with `walk()` through the same loop.
- Acting: `act(who, name, ms)` plays a gesture from `ACT` (figures.js), given as where the hands go. Things held are in `PROP` and must be listed in `HOLD`.
- The story runs in three acts, `S.act` 1 to 3. Testimony lines and `LIE` entries can belong to certain acts. `S.mid` is on while the false ending (`interlude()`) plays; `S.gave` when the player asked to be shown the ending.
- The casebook holds one theory at a time: `ST` statements, `TH` theories, `tryTheory()` (case.js). Changing the theory gives back what was struck out.
- Conversations are never listed in full (the owner's wish): `box()` and `play()` show one line at a time.
- Evidence notes (`EV`) state facts only. Never let one say what it means.
- clock.js holds the study clock close up: how she lay, the wax, the count wheel and the chipped sevens.
- The drawn film and both endings are written as shots with `director()` (stage.js): `nar` narrates, `speak` is a line, `scene` changes the picture.
- The playback bar (reel.js) is under the film and both endings. An ending is a script, not a recording: to jump, the script is run unseen at great speed up to the place. So an ending must wait only with `T()`, `hear()`, `speak()` and `go2()`, never `setTimeout`, and be started with `showReel()`. After changing an ending or its recordings run `python tools/marks.py`, or the bar shows the wrong time.
- Voices (voice.js): each line has a recording, `voice/<who>/<lineId>.mp3`, named from its exact words, so changing a line's text loses its recording. Then the British voice on the player's device reads it (`VO` casts them), and the tests fail with "no recording for". Record the new line, then run `python tools/lines.py`. Casting and recording: `docs/VOICES.md`. Everything must still work with no voice at all.
- The music (music.js) is original. Never copy or imitate the theme of a film or TV series.
- To add a thing to examine: draw it with `hs()` in art.js, add it to `STAND` and `IN` in actors.js, and to `D` in puzzles.js.
- To add a person: `LK` for the figure, `LOOK` (portraits.js) for the portrait, `VO` for the voice, `W` for testimony, `NPC` for where they pace.
- Respect `prefers-reduced-motion`: `RM` makes figures jump instead of walk.

## The truth of the case (spoilers)

Every scene, line and clue must agree with this timeline, 14 November 1895:

| Time | What happens |
| --- | --- |
| 7:00 pm | Hobbs lights a new 8-inch candle, which burns an inch an hour |
| 7:05, 7:20 | Leighton and Quill arrive |
| Before dinner | Harlow gives Leighton the letter: one night to confess to the £4,000 |
| 9:00 | The study clock strikes nine. Hobbs, Julian, Clara and Leighton are in the drawing room until 10:00 |
| 9:00 to 9:10 | Harlow tells Quill that Pym will come at nine in the morning to see "the clock" |
| 9:10 | Quill leaves by the front door and goes round to the garden. It is dry |
| 9:20 | Harlow lets him in by the garden window. Quill kills him and stops the clock |
| 9:20 to 9:35 | Quill hushes the bell with a folded cloth, lets the count wheel run through ten, lays the clock on the cloth and breaks the glass |
| 9:55 | Quill is in the Swan, dry, until 11:30 |
| 10:00 | Rain begins. **The clock does not strike.** Julian slips out to his club and signs an IOU there at 10:30 |
| 10:15 | Leighton leaves by the front door, then doubles back. Clara plays the piano until 11:00 |
| 10:30 | Leighton enters by the garden window with muddy boots. The draught blows out the candle and throws wax on the broken glass. He finds Harlow dead, burns the letter and runs |
| 10:50 | Rain stops |
| 11:40 | Hobbs finds the body and sends a boy to Hampstead, 40 minutes away |
| 11:50 | Leighton "arrives" on foot, far too soon |
| About 6 am | Rain again. Holmes and Watson leave 221B by hansom cab and arrive at first light |
| 8:15 am | Leighton is arrested: the false ending |
| 9:00 am | Pym calls with Harlow's letter |

- Killer: Samuel Quill, clockmaker, who made three of the four "antique" wall clocks. False killer: Dr Percival Leighton (P.L.), who did steal the £4,000.
- The clock is honest: Harlow died at 9:20. Only her strike was forged. At 9:20 only Quill has no alibi; at 10:30 only Leighton has none.
- The key: with her hands at ten she strikes eleven, so ten was already counted, yet nobody heard ten.
- What Quill was told: that she stopped at 9:20, and nothing else. He says "stand her up first".
- Quill always says "them"; Harlow and his diary say "the clock". The 1688 clock is the only real antique, and the only one Quill leaves behind.
- Safe: 7412, from the wall clocks oldest first (1688 at 7:00, 1712 at 4:00, 1745 at 8:30, 1790 at 2:00).
- Everyone calls the study clock "she", so nobody notices when Quill does.
- Before the last act, nothing may say outright that Quill did it or that the clock is honest, the opening film included.

## Style

- Palette: arsenic green, oxblood, candle yellow. Yellow is only for light and for things the player can act on.
- The murder may be told, but not shown: shadows on a wall, cut to black before the blow lands. No blood. In both endings Leighton finds Harlow fallen across his desk, by match light (the owner asked for this); nowhere else.
- Draw original designs only. Holmes and Watson follow the 1890s stories, not any film or TV version.
