---
name: icm-conduct
description: Use when you need to determine the current ICM step, the next authorized act, what blocks it, and which gate applies. Reads the tree; never changes a status.
---

# ICM conduct

Adapted from Machina Gygax, skills/icm-conduct/SKILL.md, CC BY 4.0. Changes: tool paths point to Mikael's copy; imported at commit 21b9591.

## Use when
- A session starts and you need the current position.
- The owner asks "where are we?" or "what is next?".
- You are about to write an artifact and need to know which step owns it.
- A receipt is stale and you need to know whether to re-run the gate.

## Read
1. `AGENTS.md` and `docs/PROCESS.md` (the local rules).
2. The epic and sprint cards under `.pace/`.
3. The step files and their frontmatter.
4. `docs/decisions/_proposed/` and the decision log.
5. The receipt log beside the current scope.

## Do
1. Run the derivation in [`methodology/05-icm.md` §5.6](https://github.com/gummms/machina_gygax/blob/21b95911c4ffad3dfa378ec646f1698c33145b37/methodology/05-icm.md), or `mikael status`.
2. Validate the tree first. A position derived from an invalid tree is a guess.
3. Report: current epic/sprint/step, its gate, the last receipt and its freshness, open issues, blockers.
4. Name the **next authorized act** and who may perform it. If the only remaining act is the owner's, say so;
   do not invent a step.
5. If an artifact changed after the last verdict, say `stale` and name the files.

## Do not
- Write `status:`, `human_check:`, `state:` or a receipt.
- Open or close a sprint, or move a decision out of `_proposed/`.
- Treat a convenience index or a dashboard as truth.
- Guess a position when validation fails; report the inconsistency.

## Output
```text
position: <epic>/<sprint> · <step>
gate: <name> · receipt: <id> · freshness: current|stale|no_receipt|no_artifact
blockers: <list or none>
next act: <one action> — <who>
```
