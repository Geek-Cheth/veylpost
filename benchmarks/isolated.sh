#!/bin/sh
# Called by run.sh and accessibility.sh from the repository root.
set -eu
unset DISPLAY WAYLAND_DISPLAY WAYLAND_SOCKET AT_SPI_BUS_ADDRESS IBUS_ADDRESS IBUS_ADDRESS_FILE
unset DBUS_SESSION_BUS_ADDRESS
# Older xvfb-run merges stderr into stdout. Newer versions reserve fd 3.
exec 9>&2
# Noninteractive runs must not let xvfb-run probe the caller's terminal.
exec </dev/null
exec xvfb-run -a -s "-screen 0 1280x900x24 -dpi 96" sh -c \
    'exec dbus-run-session --config-file=benchmarks/session.conf -- \
        env VEYLPOST_ISOLATED=1 python3 "$@" 2>&9 9>&-' sh "$@"
