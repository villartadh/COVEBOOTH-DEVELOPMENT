# Runtime choices

| Option | Device and print path | Trade-offs |
|---|---|---|
| Cove HTML, Canvas and IndexedDB | Browser camera, print dialog and local files | Small package, offline, cross-platform UI. Browser memory and storage policy vary. No direct camera SDK access. |
| C# WPF and SQLite | Windows drivers, native SDK adapters and spooler | Preferred production host for Windows-only peripherals. More integration and packaging work. |
| WinUI 3 | Native Windows integration | Additional deployment work and Windows-only UI |
| Electron | Chromium plus native bridge | Predictable runtime, larger distribution and memory footprint |
| Tauri | WebView2 and Rust commands | Smaller distribution but requires WebView2 and native bindings |
| Qt and C++ | Native vendor libraries | Portable interface, more build complexity and licensing review |
| PostgreSQL | Shared service for multiple stations | Adds server operations and network failure modes |

The preview includes qrcode-generator 2.0.4 by Kazuhiko Arase, MIT license. The encoder runs offline. The source distribution file dist/qrcode.js had SHA-256 79ec86f82856005b1c887905cfccfcfbec3821ca61c7fd5a952faa5f778f791c before whitespace normalization. jsQR 1.4.0 is an independent test-only decoder. See THIRD-PARTY-NOTICES.txt. Build dependencies are GCC and GNU binutils. QA uses Playwright, Pillow, PyMuPDF and Chromium. REA and Python are research tools. The original dependency matrix with exact referenced assembly versions is in evidence/rea.json. No production SDK license, redistributable clearance, lifecycle guarantee, runtime benchmark or cross-platform support is assumed.

The helper build used Zig 0.13.0 with its Windows GNU target. Runtime interfaces include Windows common dialogs, GDI, Shell and COM Automation. The camera needs WIA Automation with Take Picture and JPEG transfer. API references include [StartDocW](https://learn.microsoft.com/en-us/windows/win32/api/wingdi/nf-wingdi-startdocw), [WIA commands](https://learn.microsoft.com/en-us/previous-versions/windows/desktop/wiaaut/-wiaaut-consts-commandid) and [ExecuteCommand](https://learn.microsoft.com/en-us/previous-versions/windows/desktop/wiaaut/-wiaaut-idevice-executecommand). Driver compatibility is unverified.

Setup uses Zig 0.13.0 and Win32 user32 dialogs. axe-core 4.10.3 is a test dependency only.
