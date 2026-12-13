#!/bin/sh
# Ask a disposable AT-SPI registry what a desktop accessibility client can see.
set -eu
cd "$(dirname "$0")/.."
script=benchmarks/accessibility.py
case "${1:-}" in
    --desktop) script=benchmarks/desktop.py ;;
    "") ;;
    *) echo "usage: $0 [--desktop]" >&2; exit 2 ;;
esac
exec sh benchmarks/isolated.sh "$script"
