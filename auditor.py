#!/usr/bin/env python3
"""Whole-History Agent Auditor.

Reads an autonomous agent's ENTIRE working history -- standing rules, skill
files, decision logs, run logs, submission results -- and sends it to SubQ
Savant in ONE request, exploiting its 4M-token context window. The model
returns a structured audit:

  1. Rules that contradict each other right now.
  2. Superseded rules that are still alive in other files (zombie rules).
  3. Recurring failure patterns across weeks of logs.
  4. A timeline of how the rule set actually evolved.
  5. Concrete cleanup recommendations.

Why one giant request instead of RAG/chunking: the contradictions are
TEMPORAL. A December rule cancels a November rule; the November text is
still sitting in a skill file the agent reads every run. Retrieval finds
similar passages, not supersession chains, and a chunker never sees the
whole timeline at once. With the full history in context, the model can
trace "rule X was set on Nov 16, raised Nov 24, abolished Dec 1, but the
playbook still enforces the Nov 16 version" -- the exact class of bug
that makes long-running agents disobey their operator while believing
they are following orders.

Usage:
  export SUBQ_API_KEY=...            # from https://console.subq.ai
  python3 auditor.py sample-corpus/ --out examples/sample-report.md
  python3 auditor.py sample-corpus/ --dry-run   # size the request only

No third-party dependencies: Python 3.9+ standard library only.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

API_URL = "https://api.subq.ai/v1/chat/completions"
DEFAULT_MODEL = "subq-savant-1.4"
TEXT_SUFFIXES = {".md", ".txt", ".log", ".json", ".yaml", ".yml"}
DATE_RE = re.compile(r"(20\d\d-\d\d-\d\d)")

SYSTEM_PROMPT = """\
You are a forensic auditor for autonomous AI agents. You will receive the
COMPLETE working history of one agent in a single message: standing rules,
skill/playbook files, decision logs, daily run logs, and results, each file
marked with its path and date. The history spans weeks. Rules were added,
changed, and abolished over time, and not every file was updated.

Your job is to audit the whole history at once. Temporal reasoning is the
point: a later instruction supersedes an earlier one, but the earlier text
often survives in another file the agent still reads. Find those cases.

Rules for your report:
- Cite evidence for every finding: file path + date + a short quote.
- Distinguish three different things and never merge them:
  (a) LIVE CONFLICT: two currently-in-force instructions disagree.
  (b) ZOMBIE RULE: an instruction was superseded/abolished, but the old
      text still exists in a file that is still read or enforced.
  (c) HISTORICAL CHANGE: a rule changed cleanly and no stale copy remains
      (list these only in the timeline, not as problems).
- For failure patterns, count occurrences with dates. A pattern needs at
  least two dated incidents. Quote the log lines.
- Note real-world consequences visible in the logs (missed deadlines,
  wasted quota, wrong decisions caused by a zombie rule).
- Be specific and terse. No generic advice. If a section has no findings,
  say so explicitly instead of inventing some.
"""

USER_TEMPLATE = """\
Below is the complete history of one autonomous agent: {n_files} files,
approximately {est_tokens:,} tokens, spanning {span}. Audit it end to end
and produce a Markdown report with exactly these sections:

# Whole-History Audit
One paragraph: what this agent does, the period covered, and the single
most dangerous finding.

## 1. Live rule conflicts
Numbered findings. For each: the two (or more) instructions in conflict,
evidence (file, date, quote) for each side, which one the agent appears to
follow in practice (from the logs), and the risk.

## 2. Zombie rules (superseded but still alive)
Numbered findings. For each: the original rule and date, when and how it
was superseded/abolished (evidence), every file where the old text still
lives, and any log incident where the zombie rule actually changed
behaviour.

## 3. Recurring failure patterns
Numbered patterns. For each: name, occurrence count, dated incidents with
evidence quotes, root cause as far as the history shows it, and whether
any rule change was supposed to fix it (and whether it worked).

## 4. Rule-change timeline
A table: Date | Change | Supersedes | Stale copies remaining (files) or "clean".

## 5. Recommendations
Prioritised, concrete edits: which file, what to change, and why. Separate
"fix now" from "fix soon".

