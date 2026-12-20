# Cove Booth 0.39.0 | Release audit

20 December 2026 · Engineering preview · Windows x64 target

**Decision: keep production release on hold.** The application passed the available local checks. A supervised Windows trial with disposable photos is the next step. Camera, printer and native installation behavior still need direct verification.

## Results

| Validation | Outcome | Scope |
|---|---:|---|
| Python regression suites | 46 of 46 passed | 1,154 named checks, no recorded skips |
| Setup lifecycle | 9 of 9 passed | Zig tests on Linux with the exact 0.38.0 predecessor |
| Video compatibility | 4 of 4 passed | Stalled frame, missing callback API, retake and exceptions |
| **Total** | **1,167 passed** | Counts final results once. Earlier runs are excluded. |

Thirteen separate release checks verified application and worksheet versions, setup content, recovery references, Windows executable format and the regression evidence. These checks are excluded from the total above.

## Findings and corrections

| Finding | Change and evidence |
|---|---|
| The pause PIN field could retain its value until a deferred close event. | Prompt closure now clears the field immediately. The new test checks the value before the visibility handler returns. The pause suite passed all 29 checks. |
| A synthetic framed video initially decoded with a black center pixel. | Framed video waits for a fresh presented frame when supported. A missing frame stops startup after 2.5 seconds. The repeat run measured RGB 110, 110, 110 and verified the color logo, retake and recovery. Root cause on physical devices remains unconfirmed. |
| The optional PowerShell installer could replace an unrecognized copy of Cove.html. | It now leaves differing files intact, preserves unrelated shortcuts and accepts identical installed files. A Windows test was added. It has not run here. Use CoveSetup.exe for a supported upgrade. |
| Hosted workflow omitted three local test programs. | The new runner discovers test files and includes older-build GIF comparison, upgrade and rollback, and gallery benchmarking. Hosted execution remains pending. |

The initial run passed 44 of 46 suites. The PIN and video suites failed. All 46 ran again after the corrections.

## Compatibility and performance

- Linux headless Chromium 158.0.8127.0 exercised the local HTML application with synthetic data and simulated cameras. The suite includes 25 effective Studio widths and 32 automated accessibility scans. Native Windows scaling, touch and screen-reader operation remain unverified.
- Saved rows and settings survived same-path upgrade from 0.38.0 and rollback. Back up photos, settings and responses before updating. An HTML rollback does not restore browser data.
- The gallery benchmark used 1,001 synthetic records and fetched eight full records per repeat visit. Median time to insert cards was 59 ms for 0.39.0 and 54 ms for 0.38.0 over five visits each. These concurrent test timings exclude final painting and do not predict production performance.
- The cross-built installer embeds the tested HTML. Rebuilt camera and print helpers matched the packaged files after excluding the COFF timestamp. Neither program was executed on Windows.
- Ten supplied template slot counts and two synthetic overlay probes are limited compatibility checks. No original application workflow group has verified end-to-end parity.

## Before a live event

1. Test clean install, relaunch, upgrade, rollback and removal on isolated Windows profiles. Confirm camera and printer helpers start and that modified files are preserved.
2. Verify actual capture, unplug and reconnect, pause, cancel and resume. Inspect 4×6 prints in both orientations, margins, colors, copies and paper jams. Compare the queue with physical output.
3. Complete the Windows worksheet for native display scaling, input and recovery. Exercise disk exhaustion, interruptions, backups and multi-tab changes with anonymous data.
4. Resolve the remaining release checklist, including signing, privacy review, licensed reference comparisons and hardware acceptance. Keep guest mode supervised.

## Evidence

The engineering package includes evidence/regression.json, the suite logs, the two additional test logs and the Git recovery bundle. The manifest binds the tested HTML and each current regression log to its SHA-256 digest. Older logs are retained for history.

| Suite | Passed |
|---|---:|
| guest_setup_test.py | 24 |
| session_test.py | 39 |
| upgrade_test.py | 3 |
| video_test.py | 35 |
| accessibility_test.py | 32 |
| adjustments_test.py | 29 |
| animation_compare.py | 2 |
| animation_test.py | 22 |
| attendant_test.py | 24 |
| booth_audit_test.py | 33 |
| branding_test.py | 29 |
| camera_controls_test.py | 28 |
| camera_recovery_test.py | 9 |
| choices_test.py | 47 |
| closeout_test.py | 20 |
| creative_test.py | 41 |
| dashboard_test.py | 34 |
| delivery_test.py | 28 |
| designer_test.py | 35 |
| event_test.py | 28 |
| field_test.py | 9 |
| gallery_benchmark.py | 2 |
| gallery_test.py | 17 |
| gif_progress_test.py | 13 |
| guest_demo.py | 1 |
| large_event_test.py | 19 |
| launch_test.py | 28 |
| layers_test.py | 22 |
| monitor_test.py | 31 |
| native_test.py | 18 |
| operations_test.py | 20 |
| pause_test.py | 29 |
| polygon_test.py | 34 |
| preflight_test.py | 28 |
| print_profile_test.py | 30 |
| queue_test.py | 22 |
| rehearsal_test.py | 28 |
| response_test.py | 19 |
| retakes_test.py | 34 |
| screen_layout_test.py | 34 |
| sharing_test.py | 13 |
| stress_test.py | 8 |
| survey_recovery_test.py | 5 |
| survey_test.py | 34 |
| tests.py | 79 |
| welcome_test.py | 35 |
