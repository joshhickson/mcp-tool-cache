# MCP Tool Cache — Design Doc

## Vision

A local MCP server that caches tool outputs in SQLite. When an AI client calls an
expensive tool twice with the same arguments, the second call is served from cache.

**Feature 1 (this doc): Tool Indexing** — discover every MCP server the user has
configured, connect to each one, enumerate its tools, and store the catalog in SQLite.
The index is the foundation: cached outputs must be keyed to a specific tool *and* a
specific version of that tool's schema, or we'd serve stale results after a tool changes.

## Requirements

### Functional
- F1: Discover MCP servers from the user's client config files (no manual registration).
- F2: Connect to each discovered server, call `tools/list`, and capture every tool's
  name, description, and input schema.
- F3: Persist the catalog in a local SQLite database.
- F4: Re-running the indexer updates the catalog (new tools added, changed schemas
  versioned, removed tools marked inactive — not deleted, since cache rows may reference them).
- F5: Expose the index to the user: a CLI command (`index`, `list`) and an MCP tool
  (`list_indexed_tools`) so the AI can query it too.

### Non-functional
- Single user, local machine. No concurrency story needed beyond one writer (SQLite default).
- Indexing should tolerate broken servers: one server failing to start must not abort the run.
- A full index of ~10 servers should finish in seconds; servers are spawned in parallel
  with a per-server timeout (default 15s).
- Windows-first (your machine), but nothing platform-specific in the design.

### Constraints
- Python 3.11+, official `mcp` SDK, stdlib `sqlite3`. No ORM — the schema is small.

## High-Level Design

```
 ┌──────────────────────────────────────────────────────┐
 │                      indexer (CLI)                   │
 │                                                      │
 │  ┌────────────┐   ┌─────────────┐   ┌─────────────┐  │
 │  │ discovery  │──▶│  prober     │──▶│  catalog    │  │
 │  │ (read      │   │ (spawn each │   │ (upsert     │  │
 │  │  configs)  │   │  server,    │   │  into       │  │
 │  └────────────┘   │  tools/list)│   │  SQLite)    │  │
 │                   └─────────────┘   └──────┬──────┘  │
 └─────────────────────────────────────────── │ ────────┘
                                              ▼
                                   %USERPROFILE%\.mcp-tool-cache\cache.db
```

Three modules, one data flow:

1. **discovery** — parses client configs and returns a deduplicated list of
   `ServerConfig(name, command, args, env, source_file)`. Config locations, in priority
   order (later duplicates by name are ignored):
   - `~/.claude.json` → `mcpServers` (global) and per-project `projects.<path>.mcpServers`
   - `.mcp.json` in the current project directory
   - Claude Desktop: `%APPDATA%\Claude\claude_desktop_config.json` → `mcpServers`

   Only stdio servers (those with a `command`) are probed in v1. Remote/SSE servers
   (`url`-based) are recorded in the DB with `transport='remote'` but skipped by the
   prober — they often need OAuth, which is its own feature.

2. **prober** — for each `ServerConfig`, spawns the process over stdio using the `mcp`
   SDK client, performs the initialize handshake, calls `tools/list` (paginated —
   follow `nextCursor` until exhausted), then shuts the process down. Each probe runs
   as an asyncio task with a timeout; failures are captured per-server, never raised.

3. **catalog** — writes results to SQLite inside one transaction per run.

## Data Model

```sql
CREATE TABLE servers (
    id           INTEGER PRIMARY KEY,
    name         TEXT NOT NULL UNIQUE,      -- key from mcpServers config
    transport    TEXT NOT NULL,             -- 'stdio' | 'remote'
    command      TEXT,                      -- launch command (stdio only)
    args         TEXT,                      -- JSON array
    source_file  TEXT NOT NULL,             -- which config it came from
    first_seen   TEXT NOT NULL,             -- ISO-8601 UTC
    last_indexed TEXT,
    last_status  TEXT NOT NULL DEFAULT 'pending',  -- 'ok' | 'error' | 'timeout' | 'skipped'
    last_error   TEXT
);

CREATE TABLE tools (
    id           INTEGER PRIMARY KEY,
    server_id    INTEGER NOT NULL REFERENCES servers(id),
    name         TEXT NOT NULL,
    description  TEXT,
    input_schema TEXT NOT NULL,             -- raw JSON Schema, verbatim
    schema_hash  TEXT NOT NULL,             -- sha256 of canonicalized input_schema
    first_seen   TEXT NOT NULL,
    last_seen    TEXT NOT NULL,
    active       INTEGER NOT NULL DEFAULT 1,
    UNIQUE (server_id, name, schema_hash)
);

CREATE INDEX idx_tools_lookup ON tools (server_id, name, active);
```

