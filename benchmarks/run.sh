#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
# Some Ubuntu xvfb-run versions merge stderr into stdout. Preserve both.
script=benchmarks/run.py
if [ "${1:-}" = --clipboard ]; then script=benchmarks/clipboard.py; shift; fi
exec 3>&2
exec xvfb-run -a -s "-screen 0 1280x900x24 -dpi 96" \
    sh -c 'exec env VEYLPOST_ISOLATED=1 python3 "$@" 2>&3' sh "$script" "$@"
