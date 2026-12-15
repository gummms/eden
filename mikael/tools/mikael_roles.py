#!/usr/bin/env python3
"""Render Mikael's roles for a harness, and install them with the skills they use.

    python3 mikael/tools/mikael_roles.py render <role> --harness claude-code|omp
    python3 mikael/tools/mikael_roles.py install <project> --harness claude-code|omp [--roles ID ...]

Each role is `mikael/roles/<id>/method.md` (portable) plus `bindings/<harness>.md` (frontmatter and notes for
one harness). Rendering joins them: the method's name and description, the binding's frontmatter, the method's
body, then the binding's notes. The omp binding's `model_role` becomes an alias in `.omp/config.yml`, never a
model in the role file. Standard library only. Never overwrites a file.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

MIKAEL = Path(__file__).resolve().parent.parent
ROLES = MIKAEL / "roles"
HARNESSES = ("claude-code", "omp")
AGENT_DIR = {"claude-code": ".claude/agents", "omp": ".omp/agents"}
SKILL_DIR = {"claude-code": ".claude/skills", "omp": ".omp/skills"}
SKILLS = ["tooling", "writing", "design-workflow", "icm-conduct", "dispatch-brief", "evidence-review"]
OMP_ONLY_SKILLS = ["omp-session-forensics"]
LESSON_LINK = ("](../../lessons/", "](../../docs/lessons/")  # agents sit two levels deep, like roles/<id>/


def split(text: str) -> tuple[list[str], str]:
    """Frontmatter lines and body of a `---` delimited file."""
    _, head, body = text.split("---\n", 2)
    return head.rstrip("\n").splitlines(), body.lstrip("\n")


def field(lines: list[str], key: str) -> str:
    for line in lines:
        if line.startswith(f"{key}:"):
            return line.split(":", 1)[1].strip()
    raise SystemExit(f"error: missing '{key}'")


def all_roles() -> list[str]:
    return sorted(p.name for p in ROLES.iterdir() if (p / "method.md").is_file())


def load(role: str, harness: str) -> tuple[list[str], str, list[str], str]:
    method_head, method_body = split((ROLES / role / "method.md").read_text(encoding="utf-8"))
    bind_head, bind_body = split((ROLES / role / "bindings" / f"{harness}.md").read_text(encoding="utf-8"))
    return method_head, method_body, bind_head, bind_body


def render(role: str, harness: str) -> str:
    method_head, method_body, bind_head, bind_body = load(role, harness)
    head = [f"name: {field(method_head, 'name')}", f"description: {field(method_head, 'description')}"]
    head += [line for line in bind_head if not line.startswith("model_role:")]
    body = method_body.rstrip("\n").replace(*LESSON_LINK)
    notes = bind_body.strip()
    title = {"claude-code": "Claude Code", "omp": "omp"}[harness]
    return "---\n" + "\n".join(head) + "\n---\n\n" + body + f"\n\n## Harness notes ({title})\n\n{notes}\n"


def model_roles(roles: list[str]) -> dict[str, str]:
    return {r: field(load(r, "omp")[2], "model_role") for r in roles}


def claude_loop(roles: list[str]) -> str:
    consts = []
    for const, role in (("LEAD", "00-lead"), ("IMPLEMENTATION", "42-implementation"), ("REVIEW", "60-review")):
        if role not in roles:
            raise SystemExit(f"error: the build loop needs {role}")
        bind = load(role, "claude-code")[2]
        consts.append(f"const {const} = {{ agentType: '{role}', model: '{field(bind, 'model')}', "
                      f"effort: '{field(bind, 'effort')}' }}")
    text = (MIKAEL / "bindings/claude-code/build-loop.js").read_text(encoding="utf-8")
    return text.replace("/*ROLES*/", "\n".join(consts))


def plan(target: Path, harness: str, roles: list[str]) -> dict[str, str]:
    """Every file `install` writes, relative path → content."""
    files = {f"{AGENT_DIR[harness]}/{r}.md": render(r, harness) for r in roles}
    skills = SKILLS + (OMP_ONLY_SKILLS if harness == "omp" else [])
    for name in skills:
        files[f"{SKILL_DIR[harness]}/{name}/SKILL.md"] = (MIKAEL / "skills" / name / "SKILL.md").read_text(encoding="utf-8")
    for lesson in sorted((MIKAEL / "lessons").glob("*.md")):
        files[f"docs/lessons/{lesson.name}"] = lesson.read_text(encoding="utf-8")
    if harness == "claude-code":
        files[".claude/workflows/build-loop.js"] = claude_loop(roles)
        files["CLAUDE.md"] = (MIKAEL / "bindings/claude-code/CLAUDE.md").read_text(encoding="utf-8")
    else:
        lines = [f'    {role}: "@{alias}"' for role, alias in model_roles(roles).items()]
        files[".omp/config.yml"] = (
            "# Role → model alias. Concrete models go only in modelRoles (here or in ~/.omp/agent/config.yml).\n"
            "task:\n  agentModelOverrides:\n" + "\n".join(lines) + "\n")
    return files


def install(target: Path, harness: str, roles: list[str]) -> list[str]:
    files = plan(target, harness, roles)
    clashes = [rel for rel in files if (target / rel).exists()]
    if clashes:
        raise SystemExit("error: would overwrite " + ", ".join(clashes))
    for rel, text in files.items():
        out = target / rel
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding="utf-8", newline="\n")
    return sorted(files)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Render and install Mikael's roles for a harness.")
    sub = parser.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("render", help="print one rendered role")
    r.add_argument("role", choices=all_roles())
    r.add_argument("--harness", choices=HARNESSES, required=True)
    i = sub.add_parser("install", help="write roles, skills and harness config into a project")
    i.add_argument("target", type=Path)
    i.add_argument("--harness", choices=HARNESSES, required=True)
    i.add_argument("--roles", nargs="+", choices=all_roles(), default=all_roles())
    args = parser.parse_args(argv)
    if args.cmd == "render":
        sys.stdout.write(render(args.role, args.harness))
        return 0
    for rel in install(args.target, args.harness, args.roles):
        print(f"  {rel}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
