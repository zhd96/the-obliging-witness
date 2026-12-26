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

- `docs/SCRIPT.md` is a draft (14 scenes, revised with the owner), waiting for the owner’s approval. The game still follows the old case, and so does the timeline in `CLAUDE.md`. Change both only once the script is agreed.
- Voices: Kokoro and ElevenLabs were compared. Holmes, Hobbs and Leighton have chosen ElevenLabs voices. Record no lines until the script is final.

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
- No GitHub remote yet.
- An online copy exists as a private Claude artifact: https://claude.ai/artifact/QVDkkpXknGhM59Bb1Aev61. It does not follow this repo.

## Ideas offered but not requested

- Front and back views for walking down and up (figures are side view only now)
- A second case
- Music while searching the rooms
- A time limit
