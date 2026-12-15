#!/usr/bin/env python3
# Adapted from Machina Gygax tools/omp_session.py (MIT, Copyright (c) 2026 Machina Gygax contributors; full notice in mikael/LICENSE-machina-gygax.md). Changes: none; imported at commit 21b9591.
"""Inspect omp sessions offline: list, show, tail, last, export.

Reads the session JSONL directly. It does not call a model.
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

import omp_common as common


def cmd_list(args: argparse.Namespace) -> int:
    sessions = list(common.iter_sessions(args.sessions_dir, args.cwd_filter))
    sessions.sort(key=lambda item: item["mtime"], reverse=True)
    if args.limit:
        sessions = sessions[: args.limit]

    rows = []
    for item in sessions:
        header = item["header"]
        summary = common.summarize_session(header, item["entries"])
        rows.append([
            str(header.get("id", ""))[:12],
            (summary["title"] or "?")[:40],
            common.datetime.fromtimestamp(item["mtime"]).strftime("%Y-%m-%d %H:%M")
            if hasattr(common, "datetime") else "?",
            summary["messages"],
            ",".join(summary["models"])[:28] or "?",
            common.human_cost(summary["usage"]["cost"]),
            str(item["path"]),
        ])

    if args.json:
        print(json.dumps([
            {
                "id": item["header"].get("id"),
                "title": item["header"].get("title"),
                "cwd": item["header"].get("cwd"),
                "path": str(item["path"]),
                "messages": common.summarize_session(item["header"], item["entries"])["messages"],
            }
            for item in sessions
        ], indent=2))
    else:
        print(common.format_table(
            ["id", "title", "modified", "msgs", "model", "cost", "path"],
            rows,
        ))
        print(f"\n{len(sessions)} session(s)")
    return 0


def cmd_show(args: argparse.Namespace) -> int:
    path = common.resolve_session(args.session, args.sessions_dir)
    if not path:
        print(f"session not found: {args.session}", file=sys.stderr)
        return 1
    header, entries = common.read_session(path)
    summary = common.summarize_session(header or {}, entries)
    messages = common.session_messages(header or {}, entries)

    if args.messages:
        messages = messages[-args.messages:]

    if args.json:
        payload = {
            "session": str(path),
            "summary": summary,
            "messages": [
                {
                    "role": m.get("role"),
                    "model": m.get("model"),
                    "text": common.message_text(m),
                    "tool_calls": common.message_tool_calls(m),
                    "usage": m.get("usage"),
                }
                for m in messages
            ],
        }
        print(json.dumps(payload, indent=2, ensure_ascii=False))
        return 0

    print(f"session: {path}")
    print(f"id:      {summary['id']}")
    print(f"title:   {summary['title'] or '(untitled)'}")
    print(f"cwd:     {summary['cwd']}")
    print(f"models:  {', '.join(summary['models']) or '(none recorded)'}")
    print(f"turns:   {summary['messages']} messages · {len(summary['tool_calls'])} tool calls")
    print(f"duration:{common.human_duration(summary['duration_s'])}")
    print(f"tokens:  {summary['usage']['totalTokens']} · cost {common.human_cost(summary['usage']['cost'])}")
    if summary["errors"]:
        print(f"errors:  {len(summary['errors'])} failed tool result(s)")
    print()

    for message in messages:
        role = message.get("role", "?")
        text = common.message_text(message).strip()
        calls = common.message_tool_calls(message)
        if text:
            first = text.splitlines()[0]
            print(f"[{role}] {first[:160]}")
        for call in calls:
            print(f"[{role}] -> {call['name']}({json.dumps(call['arguments'], ensure_ascii=False)[:160]})")
    return 0


def cmd_tail(args: argparse.Namespace) -> int:
    path = common.resolve_session(args.session, args.sessions_dir)
    if not path:
        print(f"session not found: {args.session}", file=sys.stderr)
        return 1
    header, entries = common.read_session(path)
    entries = entries[-args.n:]
    if args.json:
        print(json.dumps({"session": str(path), "header": header, "entries": entries}, indent=2, ensure_ascii=False))
    else:
        print(json.dumps(header, ensure_ascii=False))
        for entry in entries:
            print(json.dumps(entry, ensure_ascii=False)[:1000])
    return 0


def cmd_last(args: argparse.Namespace) -> int:
    sessions = list(common.iter_sessions(args.sessions_dir, args.cwd_filter))
    if not sessions:
        print("no sessions found", file=sys.stderr)
        return 1
    sessions.sort(key=lambda item: item["mtime"], reverse=True)
    args.session = str(sessions[0]["path"])
    args.messages = args.messages or 10
    return cmd_show(args)


def cmd_export(args: argparse.Namespace) -> int:
    path = common.resolve_session(args.session, args.sessions_dir)
    if not path:
        print(f"session not found: {args.session}", file=sys.stderr)
        return 1

    out_dir = Path(args.out).expanduser()
    out_dir.mkdir(parents=True, exist_ok=True)

    if args.html:
        omp = common.find_omp()
        if not omp:
            print("omp not found; cannot export HTML", file=sys.stderr)
            return 127
        result = common.run_cmd([omp, "--export", str(path)], timeout=args.timeout)
        if result["stdout"].strip():
            print(result["stdout"].strip())
        if result["returncode"] != 0:
            print(result["stderr"].strip(), file=sys.stderr)
        return result["returncode"]

    target = out_dir / path.name
    if target.resolve() != path.resolve():
        shutil.copy2(path, target)
    print(target)
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Inspect omp sessions offline: list, show, tail, last, export.",
    )
    parser.add_argument("--sessions-dir", dest="sessions_dir_global", help="override the sessions directory")
    sub = parser.add_subparsers(dest="command", required=True)

    p_list = sub.add_parser("list", help="list sessions")
    p_list.add_argument("--cwd", dest="cwd_filter", help="only sessions whose header cwd matches")
    p_list.add_argument("--limit", type=int, default=20)
    p_list.add_argument("--json", action="store_true")
    p_list.set_defaults(func=cmd_list, sessions_dir=None)

    p_show = sub.add_parser("show", help="show one session")
    p_show.add_argument("session", help="session path, id prefix, or outdir basename")
    p_show.add_argument("--messages", type=int, default=0, help="show the last N messages")
    p_show.add_argument("--json", action="store_true")
    p_show.set_defaults(func=cmd_show, sessions_dir=None)

    p_tail = sub.add_parser("tail", help="print the last raw entries")
    p_tail.add_argument("session")
    p_tail.add_argument("--n", type=int, default=10)
    p_tail.add_argument("--json", action="store_true")
    p_tail.set_defaults(func=cmd_tail, sessions_dir=None)

    p_last = sub.add_parser("last", help="show the most recent session")
    p_last.add_argument("--cwd", dest="cwd_filter")
    p_last.add_argument("--messages", type=int, default=10)
    p_last.add_argument("--json", action="store_true")
    p_last.set_defaults(func=cmd_last, sessions_dir=None)

    p_export = sub.add_parser("export", help="copy a session JSONL, or export HTML")
    p_export.add_argument("session")
    p_export.add_argument("--out", default=".", help="output directory (default: .)")
    p_export.add_argument("--html", action="store_true", help="call `omp --export` for HTML")
    p_export.add_argument("--timeout", type=int, default=120)
    p_export.set_defaults(func=cmd_export, sessions_dir=None)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    # The subparsers set a local default; the global option wins when present.
    if getattr(args, "sessions_dir", None) is None:
        args.sessions_dir = getattr(args, "sessions_dir_global", None)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
