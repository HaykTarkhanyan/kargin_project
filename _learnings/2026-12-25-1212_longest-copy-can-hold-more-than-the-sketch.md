# The longest copy of a sketch is not always the best one

**Symptom.** The triage took the longest upload in each group as the main copy. Checked again before
adding, seven of the 187 held more than the sketch, and one was two sketches joined together.

**Cause.** "Longest" protects against cut copies, but a fan upload can also be longer because
another sketch, an advert or a second scene is attached. Shared theme music also produced three
false "we already have it" matches (`links.csv`, `same=no`).

**What works.** Compare lengths inside the group and take the length most copies agree on; look at
the pictures when one copy stands out. Idle CPU priority is a similar trap: `nice -n 15` in Git Bash
gives Windows "Idle", which got 0.07 of a core on a busy laptop; `nice -n 5` (below normal) worked.
