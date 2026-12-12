# Whole-History Agent Auditor

**Your agent is not disobeying you. It is obeying a rule you abolished
three weeks ago — because the old text still lives in a file it reads
every run.**

Whole-History Agent Auditor feeds an autonomous agent's *entire* working
history — standing rules, skill/playbook files, decision logs, run logs,
results — into SubQ Savant in **one request**, using its 4M-token
context window, and gets back a forensic audit:

1. **Live rule conflicts** — instructions currently in force that
   disagree with each other.
2. **Zombie rules** — rules that were superseded or abolished, whose old
   text still sits in a skill file, checklist, or scheduled prompt the
   agent actually reads — plus the log incidents where the zombie rule
   changed behaviour (missed deadlines, skipped submissions, wrong
   judge, report spam).
3. **Recurring failure patterns** — the same incident happening again
   and again across weeks of logs, counted and dated.
4. **A rule-change timeline** — how the rule set really evolved, and
   which changes left stale copies behind.
5. **Prioritised fixes** — which file to edit, what to change, why.

Every finding cites evidence: file, date, and a short quote.

## Why this needs a 4M-token context

The contradictions are **temporal**. A December order cancels a November
rule; the November text survives in a playbook. To catch that, a model
must hold the *whole* timeline at once: the original rule, the order
that killed it, every file still carrying the corpse, and the log line
where the corpse moved.

- **RAG** retrieves passages similar to a query. "What is the submission
  cap?" retrieves the cap — both versions, maybe — but not the
  abolition order, the playbook that never got updated, and the Dec 3
  log where the agent skipped a closing challenge because of a cap that
  no longer existed. Similarity is not supersession.
- **Chunking** summarises each week separately. The conflict lives
  *between* the chunks; each chunk looks internally consistent.
- **Small-context models** force you to pre-select what to show them —
  but you don't know which three-week-old file is the problem. That's
  the thing you're auditing for.

With Savant, the selection problem disappears: send everything, once.
The demo in this repo sends **27 files, 1.14M characters, 374,868
prompt tokens** (API-reported) in a single request — and that is a
*small* agent history. A real one (months of logs, dozens of skill
files) is exactly the regime the 4M window exists for.

## Quick start

```bash
export SUBQ_API_KEY=...        # from https://console.subq.ai
python3 auditor.py sample-corpus/ --out examples/sample-report.md
```

Size a request without calling the API:

```bash
python3 auditor.py sample-corpus/ --dry-run
# corpus      : sample-corpus (27 files, 2026-11-16 to 2026-12-06)
# request size: 1,142,342 chars, ~285,585 tokens estimated
# model       : subq-savant-1.4 (single request, no chunking, no RAG)
```

Point it at your own agent:

```bash
python3 auditor.py ~/.my-agent/history/ --out audit-2026-12.md
```

It reads `.md`, `.txt`, `.log`, `.json`, `.yaml` files recursively,
dates each file from its filename or first dated line, sorts them into
a timeline, wraps each in a `FILE / DATE` marker, and sends the lot as
one message. Python 3.9+ standard library only — no dependencies.

Options: `--model` (default `subq-savant-1.4`), `--max-tokens` for the
report length, `--timeout` for slow giant-context calls.

> Note: the SubQ API requires `temperature` to be exactly 1; the CLI
> sets that for you.

## The demo

`sample-corpus/` is a fictional agent, FORGE, with three weeks of
history: hand-written rules, skill files, and a decision log, plus
generated bulk run logs (`tools/make_sample_corpus.py`, deterministic —
re-running it reproduces the corpus byte for byte). Eight zombie rules,
two live conflicts, and three recurring failure patterns are planted in
it, each with a dated consequence in the logs.
[`examples/GROUND-TRUTH.md`](examples/GROUND-TRUTH.md) lists them, so
you can score the audit yourself.

[`examples/sample-report.md`](examples/sample-report.md) is the real,
unedited output of one Savant request over that corpus (374,868 prompt
tokens, 726 seconds elapsed). Its header records the model, corpus
size, API usage, and elapsed time. It found all eight planted zombie
rules, both live conflicts, and all three recurring failure patterns,
with dated citations — and correctly classified the one clean rule
change as clean.

The planted story in one line: the operator abolished the daily
submission cap on Dec 1, but the playbook still said "maximum 3 per
day" — so on Dec 3 the agent watched a closing challenge expire
unentered, faithfully obeying a dead rule. Multiply that by a retired
judge, a stale cooldown, an abolished ask-first rule that cost a
deadline, and four duplicate submissions nobody promoted from log
lesson to skill file. That is what long-running agents actually die of,
and it is invisible to any tool that reads one file at a time.

## How it works

1. **Collect** — walk the corpus folder, keep text files, date and sort
   them.
2. **Frame** — one system prompt defining the audit (live conflict vs
   zombie rule vs clean historical change; evidence required for every
   finding), one user message containing the entire marked-up history.
3. **Send once** — a single chat-completions request to
   `api.subq.ai` with model `subq-savant-1.4`. No chunking, no
   embeddings, no retrieval, no summarisation passes.
4. **Report** — the model's structured Markdown, saved with a
   provenance header (model, corpus stats, API usage, elapsed time).

## Honest limitations

- **The audit is only as good as the history.** If rule changes were
  never written down, there is nothing to trace. Undated files weaken
  temporal reasoning; the CLI dates files from filenames/content but
  cannot invent dates.
- **One sample, temperature 1.** The API fixes temperature at 1, so
  findings can vary between runs. Treat the report as a very strong
  reviewer, not a proof: every finding carries citations precisely so a
  human can verify it in seconds.
- **Cost scales with history.** One giant request is the point, but it
  is still one giant request. `--dry-run` shows the size before you
  spend anything. For most agents, a weekly audit is plenty; rule rot
  accumulates over weeks, not minutes.
- **Secrets hygiene is on you.** The CLI sends whatever is in the folder
  you point it at. Scrub credentials from logs before auditing — which,
  if your agent has been printing token fragments into logs, the audit
  will happily point out (it does in the demo, twice).

## Why I built this

I run a long-lived autonomous agent with dozens of rule and skill files
that have been amended for weeks: caps abolished, gates deleted,
targets tightened, judges replaced. Every amendment is a chance for a
stale copy to survive somewhere the agent still reads — and the agent
then follows the dead rule with complete confidence. I wanted a tool
that reads the *whole* history the way the agent experiences it: all at
once, contradictions included. Savant's context window is the first
one big enough to make that a single request instead of a research
project.

Built with SubQ Savant for the Contextmaxxing contest. MIT licensed.
