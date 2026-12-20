const std = @import("std");
const refs = @import("expected.zig");
const alloc = std.heap.page_allocator;
const win = std.os.windows.WINAPI;
const wide = std.unicode.utf8ToUtf16LeStringLiteral;
const Version = extern struct {
    size: u32 = @sizeOf(Version),
    major: u32 = 0,
    minor: u32 = 0,
    build: u32 = 0,
    platform: u32 = 0,
    service: [128]u16 = [_]u16{0} ** 128,
};
extern "ntdll" fn RtlGetVersion(*Version) callconv(win) i32;
extern "user32" fn SetProcessDPIAware() callconv(win) i32;
extern "user32" fn GetSystemMetrics(i32) callconv(win) i32;
extern "user32" fn GetDC(?*anyopaque) callconv(win) ?*anyopaque;
extern "user32" fn ReleaseDC(?*anyopaque, *anyopaque) callconv(win) i32;
extern "gdi32" fn GetDeviceCaps(*anyopaque, i32) callconv(win) i32;
extern "winspool" fn GetDefaultPrinterW(?[*]u16, *u32) callconv(win) i32;
extern "user32" fn MessageBoxW(?*anyopaque, [*:0]const u16, [*:0]const u16, u32) callconv(win) i32;
const Snapshot = struct {
    kind: []const u8 = "CoveWindowsProbe",
    build: []const u8 = refs.build,
    timeMs: i64,
    windowsBuild: u32 = 0,
    width: i32 = 0,
    height: i32 = 0,
    dpi: i32 = 0,
    defaultPrinterReported: bool = false,
    files: [refs.names.len]bool = [_]bool{false} ** refs.names.len,
};
fn matches(dir: std.fs.Dir, name: []const u8, expected: []const u8) bool {
    const data = dir.readFileAlloc(alloc, name, 8 * 1024 * 1024) catch return false;
    defer alloc.free(data);
    var digest: [32]u8 = undefined;
    std.crypto.hash.sha2.Sha256.hash(data, &digest, .{});
    return std.mem.eql(u8, &std.fmt.bytesToHex(digest, .lower), expected);
}
fn record(dir: std.fs.Dir, s: Snapshot, name: []const u8) !void {
    const data = try std.json.stringifyAlloc(alloc, s, .{});
    defer alloc.free(data);
    const f = try dir.createFile(name, .{ .exclusive = true });
    errdefer dir.deleteFile(name) catch {};
    defer f.close();
    try f.writeAll(data);
    try f.sync();
}
fn collect(dir: std.fs.Dir) !bool {
    var s = Snapshot{ .timeMs = std.time.milliTimestamp() };
    var v = Version{};
    if (RtlGetVersion(&v) == 0) s.windowsBuild = v.build;
    _ = SetProcessDPIAware();
    s.width = GetSystemMetrics(0);
    s.height = GetSystemMetrics(1);
    if (GetDC(null)) |dc| {
        s.dpi = GetDeviceCaps(dc, 88);
        _ = ReleaseDC(null, dc);
    }
    // Ask for the required buffer length only. No queue name is collected.
    var chars: u32 = 0;
    _ = GetDefaultPrinterW(null, &chars);
    s.defaultPrinterReported = chars > 1;
    var ok = true;
    for (refs.names, refs.hashes, 0..) |key, expected, i| {
        s.files[i] = matches(dir, key, expected);
        if (!s.files[i]) ok = false;
    }
    var buf: [96]u8 = undefined;
    try record(dir, s, try std.fmt.bufPrint(&buf, "Cove-Windows-{d}.json", .{s.timeMs}));
    return ok;
}
fn run() !bool {
    const root = try std.fs.selfExeDirPathAlloc(alloc);
    defer alloc.free(root);
    var dir = try std.fs.openDirAbsolute(root, .{});
    defer dir.close();
    return collect(dir);
}
pub fn main() u8 {
    const args = std.process.argsAlloc(alloc) catch return 1;
    defer std.process.argsFree(alloc, args);
    const quiet = args.len == 2 and std.mem.eql(u8, args[1], "--check");
    const ok = run() catch {
        if (!quiet) _ = MessageBoxW(null, wide("Could not save the report. Extract the ZIP to a writable folder and retry."), wide("Cove diagnostics"), 0x10);
        return 1;
    };
    if (!quiet) _ = MessageBoxW(null, if (ok) wide("Report saved beside this program. Open Windows-Checks.html and attach the new Cove-Windows JSON. Hardware checks remain manual.") else wide("One or more files differ or are missing. Review the saved JSON in Windows-Checks.html before using this copy."), wide("Cove diagnostics"), if (ok) 0x40 else 0x30);
    return if (ok) 0 else 2;
}
test "matching, changed and missing files" {
    var d = std.testing.tmpDir(.{});
    defer d.cleanup();
    const digest = "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad";
    try std.testing.expect(!matches(d.dir, "x", digest));
    try d.dir.writeFile(.{ .sub_path = "x", .data = "abc" });
    try std.testing.expect(matches(d.dir, "x", digest));
    try d.dir.writeFile(.{ .sub_path = "x", .data = "abd" });
    try std.testing.expect(!matches(d.dir, "x", digest));
}
test "report round trip and existing reports preserved" {
    var d = std.testing.tmpDir(.{});
    defer d.cleanup();
    var s = Snapshot{ .timeMs = 123456789, .windowsBuild = 26100, .width = 1920, .height = 1080, .dpi = 120 };
    s.files[0] = true;
    try record(d.dir, s, "r.json");
    try std.testing.expectError(error.PathAlreadyExists, record(d.dir, .{ .timeMs = 1 }, "r.json"));
    const text = try d.dir.readFileAlloc(alloc, "r.json", 4096);
    defer alloc.free(text);
    const parsed = try std.json.parseFromSlice(Snapshot, alloc, text, .{});
    defer parsed.deinit();
    try std.testing.expectEqualDeep(s, parsed.value);
    if (std.process.getEnvVarOwned(alloc, "COVE_FIXTURE_DIR")) |path| {
        defer alloc.free(path);
        var folder = try std.fs.openDirAbsolute(path, .{});
        defer folder.close();
        s.timeMs = std.time.milliTimestamp();
        try record(folder, s, "synthetic-probe.json");
    } else |_| {}
}
test "Windows version layout" {
    try std.testing.expectEqual(@as(usize, 276), @sizeOf(Version));
}
