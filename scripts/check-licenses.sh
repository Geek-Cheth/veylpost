#!/usr/bin/env bash
# Compare with the reviewed normal and build dependencies on x86_64 Linux.
set -euo pipefail
cd "$(dirname "$0")/.."
echo '3972dc9744f6499f0f9b2dbf76696f2ae7ad8af9b23dde66d6af86c9dfb36986  LICENSE' | sha256sum -c - >&2
cargo metadata --no-deps --locked --format-version 1 | python3 -c '
import json, sys
for package in json.load(sys.stdin)["packages"]:
    if package["license"] != "GPL-3.0-only":
        sys.exit("Check the first-party license for " + package["name"])
'
cargo tree --workspace --locked -e normal,build --target x86_64-unknown-linux-gnu \
    --prefix none --format '{p} {l}' --no-dedupe |
    sed -E 's/ \(proc-macro\)//; /^$/d; /^veylpost-/d' |
    LC_ALL=C sort -u | diff -u docs/linux-licenses.txt -
