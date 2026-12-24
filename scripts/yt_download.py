"""What every yt-dlp downloader here has in common, in one place.

Needs yt-dlp[default] and deno: YouTube hands out a JavaScript challenge, and without the
solver package downloads fail at random with 403 (_learnings/2026-12-24-1340_yt-dlp-needs-its-challenge-solver-package.md).
"""
from __future__ import annotations

import logging

# Not the whole sentence: YouTube also sends it with a curly apostrophe (you\u2019re not a bot),
# and then a run would not stop.
BOT_CHECK = "not a bot"
AGE_GATE = "confirm your age"
BOT_DETECTION_MARKERS = (BOT_CHECK, AGE_GATE)


def options(log: logging.Logger, **extra) -> dict:
    """yt-dlp options shared by all: resumable, quiet, but with warnings in our own log.

    `no_warnings` is left out on purpose. It hid the missing challenge solver for weeks."""
    return {"restrictfilenames": True, "quiet": True, "noprogress": True, "logger": log,
            "retries": 2, "fragment_retries": 2, "continuedl": True, **extra}


def error_line(e: Exception) -> str:
    """First line of a DownloadError. A messageless one has no lines at all."""
    return (str(e).splitlines() or [""])[0][:300]
