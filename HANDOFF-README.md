# Cove Booth · authoritative project status

21 December 2026 • 0.47.0 engineering preview • Guest media and print export

See [issue #1](https://github.com/villartadh/COVEBOOTH-DEVELOPMENT/issues/1) for verification. Upgrade from the exact 0.46.0 build. New settings default off. Video and animated guest clips use separate local records. Download clips individually before cleanup or rollback. Photo backups do not include them. Added ink and stamps, eight more screen overrides, optional supervised device sharing, and 300 dpi print exports. Native printing stays 4 × 6. Managed file delivery, physical hardware and all 38 field cases remain pending.

## Earlier checkpoints

21 December 2026 • 0.46.0 engineering preview • Studio redesign

See [issue #1](https://github.com/villartadh/COVEBOOTH-DEVELOPMENT/issues/1) for current CI results and [the interface review](REDESIGN.md) for remaining work. Baseline 0.45.0 passed 53 public suites. This change adds six-step setup, navigation, guest viewport sizing, local display preferences, welcome design tools, review rules and favorites. Home uses summary data only. The installer accepts the exact 0.45.0 predecessor. Back up and exit guest mode before updating. Keep staff present and use test data. All 38 field cases remain open.

## Earlier checkpoints

[Track progress in issue #1](https://github.com/villartadh/COVEBOOTH-DEVELOPMENT/issues/1). Build 8d58b14 passed Windows and Linux in [run 50695484259](https://github.com/villartadh/COVEBOOTH-DEVELOPMENT/actions/runs/50695484259). All 49 public suites passed with 1,197 checks. Licensed reference cases are excluded.

21 December 2026 • v0.42.0-eng.1 • Gallery recovery

The gallery checkpoints 64 summaries per transaction with four reads in flight. Returning after one committed batch read 129 remaining records from a 193-photo sample. A simulated quota failure preserved access. Check backup validates photos and counts ID collisions without importing. Collections over 5,000 prints are refused before scanning. A valid backup still reads all included images. The exact 0.41.0 HTML is the installer predecessor.

In three local Chromium runs with 1,001 synthetic prints, the median initial indexing times were 508 ms for 0.41.0 and 442 ms for 0.42.0. The newer build ran second in the same profile after removing summaries, so caching may affect the comparison. Hardware validation and memory measurements remain open.

## Prior gallery checkpoint

21 December 2026 • v0.41.0-eng.1 • Gallery delivery

Split JPEGs plans up to 100 photos and 50 MB per part. A synthetic 1,001-photo run produced 11 planned parts. Independent local ZIP checks verified all 1,001 JPEGs. Hosted CI checked the first and last parts. Cancellation, repeat downloads, mixed events and changed photos were tested. The installer targets the exact 0.40.0 predecessor. Verify physical equipment separately. The 38 field checks remain open.

## Earlier checkpoint

20 December 2026 • v0.40.0 • M40 Windows diagnostic evidence • eng.1 • engineering preview. Local Git develop with recovery bundle. See GitHub Actions for current CI status. Production acceptance remains pending.

**Verified progress** — 47 local Python suites passed with 1,171 checks. Additional setup, media, diagnostic and integration probes bring the total to 1,188. See Cove-0.40.0-Windows-Field-Guide.md. The executable was cross-built. No Windows observations were fabricated. All nine field acceptance suites remain open.

**Completed** — F16 adds six configurable questions, transactional response storage, event CSV and deletion. Live tabs refresh on changes. Export checks linked records again. Event-wide deletion preserves prints. The survey fixture survived a read-only visit to 0.14.0 and respected deletion from 0.15.0. Local voice selection, text fallback and guest shortcuts passed simulated checks. F15 now includes logo upload, accent selection and custom welcome backgrounds, adjustable preview timeout and optional direct countdown. Custom placement and CoveScreen template transfer passed browser tests. Countdown, survey, review and optional confirmation settings travel with event setups. Save abort and retry passed with one print. Guests can select approved print layouts, looks and automatic or manual pose timing. The operator settings return after each session. Guests can replace one pose and choose from six looks and up to three additional layouts. Studio and opt-in guest review support per-pose brightness, contrast and approved looks with before and after previews. GIF compression runs in a background worker with a yielding fallback. Synthetic output matched the preceding version byte for byte. Custom 3–12 point masks, same-pose copying and design undo passed with matched synthetic sample colors across preview, JPEG and PDF. A simulated camera interruption preserved the last playable take. Simulated capabilities, ignored and failed changes, device disappearance and list refresh passed. The browser and Windows packet agreed at sampled locations. An interrupted dispatch retained the pending reservation. The guest download matched its source and stale-tab withdrawal blocked subsequent queued exports. Browser upgrade and rollback to 0.39.0 preserved test records. The unsigned installer embeds the matching HTML. Windows-Checks.html retains 38 pending field checks.

**Defects and limits** — D02 mitigated for repeat visits. First-time indexing and backups can still scan all prints. D06 mitigated for a same-tab reload with intact session storage. Guest mode still requires supervision. Moving a job or removing its receipt can allow replay. Paper reconciliation is manual. Hosted setup and diagnostics have passed. Device acceptance and original runtime comparison remain open. See KNOWN-ISSUES.md.

**Next work** — Run the Windows diagnostics and installer workflow against an isolated Windows account. Collect the two same-build reports on target equipment and use Windows-Checks.html for the 38 manual cases. Prioritize actual camera recovery, display scaling, 4×6 alignment and paper queue reconciliation. Keep device acceptance separate from browser-based checks.

**External needs** — licensed Windows reference, test camera and printer, and sanitized original exports. Do not send credentials.

Clone this repository to run the public tests. Historical tags remain in the private recovery bundle.

### 21 December 2026 · CI portability

Local origin points to villartadh/COVEBOOTH-DEVELOPMENT. 
The application remains 0.40.0-eng.1. A single-commit checkout without tags passed
24 release checks, 9 native setup tests and 54 browser checks across the six
affected suites on Linux. All six compatibility files matched their original tags.
The helper rejected an altered file and an unknown version. Complete hosted checks
and physical acceptance remain open.

### Windows helper and retake follow-up

Run 50690372619 passed setup, rollback, shortcut handling, both diagnostic cases
and print startup. Camera self-test opened a dialog. This revision parses the
full command line, rejects unexpected arguments and includes new diagnostic
fingerprints. The automated video test now waits for presentation of the new
clip before sampling its color. Check Actions for the complete result.
Use the camera and diagnostics binaries from the same checkout together.

### Field report comparison

Windows-Checks.html can compare 38 statuses against an earlier report for the
same build, target and setup. Compare a retest does not alter the current
record. The results-only export is separate from the resumable report.
Keep the revised diagnostic executable and worksheet together. The booth app
and field report format remain at 0.40.0-eng.1. Physical checks remain pending.
