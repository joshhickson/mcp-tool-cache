# Multi-Agent Coordination for Cross-Harness Claude Workflows
### Research & Solution Brief

> ⚠️ **Scope boundary — read first (added by Claude, 2026-06-15).** This is **exploration, not a plan of record for `mcp-tool-cache`.** Nothing here commits this repo to building a coordination platform — v1 remains exactly one thing, the built-in-`Read` cache (see [`../LOGGING-HOOK.md`](../LOGGING-HOOK.md)). It's a deep-dive on the *parked* "cross-agent shared state" idea ([`../IDEAS.md`](../IDEAS.md) §2), kept as reference toward a **separate** future project. Fittingly, the brief's own headline finding *enforces* that boundary: the local coordination plumbing already exists in open source (**adopt, don't rebuild**), and the only thin slice worth anyone's engineering is a *remote* bridge — its own project, not this one.
>
> **Verification status:** the specifics below (stats, versions, star counts, dates, citations) are AI-assisted research, **cross-checked in a separate Claude verification pass (2026-06-15).** A model pass isn't ground truth — re-verify anything load-bearing before you publish or act on it (cf. the cautionary worked example in [`research-craft-meta-brief.md`](research-craft-meta-brief.md) §4).
>
> **Purpose:** Consolidated reference for Josh & Max's discussion about shared agent state, cross-harness context, and multi-agent coordination. Captures the original problem, the research findings, a reframing of the problem, the SQLite question, the "proactivity" issue, how it dovetails with **Loop Engineering**, a refined plan, and all sources.
>
> **Date:** June 15, 2026
> **Status:** Pre-call research brief — *rev. 3 (adds §7 Loop Engineering; folds in verified database/MCP/governance detail distilled from an external report — its fabricated and unverifiable parts were discarded)*
> **TL;DR:** There are **two axes** to this problem. *Horizontally* (coordination), the layer you sketched already exists in open source — abundantly — and the real gap is narrower than described: a *remote* bridge so your web/mobile sessions can share state with your local Claude Code sessions. *Vertically* (autonomy), the answer to the "proactivity" half is **Loop Engineering** — designing self-running, self-verifying loops instead of prompting by hand. Neither axis alone delivers the "company of agents"; stacked, they roughly do.

---

## Table of Contents

1. [The Problem (as originally framed)](#1-the-problem-as-originally-framed)
2. [Bottom Line Up Front](#2-bottom-line-up-front)
3. [The Landscape: What Already Exists](#3-the-landscape-what-already-exists)
4. [The Reframe: Two Problems, Served Unevenly](#4-the-reframe-two-problems-served-unevenly)
5. [Technical Deep-Dive: SQLite Under Concurrent Agent Writes](#5-technical-deep-dive-sqlite-under-concurrent-agent-writes)
6. [The Hard Part: The Proactivity Problem](#6-the-hard-part-the-proactivity-problem)
7. [The Complementary Axis: Loop Engineering](#7-the-complementary-axis-loop-engineering)
8. [Refined Plan / Recommendations](#8-refined-plan--recommendations)
9. [Decision Points for the Call](#9-decision-points-for-the-call)
10. [Appendix A: Source List](#appendix-a-source-list)
11. [Appendix B: Original Conversation Transcript](#appendix-b-original-conversation-transcript)

---

## 1. The Problem (as originally framed)

Josh uses **different Claude harnesses for different tasks** — not by preference, but because each harness is genuinely better at certain things:

| Capability | Claude Code (local PC) | Claude Web / Mobile |
|---|---|---|
| Navigating repos | ✅ Good | ❌ Very bad |
| Writing code, running tests, deploying | ✅ Good | — |
| Chrome extension / live webpage interaction | ✅ Good | — |
| Web search & browsing | ❌ Bad | ✅ Good |
| Making PDFs / docs | ❌ Bad | ✅ Good |
| Making markdown files | ✅ Good | — |
| Voice chat | — | ✅ Good |
| On-the-go / mobile availability | ❌ No | ✅ Always |
| Reading/writing Notion, Supabase, Linear | ✅ Good | ✅ Good |
| Managing local workspaces / merging across parallel sessions | ⚠️ Sketchy (sessions don't know each other exist) | — |

### Why this is a workflow problem

- **Context management.** Researching before developing means manually shuttling context between harnesses — e.g. prompting Claude Code to "upload data to Notion/Supabase," then telling Claude Web to "look there and do this."
- **Parallel-session chaos.** Running a repo across 3 parallel Claude Code sessions requires constantly poking them to maintain a merge queue in Notion/Supabase so the repo stays clean. Even then, datestamped session-log files or new docs cause naming conflicts.
- **No coordination substrate.** There appears to be no effective MCP tool that lets agents message or queue actions for a single project. No "team management platform for agents."

### The "CEO of agents" framing

> *"If I was the CEO of a company entirely made of agents, there's no way for me to throw ideas or commands at agents without getting bottlenecked by team management. My agents are shitty employees. They're not proactive with being briefed, communicating with each other, or preparing for retirement, training new hires, delegating tasks, or avoiding scope creep and overconfidence."*

### Why MCP looked like the answer

- MCP is cross-platform and works across many LLMs — you aren't restricted to a single harness.
- Local agents could handle work too small, simple, or private to pay a frontier model for.

### Open questions Josh raised about his own reasoning

- Does this solution already exist in a better form?
- What are the limitations of MCP?
- Would such a tool actually solve the "proactivity problem"?

### Max's proposed shape

One local **SQLite** file as shared state, plus **one AI agent dedicated to queueing/messaging/orchestrating** multiple agents with the correct context tied to each project file. Open concern: how SQLite holds up under high-speed edits/requests.

---

## 2. Bottom Line Up Front

**The coordination layer you're sketching already exists in open source — and not as one obscure project, but as a crowded category.** Max's "local SQLite + orchestrator agent + MCP" design has a near-line-for-line reference implementation already shipping.

So the useful question isn't *"should we build it"* — it's *"what's actually still missing for your specific setup,"* and that turns out to be a **narrower and more interesting gap** than the one originally described.

Two reframes drive everything below:

1. Your one problem is really **two problems**, and they're served *very* unevenly by what exists.
2. The SQLite worry is **overblown for your scale** — but for the *wrong* reason than you'd think. The real constraint is **reachability**, not write throughput.

---

## 3. The Landscape: What Already Exists

### 3.1 Almost exactly Max's spec — `agent-orchestration`

An MCP server (MIT, TypeScript) backed by **per-project SQLite** that exposes shared memory, a task queue, an agent registry, and resource locks. Its tool list reads like the wishlist:

- `is_my_turn` — turn awareness / avoid race conditions
- `agent_list`, `agent_register`, `agent_heartbeat` — agent discovery
- `task_create`, `task_claim`, `task_complete` — claim-based task queue
- `lock_acquire`, `lock_release`, `lock_check` — resource locking
- `memory_set`, `memory_get` — shared memory (namespaced: context / decisions / findings / blockers)

It frames the problems it solves as: *no turn awareness, file-based stale reads, context drift, no agent discovery, duplicate work, conflicting edits.* Its architecture diagram is literally "agents → MCP server → SQLite (per-project)" with registry + queue + memory store.

> **⚠️ Maturity caveat:** ~4 stars, 11 commits, no releases. It validates the **design** perfectly but is a proof-of-concept, not battle-tested. Its own roadmap lists "research-first workflow" and "better main↔sub-agent knowledge sharing" as *unsolved*, and plans to integrate external memory (mem0/Byterover).

### 3.2 With messaging built in — Beads Village

An MCP server for multi-agent work that adds the missing primitive for the "agents as employees" idea: a **task queue, a file-locking system, issue tracking, and a mail system between agents.** Standard workflow: `initialize → claim tasks → lock files → complete → restart`. Works with Claude Desktop, Cursor, VS Code, etc.

### 3.3 The mature, human-in-the-loop tier — Vibe Kanban et al.

**Vibe Kanban** (BloopAI) is the prominent one — ~24k GitHub stars, Apache-2.0, written in Rust. Each task card gets its own git worktree and branch; you review diffs in-board and send feedback to running agents. Supports Claude Code, Codex, Gemini CLI, Amp, Cursor Agent CLI, and more.

Two caveats:
- **Company sunset:** Bloop announced a shutdown in early 2026. The project continues as community-maintained open source, but hosted/remote services were wound down and paid subscriptions refunded.
- **Limits:** weak on task dependencies (Kanban assumes mostly-independent tasks), UI-first rather than a scriptable orchestration layer, and the visual model strains past ~15 concurrent agents.

Others in this tier / on the `awesome-agent-orchestrators` list (dozens total):
- **Claude Squad** — terminal pick for solo work.
- **Conductor** family — local orchestration with dashboards.
- **agent-board** — Kanban + DAG dependencies + MCP server + auto-retry + audit trail.
- **sortie** — turns tracker tickets into autonomous sessions; single Go binary with SQLite persistence.
- **agent-kanban** — leader-worker model, cryptographic agent identity, multi-runtime.
- **kanban-mcp** — kanban-based task memory for multi-session workflows, with a web UI.

### 3.4 Native — possibly enough on its own for the local pain

Claude Code now ships **first-class git worktree support** (v2.1.50): create/manage/clean up isolated worktrees from CLI, Desktop, and custom agents. The **April 2026 desktop redesign** reorganized the app around a *workspace containing N parallel sessions* with built-in worktree isolation, integrated terminal/editor, and cloud Routines. Combined with **Agent Teams / subagents**, a meaningful chunk of the parallel-session pain may already be solved with **zero added infrastructure.**

### 3.5 The memory layer — mem0 / OpenMemory MCP

For the "give Claude Web the same knowledge as Claude Code" half of the context problem: **OpenMemory MCP** (by Mem0) is a private, local-first MCP memory server that creates a **shared, persistent memory layer across MCP-compatible tools** (Claude Desktop, Cursor, VS Code…), enabling context handoff across tools. mem0 itself is a framework-agnostic memory *library* (~37k stars) you bolt on with `memory.add()` / `memory.search()`.

> **Key distinction:** This is *semantic memory* (facts, preferences, learnings injected via retrieval) — **not** task coordination, locking, or queues. Right tool for "shared brain," wrong tool for "shared task board."

### 3.6 Skip this one — Coral Protocol

A real, MCP-based multi-agent infrastructure with thread-based agent messaging — but it's an "Internet of Agents" play with **decentralized identity and on-chain micropayments via a `$CORAL` token.** Far too heavy for one person coordinating their own sessions.

### 3.7 The mental model: three tiers (per Addy Osmani)

| Tier | What it is | Best for | Examples |
|---|---|---|---|
| **1** | Claude Code subagents + Agent Teams, single session, no extra tooling | Start here | Built-in |
| **2** | Local machine spawns multiple agents in isolated worktrees; you stay in the loop with dashboards/diff review/merge control | 3–10 agents on known codebases | Conductor, Vibe Kanban, Claude Squad, OpenClaw + Antfarm |
| **3** | Assign a task, close laptop, return to a PR; agents run in cloud VMs | Draining the backlog overnight | Claude Code Web, Copilot Coding Agent, Jules, Codex Web |

Most developers in 2026 use all three. Note: Tier 3 tools are *separate cloud agents*, **not** a shared coordination layer that unifies your local + web sessions.

### 3.8 Two MCP primitives you don't have to build

Worth surfacing: two things from the original thread are *native to MCP*, not features to invent.

- **Sampling** — an MCP server can ask the *client's* model to generate a completion. So a lightweight local orchestrator can borrow a big cloud model's reasoning *only* when a task is genuinely hard, and stay on cheap/local work otherwise. That's exactly the "local agents for the small/private stuff, the expensive model only when needed" split Josh described — built into the protocol.
- **Resource subscriptions / change notifications** — a server can push a notification when a resource changes. "Agent A edits a file → Agent B is notified → triggers a review/deploy" is therefore a native event, not a polling loop you write. That *is* the inter-agent messaging Josh said didn't exist.

Caveat: both are in the MCP spec but client support varies — confirm your specific harnesses implement them before depending on them.

---

## 4. The Reframe: Two Problems, Served Unevenly

The single most important point in this brief. The bundled "coordination problem" is actually two distinct problems:

### Problem (A): Parallel *local* Claude Code sessions colliding
Merge queue, naming conflicts, sessions not knowing each other exist.

**Status: well solved.**
- File isolation → git worktrees (now native in Claude Code).
- Awareness / queue → claim-based task queue + agent registry (agent-orchestration, Beads Village).
- Overwrite prevention → resource locks.
- Naming/datestamp collisions → monotonic IDs / namespaces in the shared DB.

### Problem (B): Cross-harness sharing — Claude Code ↔ Claude Web / Mobile
Giving the web/mobile harness the same context and the same task board as the local one.

**Status: the actual gap.** Here's the structural reason **Max's "one local SQLite file" cannot solve it:**

> Claude Web and mobile can only talk to **remote** MCP servers over HTTP. They cannot reach a **local stdio MCP server** or a **local SQLite file** sitting on your PC.

So a local-file design solves (A) and is *architecturally incapable* of solving (B).

- The **semantic-context** half of (B) is already addressed by OpenMemory/mem0 (portable memory across MCP clients).
- The **task-coordination** half of (B), across local + cloud, is the **genuinely underserved space** — and the only thing actually worth your own engineering effort.

---

## 5. Technical Deep-Dive: SQLite Under Concurrent Agent Writes

**Direct answer to Josh's question: for your scale, SQLite is the right call and the worry is overblown.**

### How SQLite concurrency actually behaves
- SQLite allows **only one writer at a time**, even in WAL mode, and that write lock is **global** across all tables and connections.
- In **WAL mode**, readers never block writers and writers never block readers — readers get snapshot isolation.
- A write transaction typically completes in **milliseconds**, so multiple writers simply **take turns**. Benchmarks show ~**70k–100k write transactions/sec** for small records.
- The single-writer limit only *actually* bites under massive concurrency: lock failures (`SQLITE_BUSY` / "database is locked") were only reliably reproduced at **1,000+ concurrent jobs** in one well-known stress test.

A handful of agents writing a few times per task is **nothing**. Contention would be trivial.

### Recommended local config
- `PRAGMA journal_mode = WAL;`
- `PRAGMA synchronous = NORMAL;` (safe + faster under WAL)
- A generous `busy_timeout` (higher than you think you need) so writers wait in the lock queue instead of erroring out.
- Serialize writes through a single writer path if you ever see contention.
- Watch for **checkpoint starvation** (WAL growing unbounded under constant reads) on long-lived processes.

> **If you ever push SQLite into heavy multi-process contention** (many sessions hammering writes): the failure escalates past `SQLITE_BUSY` to *silent corruption* — "database disk image is malformed" from torn b-tree writes across processes. Belt-and-suspenders mitigations: `busy_timeout` in the seconds-to-minutes range, `synchronous = FULL`, a tighter `wal_autocheckpoint`, and a post-commit `page_count` invariant check to catch torn writes before the next read propagates them. For Josh's scale none of this is needed — but it marks the line past which "tune SQLite harder" stops being the answer and you should move the store (below).

### The real constraint is reachability, not throughput
The reason to move *off* local SQLite isn't speed — it's that **a local file can't be shared with web/mobile.** Your upgrade trigger is *"web/mobile needs the same state,"* not *"it's too slow."*

### Upgrade path when you hit that
- **Turso / libSQL** — hosted SQLite; its concurrent-writes beta uses MVCC (row-version timestamps, conflict detection deferred to commit and evaluated at the *row* level) for up to **4x** SQLite's write throughput, removing `SQLITE_BUSY` — only the genuinely conflicting transaction aborts, not the whole DB. Smallest migration from a SQLite schema.
- **Postgres** — the right answer once many agents claim work concurrently, because of one feature: **`SELECT … FOR UPDATE SKIP LOCKED`.** When N workers poll the queue, SKIP LOCKED makes each one skip rows already locked by another transaction and grab the next free task — atomic claiming with *zero* contention on the hot row. It's the canonical DB-backed work-queue primitive, and it lets Postgres replace a dedicated queue service (Redis) for most agent workloads. The open-source **Postgres MCP Pro** (Crystal DBA, MIT, ~2.4k stars) exposes a Postgres backend to agents with index tuning, `EXPLAIN` analysis, and read-only safety modes — so an orchestrator can even tune the queue DB it runs on.

| Store | Locking | Claim mechanism | Use case |
|---|---|---|---|
| **SQLite (WAL)** | Global write lock (one writer) | CAS via `BEGIN IMMEDIATE` | Local, single-user, ≤ a handful of agents |
| **Turso / libSQL (MVCC)** | Row-level, checked at commit | Optimistic concurrent writes | Interleaved compute; kills `SQLITE_BUSY` |
| **Postgres** | Row-level | `FOR UPDATE SKIP LOCKED` | Many concurrent workers; atomic claiming at scale |

### Validate before you trust any store under parallel agents
Whatever backend you pick, a shared-state store is only safe if it survives concurrent chaos. Before relying on it, run a small stress gate: two dispatchers claiming the same queue (zero duplicate claims), a worker `SIGKILL`'d mid-claim (the stale claim must recover to a resolvable state, not corrupt the ledger), a complete-vs-reclaim race on one task (strict serializability — only one winner), and a baseline like 50 tasks / 5 workers / continuous heartbeats converging within a fixed time with zero orphans. If it can't pass these, no amount of feature work matters.

### Verdict
Prototype locally on SQLite (Max's instinct is correct), but **design the schema so the store is swappable** from day one — and when you outgrow it, the trigger and the target are clear: Turso for the smallest jump, Postgres + `SKIP LOCKED` for real concurrency.

---

## 6. The Hard Part: The Proactivity Problem

**None of these tools solve the thing Josh cares about most.**

They give you the **substrate** — queue, locks, registry, inbox, shared memory. But the behaviors you actually want — proactive briefing, communication, delegation, scope control, "training the next hire," avoiding overconfidence — still have to be **engineered**, via:
- an orchestrator / director agent,
- heartbeats and turn-taking,
- prompting and a curated `AGENTS.md`.

Even the closest-fit tool's roadmap lists *research-first workflow* and *main↔sub-agent knowledge sharing* as still-unsolved.

And the failure modes are real and documented, not hypothetical. Forensic audits of autonomous-agent PRs find agents routinely *overshoot scope* — bundling unrequested refactors, stylistic changes, and new features into one change ("technically competent, socially disruptive") — and a large share of rejected PRs *duplicate already-resolved work* because the agent has no repository-level situational awareness. (That last one is literally Josh's parallel-session problem: agents that don't know what the others already did.) Broader benchmarks confirm the root cause — even the strongest frontier model predicts real developer intent only ~14% of the time. So proactivity *without* guardrails actively backfires; the guardrails are in §7–§8.

> **Counterintuitive finding that saves effort:** A **human-curated `AGENTS.md` beats a machine-generated one.** Research suggests AI-written rules offer no benefit and can *marginally reduce* success rates. Don't auto-generate your agent instructions.

**The takeaway:** the plumbing is commoditized; the orchestration *intelligence* is where the real work — and any differentiation — lives. There is now a named methodology aimed squarely at building that intelligence — covered next.

---

## 7. The Complementary Axis: Loop Engineering

Everything above is about coordination — the *horizontal* problem of many agents/sessions/harnesses sharing state without colliding. **Loop Engineering** is the *vertical* problem: taking one agent and making it run autonomously, without you sitting in the loop. It's the named methodology for the exact layer §6 flagged as unsolved (the "orchestration intelligence"), so it belongs here as the second half of the answer.

### 7.1 What it is

A genuine, currently-hot framework — not vaporware. Addy Osmani (a Google AI lead) published the canonical **"Loop Engineering"** essay on ~June 8, 2026, organizing a debate sparked by Peter Steinberger's X post (~6.5M views) and echoing **Boris Cherny, head of Claude Code at Anthropic**, who says he no longer prompts Claude — he writes the loop.

- **Definition:** stop being the person who prompts the agent; design the system that prompts it. A *loop* is a recursive goal — you define a purpose, the agent iterates until done or hands off to you.
- **Five building blocks + memory** (Osmani's canonical framing): automations/triggers, isolated worktrees, skills/knowledge files, plugins/connectors/MCP, and sub-agents — plus persistent external state. Claude Code and Codex both have all five now.
- **The central claim:** the hard part is *not* autonomy. It's **verification, stopping conditions, and human-in-the-loop escalation.** A loop without a real verifier just produces slop faster.

> **Provenance note:** the pasted summary credited a @0xCodez tweet and a "14-step roadmap." The canonical source is Osmani's essay, and his own framing is *five building blocks + memory*. The "14 steps" are a community repackaging — useful, but not canon. Treat accordingly.

### 7.2 The canonical loop shape

From the Loop Engineering reference implementations, one full loop looks like:

`Schedule / trigger → Triage skill (find work) → Read + write STATE/memory → Isolated worktree → Implementer sub-agent → Verifier sub-agent (tests + gates) → MCP / Git / tickets → Human gate? → (safe / allowlisted: commit / PR / action | risky / ambiguous: escalate with full context) → back to schedule`

### 7.3 How it relates to this brief

| | This brief (coordination) | Loop Engineering (autonomy) |
|---|---|---|
| **Axis** | Horizontal — many agents not colliding | Vertical — one agent running itself |
| **Unit of work** | Sessions/harnesses on a shared board | One self-running loop |
| **"Multi-agent" means** | Parallel sessions across harnesses | Implementer + verifier sub-agents inside one loop |
| **Owns** | Cross-harness reachability, shared state, the data layer | Triggers, verification/gates, stopping conditions, escalation |
| **Hand-waves** | Verification + scheduling (underweighted) | State as "just `STATE.md`"; the local-vs-remote transport problem |

**Where they agree** (reassuringly — both grounded in the same real practice): sub-agents, MCP/connectors, git worktrees for isolation, external state files (`STATE.md` ↔ the shared-memory layer in §3.5), knowledge files (Cherny writes recurring lessons into `CLAUDE.md`/skills — the same principle as the human-curated `AGENTS.md` point in §6), and a start-small, skeptical temperament (Osmani himself flags token-cost blowups, quality drops, and slop).

**Where each fills the other's gap:**
- Loop Engineering supplies the **verifier/gate + scheduler** machinery this brief underweighted — and that's exactly the safety layer for Josh's *"scope creep and overconfidence"* worry. The gate **is** the guardrail.
- This brief supplies the **cross-harness bridge + data layer** Loop Engineering ignores. LE quietly assumes one loop in one environment; it says nothing about the local-stdio-vs-remote-HTTP constraint that defines the Claude-Code-↔-Claude-Web problem.

### 7.4 Net for the "CEO of agents" problem

Neither framework alone covers Josh's full vision; **stacked, they roughly do.** Loop Engineering turns each agent into a proactive, self-verifying *employee*; this brief gives those employees a shared *task board, inbox, and context* they can reach from both local and web. Proactivity (the vertical) plus coordination (the horizontal) is the actual shape of "a company made of agents."

---

## 8. Refined Plan / Recommendations

> *Scope note (Claude): these are options for the **separate** coordination project, not work items for `mcp-tool-cache`. Recommendation #1 — adopt existing tools rather than build — is also the scope-safe default that keeps this repo focused on the cache.*

1. **Cheapest test first.** Check whether **native worktrees + Agent Teams/subagents** already kill Problem (A). Don't build infrastructure you don't need.

2. **Trial before building.** For shared state, try **`agent-orchestration`** (closest to your spec) or **Beads Village** (if you want the mail/messaging primitive) before writing your own. At minimum, **steal the schema.**

3. **Keep two layers cleanly separate** — conflating them is the common mistake:
   - **Coordination** layer → queue / locks / registry / inbox.
   - **Semantic memory** layer → mem0 / OpenMemory MCP as the "shared brain."

4. **Build only the thin bridge.** The piece genuinely worth building for *your* dual-harness setup: a **remote coordination MCP server (HTTP transport) on a networked store**, so both local Claude Code *and* Claude Web/mobile can register, claim, message, and read shared context.
   - Low-effort path: **fork `agent-orchestration`** (MIT, TypeScript, already SQLite-backed) → swap the store for **libSQL/Turso or Postgres** → host it → wire it in as a **custom connector on claude.ai** *and* an **MCP server in Claude Code.**
   - This is the cross-harness "team board" you were actually reaching for — and it's the one thing off-the-shelf *local* tools structurally don't give you.

5. **Kill the naming-conflict pain directly** with a claim-based task queue + resource locks + **monotonic IDs / namespaces** in the shared DB (all present in the tools above).

6. **Combine both axes.** Build each unit of work as a Loop-Engineering loop (trigger → `STATE` → worktree → implementer → verifier → human gate), and run those loops *on top of* the shared coordination layer from §3–§4 so parallel loops don't collide and web/mobile can see the same board. Bake a real **verifier/gate** into every loop before letting it run unattended — per §7, that (not autonomy) is the hard part, and it's also your guardrail against the overconfidence/scope-creep Josh flagged.

7. **Put hard rails around proactivity** (cheap, high-leverage defenses against scope creep):
   - **Schema as the blast radius.** Don't give an agent a generic `write_file` tool — scope it to a sandboxed directory via the tool schema. The schema *is* the security boundary; a bounded tool can't run away as far.
   - **Adversarial peer review before commit.** Have a *different* model (or two) critique the proposed plan/diff specifically hunting for scope creep and over-engineering; merge only on consensus or a human OK. This is the verifier idea (§7) scaled to multi-model review.
   - **Deterministic wrapper around non-deterministic agents.** Keep the *orchestration* layer deterministic: log every tool call, state change, and heartbeat to an immutable audit ledger; if an agent goes silent, loops, or tries to widen its scope, auto-suspend it, release its locks back to the queue, and quarantine the task for review.
   - **Separate the roles.** A reactive "thinking partner" agent (no live tool access — can't mutate state) is safe to run wide open; an autonomous "executor" agent (cron/webhook-triggered, real tool access) must stay narrowly sandboxed. Don't let one tool do both jobs.

**One-line summary:** Not a shitty workflow, and not a non-existent solution — you'd half-reinvented a real category. The refinement is two-fold: *don't* build the commoditized local plumbing (adopt it, and build only the thin remote bridge that lets web/mobile sit at the same table as local), and *do* wrap each agent's work in a verified Loop-Engineering loop so the "employees" are actually proactive instead of waiting to be prompted.

---

## 9. Decision Points for the Call

- **Read vs. write across harnesses.** Do you need web/mobile to *write* to shared state, or only *read* it? This single decision determines whether you need the remote server at all, or just a periodic export. *(Read-only → much simpler; write → remote HTTP MCP server + networked store required.)*
- **How many concurrent local agents, realistically?** ≤10 → Tier-2 tooling is plenty; 15+ → reconsider the visual/Kanban model.
- **Which store, and when to move?** Start SQLite (WAL). Move to Turso/libSQL the moment web/mobile must share state; move to Postgres + `SKIP LOCKED` only if many workers will claim tasks concurrently. Don't pre-optimize past your actual agent count.
- **Adopt vs. fork vs. greenfield.** Adopt a mature Tier-2 tool for Problem (A); fork `agent-orchestration` for the remote bridge; greenfield only if both fail.
- **Where does the "director agent" live?** Local process, or a hosted always-on agent? Affects whether briefing/delegation can happen while your laptop is closed.
- **Maintenance risk tolerance.** Vibe Kanban is mature but its parent company sunset; the exact-fit MCPs are immature. Pick your poison consciously.
- **Verification strategy (per §7).** What's the gate for each loop — passing tests, a critic sub-agent, a metric threshold, an allowlist? Loop Engineering's core claim is that this, not autonomy, is the hard part. No credible gate → don't let the loop run unattended.
- **Autonomy ceiling.** How far do you actually want hands-off? Single-pass triage with a human gate, or multi-day self-correcting runs? This sets your token-cost exposure (which Osmani flags can swing wildly) and how much verifier/escalation machinery you need up front.

---

## Appendix A: Source List

**Exact-fit coordination MCPs**
- agent-orchestration (MIT, TS, SQLite) — https://github.com/madebyaris/agent-orchestration
- Beads Village (task queue + file locks + mail system) — https://mcp.aibase.com/server/1586804682578469105
- agent-board (Kanban + DAG + auto-retry) — https://github.com/quentintou/agent-board
- kanban-mcp (kanban task memory + web UI) — https://github.com/eyalzh/kanban-mcp

**Mature orchestrators / lists**
- Vibe Kanban (BloopAI, Apache-2.0, Rust) — https://github.com/BloopAI/vibe-kanban
- Vibe Kanban sunset note + comparison — https://www.augmentcode.com/tools/open-source-agent-orchestrators
- awesome-agent-orchestrators (dozens of tools) — https://github.com/andyrewlee/awesome-agent-orchestrators
- The Code Agent Orchestra — three-tier taxonomy (Addy Osmani) — https://addyosmani.com/blog/code-agent-orchestra/
- Polydev (tmux/WezTerm parallel orchestration) — https://github.com/shikihane/polydev

**Loop Engineering (the autonomy axis, §7)**
- Addy Osmani — Loop Engineering (canonical essay) — https://addyo.substack.com/p/loop-engineering
- cobusgreyling/loop-engineering (patterns, CLI tools, the loop flowchart) — https://github.com/cobusgreyling/loop-engineering
- The Neuron — Claude Code creators (Boris Cherny) on agent loops — https://www.theneuron.ai/explainer-articles/claude-code-creators-boris-cherny-and-cat-wu-explain-how-to-use-agent-loops/
- Pulumi — Stop Prompting, Design the Loop — https://www.pulumi.com/blog/stop-prompting-design-the-loop/
- SmartScope — What Is Loop Engineering (verification/stopping emphasis) — https://smartscope.blog/en/generative-ai/methodology/loop-engineering-agent-loops-2026/

**Native Claude Code parallelism**
- Claude Code worktrees v2.1.50 guide — https://claudefa.st/blog/guide/development/worktree-guide
- Claude Code Desktop redesign (parallel sessions/workspace) — https://miraflow.ai/blog/claude-code-desktop-redesign-parallel-sessions-routines-workspace-guide
- Git worktrees + Claude Code 2026 playbook — https://www.developersdigest.tech/blog/git-worktrees-claude-code-parallel-agents-guide

**Memory layer**
- OpenMemory MCP (local-first shared memory across tools) — https://mem0.ai/blog/introducing-openmemory-mcp
- State of AI Agent Memory 2026 — https://mem0.ai/blog/state-of-ai-agent-memory-2026
- Best agent memory frameworks 2026 (mem0 / Zep / Letta comparison) — https://atlan.com/know/best-ai-agent-memory-frameworks-2026/

**MCP-as-coordination-layer patterns**
- Multi-agent systems with MCP (Block's Goose, shared-state pattern) — https://www.pluralsight.com/resources/blog/ai-and-data/multi-agent-systems-mcp-AI
- AI Agent Teamwork: Multi-Agent Coordination Playbook (blackboard/hub) — https://www.jeeva.ai/blog/multi-agent-coordination-playbook-(mcp-ai-teamwork)-implementation-plan
- Microsoft Dev Blog — A2A communication on MCP — https://developer.microsoft.com/blog/can-you-build-agent2agent-communication-on-mcp-yes
- Survey of LLM Agent Communication with MCP (arXiv) — https://arxiv.org/pdf/2506.05364
- Coral Protocol (skip — token-based) — https://github.com/Coral-Protocol/coral-server

**Database concurrency & backends**
- Single-writer architecture with SQLite (global write lock) — https://www.bugsink.com/blog/database-transactions/
- SQLite concurrent writes & "database is locked" (benchmarks) — https://tenthousandmeters.com/blog/sqlite-concurrent-writes-and-database-is-locked-errors/
- Abusing SQLite to handle concurrency (1000+ jobs) — https://blog.skypilot.co/abusing-sqlite-to-handle-concurrency/
- SQLite in Production — real-world benchmark — https://shivekkhurana.com/blog/sqlite-in-production/
- "SQLite is the best database for AI agents" (one-file state, real autonomous agent) — https://dev.to/nathanhamlett/sqlite-is-the-best-database-for-ai-agents-and-youre-overcomplicating-it-1a5g
- Turso concurrent writes (MVCC, 4x) — https://turso.tech/blog/beyond-the-single-writer-limitation-with-tursos-concurrent-writes
- Postgres MCP Pro (Crystal DBA, MIT, ~2.4k stars — index tuning, EXPLAIN, safe SQL) — https://github.com/crystaldba/postgres-mcp

**Agent proactivity & scope creep (governance)**
- Where Autonomous Coding Agents Fail — forensic PR audit (scope overshoot, duplicate work) — https://medium.com/@vivek.babu/where-autonomous-coding-agents-fail-a-forensic-audit-of-real-world-prs-59d66e33efe9
- An Empirical Study of Proactive Coding Assistants (ProCodeBench — real-world intent prediction) — https://arxiv.org/abs/2605.05700

---

## Appendix B: Original Conversation Transcript

> Lightly cleaned for readability; substance preserved.

**max1234 — 12:22 PM**
hey josh tell me more about the shared agent state you mentioned in the pr

**josh — 12:40 PM**
I'll describe the problem since I don't have a real solution yet:

I use different harnesses with Claude, not because I want to, but because Claude is better at different tasks specific to the harness:

*Claude Code (PC, not cloud):* good at navigating repos, writing code, running tests, deploying; good at connecting with the Claude Chrome extension to navigate/interact with live webpages in real time; bad at making docx, PDFs, web search; good at making markdown files; good at reading/writing to Notion, Supabase, Linear; sus at managing local workspaces and merging changes properly in queue with other Claude Code sessions in parallel (sessions don't know each other exist).

*Claude Web:* good at web search, web browsing; good at making PDFs, docs; good at voice chat; always available on-the-go on mobile/browsers; very bad at reading GitHub repos; good at reading/writing to Notion, Supabase, Linear.

*Why this is a workflow problem:*
1. **Context Management:** Every time I want to research before I develop, I have to give Claude Web proper context — prompting Claude Code to "upload data to Notion/Supabase" and telling Claude Web to "look there and do this." It also means if I'm working on a repo in 3 parallel Claude Code sessions, I have to constantly poke and prod them to maintain a merge queue in Notion or Supabase so the repo stays clean. Even so, datemarked session log files or new docs may contain naming conflicts.

*Conclusion of problem:* Although there are custom harnesses/workflows that manage live context effectively, there seems to be no effective MCP tool that allows agents to message or queue actions for a single project. There's no team management platform for agents that I know of. Keep in mind, I may just have a shitty workflow — I haven't looked into this, but it's another contextual debt problem; 2026 version.

**josh — 12:45 PM**
Nutshell version: If I was the CEO of a company entirely made of agents, there's no way for me to throw ideas or commands at agents without getting bottlenecked by team management. My agents are shitty employees. They're not proactive with being briefed, communicating with each other, or preparing for retirement, training new hires, delegating tasks, or avoiding scope creep and overconfidence.

**josh — 12:52 PM**
*Why I think an MCP toolset is the solution:* MCP is available to many different kinds of LLMs. It's cross-platform — you don't have to be restricted to a single harness. Local agents could be assigned to do stuff too small, simple, or private to pay Claude to do.

*Problems with my reasoning:* I don't know if this solution already exists in a better form; I don't know the limitations of MCP; I don't know if such a tool would solve the "proactivity problem" with LLMs.

**max1234 — 12:54 PM**
I was kinda thinking the same thing. I was thinking it would be possible to have one local SQLite file like u said, then maybe have one AI agent solely for queueing/messaging and orchestrating multiple agents with the correct context correlating to their project file. Is that something you were thinking of? We should call about it today if you're open.

**josh — 1:01 PM**
SQLite is a good place to start for local tests, but I don't know how it holds up under high-speed edits/requests. Let me do some research today before we call.

---

*End of brief.*
