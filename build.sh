set -eu
d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT
for lib in shell kernel user; do
 sed -n '3,$p' "$lib.def" | sed 's/^/.global &/;p;s/.global //;s/$/: ret/' | as -o "$d/stub.o"
 ld -mi386pep --dll --out-implib "$d/$lib.a" "$lib.def" "$d/stub.o" -o "$d/dummy.dll"
done
gcc -fno-ident -fshort-wchar -mabi=ms -Os -ffreestanding -fno-asynchronous-unwind-tables -fno-stack-protector -fpie -c launcher.c -o "$d/launcher.o"
ld -mi386pep --no-insert-timestamp --image-base 0x400000 --subsystem windows -e entry -s "$d/launcher.o" "$d"/*.a -o Cove.exe
objdump -p Cove.exe | grep -E 'DLL Name|ShellExecuteW|GetModuleFileNameW|ExitProcess|MessageBoxW'
