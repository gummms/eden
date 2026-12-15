#!/usr/bin/env python3
# Adapted from Machina Gygax tools/omp_agents.py (MIT, Copyright (c) 2026 Machina Gygax contributors; full notice in mikael/LICENSE-machina-gygax.md). Changes: a Claude Code model alias (opus, sonnet, haiku, inherit) in .claude/agents/ is not a finding; imported at commit 21b9591.
"""Inspect and validate a project's agent roster.

Scans the places omp looks for task agents under a project root. It does not
call a model and does not edit a role.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import omp_common as common

AGENT_DIRS = [".omp/agents", ".pace/agents", ".claude/agents"]


def discover(root: Path, include_user: bool = False) -> list[dict]:
    dirs = [root / relative for relative in AGENT_DIRS]
    if include_user:
        dirs.append(Path.home() / ".omp" / "agent" / "agents")
    agents = []
    for directory in dirs:
        if not directory.is_dir():
            continue
        for path in sorted(directory.glob("*.md")):
            text = common.read_text(path)
            data, body = common.parse_frontmatter(text)
            name = str(data.get("name") or path.stem)
            agents.append({
                "name": name,
                "path": path,
                "data": data,
                "body": body,
                "source": common.relpath(path, root),
            })
    return agents


def lint(agent: dict) -> list[dict]:
    findings = []
    data = agent["data"]
    body = agent["body"]
    path = agent["path"]

    if not data.get("description"):
        findings.append({"severity": "finding", "agent": agent["name"], "path": str(path),
                         "message": "missing description (the harness cannot choose the role)"})
    if "tools" not in data:
        findings.append({"severity": "finding", "agent": agent["name"], "path": str(path),
                         "message": "missing tools list (defaults to the full built-in set)"})
    # Mikael: Claude Code resolves these aliases itself; it has no modelRoles indirection.
    claude_alias = agent["source"].replace("\\", "/").startswith(".claude/agents/") and \
        str(data.get("model")) in {"opus", "sonnet", "haiku", "inherit"}
    if data.get("model") and not claude_alias:
        findings.append({"severity": "finding", "agent": agent["name"], "path": str(path),
                         "message": "model in the role file; use a modelRoles alias in config instead"})
    if data.get("spawns") and not agent["name"].startswith(("00", "40", "41")):
        findings.append({"severity": "warn", "agent": agent["name"], "path": str(path),
                         "message": "spawns on a non-coordinator role"})
    if not (common.has_section(body, "Do not") or common.has_section(body, "Prohibitions")):
        findings.append({"severity": "finding", "agent": agent["name"], "path": str(path),
                         "message": "missing 'Do not' or 'Prohibitions' section"})
    if not common.has_section(body, "Return format") and not common.has_section(body, "Output"):
        findings.append({"severity": "warn", "agent": agent["name"], "path": str(path),
                         "message": "no Return format / Output section"})
    return findings


def cmd_list(args: argparse.Namespace) -> int:
    agents = discover(Path(args.root).resolve(), args.user)
    if args.json:
        print(json.dumps([
            {
                "name": a["name"],
                "description": a["data"].get("description"),
                "tools": a["data"].get("tools"),
                "blocking": a["data"].get("blocking"),
                "source": a["source"],
            }
            for a in agents
        ], indent=2))
        return 0
    rows = []
    for a in agents:
        tools = a["data"].get("tools")
        if isinstance(tools, list):
            tools = ", ".join(str(t) for t in tools)
        rows.append([
            a["name"],
            str(a["data"].get("description") or "?")[:70],
            str(tools or "(default)")[:50],
            str(a["data"].get("blocking", "?")),
            a["source"],
        ])
    print(common.format_table(["name", "description", "tools", "blocking", "source"], rows))
    print(f"\n{len(agents)} agent(s)")
    return 0


def cmd_check(args: argparse.Namespace) -> int:
    agents = discover(Path(args.root).resolve(), args.user)
    findings = []
    seen: dict[str, str] = {}
    for agent in agents:
        if agent["name"] in seen:
            findings.append({"severity": "finding", "agent": agent["name"], "path": agent["source"],
                             "message": f"duplicate name (also {seen[agent['name']]})"})
        seen[agent["name"]] = agent["source"]
        findings.extend(lint(agent))

    if args.json:
        print(json.dumps({"ok": not any(f["severity"] == "finding" for f in findings), "findings": findings}, indent=2))
    else:
        if not findings:
            print(f"{len(agents)} agent(s): clean")
        else:
            for item in findings:
                print(f"[{item['severity']}] {item['path']}: {item['message']}")
            print(f"\n{len(agents)} agent(s), {len(findings)} finding(s)")
    return 1 if any(f["severity"] == "finding" for f in findings) else 0


def cmd_brief(args: argparse.Namespace) -> int:
    agents = discover(Path(args.root).resolve(), args.user)
    matches = [a for a in agents if a["name"] == args.name]
    if not matches:
        print(f"agent not found: {args.name}", file=sys.stderr)
        return 1
    agent = matches[0]
    data = agent["data"]
    body = agent["body"]
    owns = common.get_section(body, "Owns")
    prohibitions = common.get_section(body, "Do not") or common.get_section(body, "Prohibitions")
    return_format = common.get_section(body, "Return format") or common.get_section(body, "Output")

    payload = {
        "name": agent["name"],
        "description": data.get("description"),
        "tools": data.get("tools"),
        "blocking": data.get("blocking"),
        "owns": [line.strip()[2:].strip() for line in owns.splitlines() if line.strip().startswith("- ")],
        "prohibitions": [line.strip()[2:].strip() for line in prohibitions.splitlines() if line.strip().startswith("- ")],
        "return_format": return_format.strip(),
        "source": agent["source"],
    }
    if args.json:
        print(json.dumps(payload, indent=2))
        return 0

    print(f"# Dispatch brief — {agent['name']}\n")
    print(f"**Role:** {data.get('description') or '(no description)'}\n")
    print(f"**Tools:** {data.get('tools') or '(default)'}\n")
    print("## Owns")
    for item in payload["owns"] or ["(no Owns section; add one before dispatch)"]:
        print(f"- {item}")
    print("\n## Cannot")
    for item in payload["prohibitions"] or ["(no prohibitions section; add one before dispatch)"]:
        print(f"- {item}")
    print("\n## Return format")
    print(payload["return_format"] or "(no return format; ask for one before dispatch)")
    print(f"\n_Read the full role at `{agent['source']}` before sending._")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Inspect and validate a project's agent roster.")
    parser.add_argument("command", choices=["list", "check", "brief"])
    parser.add_argument("name", nargs="?", help="agent name for brief")
    parser.add_argument("--root", default=".", help="project root (default: .)")
    parser.add_argument("--user", action="store_true", help="also scan ~/.omp/agent/agents")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)

    if args.command == "brief" and not args.name:
        parser.error("brief requires an agent name")
    if args.command == "list":
        return cmd_list(args)
    if args.command == "check":
        return cmd_check(args)
    return cmd_brief(args)


if __name__ == "__main__":
    raise SystemExit(main())
