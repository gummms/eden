#!/usr/bin/env python3
# Adapted from Machina Gygax onboarding/generate_reference.py, write_project_scaffold() (MIT, Copyright (c) 2026
# Machina Gygax contributors; full notice in mikael/LICENSE-machina-gygax.md). Changes: rewritten to fill
# mikael/templates/ instead of inline strings; the tree follows the rigor matrix (onboarding/03-assembly.md
# §2.2) and records the delivery type's first proof (§2.1); installs the role roster for one harness
# (mikael_roles.py); never overwrites.
"""Scaffold a project for Mikael's method at a rigor level.

    python3 mikael/tools/mikael_setup.py <target> --name NAME --rigor light|standard|high --delivery TYPE

Standard library only. Refuses a target folder that is not empty. Writes no status beyond the initial
`open` / `conditional` / `not-applicable` values; only the owner closes a gate.
"""

from __future__ import annotations

import argparse
import re
import shutil
import sys
from pathlib import Path

import mikael_roles

TEMPLATES = Path(__file__).resolve().parent.parent / "templates"

RIGORS = ("light", "standard", "high")
UI_DELIVERIES = {"web", "desktop", "game"}  # the design role switches on only for a user-facing surface
GRAPH_IGNORE = [".pace/", "docs/", ".claude/", ".omp/", "AGENTS.md", "CLAUDE.md", "DESIGN.md", "PRODUCT.md"]

# onboarding/03-assembly.md §2.1: what usually proves a delivery, and what does not.
DELIVERY = {
    "web": ("the real browser flow, an e2e test of the critical journey, accessibility", "a static screenshot"),
    "api": ("an observed request and response, the contract, an error and an authorization case", "\"the endpoint exists\""),
    "cli": ("a command with a real input and its exit code", "the help text"),
    "data": ("counts, a sample, a reconciliation, idempotency", "\"the job ran without error\""),
    "automation": ("a real event and its observed effect; failure and retry", "\"the integration is configured\""),
    "desktop": ("the installed app, the real flow, IPC and persistence", "\"the build compiles\""),
    "game": ("someone plays the main loop; save and resume", "\"the menu opens\""),
    "other": ("a command or user action and an observed result", "a plausible description"),
}

# Steps a light project usually skips (onboarding/03-assembly.md §2.2). The scaffold leaves them open: marking a
# step not-applicable is the owner's act when the tree reaches it (icm_status rejects a finished step after an
# unfinished one), so each gets a note with the rule that keeps it required.
LIGHT_SKIPS = {
    "02-domain": "decisions can go straight to docs/decisions/; keep this step once a term needs a shared definition",
    "04-tickets": "one slice needs no tickets; the step becomes required the moment there are two slices",
    "06-review": "no separate review; the step becomes required when there is a quality risk",
}

# What each rigor level adds (onboarding/03-assembly.md §2.2).
RIGOR_ROWS = {
    "light": ("01, 03, 05, 07 (02, 04, 06 not applicable until needed)", "no", "no", "only the ones that hurt"),
    "standard": ("all seven", "optional", "optional", "yes"),
    "high": ("all seven; 05 runs the bounded loop; 06 by an independent reviewer", "yes (`.pace/gate/gates.json`)", "yes", "yes, with a log"),
}


