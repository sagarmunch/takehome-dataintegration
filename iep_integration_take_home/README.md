# Journify Learning — Integration Engineer Take-Home

## Purpose

This exercise tests how you approach **messy, real-world data integrations** — the kind we deal
with when ingesting special education (IEP) data exported from external systems.

It is deliberately **small**. We care about your **judgment, reliability instincts, and
trade-off reasoning** far more than about how much code you write. A small, safe, well-explained
solution beats a large generic framework that quietly imports bad data.

> A good mental model: a teammate has to run this batch unattended at 2am and trust the result.

## Timebox — please read this carefully

> **Please spend no more than 2–3 hours total.** This is a hard cap, not a target.

We have intentionally scoped this so it fits in 2–3 hours. If you are running low on time,
**stop coding and write down what you would have done** in your README. We would rather see a
small working core plus clear notes than a half-finished large system. Do **not** polish,
over-engineer, or build for districts that don't exist yet.

Suggested budget:

- ~30 min — read the data, plan your canonical model
- ~75 min — parse + map both sources, validate, classify errors vs warnings, write the sync summary
- ~30 min — emit canonical records + a small sample of vector + graph records
- ~15 min — write your README notes

## AI tools policy

> You may use AI tools, but you are responsible for every line of code and every design
> decision. In the walkthrough, we will ask you to explain your implementation and modify
> parts of it live. Please include a short note in your README describing whether you used
> AI assistance and how you reviewed, tested, or changed the output.

## Context

Journify ingests IEP data that districts export from external systems. The data includes
students, IEP goals + goal text, baselines / present levels, accommodations, disability
category, grade level, and case managers.

These exports are messy: some systems give normalized CSVs, others give one flat denormalized
report; some provide stable IDs and others don't; values are inconsistent; fields are missing;
rows can be duplicated.

For this exercise, **assume the files have already been downloaded from SFTP.** You do **not**
need to implement SFTP, credentials, or scheduling. Everything is in `data/`.

## Provided data

Two fake source systems live under `data/`. Each has a `previous/` and a `current/` snapshot.
The **previous** snapshots are mostly clean; the **current** snapshots contain the messiness.

### 1. `frontline_like` (structured, two files)

- `frontline_students_<date>.csv`
- `frontline_goals_<date>.csv`

Students and goals are separate. Goals link to students by `frontline_student_id`. This source
**does** provide stable IDs (`frontline_student_id`, `frontline_goal_id`).

### 2. `siras_like` (denormalized, one flat file)

- `siras_flat_export_<date>.csv`

Each row is **one student-goal pair**, so a student with multiple goals appears on multiple
rows. This source has **no stable goal ID** — only an `Annual Goal #`, which is **not unique on
its own**. You'll need to decide how to build a stable identity for these goals.

## What to build

A small ingestion prototype. You do **not** need a real Postgres, vector DB, or graph DB —
**local JSON / CSV / SQLite output is fine.** We want to see the *shape* of what you'd upsert.

1. **Parse** both source formats.
2. **Map** both into one simple **canonical model** (students, goals, accommodations, case
   manager assignments).
3. **Validate** the data and **classify** each issue as a **critical error** or a **warning**.
4. **Compare** current vs previous at a basic level — at minimum, detect records that are
   **new**, **changed**, or **disappeared**. Keep this simple.
5. Produce a **sync summary** JSON (see `schemas/sync_summary.schema.example.json`).
6. Produce your **canonical records** as local output (JSON / CSV / SQLite).
7. **Vector documents** — emit a handful of JSONL records you'd send to an embedding service
   (do **not** call an embedding API). See `schemas/vector_documents.example.jsonl`. In your
   README, briefly answer: what becomes a document, how do you avoid duplicates on re-run, and
   what metadata do you attach?
8. **Knowledge graph** — emit a few example nodes + edges (see the two `schemas/knowledge_graph_*`
   files). A small sample plus a sentence on your reasoning is plenty.

You do **not** need full coverage for #7 and #8 — a representative sample that shows your
intended structure is the goal. Don't spend more than ~30 minutes here.

## What "done" looks like (checklist)

- [ ] I can run your code with a documented command.
- [ ] It reads both sources and writes a **sync summary** with status, counts, errors, warnings.
- [ ] Canonical records are written somewhere local.
- [ ] At least one **critical error** and several **warnings** are correctly classified.
- [ ] A small sample of vector docs and graph nodes/edges exists.
- [ ] Your README answers the short design questions below.

## Design questions — answer briefly in your README

Keep answers short (a few sentences each). We'll go deeper live.

1. What did you treat as **required vs optional** fields, and what makes an issue a **critical
   error vs a warning**?
2. How did you handle **identity and idempotency** — especially the `siras_like` goals that have
   no stable ID? What stops you from creating duplicates on a re-run?
3. How did you handle **records that disappeared** between previous and current (delete vs
   inactivate)?
4. What should go into the **vector DB** vs the **knowledge graph**, and why?
5. What would you **generalize** after onboarding 2–3 more districts, and what did you
   intentionally **not** build yet?
6. What would you **push back on** with the district or IEP vendor?
7. Did you use **AI tools**? If yes, how did you review, test, or modify the output?

## Submission

Please send, **at least 24 hours before the walkthrough**:

- A **GitHub repo link** or a **zip** of your solution
- **Setup / run instructions**
- Your **README / design notes** (the questions above)
- Any **generated outputs**

The ~45 minute walkthrough is **candidate-led**: the main goal is for **you to present your
solution to us**. Please come prepared to drive the session — walk us through your approach, the
trade-offs you made, and your design decisions, ideally running your code and showing the
outputs live. You don't need slides; presenting directly from your code and README is perfect.

Please make sure your code **actually runs** beforehand, since running it and showing the
outputs is part of the presentation. You won't need to memorize anything — just be ready to
navigate and reason about your own solution. We'll ask follow-up questions as you go, and we may
*optionally* ask you to make one small change live if there's time, but that is not required and
not the focus.

Good luck, and have fun with the messy data.
