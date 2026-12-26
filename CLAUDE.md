# The Obliging Witness

Animated Sherlock Holmes puzzle game. Plain HTML, CSS and JavaScript: no framework, no build step, no image or sound files. The owner writes in Chinese and English; reply in the language they use. All text inside the game is English (British spelling).

Read `docs/HISTORY.md` for what the owner asked for, what was decided and what is still untested. When a session changes the direction of the game, add a few lines there.

## Commands

- Run: open `index.html` in a browser.
- Test: `python tests/playthrough.py` (needs `pip install playwright && playwright install chromium`). `--film` watches only the opening film, `--replay` only the closing replay; run them after changing either. The three are independent, so run them at the same time. Run the plain test before every commit.

## How the code fits together

- Classic `<script>` files share one global scope and load in the order listed in `index.html`. Do not turn them into ES modules: the game must still open by double-clicking the file.
- `S` (state.js) is the whole saved game, stored in localStorage under `holmes-920-v1`. Keep old saves loading: add fields to `fresh()`, never rename them.
- `S.scr` is the current screen: `cover`, `intro`, `study`, `hall`, `ask` (the drawing room), `notes`, `claim`.
- Scenes are 1200 x 700 SVG strings. Figures are drawn with their feet at 0,0 facing right, then moved by `pose()` every frame.
- `tick()` (actors.js) is the only animation loop. The film and the replay move figures with `walk()` through the same loop.
- Acting: `act(who, name, ms)` plays a gesture from `ACT` (figures.js), given as where the hands go. Things held are in `PROP` and must be listed in `HOLD`.
- The film and the replay are written as shots with `director()` (stage.js): `nar` narrates, `speak` is a line, `scene` changes the picture.
- Voices (voice.js) use the British voices on the player's device. `VO` casts them. Everything must still work with no voice at all.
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
| 9:00 to 10:00 | Hobbs, Julian, Clara and Leighton in the drawing room |
| 9:10 | Quill leaves and walks the Embankment alone until 9:55, then sits in the Swan until 11:30 |
| 10:00 | Rain begins. Julian slips out to his club and signs an IOU there at 10:30 |
| 10:15 | Leighton leaves by the front door, then doubles back. Clara starts playing the piano |
| 10:30 | Leighton enters by the garden window, the candle goes out, he kills Harlow and sets the clock back to 9:20 |
| 10:50 | Rain stops |
| 11:40 | Hobbs finds the body and sends a boy to Hampstead, 40 minutes away |
| 11:50 | Leighton "arrives" on foot, far too soon |
| About 6 am | Rain again. Holmes and Watson leave 221B by hansom cab and arrive at first light |

- Killer: Dr Percival Leighton, treasurer (P.L.) of the hospital fund, who stole 4,000 pounds.
- At 9:20 only Quill has no alibi. At 10:30 only Leighton has none. This swap is the heart of the puzzle.
- The clock strikes eleven because a count wheel ignores the hands. Ten had already struck.
- Safe: 7412, from the wall clocks oldest first (1688 at 7:00, 1712 at 4:00, 1745 at 8:30, 1790 at 2:00).
- Nothing before the accusation may give away the killer or the time of death, the opening film included.

## Style

- Palette: arsenic green, oxblood, candle yellow. Yellow is only for light and for things the player can act on.
- The murder may be told, but not shown: shadows on a wall, cut to black before the blow lands. No blood and no body.
- Draw original designs only. Holmes and Watson follow the 1890s stories, not any film or TV version.