def slugify(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return slug or "project"


def render(name: str, values: dict[str, str]) -> str:
    text = (TEMPLATES / name).read_text(encoding="utf-8")
    for key, value in values.items():
        text = text.replace(key, value)
    return text


def light_note(text: str, reason: str) -> str:
    """Puts the light-rigor note under the first heading."""
    head, sep, rest = text.partition("\n# ")
    title, nl, body = rest.partition("\n")
    note = (f"\n> Light rigor: when the tree reaches this step, the owner may set `status: not-applicable`, "
            f"`human_check: done` and one line of reason: {reason}.\n")
    return f"{head}{sep}{title}{nl}{note}{body}"


def roster(rigor: str, delivery: str) -> list[str]:
    roles = ["00-lead", "42-implementation", "60-review"]
    if rigor != "light":
        roles.append("10-discovery")
    if delivery in UI_DELIVERIES:
        roles.append("15-design")
    return sorted(roles)


def process_extra(rigor: str, delivery: str, harness: str, roles: list[str]) -> str:
    steps, receipts, guard, decisions = RIGOR_ROWS[rigor]
    proof, not_proof = DELIVERY[delivery]
    verifier = ("`node scripts/check-ui.mjs <every built page>`: overflow at 360/768/1440, control names, focus, "
                "reduced motion, units, images, console errors. Exit 2 = findings"
                if delivery == "web" else
                "none bundled. `00-lead` records the project's own check command in `docs/ARCHITECTURE.md`")
    loop = ("the `build-loop` workflow (`.claude/workflows/build-loop.js`)" if harness == "claude-code"
            else "`00-lead`, spawning one fresh subagent per round")
    return (
        "\n## Rigor and delivery\n\n"
        "| Setting | Value |\n| --- | --- |\n"
        f"| Rigor | {rigor} |\n| Steps in play | {steps} |\n| Receipts and judge | {receipts} |\n"
        f"| Guard or hook | {guard} |\n| Decisions in `docs/decisions/` | {decisions} |\n"
        f"| Delivery type | {delivery} |\n| What proves a delivery | {proof} |\n| What does not | {not_proof} |\n"
        f"| Harness | {harness} |\n| Roster | {', '.join(f'`{r}`' for r in roles)} |\n"
        "\n## Tools\n\n"
        "| Tool | Use |\n| --- | --- |\n"
        f"| Verifier | {verifier} |\n"
        "| Code graph | `graphify` CLI, if installed (the `tooling` skill); otherwise `grep` |\n"
        "| State and gates | `mikael status`, `mikael next`, `mikael gate --step NN` |\n"
        "\n## Routing\n\n"
        "- `mikael next` names the step; the role that owns its file does the work.\n"
        "- One task, one fresh agent. Spawn prompts name the task and the files; never a decision the role owns.\n"
        f"- Step 05 runs as a bounded loop ({loop}): at most 4 rounds, inside 05 only, after the owner "
        "approves `04-tickets`. The owner's gates after `03-spec` and `06-review` stay.\n"
        "- Lessons behind these rules: `docs/lessons/`.\n"
    )


def scaffold(target: Path, name: str, rigor: str, delivery: str, owner: str, harness: str = "claude-code") -> list[str]:
    if target.exists() and any(target.iterdir()):
        raise SystemExit(f"error: {target} is not empty; mikael_setup never overwrites")
    slug = slugify(name)
    roles = roster(rigor, delivery)
    epic, sprint = f"e01-{slug}", f"s01-{slug}"
    values = {
        "{project}": name,
        "{owner}": owner,
        "e{NN}-{slug}": epic,
        "s{NN}-{slug}": sprint,
        "e{NN}": "e01",
        "s{NN}": "s01",
        "{slug}": slug,
    }
    epic_dir = f".pace/epics/{epic}"
    sprint_dir = f"{epic_dir}/sprints/{sprint}"
    files: dict[str, str] = {
        "AGENTS.md": render("AGENTS.md", values),
        "docs/PROCESS.md": render("PROCESS.md", values) + process_extra(rigor, delivery, harness, roles),
        "docs/ARCHITECTURE.md": ("# Architecture\n\nWritten by `00-lead` from `03-spec`: the current architecture and "
                                 "binding decisions only. Status lives in `.pace/`.\n"),
        ".graphifyignore": "\n".join(GRAPH_IGNORE) + "\n",
        ".gitignore": "graphify-out/\n__pycache__/\n",
        f"{epic_dir}/README.md": render("epic.md", values),
        f"{epic_dir}/01-grilling.md": render("step-grilling.md", values),
        f"{sprint_dir}/CONTEXT.md": render("sprint.md", values),
    }
    steps = [
        ("02-domain", "step-domain.md", epic_dir),
        ("03-spec", "step-spec.md", sprint_dir),
        ("04-tickets", "step-tickets.md", sprint_dir),
        ("05-implementation", "step-implementation.md", sprint_dir),
        ("06-review", "step-review.md", sprint_dir),
        ("07-handoff", "step-handoff.md", sprint_dir),
    ]
    for step, template, folder in steps:
        text = render(template, values)
        if rigor == "light" and step in LIGHT_SKIPS:
            text = light_note(text, LIGHT_SKIPS[step])
        files[f"{folder}/{step}.md"] = text
    if rigor == "high":
        files[".pace/gate/gates.json"] = (TEMPLATES / "gates.json").read_text(encoding="utf-8")
    if delivery == "web":
        files["scripts/check-ui.mjs"] = (TEMPLATES.parent / "verifiers/check-ui.mjs").read_text(encoding="utf-8")
    role_files = mikael_roles.plan(target, harness, roles)
    clash = set(files) & set(role_files)
    assert not clash, clash

    for rel, text in files.items():
        out = target / rel
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding="utf-8", newline="\n")
    for rel in ("docs/decisions/_proposed", "docs/decisions/accepted", "docs/decisions/_rejected",
                ".pace/handovers", ".pace/agents"):
        (target / rel).mkdir(parents=True, exist_ok=True)
    return sorted(files) + mikael_roles.install(target, harness, roles)


def tool_hints(delivery: str) -> list[str]:
    hints = [] if shutil.which("graphify") else ["optional: install graphify for the code graph (see its own repo)"]
    if delivery == "web" and not shutil.which("node"):
        hints.append("install Node 22+ for scripts/check-ui.mjs")
    if delivery in UI_DELIVERIES:
        hints.append("design toolkit: install intent and impeccable (mikael/README.md), then run `impeccable init` "
                     "to write PRODUCT.md")
    return hints


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Scaffold a project for Mikael's method.")
    parser.add_argument("target", type=Path)
    parser.add_argument("--name", required=True)
    parser.add_argument("--rigor", choices=RIGORS, default="standard")
    parser.add_argument("--delivery", choices=sorted(DELIVERY), default="other")
    parser.add_argument("--owner", default="the owner")
    parser.add_argument("--harness", choices=mikael_roles.HARNESSES, default="claude-code")
    args = parser.parse_args(argv)
    written = scaffold(args.target, args.name, args.rigor, args.delivery, args.owner, args.harness)
    print(f"{len(written)} files at {args.rigor} rigor for {args.harness} in {args.target}")
    for rel in written:
        print(f"  {rel}")
    for hint in tool_hints(args.delivery):
        print(f"TODO {hint}")
    print(f"Next: fill 01-grilling, then run: python3 {Path(__file__).parent / 'icm_status.py'} --root {args.target} next")
    return 0


if __name__ == "__main__":
    sys.exit(main())
