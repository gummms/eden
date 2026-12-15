#!/bin/sh
# Standalone check of raphael/install: a new vault validates, and a non-empty folder is refused.
# Needs the eden binary on PATH or in EDEN (for example target/debug/eden).
set -eu
here=$(cd "$(dirname "$0")/.." && pwd)
eden=${EDEN:-eden}
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT

"$here/install" "$tmp/vault" >/dev/null
"$eden" raphael validate "$tmp/vault"
if "$here/install" "$tmp/vault" 2>/dev/null; then
    echo "FAIL: install overwrote a non-empty folder" >&2
    exit 1
fi
echo "ok: install creates a valid vault and refuses a non-empty folder"
