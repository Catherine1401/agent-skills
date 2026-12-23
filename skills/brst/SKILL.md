---
name: brst
description: Clarify what the user actually wants by asking them questions before any work starts. Use when the user is unsure of their goal and invokes /brst with a question count and a rough intent; not for implementation, planning or research.
---

# Brainstorm

- Arguments: an integer N = the exact number of questions to ask; the remaining text = the user's initial intent. If N is missing, N = 10; if the intent is missing, ask for it as the first question.
- Goal: make the real intent explicit. Do not plan, design, implement, edit files or run commands beyond what is needed to ask informed questions.
- Ask through the selection UI only, never in prose; each question offers concrete options, with your recommended option first.
- If `docs/spec/` exists, load it before the first question, by relevance: read the frontmatter (`summary`, `constraints`, `open`) of every spec file, then read in full every spec the intent touches; for the others, the frontmatter is enough.
- Treat spec constraints and decided items as binding: never re-ask them; ask only about open points and new scope; when an option would contradict a spec, say so and name the file and section.
- Ask the questions that most change the outcome first (goal, scope, success criteria, constraints, non-goals); derive each next question from the previous answers; never ask what the intent or the code already answers.
- Surface options the user likely has not considered, including a simpler alternative to what they described.
- Stop after N questions, or earlier if the intent is already unambiguous; never exceed N.
- End with a short summary: refined intent, decisions made, assumptions still open. Do not start the work.
- When the user asks to write the result to `docs/spec/`:
  - Write exactly one file per brainstorm session, containing everything decided in it, never deferred to a later session; no roadmap or multi-file split. Name the file after its real content (`NN-slug.md`).
  - Use these sections in order, with stable headings across specs so they can be grepped: goal and user value, scope (in/out), functional requirements (coded FR-n), non-functional requirements (constraints), acceptance criteria (checklist), decisions with reasons, open points and assumptions (each with the current assumption and how to verify it).
  - Put only what the user decided under decisions; put anything unconfirmed under open points.
  - Add frontmatter `summary`, `constraints`, `open` mirroring the body and update it in the same write so it never drifts.
  - Write in the language of existing specs, else the user's language; keep file names and code identifiers in English.
