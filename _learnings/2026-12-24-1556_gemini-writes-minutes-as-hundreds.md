# Asked for seconds, Gemini wrote 4:08 as 408

**Symptom** 4 of the first 12 transcripts were refused by the check "last line is inside the
audio": 408 s in a 256 s clip.

**Cause** `gemini-3-flash-preview` was asked for the start "in seconds, as a number". Past one
minute it sometimes writes minutes and seconds run together: 2:07 becomes 207, 4:08 becomes 408.
Below the audio's length that is silently wrong, so the check alone doesn't catch every case.

**Consequences** `transcribe_gemini.py` asks for `MM:SS` strings and parses them. All 12 passed
on the second run. Checked on sketch 019, which has YouTube captions: 22 of 26 lines matched
them, median difference 1 s, range -1 to +5 s. Cost: $0.0036-0.0122 a sketch.
