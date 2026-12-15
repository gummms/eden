#!/usr/bin/env python3
# Adapted from Machina Gygax tools/icm_gate.py (MIT, Copyright (c) 2026 Machina Gygax contributors; full notice in mikael/LICENSE-machina-gygax.md). Changes: an evidence row may list several criteria ("11, 12"); imported at commit 21b9591.
"""Deterministic, model-free gate for one ICM step.

It checks the mechanical properties that should never be asked of a model:
required sections, numbered criteria, proofs, ticket coverage, one writer per
file, acyclic blocking edges, evidence rows and placeholders.

With --write it appends a content-addressed receipt to the nearest receipts.jsonl.
A `blocked` result is never written. A `findings` result is written so the owner
can see what the machine read.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import omp_common as common

STEP_TITLES = {
    "01": "grilling",
    "02": "domain",
    "03": "spec",
    "04": "tickets",
    "05": "implementation",
    "06": "review",
    "07": "handoff",
}

REQUIRED_SECTIONS = {
    "01": ["Decisions", "Discards", "Open questions"],
    "02": ["Decisions proposed", "Glossary"],
    "03": ["Implementation target", "Acceptance criteria"],
    "04": [],  # tickets are the section structure
    "05": ["Evidence"],
    "06": ["Findings"],
    "07": ["Where it stopped", "What is open", "Next concrete act"],
}

PLACEHOLDER_RE = re.compile(r"(\{\{[^}]+\}\}|\{[A-Za-z][^}]*\}|TODO|TBD|FIXME)")
CRITERION_RE = re.compile(r"^(\d+)\.\s+(.*)$", re.MULTILINE)


def finding(severity: str, path: Path, message: str, text: str | None = None, needle: str | None = None) -> dict:
    line = None
    if text and needle:
        for index, line_text in enumerate(text.splitlines(), 1):
            if needle in line_text:
                line = index
                break
    return {
        "severity": severity,
        "path": str(path),
        "line": line,
        "message": message,
    }


def find_step(root: Path, selector: str) -> tuple[Path | None, dict, str]:
    if selector.endswith(".md"):
        path = Path(selector)
        if not path.is_absolute():
            path = root / path
        if path.is_file():
            data, _ = common.parse_frontmatter(common.read_text(path))
            return path, data, ""
    match = re.match(r"^(\d\d)(?:-([a-z0-9-]+))?$", selector)
    if not match:
        return None, {}, f"invalid step selector: {selector}"
    key = match.group(1)
    candidates = list((root / ".pace" / "epics").glob(f"*/{key}-*.md"))
    candidates += list((root / ".pace" / "epics").glob(f"*/sprints/*/{key}-*.md"))
    if not candidates:
        return None, {}, f"no step file found for {selector}"
    if len(candidates) > 1:
        return None, {}, f"ambiguous step {selector}: " + ", ".join(common.relpath(p, root) for p in candidates)
    path = candidates[0]
    data, _ = common.parse_frontmatter(common.read_text(path))
    return path, data, ""


def scope_of(path: Path, data: dict) -> dict:
    sprint = data.get("sprint")
    epic = data.get("epic")
    if sprint:
        return {"scope": "sprint", "epic": epic, "sprint": sprint}
    return {"scope": "epic", "epic": epic, "sprint": None}


def receipts_file(path: Path, data: dict) -> Path:
    if data.get("sprint"):
        return path.parent / "receipts.jsonl"
    return path.parent / "receipts.jsonl"


def parse_target(text: str) -> dict[str, str]:
    section = common.get_section(text, "Implementation target")
    out: dict[str, str] = {}
    for line in section.splitlines():
        line = line.strip()
        if line.startswith("- ") and ":" in line:
            key, value = line[2:].split(":", 1)
            out[key.strip().lower()] = value.strip()
    return out


def extract_criteria(text: str) -> list[tuple[int, str]]:
    section = common.get_section(text, "Acceptance criteria")
    return [(int(m.group(1)), m.group(2).strip()) for m in CRITERION_RE.finditer(section)]


def parse_tickets(text: str) -> list[dict]:
    tickets: list[dict] = []
    current: dict | None = None
    current_file = None
    for raw in text.splitlines():
        line = raw.rstrip()
        heading = re.match(r"^##\s+(s\d+-t\d+)\s*[—-]\s*(.*)$", line)
        if heading:
            if current:
                tickets.append(current)
            current = {
                "id": heading.group(1),
                "title": heading.group(2).strip(),
                "owner": None,
                "covers": [],
                "done_when": None,
                "blocked_by": [],
                "files": [],
            }
            current_file = None
            continue
        if current is None:
            continue
        field = re.match(r"^-\s+\*\*(Owner|Covers|Done when|Blocked by|Files):\*\*\s*(.*)$", line.strip())
        if field:
            key, value = field.group(1), field.group(2).strip()
            if key == "Owner":
                current["owner"] = value
            elif key == "Covers":
                current["covers"] = [int(x) for x in re.findall(r"\d+", value)]
            elif key == "Done when":
                current["done_when"] = value
            elif key == "Blocked by":
                current["blocked_by"] = re.findall(r"s\d+-t\d+", value)
            elif key == "Files":
                current_file = True
            continue
        if current_file:
            file_match = re.match(r"^\s+-\s+`[^`]+`", line)
            if file_match:
                current["files"].append(line.strip()[2:].strip().strip("`"))
            elif line.strip() and not line.strip().startswith("-"):
                current_file = None
    if current:
        tickets.append(current)
    return tickets


def check_required_sections(key: str, text: str, path: Path) -> list[dict]:
    out = []
    for section in REQUIRED_SECTIONS.get(key, []):
        if not common.has_section(text, section):
            out.append(finding("finding", path, f"missing required section: {section}"))
    return out


def check_placeholders(text: str, path: Path) -> list[dict]:
    out = []
    for match in PLACEHOLDER_RE.finditer(text):
        value = match.group(0)
        # A shell brace expansion or a fenced code block example is not a placeholder.
        if value in ("{1..10}",):
            continue
        out.append(finding("finding", path, f"placeholder left in artifact: {value}", text, value))
    return out


def check_spec(text: str, path: Path) -> list[dict]:
    out = []
    target = parse_target(text)
    for key in ("root", "runtime", "persistence", "toolchain", "verification"):
        if key not in target or not target[key] or target[key] in ("{}", "—", "-"):
            out.append(finding("finding", path, f"implementation target is missing: {key}", text, "Implementation target"))
    criteria = extract_criteria(text)
    if not criteria:
        out.append(finding("blocked", path, "no numbered acceptance criteria found", text, "Acceptance criteria"))
    for number, criterion in criteria:
        if "proof" not in criterion.lower():
            out.append(finding("finding", path, f"criterion {number} does not name a proof", text, f"{number}."))
        elif "`" not in criterion and "→" not in criterion and "->" not in criterion:
            out.append(finding("finding", path, f"criterion {number} names a proof but no command or expected result", text, f"{number}."))
    if re.search(r"unit test|unit tests|test the function|test the helper", text, re.IGNORECASE):
        out.append(finding("finding", path, "spec asks for small/unit tests; the project policy must agree", text, "unit test"))
    return out


def check_tickets(tickets_text: str, spec_text: str, path: Path) -> list[dict]:
    out = []
    tickets = parse_tickets(tickets_text)
    if not tickets:
        return [finding("blocked", path, "no tickets found", tickets_text, "## ")]
    criteria = [number for number, _ in extract_criteria(spec_text)]
    covered: set[int] = set()
    owners: dict[str, str] = {}
    for ticket in tickets:
        covered.update(ticket["covers"])
        if not ticket["owner"]:
            out.append(finding("finding", path, f"{ticket['id']} has no Owner", tickets_text, ticket["id"]))
        if not ticket["done_when"]:
            out.append(finding("finding", path, f"{ticket['id']} has no Done when", tickets_text, ticket["id"]))
        if not ticket["files"]:
            out.append(finding("finding", path, f"{ticket['id']} owns no files", tickets_text, ticket["id"]))
        for file_path in ticket["files"]:
            if file_path in owners and owners[file_path] != ticket["id"]:
                out.append(finding(
                    "finding", path,
                    f"file {file_path} is owned by {owners[file_path]} and {ticket['id']}",
                    tickets_text, file_path,
                ))
            owners[file_path] = ticket["id"]
    missing = [number for number in criteria if number not in covered]
    if missing:
        out.append(finding("finding", path, f"criteria not covered by any ticket: {missing}", tickets_text, "Coverage"))
    ids = {ticket["id"] for ticket in tickets}
    for ticket in tickets:
        for blocker in ticket["blocked_by"]:
            if blocker not in ids:
                out.append(finding("finding", path, f"{ticket['id']} is blocked by unknown {blocker}", tickets_text, blocker))
    graph = {ticket["id"]: ticket["blocked_by"] for ticket in tickets}
    visiting: set[str] = set()
    visited: set[str] = set()
    def has_cycle(node: str) -> bool:
        if node in visiting:
            return True
        if node in visited:
            return False
        visiting.add(node)
        for nxt in graph.get(node, []):
            if has_cycle(nxt):
                return True
        visiting.remove(node)
        visited.add(node)
        return False
    for node in graph:
        if has_cycle(node):
            out.append(finding("finding", path, f"blocking cycle involving {node}", tickets_text, node))
            break
    return out


def check_implementation(text: str, spec_text: str, path: Path) -> list[dict]:
    out = []
    criteria = [number for number, _ in extract_criteria(spec_text)]
    if not criteria:
        return [finding("blocked", path, "cannot check implementation without spec criteria")]
    section = common.get_section(text, "Evidence")
    if not section:
        return [finding("finding", path, "missing Evidence section", text, "Evidence")]
    rows = [line for line in section.splitlines() if line.strip().startswith("|") and "---" not in line]
    data_rows = rows[1:] if rows else []
    seen: set[int] = set()
    for row in data_rows:
        cells = [cell.strip() for cell in row.strip().strip("|").split("|")]
        # Mikael: one row may prove several criteria ("11, 12, 13"); trailing words are a note.
        ids = re.match(r"\d+(?:\s*,\s*\d+)*", cells[0]) if len(cells) >= 3 else None
        if not ids:
            continue
        for number in (int(n) for n in re.findall(r"\d+", ids.group())):
            seen.add(number)
            if not cells[1] or not cells[2]:
                out.append(finding("finding", path, f"criterion {number} has no command or observed result", text, row))
    for number in criteria:
        if number not in seen:
            out.append(finding("finding", path, f"criterion {number} has no evidence row", text, "Evidence"))
    if re.search(r"\b(reading|reviewed the code|looks good)\b", section, re.IGNORECASE) and not re.search(r"`|exit|passed|failed", section):
        out.append(finding("finding", path, "evidence appears to be reading only, not execution", text, "Evidence"))
    return out


def check_review(text: str, path: Path) -> list[dict]:
    out = []
    section = common.get_section(text, "Findings")
    if not section:
        return [finding("finding", path, "missing Findings section", text, "Findings")]
    rows = [line for line in section.splitlines() if line.strip().startswith("|") and "---" not in line]
    data_rows = rows[1:] if rows else []
    for row in data_rows:
        cells = [cell.strip() for cell in row.strip().strip("|").split("|")]
        if len(cells) < 3:
            continue
        if not cells[1] or cells[1] in ("—", "-"):
            out.append(finding("finding", path, "finding has no evidence", text, row))
        if len(cells) < 3 or not cells[2] or cells[2] in ("—", "-"):
            out.append(finding("finding", path, "finding has no outcome", text, row))
    if not common.has_section(text, "Verdict"):
        out.append(finding("finding", path, "missing Verdict section", text, "Verdict"))
    return out


def check_handoff(text: str, path: Path) -> list[dict]:
    out = []
    for section in ("Where it stopped", "What is open", "Next concrete act"):
        if not common.has_section(text, section):
            out.append(finding("finding", path, f"missing handoff section: {section}"))
    if re.search(r"\b(done|verified|passed)\b", text, re.IGNORECASE) and not re.search(r"`|command|exit", text):
        out.append(finding("finding", path, "handoff claims execution without a command or result", text, "done"))
    return out


def run_gate(root: Path, selector: str, write: bool) -> tuple[dict, list[dict], str | None]:
    path, data, error = find_step(root, selector)
    if not path:
        return {"ok": False, "verdict": "blocked", "error": error}, [], None

    text = common.read_text(path)
    key = path.name[:2]
    title = STEP_TITLES.get(key, key)
    scope = scope_of(path, data)

    if data.get("status") == "not-applicable":
        return {
            "ok": True,
            "verdict": "no_findings",
            "skipped": True,
            "step": path.stem,
            "path": str(path),
            "scope": scope,
            "receipt": None,
            "receipt_written": None,
            "findings": [],
            "note": "step is not-applicable; there is no artifact to gate",
        }, [], None

    findings: list[dict] = []

    findings.extend(check_required_sections(key, text, path))
    findings.extend(check_placeholders(text, path))

    artifacts = {common.relpath(path, root): common.sha256_file(path)}
    spec_path = None
    tickets_path = None

    if scope["scope"] == "sprint":
        sprint_dir = path.parent
        spec_path = next(iter(sorted(sprint_dir.glob("03-*.md"))), None)
        tickets_path = next(iter(sorted(sprint_dir.glob("04-*.md"))), None)
    else:
        epic_dir = path.parent
        spec_path = next(iter(sorted(epic_dir.glob("03-*.md"))), None)

    if key in ("03",) and path:
        findings.extend(check_spec(text, path))
    elif key == "04":
        if spec_path:
            artifacts[common.relpath(spec_path, root)] = common.sha256_file(spec_path)
            findings.extend(check_tickets(text, common.read_text(spec_path), path))
        else:
            findings.append(finding("blocked", path, "cannot check tickets without a spec"))
    elif key == "05":
        if spec_path:
            artifacts[common.relpath(spec_path, root)] = common.sha256_file(spec_path)
            findings.extend(check_implementation(text, common.read_text(spec_path), path))
        else:
            findings.append(finding("blocked", path, "cannot check implementation without a spec"))
    elif key == "06":
        findings.extend(check_review(text, path))
    elif key == "07":
        findings.extend(check_handoff(text, path))

    status = data.get("status")
    human = data.get("human_check")
    if status == "done" and human != "done":
        findings.append(finding("finding", path, "status done requires human_check done", text, "status: done"))
    if human == "done" and status not in ("done", "review"):
        findings.append(finding("finding", path, "human_check done on a step that is not done/review", text, "human_check: done"))

    blocked = any(f["severity"] == "blocked" for f in findings)
    verdict = "blocked" if blocked else ("findings" if findings else "no_findings")

    artifact_map = dict(sorted(artifacts.items()))
    receipt_id = common.stable_hash({
        "gate": title,
        "scope": scope,
        "step": path.stem,
        "artifacts": artifact_map,
        "tool": "icm_gate.py",
    })
    receipt = {
        "type": "verdict",
        "at": common.now_iso(),
        "gate": title,
        "scope": scope,
        "step": path.stem,
        "verdict": verdict,
        "findings": findings,
        "artifacts": artifact_map,
        "receipt": receipt_id,
        "calibrated": False,
        "model": None,
    }

    written = None
    if write and verdict != "blocked":
        target = receipts_file(path, data)
        existing = common.read_jsonl(target)
        if not any(x.get("type") == "verdict" and x.get("receipt") == receipt_id for x in existing):
            common.append_jsonl(target, receipt)
            written = str(target)

    result = {
        "ok": verdict == "no_findings",
        "verdict": verdict,
        "step": path.stem,
        "path": str(path),
        "scope": scope,
        "receipt": receipt_id,
        "receipt_written": written,
        "findings": findings,
    }
    return result, findings, written


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Deterministic, model-free gate for one ICM step.",
    )
    parser.add_argument("--root", default=".", help="project root (default: .)")
    parser.add_argument("--step", required=True, help="step selector: 03, 03-spec, or a path")
    parser.add_argument("--write", action="store_true", help="append a receipt to receipts.jsonl")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)

    root = Path(args.root).expanduser().resolve()
    result, findings, written = run_gate(root, args.step, args.write)

    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print(f"step:    {result.get('step') or args.step}")
        print(f"verdict: {result['verdict']}")
        if result.get("skipped"):
            print(f"note:    {result.get('note', 'step is not-applicable')}")
        if result.get("error"):
            print(f"error:   {result['error']}")
        if written:
            print(f"receipt: {result['receipt']} → {written}")
        elif result.get("receipt"):
            print(f"receipt: {result['receipt']} (not written)")
        if findings:
            print()
            for item in findings:
                location = item["path"]
                if item.get("line"):
                    location += f":{item['line']}"
                print(f"  [{item['severity']}] {location}: {item['message']}")
        else:
            print("no findings")

    return 0 if result["verdict"] == "no_findings" else 1


if __name__ == "__main__":
    raise SystemExit(main())
