#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
script=benchmarks/run.py
if [ "${1:-}" = --clipboard ]; then script=benchmarks/clipboard.py; shift; fi
exec sh benchmarks/isolated.sh "$script" "$@"
