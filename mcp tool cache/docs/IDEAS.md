# Ideas & Parked Directions

> **Captured 2026-06-14 by Claude (AI pair), at Josh's request.** A holding pen for ideas raised
> in discussion that we've *deliberately chosen not to start yet* — recorded and dated so they
> aren't lost, without splitting focus from the v1 cache (see `LOGGING-HOOK.md`). Tags mark who
> raised/shaped each point: **(Max)** repo owner · **(Josh)** collaborator · **(Claude)** AI pair.
>
> **Working rule (Josh):** an idea graduates from this file to a real project only when it solves
> a problem we *actually hit*, not one we reason our way toward.

## 1. Commit-history co-change graph

**Proposed by Max** (DMs, week of 2026-06-08). **Status: parked** — revisit after the v1 cache ships.

### The idea (Max)
Scan the repo's git history and build a graph where files frequently committed together share a
stronger connection. Serve that graph to an AI agent so it navigates by *relationship* instead of
reading every file. Store in SQLite, run locally. Distinct from the two existing families of agent
code-graphs (structural/AST and vector-embedding), which already exist.

### Why it might be worth building (Claude)
- **It's a real, named technique** — "logical / change coupling." There's classic research on
  using it to guide changes (Zimmermann et al., *ROSE*: "developers who changed X also changed Y")
  and it's productized for humans by CodeScene. The signal is validated; the fresh angle is
  *serving it to an AI agent*.
- **The differentiator is cost** *(Claude, answering Josh's "is it faster because it's
  lightweight?")*. Structural/embedding graphs must parse or embed *every file* and re-index on
  change. A co-change graph reads only `git log` metadata — it **never opens a file**. Near-zero
  indexing, trivially incremental (one commit = a few edge updates).
- **It surfaces coupling structure can't see** — "every time you touch the schema you touch the
  serializer, but nothing imports anything." That hidden coupling is the value; grep and
  import-following already cover the visible kind.

### Open questions — the spec to answer before building (Josh)
1. What makes the connections valuable for *your* workflow? What problem are you solving for
   yourself? *(Still the load-bearing question — see the working rule above.)*
2. How are connections formed — a simple algorithm over commit history, or is file content scanned
   too (time + compute cost)?
3. Stored locally or cloud? What format/platform? How do agents access it? Do humans see it?
4. What happens when a file is renamed, moved, or deleted?
5. What happens when two files are committed together regularly but are *unrelated* — the
   false-connection problem (cf. Obsidian graph view / bracket links)?

### Design notes / answers so far (Claude)
- **It's a weighted graph (adjacency), not a vector space.** Don't force "vector coordinates." v1
  is one SQL query: *given file X, return its top-k co-changed files.* No embeddings, no content
  scan — that's what keeps it cheap. (Answers Q2 & Q3.)
- **Spurious edges (Q5) are the core engineering challenge.** Mitigations are known but not free:
  drop merge commits and bulk/mechanical commits (cap files-per-commit — a 200-file reformat is
  noise), weight by **confidence** `P(Y changed | X changed)` not raw count, and time-decay old
  history. This is where the weeks go.
- **Renames/deletes (Q4):** `git log --follow` carries history across moves; soft-delete the node
  on file deletion (consistent with DESIGN.md's "never hard delete" instinct).
- **Adoption risk (Claude):** a graph the model never queries is dead weight — the same "how do we
  get models to *proactively* use our tools" problem Josh raised. True for the cache too.

### Why parked, not killed (Josh + Claude)
The cache solves a pain we hit constantly; this solves a pain we're reasoning toward, not running
into. One shipped repo beats two half-built ones. Come back once the cache proves out and the
cheap-indexing "why" can be tested against a real workflow. *(Max, last DM: "I'm not saying kill
it." Agreed — parked, not killed.)*

## 2. Cross-agent shared state (local SQLite ↔ cloud SQL sync)

**Proposed by Josh** (DMs, week of 2026-06-08). **Status: candidate for project #2** — keep
separate from the cache.

### The problem (Josh)
Claude Web and Claude Code have different abilities, so Josh runs both and needs them to share
state. Current workaround: tell the coding session to update a Notion/Supabase record, then poke a
web agent to read it — faster than pushing markdown to GitHub. Natural extension: have a local
tool's SQLite sync autonomously to Supabase (or any cloud SQL with a good MCP), so heterogeneous
agents share a live store.

### Why it's promising (Claude)
This has the *why* the commit-graph is still hunting for: a real, recurring pain with an existing
hand-rolled workaround. **A workaround you already maintain is the strongest market signal there
is.** Cross-agent state coordination is under-served, and Josh feels it weekly.

### The caveat — don't bolt it onto the cache (Claude)
Josh floated pairing this with the MCP cache (sync its SQLite to Supabase). Keep them **separate**:
the cache is *session-local token dedup* — there's nothing useful to share to the cloud, and
syncing it just muddies a clean local tool. This shared-state idea is its own, arguably more
valuable, product. Let the cache stay small; give this its own repo when its turn comes.

### Open questions (to answer later)
- Conflict model when two agents write at once? (last-write-wins, CRDT, append-only log?)
- What's the actual shared schema — task/project state, logs, artifacts?
- Push vs. poll: how does an agent learn the store changed without constant polling?
- Auth/secrets for the cloud side (the env-var sensitivity DESIGN.md already flags).

---

*Add new ideas as `## N. <title>` with **Proposed by**, a **why**, and a **status**. An idea
without a problem it solves stays in this file.*
