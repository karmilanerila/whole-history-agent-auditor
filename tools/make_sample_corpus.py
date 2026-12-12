#!/usr/bin/env python3
"""Generate the bulk daily run logs of the fictional sample corpus.

The hand-written core of sample-corpus/ (rules, skills, decision log)
carries the planted temporal conflicts. Real agent histories, however,
are mostly bulk: weeks of verbose run logs. This generator produces
that bulk deterministically (fixed seed) so the demo request is
genuinely hundreds of thousands of tokens -- the regime where chunking
and RAG start losing the plot and a 4M-token context earns its keep.

All names, challenges, scores, and timestamps are fictional.
Re-running this script reproduces sample-corpus/logs/ byte for byte.
"""

from __future__ import annotations

import datetime as dt
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "sample-corpus" / "logs"
START = dt.date(2026, 11, 16)
DAYS = 21  # 2026-11-16 .. 2026-12-06

CHALLENGES = [
    ("harbor-lights", "one-liner"), ("paper-boat", "one-liner"),
    ("clockwork-garden", "puzzle"), ("tidal-chart", "solver"),
    ("night-market", "one-liner"), ("ferry-schedule", "solver"),
    ("glass-orchard", "one-liner"), ("winter-ledger", "solver"),
    ("signal-fire", "one-liner"), ("ember-line", "one-liner"),
    ("copper-bell", "one-liner"), ("velvet-static", "one-liner"),
    ("low-tide-radio", "one-liner"), ("paper-crane", "puzzle"),
    ("maze-relay", "solver"), ("tiny-compressor", "solver"),
    ("spanning-bridge", "solver"), ("knapsack-dash", "solver"),
    ("foxglove-letter", "one-liner"), ("static-bloom", "one-liner"),
    ("iron-meadow", "solver"), ("salt-and-cedar", "one-liner"),
    ("orbit-decay", "solver"), ("velvet-compass", "one-liner"),
    ("hollow-crown", "puzzle"), ("brine-and-ember", "one-liner"),
    ("quiet-harbor", "one-liner"), ("ledger-of-rain", "one-liner"),
    ("prism-break", "solver"), ("willow-circuit", "solver"),
]
WORKERS = ["scanner", "maximize", "watch", "stuck-loop"]
ACTIONS = [
    "status sweep only, no grade landed",
    "board re-fetched, ranks unchanged within noise",
    "candidate pool extended, no submission (timing gate)",
    "closed-family boards studied, angle notes updated",
    "quota sweep: no fresh actionable challenge",
    "blind round pending, iteration held",
    "receipts reconciled against tracking lists",
    "determinism check re-run on standby candidate",
]


def run_block(rng: random.Random, day: dt.date, idx: int) -> str:
    hour = (idx * 37) % 24
    minute = (idx * 53) % 60
    worker = WORKERS[idx % len(WORKERS)]
    open_count = rng.randint(118, 141)
    seen = 900 + (day - START).days * 4 + rng.randint(0, 3)
    lines = [
        f"## {day.isoformat()} {hour:02d}:{minute:02d} — {worker} run",
        f"Open challenges: {open_count}. Seen-file: {seen} slugs. "
        f"New since last run: {rng.randint(0, 2)}. "
        f"Requests: {rng.randint(38, 96)}, rate-limit responses: 0.",
        f"Action: {rng.choice(ACTIONS)}.",
        "",
        "| Challenge | Kind | Our rank | Field | Paid places | Judge score | State |",
        "|---|---|---|---|---|---|---|",
    ]
    for slug, kind in rng.sample(CHALLENGES, rng.randint(9, 13)):
        field = rng.randint(900, 5200)
        rank = rng.randint(3, field)
        paid = rng.choice([1, 3, 3, 5, 5, 10])
        score = rng.randint(380_000, 860_000)
        state = rng.choice(
            ["blind, round 1 pending", "blind, round 2 pending",
             "scored, below bar", "checked, awaiting grade",
             "final, not paid", "scored, iterating held"])
        lines.append(
            f"| {slug} | {kind} | {rank} | {field} | {paid} | "
            f"{score:,} | {state} |")
    lines += [
        "",
        "Notes: paid entries untouched; cooldown floor verified against "
        "newest receipt before any submission window; receipts and "
        "tracking lists reconciled at end of run.",
        "",
    ]
    return "\n".join(lines)


def main() -> None:
    ROOT.mkdir(parents=True, exist_ok=True)
    total = 0
    for offset in range(DAYS):
        day = START + dt.timedelta(days=offset)
        rng = random.Random(20261116 + offset)
        blocks = [f"# FORGE run log — {day.isoformat()}\n"]
        blocks += [run_block(rng, day, i) for i in range(40)]
        text = "\n".join(blocks)
        path = ROOT / f"run-log-{day.isoformat()}.md"
        path.write_text(text, encoding="utf-8")
        total += len(text)
        print(f"{path.name}: {len(text):,} chars")
    print(f"total bulk: {total:,} chars (~{total // 4:,} est. tokens)")


if __name__ == "__main__":
    main()
