# Fan uploads vanish a whole channel at a time

**Measured.** Of 1,936 candidate and pool videos that were up on 3 Nov 2026, 258 were gone on
24 Dec (13% in 51 days). It is not a steady trickle: 223 of them were the entire Kargin Club
channel, 23 of 26 were one other channel (Մարկ), and all the rest together lost 12.
All 702 archive videos (KarginTV) were still public, embeddable and unblocked.

**What it cost.** 92 of the 418 `new` clusters lost their last copy before anyone triaged
them. We hold 90 s of audio for each, nothing else.

**Consequences.**
- Save a candidate when it is found, not after it is approved: `backup_candidates.py`.
- Refresh `fetch_candidate_status.py` right before a triage session; the queue leaves out
  clusters with nothing to play.
- For the site, prefer an official or long-lived upload, and keep the alternates: a sketch
  that lives on one fan channel can disappear overnight (plan step B20, Q16).
