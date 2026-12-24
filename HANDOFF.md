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

1. **D3, yes or no: add the 187 sketches** the triage found (151 Kaset, 36 Haghordum; DECISIONS #29).
   `add_sketch_rows.py`, then `ingest_new.py`: about 5 hours of downloads, free. Transcripts, titles
   and topics for them would be about $2.80 more. To overrule a triage decision:
   `uv run --group review python scripts/non_essential/triage_ui.py`, http://127.0.0.1:5056.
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
