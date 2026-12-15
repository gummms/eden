#!/usr/bin/env python3
# Adapted from Machina Gygax tools/icm_status.py (MIT, Copyright (c) 2026 Machina Gygax contributors; full notice in mikael/LICENSE-machina-gygax.md). Changes: none; imported at commit 21b9591.
"""Derive and validate the position of an ICM tree.

The grammar is in methodology/05-icm.md. This tool reads frontmatter only; it
never writes a status. `validate` fails closed; `status` and `next` use the
validated tree.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import omp_common as common

EPIC_STATES = {"proposed", "in-progress", "delivered"}
SPRINT_STATES = {"conditional", "open", "in-progress", "review", "closed", "blocked"}
STEP_STATES = {"open", "in-progress", "review", "done", "not-applicable"}
HUMAN_STATES = {"pending", "done"}
ISSUE_STATES = {"open", "in-progress", "review", "closed", "blocked"}
EPIC_STEPS = ["01", "02"]
SPRINT_STEPS = ["03", "04", "05", "06", "07"]


def step_key(path: Path) -> str:
    match = re.match(r"^(\d\d)-", path.name)
    return match.group(1) if match else ""


def load_tree(root: Path) -> dict:
    pace = root / ".pace"
    epics = []
    if not (pace / "epics").is_dir():
        return {"epics": [], "sprints": [], "steps": [], "issues": [], "errors": []}

    for epic_dir in sorted(p for p in (pace / "epics").iterdir() if p.is_dir()):
        card = epic_dir / "README.md"
        if not card.is_file():
            epics.append({
                "id": epic_dir.name,
                "dir": epic_dir,
                "path": card,
                "data": {},
                "missing": True,
            })
            continue
        data, _ = common.parse_frontmatter(common.read_text(card))
        epics.append({
            "id": str(data.get("epic") or epic_dir.name),
            "dir": epic_dir,
            "path": card,
            "data": data,
            "missing": False,
        })

    sprints = []
    steps = []
    for epic in epics:
        for step_path in sorted(epic["dir"].glob("0[12]-*.md")):
            data, _ = common.parse_frontmatter(common.read_text(step_path))
            steps.append({
                "key": step_key(step_path),
                "path": step_path,
                "data": data,
                "scope": "epic",
                "epic": epic["id"],
                "sprint": None,
            })
        sprint_root = epic["dir"] / "sprints"
        if not sprint_root.is_dir():
            continue
        for sprint_dir in sorted(p for p in sprint_root.iterdir() if p.is_dir()):
            context = sprint_dir / "CONTEXT.md"
            if not context.is_file():
                sprints.append({
                    "id": sprint_dir.name,
                    "dir": sprint_dir,
                    "path": context,
                    "data": {},
                    "epic": epic["id"],
                    "missing": True,
                })
                continue
            data, _ = common.parse_frontmatter(common.read_text(context))
            sprints.append({
                "id": str(data.get("sprint") or sprint_dir.name),
                "dir": sprint_dir,
                "path": context,
                "data": data,
                "epic": str(data.get("epic") or epic["id"]),
                "missing": False,
            })
            for step_path in sorted(sprint_dir.glob("0[3-7]-*.md")):
                step_data, _ = common.parse_frontmatter(common.read_text(step_path))
                steps.append({
                    "key": step_key(step_path),
                    "path": step_path,
                    "data": step_data,
                    "scope": "sprint",
                    "epic": epic["id"],
                    "sprint": str(step_data.get("sprint") or sprint_dir.name),
                })

    issues = []
    issue_root = pace / "issues"
    if issue_root.is_dir():
        for issue_path in sorted(issue_root.glob("*.md")):
            data, _ = common.parse_frontmatter(common.read_text(issue_path))
            issues.append({"path": issue_path, "data": data})

    return {"epics": epics, "sprints": sprints, "steps": steps, "issues": issues, "errors": []}


def validate(root: Path) -> tuple[dict, list[str]]:
    tree = load_tree(root)
    errors: list[str] = []

    for epic in tree["epics"]:
        if epic["missing"]:
            errors.append(f"{common.relpath(epic['path'], root)}: missing epic card")
            continue
        state = epic["data"].get("state")
        if state not in EPIC_STATES:
            errors.append(f"{common.relpath(epic['path'], root)}: invalid epic state {state!r}")
        if str(epic["data"].get("epic", "")).strip() != epic["id"]:
            errors.append(f"{common.relpath(epic['path'], root)}: epic id does not match folder")

    for sprint in tree["sprints"]:
        if sprint["missing"]:
            errors.append(f"{common.relpath(sprint['path'], root)}: missing sprint card")
            continue
        status = sprint["data"].get("status")
        if status not in SPRINT_STATES:
            errors.append(f"{common.relpath(sprint['path'], root)}: invalid sprint status {status!r}")
        if str(sprint["data"].get("epic", "")).strip() != sprint["epic"]:
            errors.append(f"{common.relpath(sprint['path'], root)}: sprint epic does not match parent")

    by_scope: dict[tuple[str, str | None], list[dict]] = {}
    for step in tree["steps"]:
        data = step["data"]
        rel = common.relpath(step["path"], root)
        status = data.get("status")
        human = data.get("human_check")
        if status not in STEP_STATES:
            errors.append(f"{rel}: invalid step status {status!r}")
        if status != "not-applicable" and human not in HUMAN_STATES:
            errors.append(f"{rel}: invalid or missing human_check {human!r}")
        if status == "done" and human != "done":
            errors.append(f"{rel}: status done requires human_check done")
        if data.get("step") not in (None, "") and str(data.get("step")) != step["key"] + "-" + step["path"].stem.split("-", 1)[-1]:
            # The step id in the file is usually the full file stem, e.g. 03-spec.
            if not str(data.get("step", "")).startswith(step["key"] + "-"):
                errors.append(f"{rel}: step id does not match file name")
        if step["scope"] == "epic":
            parent = data.get("epic")
            if parent and str(parent) != step["epic"]:
                errors.append(f"{rel}: epic parent does not match folder")
        else:
            parent = data.get("sprint")
            if parent and str(parent) != step["sprint"]:
                errors.append(f"{rel}: sprint parent does not match folder")
        by_scope.setdefault((step["epic"], step["sprint"]), []).append(step)

    for (epic, sprint), steps in by_scope.items():
        steps.sort(key=lambda s: s["key"])
        seen_unfinished = False
        for step in steps:
            status = step["data"].get("status")
            rel = common.relpath(step["path"], root)
            if status in ("done", "not-applicable") and seen_unfinished:
                errors.append(f"{rel}: finished step after an unfinished step")
            if status not in ("done", "not-applicable"):
                seen_unfinished = True

    for sprint in tree["sprints"]:
        if sprint["data"].get("status") != "closed":
            continue
        steps = [s for s in tree["steps"] if s["sprint"] == sprint["id"]]
        unfinished = [s for s in steps if s["data"].get("status") not in ("done", "not-applicable")]
        if unfinished:
            rel = common.relpath(sprint["path"], root)
            names = ", ".join(common.relpath(s["path"], root) for s in unfinished)
            errors.append(f"{rel}: closed sprint has unfinished steps: {names}")

    decision_root = root / "docs" / "decisions"
    if decision_root.is_dir():
        folders = ["_proposed", "accepted", "_rejected"]
        seen: dict[str, str] = {}
        for folder in folders:
            directory = decision_root / folder
            if not directory.is_dir():
                continue
            for path in sorted(directory.glob("*.md")):
                if path.name in seen:
                    errors.append(
                        f"docs/decisions: {path.name} appears in both {seen[path.name]} and {folder}"
                    )
                seen[path.name] = folder
                if folder == "accepted":
                    data, _ = common.parse_frontmatter(common.read_text(path))
                    if "status" in data:
                        errors.append(f"{common.relpath(path, root)}: accepted decision has a status field")

    return tree, errors


def is_finished(step: dict) -> bool:
    return step["data"].get("status") in ("done", "not-applicable")


def current(tree: dict) -> dict:
    epics = sorted(tree["epics"], key=lambda e: e["id"])
    if not epics:
        return {
            "epic": None,
            "sprint": None,
            "step": None,
            "human_act": False,
            "note": "no epics found; create .pace/epics/e01-<slug>/README.md",
        }
    active_epic = next((e for e in epics if e["data"].get("state") != "delivered"), None)
    if active_epic is None:
        return {
            "epic": None,
            "sprint": None,
            "step": None,
            "human_act": True,
            "note": "all epics are delivered; the next act belongs to the owner",
        }

    epic_steps = sorted(
        [s for s in tree["steps"] if s["epic"] == active_epic["id"] and s["scope"] == "epic"],
        key=lambda s: s["key"],
    )
    open_epic_step = next((s for s in epic_steps if not is_finished(s)), None)
    if open_epic_step:
        return {
            "epic": active_epic["id"],
            "sprint": None,
            "step": open_epic_step["key"],
            "path": str(open_epic_step["path"]),
            "human_act": False,
            "note": None,
        }

    sprints = sorted(
        [s for s in tree["sprints"] if s["epic"] == active_epic["id"]],
        key=lambda s: s["id"],
    )
    active_sprint = next((s for s in sprints if s["data"].get("status") != "closed"), None)
    if active_sprint is None:
        note = (
            "the epic has no sprint; create the first sprint"
            if not sprints
            else "the epic has no open sprint; marking it delivered is the owner's act"
        )
        return {
            "epic": active_epic["id"],
            "sprint": None,
            "step": None,
            "human_act": not sprints,
            "note": note,
        }

    sprint_steps = sorted(
        [s for s in tree["steps"] if s["sprint"] == active_sprint["id"]],
        key=lambda s: s["key"],
    )
    open_sprint_step = next((s for s in sprint_steps if not is_finished(s)), None)
    if open_sprint_step is None:
        return {
            "epic": active_epic["id"],
            "sprint": active_sprint["id"],
            "step": None,
            "human_act": True,
            "note": "the sprint has no unfinished step; closing it is the owner's act",
        }

    sprint_status = active_sprint["data"].get("status")
    if sprint_status == "conditional":
        note = "the sprint is conditional; opening it is the owner's act"
    elif sprint_status in ("open",):
        note = "the sprint is open; start the step or authorize it"
    else:
        note = None

    return {
        "epic": active_epic["id"],
        "sprint": active_sprint["id"],
        "step": open_sprint_step["key"],
        "path": str(open_sprint_step["path"]),
        "sprint_status": sprint_status,
        "human_act": False,
        "note": note,
    }


def print_status(root: Path, tree: dict, position: dict, errors: list[str]) -> None:
    rows = []
    for epic in sorted(tree["epics"], key=lambda e: e["id"]):
        rows.append(["epic", epic["id"], epic["data"].get("state", "?"), common.relpath(epic["path"], root)])
    for sprint in sorted(tree["sprints"], key=lambda s: (s["epic"], s["id"])):
        rows.append(["sprint", sprint["id"], sprint["data"].get("status", "?"), common.relpath(sprint["path"], root)])
    for step in sorted(tree["steps"], key=lambda s: (s["epic"], s["sprint"] or "", s["key"])):
        human = step["data"].get("human_check", "—")
        rows.append([
            "step",
            f"{step['key']} ({'epic' if step['scope'] == 'epic' else step['sprint']})",
            f"{step['data'].get('status', '?')} / {human}",
            common.relpath(step["path"], root),
        ])

    print(common.format_table(["level", "id", "state", "path"], rows))
    print()
    if errors:
        print(f"validation: {len(errors)} error(s)")
        for error in errors:
            print(f"  - {error}")
    else:
        print("validation: clean")
    print()
    print(f"current epic:   {position.get('epic') or '—'}")
    print(f"current sprint: {position.get('sprint') or '—'}")
    print(f"current step:   {position.get('step') or '—'}")
    if position.get("note"):
        print(f"note:           {position['note']}")
    if position.get("human_act"):
        print("next act:       owner only")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Derive and validate the position of an ICM tree.",
    )
    parser.add_argument("command", nargs="?", default="status", choices=["status", "validate", "next"])
    parser.add_argument("--root", default=".", help="project root (default: .)")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)

    root = Path(args.root).expanduser().resolve()
    tree, errors = validate(root)
    position = current(tree)

    if args.command == "validate":
        if args.json:
            print(json.dumps({"ok": not errors, "errors": errors}, indent=2))
        else:
            if errors:
                print(f"{len(errors)} error(s):")
                for error in errors:
                    print(f"  - {error}")
            else:
                print("validation: clean")
        return 1 if errors else 0

    if args.command == "next":
        if args.json:
            print(json.dumps(position, indent=2, default=str))
        else:
            print(f"epic:   {position.get('epic') or '—'}")
            print(f"sprint: {position.get('sprint') or '—'}")
            print(f"step:   {position.get('step') or '—'}")
            if position.get("note"):
                print(f"note:   {position['note']}")
            if position.get("human_act"):
                print("act:    owner only")
        return 1 if errors else 0

    if args.json:
        print(json.dumps({
            "ok": not errors,
            "errors": errors,
            "position": position,
            "epics": [
                {"id": e["id"], "state": e["data"].get("state"), "path": str(e["path"])}
                for e in tree["epics"]
            ],
            "sprints": [
                {"id": s["id"], "epic": s["epic"], "status": s["data"].get("status"), "path": str(s["path"])}
                for s in tree["sprints"]
            ],
            "steps": [
                {"id": s["key"], "scope": s["scope"], "sprint": s["sprint"],
                 "status": s["data"].get("status"), "human_check": s["data"].get("human_check"),
                 "path": str(s["path"])}
                for s in tree["steps"]
            ],
        }, indent=2, default=str))
    else:
        print_status(root, tree, position, errors)
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
