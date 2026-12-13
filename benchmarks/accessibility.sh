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
exec 3>&2
exec xvfb-run -a sh -c \
    'exec dbus-run-session -- env VEYLPOST_ISOLATED=1 python3 "$1" 2>&3' sh "$script"
