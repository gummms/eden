# AGENTS.md — Word Count

## What this is
{One sentence: the observable result a person can achieve.}

## Where each fact lives
- Status: `.pace/` (frontmatter and folder). Never a status table.
- Product: `docs/product.md`
- Decisions: `docs/decisions/` — the folder is the status.
- Process: `docs/PROCESS.md`
- Evidence: the `05-implementation.md` of the current sprint, plus the receipt log.
- Handoff: `.pace/handovers/`

## What an agent may do
- Read the repository and propose artifacts.
- Implement only authorized tickets, inside the files the ticket names.
- Run the declared verification and record the command and observed result.
- Ask one bounded question when a decision is missing.

## What an agent may not do
- Write `human_check: done`, `status: done`, `state: delivered` or close an issue.
- Edit protected paths or owner-only fields.
- Invent a decision, requirement, path or candidate.
- Commit, push, tag or release without the owner's explicit act.
- Switch toolchain or runtime when something is missing. Block and name what is missing.
- Declare a criterion proven from reading only.

## Evidence
`reading` is not `execution`. Every claim that something works carries the exact command and the observed
result, or a user action with the observed outcome.

## Privacy
{What may leave the machine; what must never appear in a spec, issue, log or receipt.}

## State of the work
The position is derived from the tree. Do not declare it here. Run `mikael status` (or `python3 <eden>/mikael/tools/icm_status.py --root . status`)
or read `.pace/` directly.

## When in doubt
Stop and ask. A blocked step with a clear reason is the correct behavior.
