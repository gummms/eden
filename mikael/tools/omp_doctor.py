#!/usr/bin/env python3
# Adapted from Machina Gygax tools/omp_doctor.py (MIT, Copyright (c) 2026 Machina Gygax contributors; full notice in mikael/LICENSE-machina-gygax.md). Changes: none; imported at commit 21b9591.
"""Check the environment, config and project context an omp session depends on."""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

import omp_common as common


def parse_model_roles(path: Path) -> list[str]:
    """Read the top-level modelRoles keys without a YAML dependency."""
    text = common.read_text(path)
    roles: list[str] = []
    in_block = False
    for line in text.splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        indent = len(line) - len(line.lstrip(" "))
        stripped = line.strip()
        if indent == 0:
            in_block = stripped.startswith("modelRoles:")
            continue
        if in_block and ":" in stripped:
            key = stripped.split(":", 1)[0].strip()
            if key and not key.startswith("-"):
                roles.append(key)
    return roles


def check(name: str, status: str, detail: str) -> dict[str, str]:
    return {"name": name, "status": status, "detail": detail}


def run(project: Path, json_output: bool) -> int:
    checks: list[dict[str, str]] = []

    # Python
    if common.python_ok():
        checks.append(check("python", "PASS", sys.version.split()[0]))
    else:
        checks.append(check("python", "FAIL", f"need >= 3.10, got {sys.version.split()[0]}"))

    # omp on PATH
    omp = common.find_omp()
    if omp:
        checks.append(check("omp", "PASS", omp))
    else:
        checks.append(check("omp", "FAIL", "not found on PATH (set OMP_BIN to test a specific binary)"))

    # omp version
    version = common.omp_version() if omp else None
    if version:
        checks.append(check("omp_version", "PASS", version))
    elif omp:
        checks.append(check("omp_version", "FAIL", "`omp --version` failed"))
    else:
        checks.append(check("omp_version", "WARN", "skipped; omp is unavailable"))

    # agent dir
    agent_dir = Path(
        os.environ.get("PI_CODING_AGENT_DIR", str(Path.home() / ".omp" / "agent"))
    ).expanduser()
    if agent_dir.is_dir():
        checks.append(check("agent_dir", "PASS", str(agent_dir)))
    else:
        checks.append(check("agent_dir", "WARN", f"missing: {agent_dir}"))

    # user config
    user_config = agent_dir / "config.yml"
    if user_config.is_file():
        roles = parse_model_roles(user_config)
        if roles:
            checks.append(check("model_roles", "PASS", ", ".join(roles)))
        else:
            checks.append(check("model_roles", "WARN", "config.yml has no modelRoles block"))
    else:
        checks.append(check("user_config", "WARN", f"missing: {user_config}"))

    # project config
    project_config = project / ".omp" / "config.yml"
    if project_config.is_file():
        roles = parse_model_roles(project_config)
        detail = str(project_config)
        if roles:
            detail += " (roles: " + ", ".join(roles) + ")"
        checks.append(check("project_config", "PASS", detail))
    else:
        checks.append(check("project_config", "WARN", f"missing: {project_config}"))

    # context file
    context_candidates = [project / "AGENTS.md", project / ".omp" / "AGENTS.md"]
    context = next((p for p in context_candidates if p.is_file()), None)
    if context:
        checks.append(check("context_file", "PASS", str(context)))
    else:
        checks.append(check("context_file", "WARN", "no AGENTS.md or .omp/AGENTS.md"))

    # MCP config parse
    mcp_candidates = [project / ".omp" / "mcp.json", agent_dir / "mcp.json"]
    mcp = next((p for p in mcp_candidates if p.is_file()), None)
    if mcp:
        data = common.read_json(mcp)
        if isinstance(data, dict) and isinstance(data.get("mcpServers", {}), dict):
            checks.append(check("mcp", "PASS", f"{mcp} ({len(data.get('mcpServers', {}))} servers)"))
        else:
            checks.append(check("mcp", "FAIL", f"invalid mcp.json: {mcp}"))
    else:
        checks.append(check("mcp", "WARN", "no mcp.json (fine if you do not use MCP)"))

    # sessions
    sessions = common.sessions_root()
    if sessions.is_dir():
        count = sum(1 for _ in sessions.rglob("*.jsonl"))
        checks.append(check("sessions", "PASS", f"{sessions} ({count} files)"))
    else:
        checks.append(check("sessions", "WARN", f"missing: {sessions}"))

    # project tree
    if (project / ".pace").is_dir():
        checks.append(check("icm_tree", "PASS", str(project / ".pace")))
    else:
        checks.append(check("icm_tree", "WARN", "no .pace/ tree"))

    # tools
    tools_dir = Path(__file__).resolve().parent
    required = ["omp_common.py", "icm_status.py", "icm_gate.py", "omp_session.py"]
    missing = [name for name in required if not (tools_dir / name).is_file()]
    if missing:
        checks.append(check("tools", "WARN", "missing: " + ", ".join(missing)))
    else:
        checks.append(check("tools", "PASS", f"{len(required)} core tools present"))

    failures = [c for c in checks if c["status"] == "FAIL"]
    warnings = [c for c in checks if c["status"] == "WARN"]

    if json_output:
        print(json.dumps({
            "ok": not failures,
            "failures": len(failures),
            "warnings": len(warnings),
            "checks": checks,
        }, indent=2))
    else:
        print(common.format_table(
            ["check", "status", "detail"],
            [[c["name"], c["status"], c["detail"]] for c in checks],
        ))
        print(f"\n{len(checks)} checks · {len(failures)} fail · {len(warnings)} warn")

    return 1 if failures else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Check the environment, config and project context an omp session depends on.",
    )
    parser.add_argument("--project", default=".", help="project directory (default: .)")
    parser.add_argument("--json", action="store_true", help="print machine-readable JSON")
    args = parser.parse_args(argv)
    return run(Path(args.project).expanduser().resolve(), args.json)


if __name__ == "__main__":
    raise SystemExit(main())
