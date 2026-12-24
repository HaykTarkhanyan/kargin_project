# Handoff

Pick-up note for the next session, overwritten at the end of each one. The history is in
`_work_sessions/`. Last written 2026-12-24 (`_work_sessions/2026-12-24-1256_review-and-fixes.toml`).

## State

- **Archive:** 714 videos of 690 recordings (24 are second uploads), all still playable on YouTube.
  Rows 703-714 were added on 2026-12-24 (DECISIONS #26).
- **Growing it (plan: `docs/superpowers/plans/2026-11-03-extend-archive.md`):** candidates are found,
  matched, saved and waiting for the owner's triage. After it: `add_sketch_rows.py`, then
  `ingest_new.py` does the rest (DECISIONS #28).
- **Site:** live at karginhaghordum.am, deployed from `main`. Since 2026-12-24: fan names, lines
  that play from their second, topics, a search that lives in the address (DECISIONS #25).
- **Bot:** the running one is the old version. The code is ahead of it (`scripts/deploy_bot.py`).
- **What to do next:** `docs/2026-12-24-review-and-todo.md`, with ids (D = database, C = code, U = UI).

## Waiting on the owner

1. **Triage (D1):** `uv run --group review python scripts/non_essential/triage_ui.py`, then
   http://127.0.0.1:5056. First the 23 longer copies of sketches we have (19 with a guess), then 278
   new ones (32 with a guess), then 30 spot checks of the engine, which can be skipped. Videos play from this laptop. If weeks have passed, first run `fetch_candidate_status.py` and
   `match_candidates.py`: fan uploads disappear.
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
