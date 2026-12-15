#!/usr/bin/env python3
# Adapted from Machina Gygax tools/omp_common.py (MIT, Copyright (c) 2026 Machina Gygax contributors; full notice in mikael/LICENSE-machina-gygax.md). Changes: none; imported at commit 21b9591.
"""Shared helpers for the Machina Gygax tools.

Standard library only. No import side effects: a tool can import this module safely.
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable

MIN_PYTHON = (3, 10)


# ---------------------------------------------------------------------------
# process helpers
# ---------------------------------------------------------------------------

def find_omp() -> str | None:
    """Return the omp executable path, or None."""
    explicit = os.environ.get("OMP_BIN")
    if explicit:
        return explicit
    return shutil.which("omp")


def run_cmd(
    args: list[str],
    cwd: str | Path | None = None,
    timeout: int = 120,
    env: dict[str, str] | None = None,
) -> dict[str, Any]:
    """Run a command and return a normalized result. Never raises on a non-zero exit."""
    merged_env = os.environ.copy()
    if env:
        merged_env.update(env)
    try:
        proc = subprocess.run(
            args,
            cwd=str(cwd) if cwd else None,
            text=True,
            capture_output=True,
            timeout=timeout,
            env=merged_env,
        )
        return {
            "returncode": proc.returncode,
            "stdout": proc.stdout,
            "stderr": proc.stderr,
            "timed_out": False,
        }
    except subprocess.TimeoutExpired as exc:
        return {
            "returncode": 124,
            "stdout": exc.stdout or "",
            "stderr": exc.stderr or "",
            "timed_out": True,
        }
    except FileNotFoundError as exc:
        return {
            "returncode": 127,
            "stdout": "",
            "stderr": str(exc),
            "timed_out": False,
        }


def omp_version(timeout: int = 20) -> str | None:
    """Return the omp version string, or None when omp is unavailable."""
    omp = find_omp()
    if not omp:
        return None
    result = run_cmd([omp, "--version"], timeout=timeout)
    if result["returncode"] != 0:
        return None
    return result["stdout"].strip().splitlines()[0] if result["stdout"].strip() else None


# ---------------------------------------------------------------------------
# text and JSONL
# ---------------------------------------------------------------------------

def read_text(path: str | Path, default: str = "") -> str:
    try:
        return Path(path).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return default


def read_json(path: str | Path, default: Any = None) -> Any:
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError, UnicodeDecodeError):
        return default


def read_jsonl(path: str | Path) -> list[dict[str, Any]]:
    """Read JSONL, skipping the title slot and malformed lines."""
    items: list[dict[str, Any]] = []
    for line in read_text(path).splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            obj = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(obj, dict):
            items.append(obj)
    return items


def append_jsonl(path: str | Path, obj: dict[str, Any]) -> None:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(obj, ensure_ascii=False, separators=(",", ":")) + "\n")


def atomic_write(path: str | Path, content: str) -> None:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp = target.with_name(f".{target.name}.tmp-{os.getpid()}")
    tmp.write_text(content, encoding="utf-8")
    os.replace(tmp, target)


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def sha256_file(path: str | Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def stable_hash(value: Any, length: int = 16) -> str:
    payload = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:length]


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


# ---------------------------------------------------------------------------
# frontmatter
# ---------------------------------------------------------------------------

def _parse_scalar(value: str) -> Any:
    value = value.strip()
    if value == "":
        return ""
    if value in ("true", "True"):
        return True
    if value in ("false", "False"):
        return False
    if value in ("null", "Null", "~"):
        return None
    if value.startswith("[") and value.endswith("]"):
        inner = value[1:-1].strip()
        if not inner:
            return []
        return [_parse_scalar(part) for part in inner.split(",")]
    if (value.startswith('"') and value.endswith('"')) or (
        value.startswith("'") and value.endswith("'")
    ):
        return value[1:-1]
    try:
        if "." in value:
            return float(value)
        return int(value)
    except ValueError:
        return value


def parse_frontmatter(text: str) -> tuple[dict[str, Any], str]:
    """Parse a small YAML frontmatter block. Returns (data, body).

    Supports scalars, inline lists, booleans, null and simple quoted strings.
    It is intentionally not a full YAML parser.
    """
    if not text.startswith("---"):
        return {}, text
    lines = text.splitlines()
    if len(lines) < 2:
        return {}, text
    end = None
    for index in range(1, len(lines)):
        if lines[index].strip() == "---":
            end = index
            break
    if end is None:
        return {}, text

    data: dict[str, Any] = {}
    for line in lines[1:end]:
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or ":" not in stripped:
            continue
        key, raw = stripped.split(":", 1)
        key = key.strip()
        if not key:
            continue
        data[key] = _parse_scalar(raw)
    body = "\n".join(lines[end + 1:])
    return data, body


def get_section(text: str, heading: str) -> str:
    """Return the body of a Markdown section whose heading starts with `heading`."""
    lines = text.splitlines()
    target = heading.strip().lower()
    start = None
    level = None
    for index, line in enumerate(lines):
        if line.lstrip().startswith("#"):
            level = len(line) - len(line.lstrip("#"))
            title = line.lstrip("#").strip().lower()
            if title.startswith(target):
                start = index + 1
                break
    if start is None:
        return ""
    out: list[str] = []
    for line in lines[start:]:
        if line.lstrip().startswith("#"):
            new_level = len(line) - len(line.lstrip("#"))
            if level is not None and new_level <= level:
                break
        out.append(line)
    return "\n".join(out).strip()


def has_section(text: str, heading: str) -> bool:
    return bool(get_section(text, heading))


# ---------------------------------------------------------------------------
# session model
# ---------------------------------------------------------------------------

def sessions_root(explicit: str | Path | None = None) -> Path:
    if explicit:
        return Path(explicit).expanduser()
    env_dir = os.environ.get("OMP_SESSION_DIR")
    if env_dir:
        return Path(env_dir).expanduser()
    agent_dir = os.environ.get("PI_CODING_AGENT_DIR")
    if agent_dir:
        return Path(agent_dir).expanduser() / "sessions"
    profile = os.environ.get("OMP_PROFILE", "").strip()
    if profile and profile not in ("default",):
        return Path.home() / ".omp" / "profiles" / profile / "agent" / "sessions"
    return Path.home() / ".omp" / "agent" / "sessions"


def read_session(path: str | Path) -> tuple[dict[str, Any] | None, list[dict[str, Any]]]:
    """Read a session JSONL file. Returns (header, entries)."""
    header: dict[str, Any] | None = None
    entries: list[dict[str, Any]] = []
    for obj in read_jsonl(path):
        if header is None and obj.get("type") == "session":
            header = obj
            continue
        entries.append(obj)
    return header, entries


def iter_sessions(
    root: str | Path | None = None,
    cwd_filter: str | Path | None = None,
) -> Iterable[dict[str, Any]]:
    base = sessions_root(root)
    if not base.exists():
        return
    cwd_norm = str(Path(cwd_filter).expanduser().resolve()) if cwd_filter else None
    for path in base.rglob("*.jsonl"):
        if path.name.startswith("."):
            continue
        header, entries = read_session(path)
        if not header and not entries:
            continue
        if cwd_norm and header:
            session_cwd = header.get("cwd")
            if session_cwd:
                try:
                    if str(Path(session_cwd).resolve()) != cwd_norm:
                        continue
                except OSError:
                    pass
        try:
            mtime = path.stat().st_mtime
        except OSError:
            mtime = 0.0
        yield {
            "path": path,
            "header": header or {},
            "entries": entries,
            "mtime": mtime,
        }


def resolve_session(value: str, root: str | Path | None = None) -> Path | None:
    candidate = Path(value).expanduser()
    if candidate.exists() and candidate.is_file():
        return candidate
    sessions = list(iter_sessions(root))
    sessions.sort(key=lambda item: item["mtime"], reverse=True)
    matches = [
        item for item in sessions
        if str(item["header"].get("id", "")).startswith(value)
        or item["path"].stem.split("_")[-1].startswith(value)
    ]
    if not matches:
        return None
    return matches[0]["path"]


def message_text(message: dict[str, Any]) -> str:
    content = message.get("content")
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for block in content:
            if isinstance(block, dict) and block.get("type") == "text":
                parts.append(str(block.get("text", "")))
        return "".join(parts)
    return ""


def message_tool_calls(message: dict[str, Any]) -> list[dict[str, Any]]:
    content = message.get("content")
    if not isinstance(content, list):
        return []
    calls = []
    for block in content:
        if isinstance(block, dict) and block.get("type") == "toolCall":
            calls.append({
                "id": block.get("id"),
                "name": block.get("name"),
                "arguments": block.get("arguments"),
            })
    return calls


def summarize_session(header: dict[str, Any], entries: list[dict[str, Any]]) -> dict[str, Any]:
    messages = [e for e in entries if e.get("type") == "message" and isinstance(e.get("message"), dict)]
    roles: dict[str, int] = {}
    models: list[str] = []
    tool_calls: list[dict[str, Any]] = []
    tool_results: list[dict[str, Any]] = []
    usage = {"input": 0, "output": 0, "cacheRead": 0, "cacheWrite": 0, "totalTokens": 0, "cost": 0.0}

    for entry in messages:
        message = entry["message"]
        role = message.get("role", "unknown")
        roles[role] = roles.get(role, 0) + 1
        if role == "assistant":
            model = message.get("model")
            if model and model not in models:
                models.append(model)
            tool_calls.extend(message_tool_calls(message))
            stats = message.get("usage") or {}
            for key in ("input", "output", "cacheRead", "cacheWrite", "totalTokens"):
                try:
                    usage[key] += int(stats.get(key, 0) or 0)
                except (TypeError, ValueError):
                    pass
            try:
                cost = stats.get("cost") or {}
                usage["cost"] += float(cost.get("total", 0) or 0)
            except (TypeError, ValueError, AttributeError):
                pass
        elif role == "toolResult":
            tool_results.append({
                "toolCallId": message.get("toolCallId"),
                "toolName": message.get("toolName"),
                "isError": message.get("isError", False),
            })

    timestamps = [e.get("timestamp") for e in entries if e.get("timestamp")]
    start = header.get("timestamp") or (timestamps[0] if timestamps else None)
    end = timestamps[-1] if timestamps else start
    duration_s = None
    if start and end:
        try:
            start_dt = datetime.fromisoformat(str(start).replace("Z", "+00:00"))
            end_dt = datetime.fromisoformat(str(end).replace("Z", "+00:00"))
            duration_s = max(0.0, (end_dt - start_dt).total_seconds())
        except ValueError:
            pass

    return {
        "id": header.get("id"),
        "title": header.get("title") or "",
        "cwd": header.get("cwd"),
        "session_file": header.get("sessionFile"),
        "started": start,
        "ended": end,
        "duration_s": duration_s,
        "messages": len(messages),
        "roles": roles,
        "models": models,
        "tool_calls": tool_calls,
        "tool_results": tool_results,
        "usage": usage,
        "errors": [r for r in tool_results if r.get("isError")],
    }


def session_messages(header: dict[str, Any], entries: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [
        e["message"] for e in entries
        if e.get("type") == "message" and isinstance(e.get("message"), dict)
    ]


# ---------------------------------------------------------------------------
# formatting
# ---------------------------------------------------------------------------

def format_table(headers: list[str], rows: list[list[Any]]) -> str:
    if not headers:
        return ""
    text_rows = [[str(cell) for cell in row] for row in rows]
    widths = [len(h) for h in headers]
    for row in text_rows:
        for index, cell in enumerate(row):
            if index < len(widths):
                widths[index] = max(widths[index], len(cell))
    def line(cells: list[str]) -> str:
        return "  ".join(cell.ljust(widths[i]) for i, cell in enumerate(cells)).rstrip()
    out = [line(headers), line(["-" * w for w in widths])]
    out.extend(line(row) for row in text_rows)
    return "\n".join(out)


def human_duration(seconds: float | None) -> str:
    if seconds is None:
        return "?"
    seconds = int(seconds)
    if seconds < 60:
        return f"{seconds}s"
    minutes, sec = divmod(seconds, 60)
    if minutes < 60:
        return f"{minutes}m{sec:02d}s"
    hours, minutes = divmod(minutes, 60)
    return f"{hours}h{minutes:02d}m"


def human_cost(value: float | None) -> str:
    if value is None:
        return "not recorded"
    return f"${value:.6f}"


def eprint(*args: Any) -> None:
    print(*args, file=sys.stderr)


def python_ok() -> bool:
    return sys.version_info >= MIN_PYTHON


def project_root(start: str | Path | None = None) -> Path:
    path = Path(start or ".").expanduser().resolve()
    if path.is_file():
        path = path.parent
    for candidate in [path, *path.parents]:
        if (candidate / ".pace").is_dir() or (candidate / ".git").exists():
            return candidate
    return path


def relpath(path: str | Path, root: str | Path) -> str:
    try:
        return str(Path(path).resolve().relative_to(Path(root).resolve()))
    except ValueError:
        return str(path)
