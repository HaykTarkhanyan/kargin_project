# Can OhanASR-v1-mini give the typed lines their times?

31 December 2026. Question Q40: YouTube never captioned 171 older sketches (7.8 h), so their typed lines
have no times. [OhanASR-v1-mini](https://huggingface.co/Metric-AI/OhanASR-v1-mini) returns every word
with its start and end. The typed lines are then matched to the words with `kargin_build/timing.py`,
the same way as with YouTube's captions.

**Test.** 10 random older sketches (seed 509, 22 minutes) that already have times from YouTube.

| | YouTube | Ohan | Either |
|---|---|---|---|
| Typed lines with a time, of 158 | 103 (65%) | 101 (64%) | 115 (73%) |

On the 89 lines both could place: median difference 0 s, 85% within 1 s, 97% within 2 s, largest 4 s.
Lines matched against the wrong sketch (a check for chance hits): 0.

**Limits.** The sketches had to have at least 6 lines timed by YouTube, which favours YouTube. Times are
compared with YouTube's, not with a human's. Site times are whole seconds.

**Speed.** 12 minutes for 22 minutes of sound on a free Colab CPU machine (2 cores, 1.8x real time), so
about 4.5 hours for the 171.

**Files.** `pick.py` chooses and packs the clips, `run_ohan.py` runs on Colab (engine and model pinned by
SHA-256), `tinyasr.mjs` is a copy from the notes repo's armenian-transcribe skill, `compare.py` makes
`compare.json`, `words.zip` holds the raw words. Rerun: `python compare.py <this folder>` from the repo root.
