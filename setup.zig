const std = @import("std");
const mem = std.mem;
const Dir = std.fs.Dir;
const alloc = std.heap.page_allocator;
const current = @embedFile("Cove.html");
const previous = "17821cb8c72db529357ad2ed6f41f182eb14277413c063b2a7f6c15827d01702";
const target = "Cove.html";
const recovery = "Cove-0.40.0.recovery.html";
const Action = enum { install, rollback };
const Result = enum { installed, upgraded, restored, unchanged };

fn read(d: Dir, name: []const u8) ![]const u8 {
    return d.readFileAlloc(alloc, name, 4 * 1024 * 1024);
}
fn matches(d: Dir, name: []const u8, bytes: []const u8) !bool {
    const data = try read(d, name);
    defer alloc.free(data);
    return mem.eql(u8, data, bytes);
}
fn known(bytes: []const u8) bool {
    var hash: [32]u8 = undefined;
    std.crypto.hash.sha2.Sha256.hash(bytes, &hash, .{});
    return mem.eql(u8, &std.fmt.bytesToHex(hash, .lower), previous);
}
fn replace(d: Dir, name: []const u8, before: ?[]const u8, bytes: []const u8, interrupt: bool) !void {
    var stage = try d.atomicFile(name, .{});
    defer stage.deinit();
    try stage.file.writeAll(bytes);
    try stage.file.sync();
    stage.file.close();
    stage.file_open = false;
    if (!try matches(d, &stage.tmp_path_buf, bytes)) return error.StagingMismatch;
    if (before) |expected| {
        if (!try matches(d, name, expected)) return error.FileChanged;
    } else {
        if (d.statFile(name)) |_| return error.FileChanged else |e| if (e != error.FileNotFound) return e;
    }
    if (interrupt) return error.Interrupted;
    try stage.finish();
    if (!try matches(d, name, bytes)) return error.VerifyFailed;
}
fn apply(d: Dir, action: Action, interrupt: bool) !Result {
    const lock = try d.createFile(".setup.lock", .{ .truncate = false, .lock = .exclusive, .lock_nonblocking = true });
    defer lock.close();
    const old = read(d, target) catch |e| {
        if (e != error.FileNotFound or action == .rollback) return e;
        try replace(d, target, null, current, interrupt);
        return .installed;
    };
    defer alloc.free(old);
    if (action == .rollback) {
        if (!mem.eql(u8, old, current)) return error.CurrentBuildRequired;
        const prior = try read(d, recovery);
        defer alloc.free(prior);
        if (!known(prior)) return error.InvalidRecovery;
        try replace(d, target, old, prior, interrupt);
        return .restored;
    }
    if (mem.eql(u8, old, current)) return .unchanged;
    if (!known(old)) return error.UnrecognizedInstallation;
    const exists = matches(d, recovery, old) catch |e| switch (e) {
        error.FileNotFound => blk: {
            try replace(d, recovery, null, old, false);
            break :blk true;
        },
        else => return e,
    };
    if (!exists) return error.RecoveryConflict;
    try replace(d, target, old, current, interrupt);
    return .upgraded;
}

const wide = std.unicode.utf8ToUtf16LeStringLiteral;
extern "user32" fn MessageBoxW(?*anyopaque, [*:0]const u16, [*:0]const u16, u32) callconv(std.os.windows.WINAPI) i32;
fn message(txt: []const u8, flags: u32) i32 {
    const w = std.unicode.utf8ToUtf16LeAllocZ(alloc, txt) catch return 0;
    defer alloc.free(w);
    return MessageBoxW(null, w, wide("Cove Booth 0.41.0 | Engineering preview"), flags);
}
fn run(action: Action) !void {
    const root = try std.process.getEnvVarOwned(alloc, "LOCALAPPDATA");
    defer alloc.free(root);
    var base = try std.fs.openDirAbsolute(root, .{});
    defer base.close();
    base.makeDir("CoveBooth") catch |e| if (e != error.PathAlreadyExists) return e;
    var d = try base.openDir("CoveBooth", .{ .no_follow = true });
    defer d.close();
    const result = try apply(d, action, false);
    const msg = try std.fmt.allocPrint(alloc, "{s}\n\nOpen this file in the same browser profile:\n{s}\\CoveBooth\\Cove.html\n\nHelpers remain in the extracted folder.", .{ switch (result) {
        .installed => "Installed Cove Booth 0.41.0.",
        .upgraded => "Updated to 0.41.0 and saved the verified 0.40.0 copy.",
        .restored => "Restored 0.40.0. Browser data was left in place.",
        .unchanged => "Version 0.41.0 is already installed.",
    }, root });
    defer alloc.free(msg);
    _ = message(msg, 64);
}
// Windows CI supplies an empty scratch directory and an exported Git fixture.
fn check() !void {
    var dir = std.fs.cwd();
    if (!try matches(dir, target, current)) return error.PayloadMismatch;
    const old = try read(dir, "prior.html");
    defer alloc.free(old);
    if (!known(old)) return error.UnrecognizedFixture;
    const scratch = try std.fmt.allocPrint(alloc, "cove-test-{x}", .{std.crypto.random.int(u128)});
    defer alloc.free(scratch);
    try dir.makeDir(scratch);
    defer dir.deleteDir(scratch) catch {};
    var d = try dir.openDir(scratch, .{ .no_follow = true });
    defer d.close();
    defer d.deleteFile(".setup.lock") catch {};
    defer d.deleteFile(target) catch {};
    defer d.deleteFile(recovery) catch {};
    if (try apply(d, .install, false) != .installed) return error.InstallFailed;
    try d.writeFile(.{ .sub_path = target, .data = old });
    if (try apply(d, .install, false) != .upgraded) return error.UpgradeFailed;
    if (try apply(d, .rollback, false) != .restored or !try matches(d, target, old)) return error.RollbackFailed;
}
pub fn main() u8 {
    const args = std.process.argsAlloc(alloc) catch return 1;
    defer std.process.argsFree(alloc, args);
    if (args.len == 2 and mem.eql(u8, args[1], "--check")) {
        check() catch return 1;
        return 0;
    }
    if (args.len > 2 or (args.len == 2 and !mem.eql(u8, args[1], "--rollback"))) return 2;
    const action: Action = if (args.len == 2) .rollback else .install;
    if (message(if (action == .install) "Install or update Cove.html in your local CoveBooth folder? Only the original 0.40.0 build can be upgraded.\n\nExport your backups and close all booth tabs first." else "Restore the saved 0.40.0 application file? Browser data will stay in place. Back up and close all booth tabs first.", 0x124) != 6) return 0;
    run(action) catch |e| {
        const hint: []const u8 = switch (e) {
            error.UnrecognizedInstallation, error.CurrentBuildRequired => "The installed file is a different build. Keep it and verify its version before trying again.",
            error.InvalidRecovery, error.RecoveryConflict, error.FileNotFound => "Check that the original 0.40.0 installation and recovery copy are available. Preserve existing files.",
            error.WouldBlock => "Close the other setup window before retrying.",
            else => "Check free space, permissions and installed files before retrying. Keep all backups.",
        };
        var buf: [512]u8 = undefined;
        _ = message(std.fmt.bufPrint(&buf, "Setup could not confirm completion ({s}).\n\n{s}", .{ @errorName(e), hint }) catch hint, 16);
        return 1;
    };
    return 0;
}

