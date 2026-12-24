# Bare `yt-dlp` misses the JS-challenge solver: random 403s and "not available"

**Symptom.** Downloads failed at random: `HTTP Error 403: Forbidden`, "Requested format is
not available", and in November two public videos that were "not available" on all four
attempts. The same video could work with one install of yt-dlp and fail with another.

**Cause.** YouTube makes the client solve a JavaScript challenge. yt-dlp needs deno AND the
solver scripts, which are a separate package, `yt-dlp-ejs`, pulled in by the `[default]`
extra. The project pinned plain `yt-dlp`. yt-dlp says so ("n challenge solving failed ...
Ensure you have a supported JavaScript runtime and challenge solver script distribution
installed"), but every downloader here ran with `no_warnings: True`, so nobody saw it.

**Evidence (2026-12-24).** `2RB5VkAzeKE`: plain 2026.12.12 failed twice, `yt-dlp[default]`
2026.12.12 downloaded it at once. With the extra installed, November's two "unavailable"
videos (`2jr-BeWAfXc`, `L_YyghytxU0`) resolve too.

**Consequences.** `pyproject.toml` now pins `yt-dlp[default]`. `screen_audio.py` and
`backup_candidates.py` pass yt-dlp's warnings to our log. The 10 `transient_http_403` rows in
`candidates_failures.csv` were probably this as well.
