# YouTube captions some uploads within minutes and others never

**Symptom.** Of 29 black batch videos with identical settings (unlisted, Armenian, fully processed),
14 got captions and 15 never did. Most of the 14 came within 40 minutes, batch 08 after 4.5 hours.
Nothing came between 28 December, 11:36, and 2026-12-31.

| Upload | Captioned |
|---|---|
| 07-12, about 1.8 h each | 6 of 6 |
| 13-23, about 1.8 h each | 5 of 11 |
| 24-35, halves of the six that failed | 3 of 12 |

**Tried without effect.** Opening the subtitle editor in Studio (11 hours). Switching the video language
away and back (1 hour). Waiting (3 days).

**Not the cause, as far as measured.** Loudness, share of Russian, typed words per minute, length and
silence in the first two minutes look the same in both groups.

**Not known.** Whether YouTube limits a channel per day, or something in the sound makes it give up.
Every failed long video has at least one failed half, which fits the second but doesn't prove it.

**When checking.** `yt-dlp` can answer "confirm you're not a bot" for some videos and work for others in
the same run. Check a video that is known to have captions before believing "none".