const t = std.testing;
const predecessor = @embedFile("prior.html");
fn seed(d: Dir) !void {
    try d.writeFile(.{ .sub_path = target, .data = predecessor });
    try d.writeFile(.{ .sub_path = "operator.json", .data = "retain" });
}
test "exact predecessor from Git" {
    try t.expect(known(predecessor) and !known(current));
}
test "clean install and repeat" {
    var f = t.tmpDir(.{});
    defer f.cleanup();
    try t.expectEqual(Result.installed, try apply(f.dir, .install, false));
    try t.expect(try matches(f.dir, target, current));
    try t.expectEqual(Result.unchanged, try apply(f.dir, .install, false));
}
test "upgrade rollback and reapply preserve unrelated data" {
    var f = t.tmpDir(.{});
    defer f.cleanup();
    try seed(f.dir);
    try t.expectEqual(Result.upgraded, try apply(f.dir, .install, false));
    try t.expect(try matches(f.dir, recovery, predecessor));
    try t.expectEqual(Result.restored, try apply(f.dir, .rollback, false));
    try t.expect(try matches(f.dir, target, predecessor));
    try t.expectEqual(Result.upgraded, try apply(f.dir, .install, false));
    try t.expect(try matches(f.dir, "operator.json", "retain"));
}
test "modified installation refused" {
    var f = t.tmpDir(.{});
    defer f.cleanup();
    try f.dir.writeFile(.{ .sub_path = target, .data = "other" });
    try t.expectError(error.UnrecognizedInstallation, apply(f.dir, .install, false));
    try t.expectError(error.CurrentBuildRequired, apply(f.dir, .rollback, false));
    try t.expect(try matches(f.dir, target, "other"));
}
test "interrupted upgrade retains old file and supports retry" {
    var f = t.tmpDir(.{});
    defer f.cleanup();
    try seed(f.dir);
    try t.expectError(error.Interrupted, apply(f.dir, .install, true));
    try t.expect(try matches(f.dir, target, predecessor));
    try t.expect(try matches(f.dir, recovery, predecessor));
    _ = try apply(f.dir, .install, false);
    try t.expectError(error.Interrupted, apply(f.dir, .rollback, true));
    try t.expect(try matches(f.dir, target, current));
}
test "recovery conflict refused" {
    var f = t.tmpDir(.{});
    defer f.cleanup();
    try seed(f.dir);
    try f.dir.writeFile(.{ .sub_path = recovery, .data = "other" });
    try t.expectError(error.RecoveryConflict, apply(f.dir, .install, false));
    try t.expect(try matches(f.dir, target, predecessor));
    try t.expect(try matches(f.dir, recovery, "other"));
}
test "missing or altered recovery refused" {
    var f = t.tmpDir(.{});
    defer f.cleanup();
    _ = try apply(f.dir, .install, false);
    try t.expectError(error.FileNotFound, apply(f.dir, .rollback, false));
    try f.dir.writeFile(.{ .sub_path = recovery, .data = "invalid" });
    try t.expectError(error.InvalidRecovery, apply(f.dir, .rollback, false));
    try t.expect(try matches(f.dir, target, current));
}
test "concurrent setup refused" {
    var f = t.tmpDir(.{});
    defer f.cleanup();
    const lock = try f.dir.createFile(".setup.lock", .{ .lock = .exclusive });
    defer lock.close();
    try t.expectError(error.WouldBlock, apply(f.dir, .install, false));
}
test "changed destination refused before promotion" {
    var f = t.tmpDir(.{});
    defer f.cleanup();
    try seed(f.dir);
    try t.expectError(error.FileChanged, replace(f.dir, target, null, current, false));
    try t.expectError(error.FileChanged, replace(f.dir, target, "other", current, false));
    try t.expect(try matches(f.dir, target, predecessor));
}
