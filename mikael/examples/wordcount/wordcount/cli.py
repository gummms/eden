import argparse
import sys

from . import count_words, read_text


def choose(gui, paths, stdin):
    """Return "window", "stdin" or "paths" for the parsed arguments and this stdin object."""
    if gui:
        return "window"
    if not paths:
        return "window" if stdin is None or stdin.isatty() else "stdin"
    return "paths"


def _reason(error):
    return error.strerror or str(error) if isinstance(error, OSError) else str(error)


def main(argv):
    parser = argparse.ArgumentParser(prog="wordcount", description="Count the words of files or stdin.")
    parser.add_argument("--gui", action="store_true", help="open the window")
    parser.add_argument("paths", nargs="*", help="files to count")
    try:
        args = parser.parse_args(argv)
    except SystemExit as exit:
        return exit.code
    if args.gui and args.paths:
        try:
            parser.error("--gui takes no paths")
        except SystemExit as exit:
            return exit.code

    action = choose(args.gui, args.paths, sys.stdin)
    if action == "window":
        from . import gui  # only here: the counting path never imports tkinter

        gui.run()
        return 0

    code = 0
    inputs = [(p, lambda p=p: read_text(p), f" {p}") for p in args.paths]
    if action == "stdin":
        inputs = [("stdin", lambda: read_text(sys.stdin.buffer.read()), "")]
    for name, load, suffix in inputs:
        try:
            print(f"{count_words(load())}{suffix}")
        except (OSError, ValueError) as error:
            print(f"wordcount: cannot read {name}: {_reason(error)}", file=sys.stderr)
            code = 1
    return code
