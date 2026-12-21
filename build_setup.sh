#!/bin/sh
set -eu
ZIG=${ZIG:-zig}
test "$("$ZIG" version)" = 0.13.0
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
python ci_fixture.py v0.43.0-eng.1 "$work/prior.html"
cp setup.zig Cove.html "$work/"
"$ZIG" test "$work/setup.zig" -O ReleaseSafe
"$ZIG" build-exe setup.zig -target x86_64-windows-gnu -O ReleaseSmall -fstrip -femit-bin="$work/CoveSetup.exe" -luser32 --subsystem windows
cp "$work/CoveSetup.exe" .
