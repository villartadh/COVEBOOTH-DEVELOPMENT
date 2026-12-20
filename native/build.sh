#!/bin/sh
set -eu
: "${ZIG:=zig}"
"$ZIG" cc -target x86_64-windows-gnu -Wall -Wextra -Werror -O2 -s -municode -Wl,--subsystem,windows native/print.c -o CovePrint.exe -lcomdlg32 -lgdi32 -luser32 -lshell32
"$ZIG" cc -target x86_64-windows-gnu -Wall -Wextra -Werror -O2 -s -municode -Wl,--subsystem,windows native/camera.c -o CoveCamera.exe -lole32 -loleaut32 -luuid -luser32 -lshell32
