# Read Probe — a logging-only hook to measure before we cache

> **Status (2026-06-14).** Proposed first artifact for the built-in-`Read` v1 (see
> `../CLAUDE.md`). This is **instrumentation, not the cache.** It fires after every
> `Read`, writes one line to a log, and **changes nothing the model sees.** Ship it,
> run normal workflows for a few days, then let the data decide whether the cache is
> worth building.

> **Authors & provenance.** Drafted by Claude (AI pair) at Josh's request, 2026-06-14.
> Tags mark contributions — **(Max)** repo owner · **(Josh)** collaborator · **(Claude)** AI pair:
> - **Mechanism & direction (Max):** cache built-in `Read` via a PostToolUse hook; the
>   token-saving reframe and the locked design decisions recorded in `../CLAUDE.md`.
> - **Strategy & review (Josh):** "ship now, measure the *why* before building"; the
>   insistence that the tool solve a problem we actually hit.
> - **This document (Claude):** live verification of the hook schema, the logging-only
>   probe design, the tokens-not-counts metric, the privacy default, and the
>   compaction-correctness risk.

## TL;DR

We pivoted the whole project onto one mechanism (Max): a PostToolUse hook that rewrites a
redundant re-read down to a stub. Before we build that, two things are still unknown, and
**both are measurable, not arguable:**

1. **Does the mechanism's schema actually look the way we think?** (`CLAUDE.md` flagged the
   field names as partially inferred.)
2. **How often does Claude Code re-read the *same file with unchanged content* inside one
   session?** If the answer is "rarely," the cache saves almost nothing and we shouldn't
   build it. Nobody knows this number yet.

A logging-only hook answers both at **zero risk** — it never emits `updatedToolOutput`, so it
can't corrupt context, drop content, or break a read. It's the cheapest possible experiment,
and it's the smoke test at the same time. *(Ship-now-measure-first framing: Josh.)*

## Verified foundation (Claude)

Checked against the live docs (`code.claude.com/docs/en/hooks.md`) so we're not building on
the inferred schema:

- **PostToolUse can replace tool output** via `hookSpecificOutput.updatedToolOutput`. The stub
  mechanism is real. ✅
- **`session_id` and `transcript_path` are both on the hook's stdin.** The first is the
  session-dedup key (`CLAUDE.md` open Question 4, Max); the second is how the *real* cache will
  later dodge the compaction trap (see Risks).
- **PreToolUse cannot supply a synthetic output** — confirms the pivot away from intercepting
  before the read. We were right to abandon it.

The probe doesn't *use* `updatedToolOutput` yet — but by logging the raw stdin keys it
**confirms the exact contract** (e.g. whether the output field is `tool_output` or
`tool_response`) before we ever write code that depends on it.

## What it does

For every `Read`, append one JSON line to `~/.mcp-tool-cache/reads.jsonl`:

- `session_id`, `tool_use_id`, timestamp
- `file_path` (from `tool_input.file_path`)
- `file_mtime` + `file_size` (cheap change-detection signal, from `os.stat` — no content re-read)
- `output_sha256` + `output_len` (the dedup signal: did this exact content already enter context?)
- `raw_keys` — the top-level stdin keys, so the first line confirms the real schema

## What it does NOT do

- **No `updatedToolOutput`, no stdout, no `decision`.** It is a pure observer; the model's
  context is byte-for-byte unaffected.
- **It never logs file contents** — only a SHA-256 and a length. The log is safe to read, share
  in a PR, or attach to an issue. (Still `.gitignore` it; paths can be sensitive.)
- **It never caches anything.** That's the next artifact, gated on this one's data.

## The hook

Stdlib only, Windows-first, and wrapped so a probe failure can **never** disrupt a read.
Suggested home when implemented: `src/mcp_tool_cache/hooks/read_probe.py`.

