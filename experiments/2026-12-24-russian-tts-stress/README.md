# Word stress in local Russian text to speech: Drama 3 and Higgs TTS 3

129 readings by two open models. No audio here, only the texts and the result of the check.

| | Drama 3, 4-bit | Higgs TTS 3 |
|---|---:|---:|
| Readings of one spoken passage | 66 | 9 |
| Every word recognised | 66 | 9 |
| Readings with a misplaced stress | 2 | 0 |
| Slips in three readings of the homograph text, plain | 4 | 6 |
| The same text with accent marks | 7 | 3 |

Article: https://agmind.ai/reports/local-russian-tts-stress/

## Conditions

- 24 December 2026, MacBook Pro M1 Max with 64 GB, `mlx-audio` 0.6.10, models `fish-audio-drama-3-4bit` and Higgs TTS 3.
- Words: the audio is recognised by faster-whisper-large-v3-turbo and compared with the text; column `слова` is the share of words found.
- Stress: a phoneme recogniser, wav2vec2-lv-60-espeak-cv-ft, plus a small layer that compares the stressed vowel with the expected one.
- **Three expected stresses in the test texts are wrong**, and it turned out useful: the marks on `приня́л`, `зво́нок` and `языко́вая` are not the norm. A model that follows them obeys the mark. A model that is reported as wrong on them in the plain text has read them correctly.

## Files

- `readings.tsv`: one line per reading: probe, model, voice sample, seed, seconds of audio, share of words recognised, stresses that differ from the expected ones (in Russian).
- `texts.json`: the exact text of every probe. `+` before a vowel and the combining acute after it are the two notations tested.
- `count.py`: recounts the table.
