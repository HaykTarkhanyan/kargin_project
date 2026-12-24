# Hiding a duplicate also hides everything only it said

**Symptom** After second uploads were left out of the results, searching the exact title
"Kargin Haghordum sketch 107" found nothing, and three names existed in no result at all.

**Cause** The two uploads were curated separately. 10 of 24 pairs list different actors, 7 have
a real location only on the hidden one, and titles always differ. Filtering the hidden row out
of the search drops its evidence, not only its card.

**Consequences** `mark_duplicates` merges actors, languages, location and missing text into the
listed upload, and puts the other's differing words into `otherUploads` (searched, not shown).
Counts (statistics, songs, changelog) come from the listed uploads only, or they disagree with
the pages they link to. Found by Codex, not by our tests: they only checked that the hidden
rows were gone.