```python
#!/usr/bin/env python3
"""PostToolUse logging probe for MCP Tool Cache.

MEASURE, don't optimize. Fires after Claude Code's Read tool, appends one compact
JSON line per read, and never modifies what the model sees (emits no
`updatedToolOutput`). 100% safe to run.

Two jobs:
  1. Confirm the PostToolUse stdin schema empirically (we log the top-level keys,
     so the first line tells us `tool_output` vs `tool_response`, etc.).
  2. Measure how often Claude Code re-reads the SAME file with UNCHANGED content in
     one session. That number is the go/no-go for building the cache.

Privacy: logs the file PATH and a SHA-256 of the output, never the content.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

# Log home. Matches the ~/.mcp-tool-cache/ convention in DESIGN.md; override with env.
LOG_DIR = Path(os.environ.get("MCP_TOOL_CACHE_DIR", Path.home() / ".mcp-tool-cache"))
LOG_PATH = LOG_DIR / "reads.jsonl"

# Read-only, single-file tools we know how to key: tool -> input field holding the
# path (CLAUDE.md decision #3, Max). v0 measures Read only; add Grep/Glob later if wanted.
PATH_ARG = {"Read": "file_path"}


def _output_text(payload: dict) -> str:
    """Tool output as text, tolerating either field name.

    CLAUDE.md flagged the output field as inferred. The docs say `tool_output`; some
    versions use `tool_response`. Accept whichever is present so the probe can't be
    wrong about it — and `raw_keys` records which one we actually saw.
    """
    for key in ("tool_output", "tool_response"):
        if key in payload:
            val = payload[key]
            if isinstance(val, str):
                return val
            return json.dumps(val, sort_keys=True, ensure_ascii=False)  # structured result
    return ""


def main() -> int:
    try:
        raw = sys.stdin.read()
        payload = json.loads(raw) if raw.strip() else {}
    except Exception:
        return 0  # never break a Read because the probe choked

    try:
        tool_name = payload.get("tool_name", "")
        if tool_name not in PATH_ARG:
            return 0  # not a tool we're measuring

        tool_input = payload.get("tool_input") or {}
        file_path = tool_input.get(PATH_ARG[tool_name])

        output = _output_text(payload)
        out_hash = hashlib.sha256(output.encode("utf-8", "replace")).hexdigest()

        mtime = size = None
        if file_path:
            try:
                st = os.stat(file_path)
                mtime, size = st.st_mtime, st.st_size
            except OSError:
                pass

        record = {
            "ts": datetime.now(timezone.utc).isoformat(),
            "session_id": payload.get("session_id"),
            "tool_name": tool_name,
            "tool_use_id": payload.get("tool_use_id"),
            "file_path": file_path,
            "file_mtime": mtime,
            "file_size": size,
            "output_sha256": out_hash,
            "output_len": len(output),
            "raw_keys": sorted(payload.keys()),  # confirms the real stdin contract
        }

        LOG_DIR.mkdir(parents=True, exist_ok=True)
        with LOG_PATH.open("a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
    except Exception:
        return 0  # a probe failure must never disrupt the session

    return 0  # no stdout => the model sees exactly what it would have


if __name__ == "__main__":
    sys.exit(main())
```

## Wiring it up

Add to **`~/.claude/settings.json`** (user-level, so it fires across all your sessions; use a
project's `.claude/settings.json` if you'd rather scope it). The `matcher` is the tool name;
the hook self-filters anyway via `PATH_ARG`.

```json
{
  "hooks": {
    "PostToolUse": [
      {
        "matcher": "Read",
        "hooks": [
          { "type": "command", "command": "python \"C:\\Users\\<you>\\path\\to\\read_probe.py\"" }
        ]
      }
    ]
  }
}
```

Notes:
- Windows JSON needs escaped backslashes (`\\`) and quotes around a path with spaces.
- If `python` isn't on PATH, use `py` or an absolute interpreter path.
- Confirm it works: do two `Read`s of the same file in one session, then check that
  `~/.mcp-tool-cache/reads.jsonl` has two lines and that line one's `raw_keys` matches the
  schema above. **That single check is the smoke test** — it nails the contract live.

## Reading the results

After a few days of normal use, run this. It reports redundant re-reads and — the number that
actually matters (Claude) — the **tokens we *could* have deduped.** Raw count is misleading: a
re-read of a 2,000-line file is worth a hundred re-reads of a 10-line one.

