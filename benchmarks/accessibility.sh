#!/bin/sh
# Ask a disposable AT-SPI registry what a desktop accessibility client can see.
set -eu
cd "$(dirname "$0")/.."
exec xvfb-run -a dbus-run-session -- env VEYLPOST_ISOLATED=1 python3 benchmarks/accessibility.py
