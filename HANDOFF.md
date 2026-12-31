# Handoff

Pick-up note for the next session, overwritten at the end of each one. The history is in
`_work_sessions/`. Last written 2026-12-31 (`_work_sessions/2026-12-24-1256_review-and-fixes.toml`).

## State

- **Archive:** 902 videos of 878 recordings: 718 Haghordum, 152 Kaset, 8 Multer. 188 come from fan
  channels (rows 715-902, DECISIONS #30); those uploads can disappear, so our copies matter.
- **Growing it (plan: `docs/superpowers/plans/2026-11-03-extend-archive.md`):** candidates are found,
  matched, saved, triaged and added (DECISIONS #28-#30). To look for more: `scout_channels.py`.
- **Site:** live at karginhaghordum.am, deployed from `main`. Since 2026-12-24: fan names, lines
  that play from their second, topics, a search that lives in the address (DECISIONS #25).
- **Bot:** the running one is the old version. The code is ahead of it (`scripts/deploy_bot.py`).
- **What to do next:** `docs/2026-12-24-review-and-todo.md`, with ids (D = database, C = code, U = UI).

## Waiting on the owner

1. **Parked by the owner on 2026-12-31: times for 171 older sketches (Q40).** YouTube never captioned
   batches 24, 26, 27, 29, 30, 31, 33, 34 and 35 (nor the long 15, 18, 19, 20, 21, 23 with the same
   sketches). All other batches are on the site. These sketches keep their typed text; only the times
   are missing. Ways on, the owner picks: A) test a forced aligner on Colab, free: it finds when the
   typed lines are said, no transcript needed; Armenian support not confirmed, so test it first on sketches
   whose times we have. B) upload the nine again as 18 shorter videos; halving rescued 3 of 12.
   C) Gemini, about $1.30 (check the price). Look once more first: `fetch_batch_captions.py`.
   **E) OhanASR-v1-mini, tested on 31 December and as good as YouTube here** (64% of the lines timed against
   65%, 97% within 2 s, `experiments/2026-12-31_ohan_line_times/`). Free, about 4.5 h on Colab. Waits for his yes.
   **The hand-typed text wins** (the owner, 2026-12-27): whatever the way, it only adds times and what
   nobody typed. `kargin_eng.csv` stays unchanged and
   `test_the_typed_dialogue_reaches_the_site_untouched` passes.
2. **Eight videos with a second scene** (`data/candidates/decisions.csv`, shape `compilation`): the
   part we don't have could become sketches of its own (plan Phase C).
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
- `web/public/google099b7b684e9be28d.html` proves to Google Search Console that the site is ours
  (Aik's Google account, 2026-12-31). It must stay. How it works: global skill `site-launch-seo`.
- Learnings: `_learnings/`, one file per lesson. Decisions: `DECISIONS.md`.
