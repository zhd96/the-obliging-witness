# The recorded voices

Each spoken line is `voice/<who>/<id>.mp3`. The id is `lineId()` in `js/voice.js`: a hash of the speaker and the line's letters and digits. `js/lines.js` lists what exists; `python tools/lines.py` writes it again.

| Who | Made with | Voice | Treatment |
| --- | --- | --- | --- |
| Watson, narration, hints | Kokoro | `watson`, version A | |
| Holmes | Kokoro | `holmes`, version B | |
| Lestrade, Julian, constable | Kokoro | `lestrade`, `julian`, `constable` | |
| Hobbs | ElevenLabs v4 | Grizzled Man - Raspy, Natural Narrator | two semitones lower, a little slower |
| Quill | ElevenLabs v4 | Grant - Deep British Male Narrator | two semitones lower, a little slower |
| Leighton | ElevenLabs v4 | Contemplative Joe | three semitones lower, a little faster |
| Harlow | ElevenLabs v4 | AK - British Posh Well-Spoken Old Man | |
| Clara | ElevenLabs v4 | Grace - 25-35 Year Old British Female | |

Kokoro is free and runs on the owner's computer; its recipes are in `cast.py` in the owner's `kokoro-tts` folder, outside this repository. ElevenLabs costs credits: one per character, so send only the new lines. The free plan allows no commercial use and asks for credit, which the cover page and README give. Finished files are 64 kbit/s mono, all brought to the same loudness.
