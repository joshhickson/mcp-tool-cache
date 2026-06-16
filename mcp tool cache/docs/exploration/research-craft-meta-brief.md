# The Craft of Research
### A Meta-Brief on Doing Research Well — for Humans

> ⚠️ **Off-scope reference — read first (added by Claude, 2026-06-15).** This brief is about how *humans* do research well; it is **not** about `mcp-tool-cache` or its roadmap, and nothing in it is project scope. It's kept only for the through-line in §6 and as a personal reference — the one directly transferable piece is the verification-discipline lesson in §4. **Recommendation: this belongs in a personal/notes repo rather than a shipping tool's repo,** and is flagged for relocation out of this project.
>
> **Purpose:** A standalone reference on how a *person* becomes a strong researcher, centered on Vivek Nair's viral 2026 framework and expanded with the canonical literature it draws on. Where the earlier briefs in this series were about getting **agents** to do work well, this one is about the upstream skill that makes all of that worth anything: getting **yourself** good at generating novel, high-value insight under uncertainty.
>
> **Date:** June 15, 2026
> **Status:** Reference brief
> **Anchor source:** Vivek Nair (@itsreallyvivek), Member of Technical Staff at Anthropic — long-form X post, June 10, 2026 (~3.3M views; reposted across the AI/research community, including by the former Qwen lead).
> **TL;DR:** Research excellence is not innate genius, trend-chasing, or performative busyness. It's a **stack of small, trainable micro-skills** — problem selection, reading, writing, fast loops, looking at raw data, breadth, collaboration, and long-term commitment — that compound into taste, speed, and clarity. Nobody teaches these explicitly, so most people learn to *look like* a researcher instead of *being* one. This brief makes the stack explicit and grounds each skill in the people who did it best.

---

## Table of Contents

