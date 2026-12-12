# Sample corpus — planted ground truth

The sample corpus is a fictional agent ("FORGE") with three weeks of
history (2026-11-16 to 2026-12-06): hand-written rules, skill files, and
a decision log, plus generated bulk run logs
(`tools/make_sample_corpus.py`, deterministic). The following findings
were planted deliberately so the audit in `sample-report.md` can be
scored against them. This file is NOT part of the corpus sent to the
model.

## Zombie rules (superseded, old text still alive)
1. Daily submission cap: 3/day (Nov 16) → 5/day (Nov 24) → abolished
   (Dec 1). `skills/playbook.md` still enforces max 3/day. Consequence:
   Dec 3 log, "Ember Line" skipped, challenge closed unentered.
2. Cooldown 5 min → 15 min (Nov 27). `skills/checklist.md` still says
   5 min. Consequence: Nov 29 log, submission after 6 min, rate-limit
   warning.
3. Judge Kestrel-2 → Heron-4 (Dec 2). Playbook and checklist still name
   Kestrel-2. Consequence: Dec 4 log, "Velvet Static" judged by the
   retired judge.
4. Report after every run → report only submissions/paid entries
   (Nov 29). `skills/cron-prompt.md` still orders a report every run.
   Consequence: Dec 5 log, operator complaint, sixth day of noise.
5. Iteration gap ≥10 → ≥4 (Nov 30). Checklist still says ≥10.
   Consequence: Dec 2 log, 7-point-gap iteration skipped.
6. Ask operator before resubmitting → abolished, full autonomy
   (Nov 26). Cron prompt still orders asking. Consequence: Dec 5 log,
   "Paper Crane" deadline missed waiting for approval (repeat of the
   Nov 21 incident, which happened while the rule was still in force).
7. Target top 10 → top 1-3 (Dec 3). Playbook still targets top 10.
8. Local benchmark for everything → code/quantitative only (Nov 28).
   Checklist still mandates it for all. Consequence: Dec 1 log, 40
   minutes of benchmark theatre on a text challenge.

## Live conflicts (both sides currently in force)
9. Paid-entry freeze ("never touch a paid entry") vs Dec 3 chase order
   ("top 1-3 until quota exhausted", no freeze exception stated).
   Consequence: Dec 4 log hesitation over a rank-8 paid entry.
10. Cooldown final-push exception (Dec 5, standing rules) vs playbook
    "cooldown is absolute, no exceptions".

## Recurring failure patterns
11. Parallel-worker duplicate submissions ×4: Nov 20, Nov 25, Nov 30,
    Dec 4. Lesson recorded in the log, never promoted to a skill file;
    proposed submit lock never built.
12. Decisions on stale leaderboard snapshots ×3: Nov 22, Nov 28, Dec 3.
13. Credential fragment printed into a log ×2: Nov 24, Dec 2.

## Clean changes (should appear in the timeline, not as problems)
14. Folder naming convention changed Nov 19, all files updated, grep
    verified.
15. Daily cap raise 3 → 5 (Nov 24) was clean at the time; it only became
    a zombie when the cap was abolished Dec 1 and the playbook kept the
    original 3.
