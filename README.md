# The Obliging Witness

[![Holmes and Watson in a hansom cab beside a cracked clock. The clock has named the killer. Sherlock Holmes doubts the clock.](docs/poster.jpg)](https://zhd96.github.io/the-obliging-witness/)

An animated Sherlock Holmes puzzle game, fully voiced, in English.

London, November 1895. A collector of antique clocks lies dead in his study, and the clock on his mantel has stopped at twenty past nine. You are Sherlock Holmes: search the house, question everyone in it, and name the killer.

## Play

**Online:** https://zhd96.github.io/the-obliging-witness/

**On your computer:**

1. Download the game: press the green **Code** button at the top of this page, then **Download ZIP**.
2. Unzip it.
3. Open `index.html` in your browser (double-click it).

There is nothing to install, and once downloaded it needs no internet connection. Keep all the files together: the page needs the folders beside it. Turn your sound on.

| To | Do this |
| --- | --- |
| Walk | Arrow keys, WASD, or the buttons under the picture |
| Examine or talk | Walk up and press E, or click |
| Film and endings: pause | Space, or click the picture |
| Film and endings: ten seconds back or on | Left and right arrow keys, or drag the bar |
| Skip the opening | Esc |

Your progress is saved in the browser. If you get stuck, ask Watson for a hint, or press "Show me the ending".

> **Spoilers:** the `docs/` and `film/` folders, `CLAUDE.md`, `js/case.js` and `js/replay.js` contain the full solution. Play first.

## Files

It is plain HTML, CSS and JavaScript, with no framework and no build step.

| To change | Look in |
| --- | --- |
| Story, evidence, testimony | `js/case.js` |
| The rooms | `js/art.js` |
| Figures, gestures, things they hold | `js/figures.js` |
| Portraits and the two oil paintings | `js/portraits.js` |
| Walking and acting | `js/actors.js` |
| Voices | `js/voice.js`; recordings in `voice/`, listed in `js/lines.js`; see `docs/VOICES.md` |
| Music | `js/music.js` |
| Sound effects | `js/sound.js` |
| Opening film | `video/opening.mp4`, made with `film/`; the drawn stand-in is `js/film.js` |
| Both endings | `js/replay.js`, with the shot tools in `js/stage.js` |
| Playback bar | `js/reel.js` |
| Puzzles | `js/puzzles.js`, and the study clock in `js/clock.js` |
| Watson's hints | `js/hints.js` |
| Pages and closing text | `js/views.js` |
| Keys and clicks | `js/main.js` |
| Saved game | `js/state.js` |
| Styles | `css/style.css` |

## Test

```
pip install playwright && playwright install chromium
python tests/playthrough.py
```

This plays the game from start to finish in about a minute. `--video` watches the opening film, `--film` the drawn one, `--false` the false ending, `--replay` the true one, and `--bar` tries the playback bar. All six can run at the same time.

## Licence

| What | Licence |
| --- | --- |
| Code | MIT, see `LICENSE` |
| Story, script, dialogue, characters, art and music, including those written inside the code files | CC BY-NC-SA 4.0, see `LICENSE-CONTENT`: share and adapt with credit, not for commercial use, and under the same licence |
| Voice recordings in `voice/`, also heard in the opening film | Covered by neither: not for commercial use, and ElevenLabs must be credited |

Voices: Holmes, Hobbs, Quill, Leighton, Harlow and Clara were made with [ElevenLabs](https://elevenlabs.io). Watson, Lestrade, Julian and the constable were made with [Kokoro](https://github.com/hexgrad/kokoro).
