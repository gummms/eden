#!/bin/sh
# Eden + Mikael at the pin in angels.toml (D017): sync the pinned tag, scaffold a project with it, and check
# Mikael's lessons against Raphael's C1 with `eden raphael validate`. Needs the network, git, Python 3.10+ and
# the eden binary (EDEN, default `eden`). Run from anywhere; it works in Eden's root.
# On Windows (Git Bash), set PYTHON=python if `python3` is the Microsoft Store stub.
set -eu
root=$(cd "$(dirname "$0")/../.." && pwd)
eden=${EDEN:-eden}
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cd "$root"

"$eden" angels sync mikael
"$eden" angels sync mikael | grep -q "up to date"
mikael="$root/.angels/bin/mikael"

"$mikael" setup "$tmp/project" --name Demo --rigor standard --delivery cli --harness claude-code >/dev/null
(cd "$tmp/project" && "$mikael" validate >/dev/null && "$mikael" agents check >/dev/null)

"$root/raphael/install" "$tmp/vault" >/dev/null
cp "$root"/.angels/mikael/lessons/L*.md "$tmp/vault/70-lessons/"
"$eden" raphael validate "$tmp/vault"

echo "ok: pinned Mikael syncs, scaffolds a valid project, and its lessons pass C1"