=== BEGIN COMPLETE AGENT HISTORY ===
{corpus}
=== END COMPLETE AGENT HISTORY ===
"""


def find_date(path: Path, text: str) -> str:
    """Best-effort date for a file: filename first, then first date in text."""
    m = DATE_RE.search(path.name)
    if m:
        return m.group(1)
    m = DATE_RE.search(text[:2000])
    if m:
        return m.group(1)
    return "undated"


def load_corpus(root: Path) -> list[tuple[Path, str, str]]:
    """Return [(relative path, date, text)] sorted by date then path."""
    files: list[tuple[Path, str, str]] = []
    for path in sorted(root.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        if path.name.startswith("."):
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        files.append((path.relative_to(root), find_date(path, text), text))
    files.sort(key=lambda item: (item[1] == "undated", item[1], str(item[0])))
    return files


def build_corpus_block(files: list[tuple[Path, str, str]]) -> str:
    parts = []
    for rel, date, text in files:
        parts.append(
            f"\n===== FILE: {rel} | DATE: {date} | {len(text):,} chars =====\n"
            f"{text.rstrip()}\n"
            f"===== END FILE: {rel} =====\n"
        )
    return "".join(parts)


def estimate_tokens(chars: int) -> int:
    """Rough English/markdown estimate; the API reports exact usage."""
    return chars // 4


def call_savant(prompt: str, model: str, max_tokens: int,
                timeout: int) -> tuple[str, dict, str | None]:
    """One streaming chat-completions request.

    Streaming matters at this scale: the model may think for minutes
    over a several-hundred-thousand-token prompt, and a silent
    non-streaming connection gets dropped by intermediaries long before
    the answer is ready. Returns (report_text, usage, finish_reason).
    """
    api_key = os.environ.get("SUBQ_API_KEY", "").strip()
    if not api_key:
        sys.exit(
            "SUBQ_API_KEY is not set. Get a key at https://console.subq.ai "
            "and export it; the key is sent only to api.subq.ai."
        )
    body = {
        "model": model,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ],
        # The SubQ API rejects any temperature other than exactly 1.
        "temperature": 1,
        "max_tokens": max_tokens,
        "stream": True,
        "stream_options": {"include_usage": True},
    }
    last_error: Exception | None = None
    for attempt in (1, 2):
        req = urllib.request.Request(
            API_URL,
            data=json.dumps(body).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {api_key}",
            },
            method="POST",
        )
        parts: list[str] = []
        usage: dict = {}
        finish_reason: str | None = None
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                for raw in resp:
                    line = raw.decode("utf-8", errors="replace").strip()
                    if not line.startswith("data:"):
                        continue
                    payload = line[5:].strip()
                    if payload == "[DONE]":
                        break
                    chunk = json.loads(payload)
                    if chunk.get("usage"):
                        usage = chunk["usage"]
                    for choice in chunk.get("choices") or []:
                        if choice.get("finish_reason"):
                            finish_reason = choice["finish_reason"]
                        delta = choice.get("delta") or {}
                        if delta.get("content"):
                            parts.append(delta["content"])
            return "".join(parts), usage, finish_reason
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")[:1000]
            sys.exit(f"SubQ API HTTP {exc.code}: {detail}")
        except (urllib.error.URLError, ConnectionError, TimeoutError) as exc:
            last_error = exc
            if attempt == 1:
                print(f"connection dropped ({exc}); retrying once ...",
                      file=sys.stderr)
    sys.exit(f"SubQ API request failed after retry: {last_error}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Audit an agent's whole history in one Savant request."
    )
    parser.add_argument("corpus", type=Path, help="folder with the agent history")
    parser.add_argument("--out", type=Path, help="write the report here (default: stdout)")
    parser.add_argument("--model", default=DEFAULT_MODEL)
    parser.add_argument("--max-tokens", type=int, default=32768,
                        help="max output tokens (reasoning + report); "
                             "giant prompts reason for a long time first")
    parser.add_argument("--timeout", type=int, default=900,
                        help="HTTP timeout in seconds (big contexts think a while)")
    parser.add_argument("--dry-run", action="store_true",
                        help="build and size the request without calling the API")
    args = parser.parse_args(argv)

    if not args.corpus.is_dir():
        sys.exit(f"corpus folder not found: {args.corpus}")

    files = load_corpus(args.corpus)
    if not files:
        sys.exit(f"no text files found under {args.corpus}")

    corpus_block = build_corpus_block(files)
    dates = [d for _, d, _ in files if d != "undated"]
    span = f"{min(dates)} to {max(dates)}" if dates else "undated files only"
    prompt = USER_TEMPLATE.format(
        n_files=len(files),
        est_tokens=estimate_tokens(len(corpus_block)),
        span=span,
        corpus=corpus_block,
    )
    total_chars = len(SYSTEM_PROMPT) + len(prompt)
    est = estimate_tokens(total_chars)

    print(f"corpus      : {args.corpus} ({len(files)} files, {span})")
    print(f"request size: {total_chars:,} chars, ~{est:,} tokens estimated")
    print(f"model       : {args.model} (single request, no chunking, no RAG)")

    if args.dry_run:
        print("dry-run: API not called.")
        return 0

    print("sending one request to Savant ...", flush=True)
    started = dt.datetime.now(dt.timezone.utc)
    report, usage, finish_reason = call_savant(
        prompt, args.model, args.max_tokens, args.timeout)
    elapsed = (dt.datetime.now(dt.timezone.utc) - started).total_seconds()

    if not report.strip():
        # Reasoning-style models can spend the whole output budget before
        # emitting content. Surface enough diagnostics to act on.
        diag = {"finish_reason": finish_reason, "usage": usage}
        sys.exit(
            "Savant returned no report text "
            f"({json.dumps(diag)}). If finish_reason is 'length', "
            "raise --max-tokens and re-run."
        )
    header = (
        "<!-- Generated by Whole-History Agent Auditor "
        "(https://github.com/karmilanerila/whole-history-agent-auditor) -->\n"
        f"<!-- model: {args.model} | corpus: {len(files)} files, {span} | "
        f"request: {total_chars:,} chars (~{est:,} est. tokens) | "
        f"API usage: {json.dumps(usage)} | elapsed: {elapsed:.0f}s | "
        f"date: {started.date().isoformat()} -->\n\n"
    )
    output = header + report.rstrip() + "\n"

    if usage:
        print(f"API usage   : {json.dumps(usage)}")
    print(f"elapsed     : {elapsed:.0f}s")

    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(output, encoding="utf-8")
        print(f"report      : {args.out} ({len(output):,} chars)")
    else:
        print("\n" + output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
