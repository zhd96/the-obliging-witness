# Project history and handover

Summary of the conversation in the Claude app on 25 December 2026 that produced this game. Read it before starting new work. Rules and the case timeline are in `CLAUDE.md`.

## What the owner asked for, in order

1. Make a game with Claude Code.
2. A puzzle game on a Sherlock Holmes theme.
3. In English. The first draft was Chinese and was fully replaced; there is no language switch.
4. Animated, with characters who walk around.
5. Four-way control of the character: up, down, left and right.
6. An opening animation before the story starts.
7. The opening should have Holmes leaving 221B on a rainy London night and taking a horse-drawn cab with Watson to the scene. She liked the existing opening story and asked only to add 221B and the rain.
8. A repo she can check files into at any time.
9. Move the project to Claude Code, with this history, and carry on there.

## What was built at each step

| Step | Result |
| --- | --- |
| First version | Original case. Study and hall to search, four puzzles, five suspects, evidence challenges, a seven-gap accusation |
| Walking version | Holmes walks, Watson follows, suspects pace in a new drawing room, footsteps, speech bubbles, replay of the crime at the end |
| Four-way control | Arrow keys, WASD, on-screen buttons and E to interact. Figures shrink as they walk to the back of the room |
| Opening film | About 70 seconds: dark window, butler, stopped clock, 221B in the rain, cab ride, arrival. Skip button or Esc |
| Repo | One HTML file split into `css/` and `js/`, plus the playthrough test |

## First feedback after playing (25 December 2026)

The owner played it through and asked for these changes, all built the same day:

- Show both men in the cab. The hansom was redrawn, they board one by one, and there is a new shot inside it.
- Oil portraits: Edmund Harlow in the hall, his late wife Eleanor in the drawing room. Both can be examined.
- Dialogue and narration read aloud in British English, a different voice for each person.
- The torn letter was dull. It is now burnt scraps with words torn in half, then three missing words to work out.
- The ending skipped the murder. The replay now starts from the motive (P.L. and the hospital ledger) and tells the murder in shadows, without blood.
- Finer figures and faces, with gestures, moods and moving mouths.
- Music for the opening. She suggested the BBC Sherlock theme. It is under copyright, so an original score was written instead.

She also asked about Dreamina and Blender for the film. Neither has been tried.

## New title (25 December 2026)

The owner renamed the game from "Twenty past nine" to "The Obliging Witness", and asked for a public GitHub repository. In the new script the witness seems to be the clock and turns out to be Quill. The local folder and the save key `holmes-920-v1` keep their old names.

## New script proposed (25 December 2026)

The owner found the case too simple and the clock clue handed over. They asked for character biographies and a short script first, then a rebuild from it, with a cleverer plot and clues that are harder to find.

- Second draft after two outside reviews the owner sent. The main changes: the count wheel is named and muffled with a folded cloth, the missing stroke at ten is now the key deduction, and candle wax on the broken glass replaces the splinter under the footprint. The last section of the script lists what was taken from each review.
- `docs/SCRIPT.md` is a draft (14 scenes, revised with the owner), later built into the game: see below.
- Voices: Kokoro and ElevenLabs were compared. Holmes, Hobbs and Leighton have chosen ElevenLabs voices. Record no lines until the script is final.

## A 3D opening in Blender (26 December 2026)

The owner asked for a new opening made in Blender from the new script, with the game's own music and no voices yet, with good movement and good rendering. They rejected the first figures, sculpted in code, as too pointed and unlike real people, and asked for a ready-made human model as the base. The cast now stands on MakeHuman (CC0). See `film/README.md`. It now opens the game.

The first whole cut is `film/out/opening.mp4` (1 min 46 s, not in git). Its frames, subtitles and light changes were checked, but nobody has yet listened to it.

The owner found the walking and gestures of that cut stiff and jumpy, the cab ride too bouncy, and Watson's coat wrong. The second cut uses motion capture of real people (CMU) for walking, standing and gestures, adds motion blur, lets the cab rock gently instead of jolting, and gives Watson a double-breasted overcoat. Lestrade stays in plain clothes: he is a detective, and only the constable wears uniform.

The owner then found that hands moved too much, that Holmes's hand seemed to come out of his chest in the cab, and that Hobbs's left hand looked wrong. The third cut keeps the passengers' hands on their knees, drops the talking gestures outside 221B except one raised arm for the cab, reduces arm swing for everyone, and has Hobbs hold the tray from below with an open palm.

