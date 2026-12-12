# FORGE Pre-Submit Checklist

Skill file, read before every submission. Written 2026-11-17.
Last edited 2026-11-21 (added the determinism check).

Run every box. One unchecked box means do not submit.

- [ ] Challenge rules read end to end; scoring metric locked.
- [ ] Paid ranks of closed same-family challenges studied.
- [ ] At least 15 candidates generated; strongest selected by the judge,
      Kestrel-2.
- [ ] Local benchmark run and recorded for this entry. Mandatory for
      every submission, all challenge types, no exceptions: if it cannot
      be benchmarked locally, it cannot be submitted.
- [ ] Benchmark beats the previous best version (for iterations).
- [ ] Iteration gap is at least 10 points on the score component being
      attacked. Below 10 points is judge noise; do not iterate.
- [ ] Determinism check: run the entry twice, identical output both times.
- [ ] Audit: no dynamic code execution, no shelling out, no network calls
      outside the challenge specification, clean terminology throughout.
- [ ] Cooldown respected: at least 5 minutes since the previous
      submission, verified against the newest receipt.
- [ ] Receipt saved, both tracking lists updated, run logged.
- [ ] If the current live entry is in the paid places, stop: paid entries
      are frozen and this checklist does not authorise replacing one.
