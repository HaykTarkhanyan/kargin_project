# Splitting a file name on "_" loses video ids that contain "_"

**Symptom.** 52 files in `data/transcripts/` had `video_id: null`, 11 of them Armenian. Nothing
failed: the site build skipped them, and ten older sketches had no timed lines for months.

**Cause.** `convert_transcripts.py` took the text after the last `_`. YouTube ids may contain `_`
(`nT_GlxMoTvQ`), so the piece was too short and the id became `None` without an error. The fetch
script had the opposite slip: it took the first 11 characters before a dot, and the title
`..._Hoviv_Hovik.flv_v5qwmwKnYRM` has a dot of its own, so it wrote "no captions" next to captions.

**Fix.** Take the last 11 characters before the final suffixes, anchored to the end of the name.
`tests/test_transcript_ids.py` also checks that every transcript belongs to a row in the CSV; that
check would have caught it on day one.

**Found by** two counts that did not agree. The first count of the day was wrong for the same reason.