Design points worth calling out:

- **`schema_hash` is the linchpin for the future cache feature.** A cached output will
  be keyed by `(tool_id, args_hash)`. Because `tools` is unique on
  `(server_id, name, schema_hash)`, a tool whose schema changes gets a *new row*; the
  old row is marked `active = 0` and its cached outputs die with it naturally.
  Canonicalize before hashing: `json.dumps(schema, sort_keys=True, separators=(',',':'))`.
- **Soft delete, never hard delete.** A server that's temporarily broken shouldn't wipe
  its tools; `active=0` + `last_seen` lets you distinguish "gone" from "unreachable today."
- **Store the raw schema verbatim**, not a parsed form. The cache layer and any future
  UI will want the original JSON Schema; parsing it now adds nothing.
- Env vars from configs are **not stored** — they frequently contain API keys. The
  prober reads them from the config at spawn time only.

## Indexing Algorithm (one run)

```
1. configs = discover()                      # list[ServerConfig]
2. results = await gather(probe(c) for c in configs)   # parallel, per-task timeout
3. BEGIN TRANSACTION
   for each server:
       upsert servers row; set last_indexed, last_status, last_error
       if probe succeeded:
           for each tool: upsert by (server_id, name, schema_hash)
               - existing row → bump last_seen
               - new row      → insert; deactivate other rows with same (server_id, name)
           deactivate tools of this server not seen in this run
       if probe failed: leave existing tools untouched (still active)
   COMMIT
```

Failure handling is per-server: a server that won't spawn, hangs, or returns garbage
gets `last_status='error'/'timeout'` with the message in `last_error`, and the run
continues. The CLI prints a summary table at the end (`N servers, M ok, K failed, T tools`).

One self-reference guard: the discovery step will find *this* server in the user's
config once it's installed. Skip any server whose name matches our own to avoid
spawning ourselves recursively.

## Interfaces

**CLI** (`python -m mcp_tool_cache ...`):
- `index` — run discovery + probe + persist; print summary
- `list [--server NAME] [--all]` — print indexed tools (active only unless `--all`)

**MCP server** (the same package, run as `python -m mcp_tool_cache serve`):
- `list_indexed_tools(server?: string)` → rows from the index
- `reindex()` → triggers an index run, returns the summary

Starting the MCP server does **not** auto-index (spawning every configured server as a
side effect of client startup would be slow and surprising). Indexing is explicit.

## Project Layout

```
mcp tool cache/
├── DESIGN.md
├── pyproject.toml
└── src/mcp_tool_cache/
    ├── __main__.py      # CLI entry (argparse: index | list | serve)
    ├── discovery.py     # config parsing → list[ServerConfig]
    ├── prober.py        # async stdio probe → ProbeResult
    ├── catalog.py       # SQLite schema + upsert logic
    └── server.py        # FastMCP server exposing list_indexed_tools / reindex
```

## Trade-offs Made

| Decision | Chose | Over | Why |
|---|---|---|---|
| Discovery | Read client configs | Proxy mode | Zero user setup; proxy is the right *eventual* shape for caching but a much bigger bite |
| Schema change handling | New row + soft delete | Update in place | Preserves referential integrity for future cached outputs |
| Storage | Raw JSON columns | Normalized param tables | Nobody queries individual params; YAGNI |
| Remote (`url`) servers | Record but skip | Full OAuth probe | Auth flows are a feature of their own |
| Index trigger | Explicit command | Auto on startup | Spawning N processes as a side effect is slow and surprising |

## Revisit Later

- **Proxy/gateway mode** — when you build output caching, reconsider sitting in the
  request path instead of (or in addition to) reading configs; interception makes
  cache writes free.
- **`listChanged` notifications** — MCP servers can announce tool-list changes; a
  long-running proxy could keep the index fresh in real time.
- **Remote server probing** with OAuth support.
- **Staleness policy** — when the cache feature lands, add per-tool TTL columns here
  (some tools are deterministic, some are "fresh for an hour", some never cacheable).
