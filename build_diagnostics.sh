#!/bin/sh
set -eu
ZIG=${ZIG:-zig}
test "$("$ZIG" version)" = 0.13.0
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp diagnostics.zig "$tmp/"
python3 - "$tmp/expected.zig" <<'PY'
from pathlib import Path
import json,hashlib,re,sys
names=['Cove.html','Cove.exe','CoveSetup.exe','CoveCamera.exe','CovePrint.exe','Windows-Checks.html']
build=re.search("latestCheck=\\{build:'([^']+)'",Path('Cove.html').read_text())[1]
def array(values):
 return '[_][]const u8{'+','.join(map(json.dumps,values))+'}'
Path(sys.argv[1]).write_text('pub const build='+json.dumps(build)+';\npub const names='+array(names)+';\npub const hashes='+array([hashlib.sha256(Path(n).read_bytes()).hexdigest() for n in names])+';\n')
PY
"$ZIG" test "$tmp/diagnostics.zig" -O ReleaseSafe
"$ZIG" build-exe "$tmp/diagnostics.zig" -target x86_64-windows-gnu -O ReleaseSmall -fstrip -femit-bin="$tmp/CoveDiagnostics.exe" -luser32 -lgdi32 -lwinspool -lntdll --subsystem windows
cp "$tmp/CoveDiagnostics.exe" .
