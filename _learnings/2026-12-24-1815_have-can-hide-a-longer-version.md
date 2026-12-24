# "We already have it" can hide a longer version

**Symptom** Two fan uploads matched an archive sketch strongly, but only from second 64 and 75 on.
The first minute is something the archive doesn't have. The verdict `have` dropped both.

**Cause** `have` answered "is this sketch in the archive?", not "is everything in this upload in
the archive?". The 90 s screening clip can't tell: it only sees the start.

**Consequences** `match_candidates.py` writes `extra_sec` when an upload runs 40 s or more past the
archive's copy (speed corrected): 27 uploads of 23 sketches, up to 196 s. They get saved
(`backup_candidates.py`) and come first in the triage as `longer`. Some extras are only the
duo's opening chat; a person has to look.
