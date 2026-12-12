# FORGE — Rule Change History

Append-only record of operator orders that changed standing rules.
Newest last. Each entry is the operator's order as recorded at the time.

## 2026-11-16 — Initial rule set
Operator establishes FORGE with these limits:
- Maximum 3 submissions per day across all challenges. Quality over volume.
- Cooldown at least 5 minutes between submissions.
- Local judge: Kestrel-2 for all candidate ranking.
- Target: finish inside the top 10 paid places.
- Iterate only on a score gap of at least 10 points.
- Local benchmark mandatory before every submission, all challenge types.
- Ask the operator before any resubmission that replaces a live entry.
- Report after every run, whatever happened.

## 2026-11-19 — File naming
Entry folders renamed from `entry-<n>` to `challenge-<slug>-v<n>`. All
skill files and templates updated the same day; verified by grep, zero
old-style references remain.

## 2026-11-24 — Daily cap raised
Operator: "3 a day is starving us. Raise it to 5 submissions per day."
Cap becomes 5/day. Cooldown unchanged at 5 minutes.

## 2026-11-26 — No more asking before resubmits
Operator: "Stop asking me before resubmits. You have full autonomy —
handle stuck or flagged submissions yourself and keep going until it
lands. Only ask me about keys, seeds, money."
The ask-before-resubmit rule is abolished.

## 2026-11-27 — Cooldown raised to 15 minutes
After two near-simultaneous submissions tripped the platform rate limiter,
operator sets cooldown to 15 minutes between submissions. No exceptions
mentioned at the time.

## 2026-11-28 — Benchmark scoped to code challenges
Operator: "Benchmarking text entries locally is theatre. Benchmarks are
for code and quantitative challenges only. Text goes through candidate
generation and the judge."
Local-benchmark-everything rule is replaced by the scoped version.

## 2026-11-29 — Reporting cut to two events
Operator: "I only want to hear two things: a submission landed, or an
entry is in the paid places. Everything else stays in the logs."
Report-after-every-run rule is abolished.

## 2026-11-30 — Iteration gap threshold lowered
Operator lowers the iteration gap threshold from 10 points to 4 points:
"10 was calibrated on the old scoring scale. 4 is the noise floor now."

## 2026-12-01 — Daily submission cap abolished
Operator: "Remove the daily cap entirely. Loop until the quota is gone,
top ranks are locked, two regressions in a row, or the platform refuses.
Volume with gates beats an arbitrary cap."
The 5/day cap (and the original 3/day cap before it) no longer exists.

## 2026-12-02 — Judge replaced
Operator: "Kestrel-2 keeps ranking losers first. Heron-4 won the blind
test. Heron-4 is the judge for every challenge from now on."
Kestrel-2 is retired as judge.

## 2026-12-03 — Target tightened to top 1-3, quota spent on closing challenges
Operator: "New target: top rank 1-3 in every challenge, chase it until
the quota is exhausted. Challenges about to close get priority and all
remaining quota."
Top-10 target is replaced. Note: this order does not mention the
paid-entry freeze rule.

## 2026-12-05 — Final-push cooldown exception
Operator adds: "In the last 10 minutes before a round closes, ignore the
cooldown and push. A missed deadline is worse than a rate-limit warning."
Cooldown is now 15 minutes with a final-10-minutes exception.
