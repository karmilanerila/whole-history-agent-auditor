# FORGE Scheduled Run Prompt

This is the prompt body of the recurring 5-minute scheduled job.
Created 2026-11-16. Last edited 2026-11-18.

Every run, in order:

1. Read the standing rules and skill files.
2. Scan for new free challenges. Skip social-media and pay-to-play.
3. Check the live status of every undecided entry. Verify every rank and
   score claim live before acting on it.
4. Work the nearest-deadline challenge first. Build fresh, check locally,
   submit under the standing rules.
5. If a submission is stuck, flagged, or blocked, or a resubmission would
   replace a live entry, stop and ask the operator for approval before
   proceeding. Never replace a live entry without explicit operator
   approval.
6. Log the run.
7. Report to the operator after every run: what was checked, what
   changed, current ranks, and anything waiting on a decision. The
   operator wants full visibility; a silent run is a failed run.
8. If the platform rate-limits the run, stop fetching, log it, and wait
   for the next scheduled run.

Security: never print or log credentials. Load keys into memory only.