```python
# analyze.py
import json, collections
from pathlib import Path

log = Path.home() / ".mcp-tool-cache" / "reads.jsonl"
rows = [json.loads(l) for l in log.read_text(encoding="utf-8").splitlines() if l.strip()]

seen = collections.defaultdict(set)   # (session, file) -> hashes already delivered
dup_chars = dup_count = 0
for r in rows:
    key = (r["session_id"], r["file_path"])
    if r["output_sha256"] in seen[key]:        # exact content already in context this session
        dup_chars += r["output_len"]; dup_count += 1
    seen[key].add(r["output_sha256"])

n = len(rows)
print(f"reads logged:       {n}")
print(f"redundant re-reads: {dup_count}  ({dup_count / max(n, 1):.0%})")
print(f"~tokens dedupable:  {dup_chars // 4:,}  (rough: chars / 4)")
```

This dedup logic (membership in a per-`(session, file)` hash set) is exactly the real stub's
decision rule — `CLAUDE.md` Question 4 (Max) — so the measurement and the eventual feature agree
by construction.

## My take (Claude)

1. **Ship the probe before anything else, and resist building the cache until the data is in.**
   If `~tokens dedupable` per session is trivial, the most valuable outcome is *knowing not to
   build it.* That's a win, not a failure.

2. **Trust the simple instinct over the heavyweight design** *(Claude — echoing Max's own DM
   instinct, "a hook file that activates every time claude reads a file," and Josh's focus).* The
   locked model in `CLAUDE.md` — durable per-file "tracks," append-only event logs, ordinal
   weights, decay-based eviction — is inherited from the *parked* MCP-server-caching vision. The
   chosen v1 needs roughly one thing: *"have I already shown this file's exact hash in this
   session?"* — a `(session_id, path) → {hashes}` set. I'd **defer (not delete)** the
   graph/eviction machinery the same way we parked the scraper, and build the 30-line version
   first.

3. **JSONL for the probe, SQLite for the real cache.** Append-only, greppable, zero-migration,
   throwaway. Save SQLite for when there's actually durable state to keep.

4. **Hash, never store content — even in the probe.** A privacy default that also makes the log
   safe to paste into a public issue. The frequency question doesn't need the bytes, only whether
   they repeat.

5. **Write the compaction guard into the cache's spec now, while we remember.** The stub assumes
   the original full read is still live in context. In a long session Claude Code may have
   summarized it away — and that's *exactly when the model re-reads*, to recover what it lost.
   Stub it then and you delete the thing it needed. The probe is immune (it stubs nothing), but
   the real cache must check `transcript_path` to confirm the original is still present before
   stubbing. This is the one correctness risk I'd refuse to hand-wave.

6. **Minor, but worth a conscious call:** the repo is `mcp-tool-cache`, yet v1 caches a *built-in*,
   not MCP tools. Fine as a "grows into the name" bet — just decide it on purpose.

## Risks & non-risks

- **Non-risk: context corruption.** The probe emits nothing to the model. Worst case it writes a
  bad log line; the read is untouched.
- **Non-risk: crashing a read.** Every path is wrapped to `return 0`. A broken probe is a silent
  no-op, never a failed `Read`.
- **Small real risk: latency.** The hook runs in the read's critical path. Hashing the output the
  hook *already has* in memory (no re-read from disk) keeps it sub-millisecond for normal files.
- **Small real risk: log growth.** JSONL grows with every read. Tiny per line (hash + path, no
  content), but rotate or truncate between measurement runs.

## Open questions for Max

- JSONL vs. SQLite for the probe — Claude leans JSONL; your call.
- Measure `Grep`/`Glob` re-reads too, or keep v0 to `Read`? (They aren't single-file, so they
  need different keying — I'd add them only after `Read` proves the idea.)
- Where should the hook script live in the tree, and do we ship a tiny installer that writes the
  `settings.json` block, or document it by hand for now?

## Next step

Merge the probe, run it across a week of real sessions (Max's and Josh's — more data, faster),
then `analyze.py`. The token number decides whether the cache gets built and how aggressive the
stub should be. **Measure first, then commit to the machinery.**