## The game rebuilt to the new script (26 December 2026)

The owner asked for the deduction part and the closing replay to follow the new script, with the drawn figures and not Blender, for a button that jumps to the ending when a player is stuck, and for the Blender film to open the game.

- Three acts: test the clock, accuse Leighton and see a false ending, then find out what became of the stroke of ten.
- New: a theory board in the casebook, a second look at the clock, the wall clocks and the safe, conversations shown as text, three-step hints, Quill's crates, Lestrade in the hall.
- Two replays: the false one keeps the P.L. and hospital ledger motive. The true one has the folded cloth, the count wheel striking in silence, Quill's motive, 9:20 in shadows, and Harlow's letter at nine.
- "Show me the ending" is under every room and needs two presses. The player can go back to the case afterwards.
- `video/opening.mp4` (11 MB, music and subtitles, no voices) is a smaller copy of `film/out/opening.mp4`. The older drawn film plays only if the video cannot.
- Quill and Leighton exchanged voices, at the owner's request. In the finished recording Watson, who also narrates and gives the hints, and Holmes will be Kokoro voices (versions A and B, chosen by the owner), so will Lestrade, Julian and the constable, to save credits; Quill, Hobbs, Harlow, Leighton (lowered three semitones) and Clara will be ElevenLabs. They were recorded the same evening: see below.
- Saves from the old story keep what was found by hand, and lose the conclusions.

After a first try the owner asked that conversations not be written out in full, so they now run one line at a time, and that Harlow be seen lying across his desk when Leighton finds him.

Not yet judged by a player: whether the third act is too hard, and whether the true replay (about five minutes) is too long.

## Recorded voices (26 December 2026)

The owner asked for every line to be recorded and put into the game, and for the talking mouths in the opening, which shook, to be made steady.

- All lines are recorded in `voice/` (see `docs/VOICES.md`). The device's voice now only stands in for a missing recording.
- Harlow's and Clara's ElevenLabs voices were chosen by Claude and not yet heard by the owner.
- The film now has the voices too. The mouths follow the loudness of each recording, smoothed and opened about half as far. Only the frames with speech were rendered again.

## New voices for Holmes, Watson and Lestrade (27 December 2026)

The owner found the three too alike: all were Kokoro voices at nearly the same pitch. They chose the ElevenLabs voice AK for Holmes, 12 per cent faster, a thinner and higher Lestrade, and a lower Watson (both Kokoro).

- Harlow keeps AK too, by the owner's choice. The two never speak in one scene, but Harlow's letter is read soon after Holmes speaks in the true ending: the place to listen to if players mix them up.
- The owner asked that the opening not be rendered again, so its new voices were fitted to the mouths as drawn. In Holmes's shortest lines his mouth moves a little longer than his voice.
- The README is now all in English and starts with how to play.

## A playback bar (27 December 2026)

The owner asked for a progress bar under the opening and the endings, so that players can pause or go forward. Both have play and pause, ten seconds back or on, and a line to drag. In the endings a jump lands at the start of the nearest line before the place, so that no sentence begins in the middle. The drawn film that replaces the video when it cannot play still has only Skip.

## Decisions made by Claude, open to change

- Plain HTML, CSS and JavaScript with no build step, so the game opens by double-clicking `index.html`.
- All art is SVG drawn in code, and all sound is generated. Music plays only in the film and the replay.
- Holmes and Watson follow the 1890s stories, not a film or TV version.
- The accusation says how many answers are wrong, never which ones.
- Hints and wrong moves only affect the rating at the end.

## State at handover

- The automatic playthrough passes, including the film, the replay and a phone-width check.
- Checked only in headless Chromium. Not yet tried in Safari or Firefox, on a real phone, or by a person listening to the sound, the music or the voices.
- Difficulty and pacing have not been judged by a player. The owner had not yet given feedback on them.
- Public repository: https://github.com/zhd96/the-obliging-witness, played online through GitHub Pages.
- An online copy exists as a private Claude artifact: https://claude.ai/artifact/QVDkkpXknGhM59Bb1Aev61. It does not follow this repo.

## Ideas offered but not requested

- Front and back views for walking down and up (figures are side view only now)
- A second case
- Music while searching the rooms
- A time limit
