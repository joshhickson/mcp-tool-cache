# CLAUDE.md — MCP Tool Cache

## What this project is
A local tool that **saves tokens in agent workflows by caching tool outputs** so the
same content isn't repeatedly re-injected into the model's context window.

> **Direction pivot (2026-06-12).** `DESIGN.md` describes an MCP-server-indexing
> approach (discover servers → probe `tools/list` → cache their outputs). The chosen
> v1 target moved **away** from that. `DESIGN.md` is now **partially superseded** —
> this file is the source of truth for the current direction. Read both, but where
> they conflict, CLAUDE.md wins.

## v1 target: cache Claude Code's built-in `Read` (via hooks)
We are caching **Claude Code's built-in `Read` tool**, NOT MCP-server tools.

Consequence: built-in tools are **not in any config file** and are **not reachable by
an MCP server** (a normal MCP server only sees calls routed to *it*; `Read` runs inside
the agent). So the only viable interception mechanism is **Claude Code hooks**.

## Verified hook constraints (adversarially checked vs. code.claude.com/docs)
- **PreToolUse CANNOT return synthetic/cached tool output.** Its output schema only has
  `permissionDecision` (allow/deny/ask), `permissionDecisionReason`, `additionalContext`,
  `updatedInput`. A denied call returns *feedback text* and the model **knows** it was
  blocked. → A transparent "skip the read, serve the cache" is **impossible**.
- **PostToolUse CAN** (a) receive the full `tool_output` on stdin → cache it to SQLite,
  and (b) emit `hookSpecificOutput.updatedToolOutput` to **transparently replace** what
  the model receives. → This is the mechanism we build on. ✅
- **CAVEAT — verify before building:** the exact PostToolUse field names (`tool_output`
  in, `updatedToolOutput` out) are high-confidence but **partially inferred on nesting**
  (the docs document PostToolUse less fully than PreToolUse). **Do a smoke test first**:
  a trivial PostToolUse hook that logs its stdin and attempts one `updatedToolOutput`
  rewrite on a real `Read`, to nail the precise JSON shape. Do NOT write cache code
  against an inferred schema.

## The token-saving reframe (important)
Running `Read` is **~0 tokens** — it's local disk I/O. Tokens are burned when the
**output enters the context window**. So the win is NOT avoiding the read; it's:

> **A PostToolUse hook rewrites a redundant re-read of *unchanged* content down to a
> stub** (e.g. `⟨auth.py unchanged since you read it earlier; 2,000 lines elided⟩`).
> The model keeps the information; the duplicate tokens never enter context.

This is **intra-session dedup**. Cross-session you generally can't stub — a fresh
context genuinely needs the bytes on first read.

## Locked design decisions (from the `/grill-me` sessions)
1. **Cache key = `(tool, file)`.** A "track" is the time-ordered history of outputs for
   one file via one tool. Different tools get different keys for the same file.
2. **Validity is decided SOLELY by whether the file changed.** A node is valid exactly
   while its file is unchanged.
3. **Eligibility = explicit hand-curated allowlist** of **read-only, single-file-input**
   tools. Per-tool rule maps tool → which argument holds the file path. Un-listed tools
   are **not cached** (never guess — caching a writer would silently drop side effects).
4. **Every node captures the file fingerprint at creation** — `mtime + size +
   content_hash` — **even though validation logic comes later.** Without the fingerprint
   captured now, retroactive validation is impossible. (`content_hash` may be computed
   lazily on first validation if huge-file read-cost is a concern, but mtime+size is
   always stamped.)
5. **Outputs-as-nodes.** Edges = elapsed time between consecutive nodes; node weight =
   incrementing ordinal (0,1,2,…) per track. Intended use: later validation + eviction
   scoring. Weight should **decay** for eviction, not increase forever (or dead-but-once-
   hot files never evict). Likely stored as an **append-only event log**, with
   edges/weights **derived** from timestamps rather than stored explicitly.

## OPEN — being decided now (Question 4)
The PostToolUse reframe adds a **session dimension** the original model lacked. The
stub-decision likely keys on **`(session_id, file, content_hash)`** — "has this exact
content already been delivered to the model in *this* session?" — layered on top of the
durable per-file track. First read in a session = pass through full; repeat unchanged
read = stub. `session_id` is available in the hook's stdin. **Not yet confirmed with the
owner.**

## Code status
- `src/mcp_tool_cache/scraper.py` — discovers MCP **servers** from config files. **Built
  and working**, but **off the critical path** for the built-in-`Read` target. Keep; do
  not delete (useful if MCP-server caching is revisited).
- Prober / catalog / MCP-server indexing — **not built, parked** (not needed for v1).
- The PostToolUse hook + SQLite cache — **not built yet** (next, after the schema smoke test).

## Constraints & conventions
- Python 3.11+, official `mcp` SDK (only relevant if MCP path is revisited), stdlib
  `sqlite3`. No ORM. Single user, local, Windows-first.
- Active shell is **PowerShell** (`$env:`, `$null`); Bash available for POSIX scripts.
- Treat config files as sensitive — never echo env vars / secrets from them.
- `codegraph` MCP tools are available but there's **no `.codegraph/` index** for this
  repo. It's a separate tool, not this project's cache.
