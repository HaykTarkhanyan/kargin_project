# Handoff

Pick-up note for the next session, overwritten at the end of each one. The history is in
`_work_sessions/`. Last written 2026-12-24 (`_work_sessions/2026-12-24-1256_review-and-fixes.toml`).

## State

- **Archive:** 714 videos of 690 recordings (24 are second uploads), all still playable on YouTube.
  Rows 703-714 were added on 2026-12-24 (DECISIONS #26).
- **Growing it (plan: `docs/superpowers/plans/2026-11-03-extend-archive.md`):** candidates are found,
  matched, saved and triaged (DECISIONS #28, #29). 187 are ready to be added.
- **Site:** live at karginhaghordum.am, deployed from `main`. Since 2026-12-24: fan names, lines
  that play from their second, topics, a search that lives in the address (DECISIONS #25).
- **Bot:** the running one is the old version. The code is ahead of it (`scripts/deploy_bot.py`).
- **What to do next:** `docs/2026-12-24-review-and-todo.md`, with ids (D = database, C = code, U = UI).

## Waiting on the owner

1. **D3, queued for 25 December (Aik: "queue this for tomorrow"): add the 187 sketches** the triage
   found (151 Kaset, 36 Haghordum; DECISIONS #29). Free steps only. In this order:
   1. `add_sketch_rows.py` with the `canonical_video_id` of every decision that is `one_sketch`, in
      scope and not already in the archive, once per series; then the YouTube metadata.
   2. Names from the fan titles (Ando Arakelian's first), Kaset number kept; check for clashes.
   3. Build, test, deploy: the pages play from YouTube, so they can go online before any media step.
   4. Reuse `data/candidates/video/`: 173 of the 187 are saved there. `download_audio.py` and
      `download_video.py` don't know that yet; a small step has to copy them over and take the audio
      out of them. Only 14 need a download.
   5. In the background afterwards: contact sheets, captions (~45 min), audio index, music (~3 h,
      the service refuses faster requests).
   Not without a yes: Gemini transcripts, titles and topics (~$2.80).
   To overrule a triage decision: `uv run --group review python scripts/non_essential/triage_ui.py`.
2. **D6, yes or no:** Gemini transcripts with times for the ~460 sketches without them, about $3.50.
   Checked on one sketch with known captions: nearly the same words, times off by about 1 s.
3. **From September:** the Armenian names and descriptions in `data/collections.csv` and the 80
   collection memberships are drafts that nobody has reviewed.
4. **`domain-dialog.md`** is a leftover Playwright dump. Delete it if you agree.

## Gotchas

- A push to `main` deploys the site. Docs-only commits can use `[skip ci]`. Never push twice
  during a deploy.
- `data/candidates/video/` can't be downloaded again once an upload is gone. Never delete a file there
  before its sketch is in the archive or rejected.
- Environment: `uv sync --python 3.11 --group review --group firebase --group match`.
- Low RAM looks like broken tests: free ~2.5 GB before `npm test` or `npm run build`.
- Learnings: `_learnings/`, one file per lesson. Decisions: `DECISIONS.md`.