1. [The Premise: Research Is a Trainable Craft](#1-the-premise-research-is-a-trainable-craft)
2. [The Eight Micro-Skills (Expanded)](#2-the-eight-micro-skills-expanded)
3. [The Masters' Toolkits](#3-the-masters-toolkits)
4. [Anti-Patterns: How "Looking Like a Researcher" Fails](#4-anti-patterns-how-looking-like-a-researcher-fails)
5. [A Starter Practice Plan](#5-a-starter-practice-plan)
6. [The Through-Line to the Agent Briefs](#6-the-through-line-to-the-agent-briefs)
7. [Appendix: Source List](#appendix-source-list)

---

## 1. The Premise: Research Is a Trainable Craft

Nair's framing is blunt: nobody really teaches you research. You get a desk, a problem someone else picked, and a vague instruction to produce something novel. So most people reverse-engineer the job from what they can *see* — papers, threads, announcements — and end up learning **how to look like a researcher rather than how to be one.** The actual skill is a stack of smaller, learnable abilities most people never deliberately practice.

This demystifies the "black box" of research talent, and it lines up with everyone who has written seriously on the subject:

- **Richard Hamming** said he became fascinated by the difference between *those who do* and *those who might have done* — and concluded the gap was mostly habit and choice, not raw ability.
- **Paul Graham** argues taste and curiosity are *developable*, not gifts you're born with: "taste is subjective" is the lazy excuse that prevents you from improving.
- **Claude Shannon** noted that a small fraction of people produce most of the important ideas — but the *catalysts* (motivation, dissatisfaction with the status quo, a handful of attack methods) are entirely trainable.

The through-line: stop performing the role, start drilling the components.

---

## 2. The Eight Micro-Skills (Expanded)

Nair's practical core is roughly eight habits. Each is presented here as **what it is → why it matters → how to practice → what the masters say.**

### 2.1 Choose your own problems

**What.** The single highest-leverage habit: learn to identify and *own* important, solvable problems instead of accepting whatever was handed to you.

**Why.** Hamming's most-quoted line is that if you don't work on an important problem, you're unlikely to do important work. He ran a now-legendary Friday "great thoughts" lunch where the standing question was: *what are the important problems in your field, and why aren't you working on them?* The point isn't grandiosity — it's that effort is roughly constant whether the problem matters or not, so problem selection dominates your output.

**How.**
- Keep a written list of candidate problems and revisit it constantly (see Feynman's "twelve problems," §3).
- Apply a feasibility × importance filter. Uri Alon's "How to Choose a Good Scientific Problem" frames the sweet spot as problems that are both genuinely interesting *and* actually doable with your tools and time — not the biggest problem, the *ripe* one.
- Graham's test for interest: *what are you excessively curious about — curious to a degree that would bore most other people?* Strange, strong tastes point at unworked ground.
- Reach the frontier of a field, then look for the gaps and irritations at the edge. That's where ownable problems live.

**Masters.** Hamming (important problems, "plant acorns that can grow into oaks"); Graham (aptitude + deep interest + scope; "excited curiosity is the engine and the rudder"); Alon (the feasible-and-interesting window).

### 2.2 Upgrade your inputs — read better, not more

**What.** Improve *how* you consume literature and prior work; go well beyond surface scanning.

**Why.** A researcher spends hundreds of hours a year reading, yet reading is almost never taught. Hamming's version: when you read, it's not the amount, it's the *way* you read that counts.

**How — Keshav's three-pass method** (the standard technique among working researchers):
- **Pass 1 (5–10 min):** title, abstract, intro; section headings; glance at the math; conclusions; skim references. Then *decide* whether to continue. Use the "5 C's" — Category, Context, Correctness, Contributions, Clarity.
- **Pass 2 (~1 hr):** read carefully but skip proofs; study every figure, table, and graph (the figures often *are* the paper); flag references worth chasing. You should now be able to summarize it in your own words.
- **Pass 3 (several hrs):** virtually re-implement it. Reconstruct the work from scratch, challenging every assumption. This is the level that builds real depth and lets you spot what the authors got wrong.
- Always read **with a purpose** — to solve a problem, not to "finish the reading."
- Read **old, foundational papers**, not just the feed. Hamming deliberately became a book reviewer so he'd be forced to range widely instead of doom-reading magazines.

### 2.3 Write everything down

**What.** Treat writing as a *thinking tool*, not just an output for publication — notes, drafts, observations, dead ends.

**Why.** Externalizing thought clarifies it and builds a compounding personal knowledge base. Hamming kept reviewing his own notes specifically because writing is how lessons "sink in." The act of writing forces the vagueness out of an idea.

**How.**
- Keep a running research log: hypotheses, what you tried, what happened, what surprised you. Date everything.
- One page (or file) per open problem, à la Feynman, so new inputs have somewhere to land.
- Write the explanation you'd give a smart colleague — if you can't write it clearly, you don't yet understand it (this is the Feynman technique, §3).
- Capture negative results. They're where most of the real information is, and they're the first thing you'll forget.

### 2.4 Tighten the experimental loop

**What.** Compress the cycle of idea → experiment → observation → iteration. Build systems for fast feedback.

**Why.** Your rate of learning is set by how many informative loops you can run per day. Slow loops don't just waste time; they let you forget context between iterations and dull your intuition.

**How.**
- Build an end-to-end skeleton first and get a *dumb baseline* working before optimizing anything (Karpathy's recipe, §3).
- Simplify aggressively — fix the random seed, shrink the dataset, strip the problem to a version that runs in seconds, then add complexity back (this is Shannon's *simplification* method applied to experiments, §3).
- Predict the result *before* you run it. A wrong prediction is the cheapest, sharpest learning signal you can get, and over time it's what builds "taste."
- Invest in tooling that removes friction from the loop; the payoff compounds across every future experiment.

### 2.5 Stare at the raw data and outputs

**What.** Spend real time looking directly at raw inputs, raw outputs, and failures — before rushing to summary statistics or conclusions.

**Why.** Andrej Karpathy's first rule for training neural nets is *"become one with the data"* — he spends *hours* scanning thousands of examples, learning their distribution and spotting patterns, before writing any model code. His second rule is the reason it matters: neural-net training (and most empirical work) **fails silently** — nothing throws an error, the numbers just quietly lie. Aggregates hide the failure; individual examples reveal it.

**How.**
- Before modeling: read hundreds of raw examples by hand. Note duplicates, label noise, weird distributions, corrupt cases.
- After every run: read the actual outputs and the *worst* errors, not just the metric. The metric tells you *that* something is wrong; the examples tell you *what*.
- Distrust a clean number you didn't sanity-check against raw cases. Verify loss at initialization; add significant digits to your eval; keep a human baseline in mind.

### 2.6 Explore adjacent subfields and old work

**What.** Deliberately wander into neighboring fields and foundational older papers to avoid getting stuck at a local maximum.

**Why.** Breakthroughs disproportionately come from importing a tool from one field into another. Feynman's habit of cross-pollination was famous; Hamming's "open door" argument is the institutional version — people who stay exposed to the wider world occasionally catch a clue about what actually matters, while the heads-down specialist drifts onto slightly-wrong problems.

**How.**
- Keep one "off-topic" paper or talk in rotation each week.
- When stuck, ask which *other* field has already solved your structural problem, then go borrow their solution (Shannon's *find a similar problem* method, §3).
- Mine old papers: the foundational work is often clearer, less crowded, and full of abandoned ideas worth reviving.

### 2.7 Find sharp collaborators

**What.** Cultivate relationships with strong, critical colleagues who will challenge you.

**Why.** Hamming was emphatic that a lunch conversation with good colleagues is often worth more than a trip to the library, and that open-door researchers — the ones who stay in contact with sharp peers — correlate strongly with those who do important work. Critique compounds your taste faster than solo effort.

**How.**
- Seek collaborators who disagree with you well — people who will tell you a problem is boring or an experiment is flawed *before* you sink a month into it.
- Trade work-in-progress, not just finished results. Early feedback is where collaboration pays.
- Be the collaborator you want: read others' drafts, ask sharp questions, share leads.

### 2.8 Commit for the long term

**What.** Sustained, patient depth in an area — while staying open to switching when something genuinely more exciting appears.

**Why.** Real breakthroughs come from compounding, not hype cycles. Hamming compared accumulated knowledge and effort to **compound interest**: consistent, directed work builds a "style" and a moat that intensity alone never matches. Graham's version: *consistency of effort matters more than intensity of effort.*

**How.**
- Pick something you can stay excessively curious about for years, and let "exciting" and "important" converge over time.
- Default to depth, but don't confuse loyalty to a *field* with loyalty to a *problem* — if a better problem appears mid-stream, Graham says switch without guilt.
- Protect the compounding: manage your environment to cut distractions (Hamming dropped low-value reading; the modern equivalent is ruthlessly pruning your feeds and notifications).

---

## 3. The Masters' Toolkits

The three figures Nair invokes each leave behind something concrete and reusable.

### Hamming — *You and Your Research* (Bell Labs / Bellcore, 1986)
The canonical talk on having a high-impact career. Core lessons:
- **Work on important problems** — and keep a mental list of what they are.
- **Open door vs. closed door:** closed-door people are more productive *this week* but tend, a decade later, to be working on slightly-wrong problems; open-door people catch clues about what matters. Aim for balance, leaning open.
- **Courage and tolerance for ambiguity:** *if you believe too much you'll never see the flaws; if you doubt too much you'll never start.*
- **Compounding:** small consistent investments in knowledge and tools become your edge.
- **Study your successes** (and others'): reverse-engineer *why* things worked and adapt the transferable parts to your own style.

### Feynman — the curiosity engine
- **Twelve favorite problems** (via Gian-Carlo Rota): keep ~a dozen open problems permanently in the back of your mind. Every new trick or result you encounter, test against all twelve. Occasionally one fits, you solve something others couldn't, and it looks like genius — it's really a filing system for serendipity.
- **The Feynman technique:** explain it simply, as if teaching a beginner. The points where your explanation breaks down are exactly the gaps in your understanding.
- **Play and cross-pollination:** by his own telling, idly working out the wobble of a spinning cafeteria plate fed directly into the rotation work that led to his Nobel-winning QED. Follow curiosity even when it looks unserious.

### Shannon — *Creative Thinking* (Bell Labs, 1952)
A near-lost talk laying out a literal toolkit of problem-attack methods. When stuck, run through:
1. **Simplify** — strip the problem to its essentials, solve that, then add the complications back.
2. **Find a similar problem** — map yours onto one already solved, possibly in another field.
3. **Structural decomposition** — break it into micro-problems, solve one, build up (divide and conquer).
4. **Generalize** — remove a simplifying assumption; the more general problem is sometimes clearer.
5. **Invert** — work backward from the answer you want. (Shannon designed a circuit by running the desired output back through feedback until it matched the input.)

Plus three attitudes: **motivation and dissatisfaction** with how things currently are; **incubation** (hand hard problems to your unconscious and step away); and the practical trick — *keep several interesting problems live at once, and always work on the most interesting one* — which also solves the hardest meta-skill: knowing when to abandon a problem.

---

## 4. Anti-Patterns: How "Looking Like a Researcher" Fails

The failure modes are mostly the inverses of the eight skills:

- **Cargo-culting the visible artifacts.** Imitating the *style* of papers and threads without the underlying craft — Nair's central warning.
- **Accepting handed-down problems forever.** Comfortable, and a near-guarantee of tangential work (Hamming).
- **Reading for volume or completion.** Plowing through papers start-to-finish with no purpose and no passes, retaining nothing.
- **Closed-door over-optimization.** Maximizing this week's output while drifting away from what matters.
- **Trusting silent numbers.** Jumping from a metric to a conclusion without ever looking at raw outputs or worst-case errors — and getting quietly fooled.
- **Hype-chasing.** Hopping trends so fast nothing ever compounds.
- **Performative busyness.** Confusing motion and activity with insight.
- **Inability to feel stupid.** Martin Schwartz's "importance of stupidity": real research means living at the edge of your competence, perpetually confused. Treat that feeling as the job, not as failure.

> **Worked example (a live one).** A polished AI-generated research report on multi-agent architecture got the verifiable parts *exactly right* (it correctly described Postgres MCP Pro — real, MIT-licensed, ~2.4k stars — and the `FOR UPDATE SKIP LOCKED` queue pattern). But its showcase "result" — five agents reconstructing SQLite in five languages to byte-identical files passing 99.9% of tests — could not be found anywhere; the famous *real* version of that story is the opposite, a cautionary tale where an LLM reimplementation ran ~20,000× slower because it reproduced the system's shape but missed one load-bearing invariant. The report had stitched a real failure into a fake triumph, alongside unverifiable statistics and a named "framework" no one could confirm. This is two anti-patterns at once — **cargo-culting the visible artifacts** (the *form* of authoritative research) and **trusting silent numbers** — and it's why a Keshav pass-3 (reconstruct and challenge every claim) matters most precisely when the prose is most confident. The polish makes verification *more* necessary, not less.

---

## 5. A Starter Practice Plan

Concrete, low-friction ways to begin this week — one per skill:

1. **Problems:** start your list of ~12 open problems. One file per problem.
2. **Reading:** adopt Keshav's three passes on the next paper you open; do Pass 1 and *decide* before reading further.
3. **Writing:** keep a dated research log starting today; write one paragraph explaining your current problem to an imaginary beginner.
4. **Loops:** take your slowest experiment and make a toy version that runs in under a minute.
5. **Data:** spend one uninterrupted hour reading raw inputs/outputs by hand — especially the failures.
6. **Breadth:** queue one paper or talk from a *neighboring* field.
7. **Collaborators:** schedule one conversation with someone who'll tell you your idea is wrong.
8. **Commitment:** pick one problem to stay with for a full quarter, and prune two distractions to protect the time.

Then, before each new study, run the **prediction drill**: write down what you expect to happen and why. Compare afterward. That single habit, repeated, is most of what "taste" actually is.

---

## 6. The Through-Line to the Agent Briefs

This brief is the human mirror of the agent work earlier in the series, and the same primitives keep recurring — which is the point:

- **Tight feedback loops** (§2.4) are exactly what Loop Engineering automates for agents (trigger → act → *verify* → iterate). A human who can't run fast, honest loops can't design good ones either.
- **Writing everything down** (§2.3) is the human `STATE.md` — externalized, persistent context — and the same reason agents need a shared memory layer.
- **Staring at raw outputs** (§2.5) is the human version of a verifier/gate: empirical work fails silently whether a human or an agent is driving, so *someone* has to look.
- **Problem selection and taste** (§2.1) are the one part that doesn't automate. Agents can run the loops; deciding *which* problems are worth pointing them at is the irreducibly human leverage — and it's a trainable skill, not a gift.

Put simply: the better you are at the craft in this brief, the better you can direct a company of agents. Proactive *agents* are worthless if the human at the top has bad taste about what matters.

---

## Appendix: Source List

**Anchor**
- Vivek Nair (@itsreallyvivek), "how to be good at research" — X post, June 10, 2026 — https://x.com/itsreallyvivek/status/2064686372737454155
- Community write-up / context (36Kr) — https://eu.36kr.com/en/p/3854041903322372

**The three masters (primary texts)**
- Richard Hamming, *You and Your Research* (Bellcore, 7 Mar 1986) — full transcript: https://www.cs.virginia.edu/~robins/YouAndYourResearch.html
- Feynman's "twelve favorite problems" (via Gian-Carlo Rota) — overview: https://fortelabs.com/blog/12-favorite-problems-how-to-spark-genius-with-the-power-of-open-questions/
- Claude Shannon, *Creative Thinking* (Bell Labs, 20 Mar 1952) — transcript: https://jamesclear.com/great-speeches/creative-thinking-by-claude-shannon ; analysis of the methods: https://spinlab.me/2017/07/30/claude-shannons-1952-lecture-on-creative-thinking/

**Practical methods**
- S. Keshav, *How to Read a Paper* (three-pass method, SIGCOMM CCR 2007) — paper: https://dslsrv1.rnet.missouri.edu/resources/HowToReadAPaper.pdf ; walkthrough: https://richardmathewsii.substack.com/p/three-pass-research-literature-review
- Andrej Karpathy, *A Recipe for Training Neural Networks* ("become one with the data"; "fails silently", 2019) — https://karpathy.github.io/2019/04/25/recipe/

**Problem selection & research taste**
- Paul Graham, *How to Do Great Work* (2023) — annotated summary: https://amandalmia18.medium.com/how-to-do-great-work-by-paul-graham-annotated-3ec241e79764
- Michael Nielsen, *Principles of Effective Research* (2004)
- Uri Alon, *How to Choose a Good Scientific Problem* (Molecular Cell, 2009)
- Martin A. Schwartz, *The importance of stupidity in scientific research* (J. Cell Sci., 2008)
- Curated reading list anchored on Hamming (further essays) — https://gwern.net/doc/science/1986-hamming

---

*End of brief.*
