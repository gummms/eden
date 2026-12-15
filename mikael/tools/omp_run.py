#!/usr/bin/env python3
# Adapted from Machina Gygax tools/omp_run.py (MIT, Copyright (c) 2026 Machina Gygax contributors; full notice in mikael/LICENSE-machina-gygax.md). Changes: none; imported at commit 21b9591.
"""Run one omp prompt headlessly and normalize the JSON event stream.

This is a small wrapper, not a framework. It exists so a script can get the final
answer, the tool calls, the usage and the exit code without parsing omp's stream
in every caller.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import omp_common as common


def build_command(args: argparse.Namespace, prompt: str) -> list[str]:
    omp = common.find_omp()
    if not omp:
        raise SystemExit("omp not found on PATH; set OMP_BIN or install omp")
    cmd = [omp, "-p", "--mode", "json", "--no-title"]
    if args.max_time:
        cmd += ["--max-time", str(args.max_time)]
    if args.max_cost is not None:
        cmd += ["--max-cost", str(args.max_cost)]
    if args.model:
        cmd += ["--model", args.model]
    if args.thinking:
        cmd += ["--thinking", args.thinking]
    if args.approval_mode:
        cmd += ["--approval-mode", args.approval_mode]
    if args.no_session:
        cmd.append("--no-session")
    if args.add_dir:
        for path in args.add_dir:
            cmd += ["--add-dir", path]
    cmd.append(prompt)
    return cmd


def parse_events(events: list[dict]) -> dict:
    assistant_messages = []
    tool_calls = []
    tool_results = []
    errors = []
    event_types: dict[str, int] = {}

    for event in events:
        event_type = event.get("type", "unknown")
        event_types[event_type] = event_types.get(event_type, 0) + 1
        if event_type == "message_end":
            message = event.get("message") or {}
            role = message.get("role")
            if role == "assistant":
                assistant_messages.append(message)
                for call in common.message_tool_calls(message):
                    tool_calls.append(call)
            elif role == "toolResult":
                tool_results.append({
                    "toolCallId": message.get("toolCallId"),
                    "toolName": message.get("toolName"),
                    "isError": message.get("isError", False),
                    "text": common.message_text(message)[:2000],
                })
        elif event_type in ("error", "terminal_error", "session_error"):
            errors.append(event)

    final_text = ""
    if assistant_messages:
        final_text = common.message_text(assistant_messages[-1])

    usage = {"input": 0, "output": 0, "cacheRead": 0, "cacheWrite": 0, "totalTokens": 0, "cost": 0.0}
    for message in assistant_messages:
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

    return {
        "final_text": final_text,
        "assistant_messages": len(assistant_messages),
        "tool_calls": tool_calls,
        "tool_results": tool_results,
        "errors": errors,
        "event_types": event_types,
        "usage": usage,
    }


def run(args: argparse.Namespace) -> int:
    prompt = " ".join(args.prompt).strip()
    if args.prompt_file:
        prompt = common.read_text(args.prompt_file).strip()
    if not prompt and not sys.stdin.isatty():
        prompt = sys.stdin.read().strip()
    if not prompt:
        print("no prompt: pass text, --prompt-file, or stdin", file=sys.stderr)
        return 2

    try:
        cmd = build_command(args, prompt)
    except SystemExit as exc:
        print(str(exc), file=sys.stderr)
        return 127

    if args.dry_run:
        print(json.dumps({"command": cmd, "cwd": str(Path(args.cwd).resolve())}, indent=2))
        return 0

    started = time.time()
    result = common.run_cmd(
        cmd,
        cwd=Path(args.cwd).expanduser(),
        timeout=args.timeout,
        env={"OMP_BIN": common.find_omp() or "omp"},
    )
    elapsed = time.time() - started

    events = []
    for line in result["stdout"].splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            events.append(json.loads(line))
        except json.JSONDecodeError:
            continue

    parsed = parse_events(events)
    normalized = {
        "ok": result["returncode"] == 0 and not parsed["errors"],
        "exit_code": result["returncode"],
        "timed_out": result["timed_out"],
        "duration_s": round(elapsed, 3),
        "cwd": str(Path(args.cwd).resolve()),
        "model": args.model or "session default",
        "prompt": prompt,
        "text": parsed["final_text"],
        "assistant_messages": parsed["assistant_messages"],
        "tool_calls": parsed["tool_calls"],
        "tool_results": parsed["tool_results"],
        "usage": parsed["usage"],
        "event_types": parsed["event_types"],
        "errors": parsed["errors"],
        "stderr_tail": "\n".join(result["stderr"].splitlines()[-20:]),
    }

    if args.out:
        out = Path(args.out).expanduser()
        payload = {
            "type": "omp_run",
            "at": common.now_iso(),
            "command": cmd[:-1] + ["<prompt>"],
            **normalized,
        }
        common.atomic_write(out, json.dumps(payload, indent=2, ensure_ascii=False) + "\n")

    if args.json:
        print(json.dumps(normalized, indent=2, ensure_ascii=False))
    else:
        if normalized["text"]:
            print(normalized["text"])
        print(
            f"\n[omp] exit={normalized['exit_code']} "
            f"time={common.human_duration(normalized['duration_s'])} "
            f"tokens={normalized['usage']['totalTokens']} "
            f"cost={common.human_cost(normalized['usage']['cost'])} "
            f"tools={len(normalized['tool_calls'])}",
            file=sys.stderr,
        )
        if normalized["errors"]:
            print(f"[omp] {len(normalized['errors'])} error event(s)", file=sys.stderr)

    return result["returncode"]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Run one omp prompt headlessly and normalize the JSON event stream.",
    )
    parser.add_argument("prompt", nargs="*", help="prompt text")
    parser.add_argument("--cwd", default=".", help="working directory (default: .)")
    parser.add_argument("--model", help="model id or role alias")
    parser.add_argument("--thinking", help="thinking level")
    parser.add_argument("--approval-mode", help="always-ask|always-ask-cached|write|yolo")
    parser.add_argument("--timeout", type=int, default=300, help="subprocess timeout in seconds (default: 300)")
    parser.add_argument("--max-time", type=int, default=300, help="omp session limit in seconds (default: 300)")
    parser.add_argument("--max-cost", type=float, default=None, help="stop at this spend in USD")
    parser.add_argument("--out", help="write a normalized receipt JSON here")
    parser.add_argument("--json", action="store_true", help="print the normalized JSON result")
    parser.add_argument("--no-session", action="store_true", help="do not persist the session")
    parser.add_argument("--prompt-file", help="read the prompt from a file")
    parser.add_argument("--add-dir", action="append", help="extra workspace root (repeatable)")
    parser.add_argument("--dry-run", action="store_true", help="print the command without running")
    args = parser.parse_args(argv)
    return run(args)


if __name__ == "__main__":
    raise SystemExit(main())
