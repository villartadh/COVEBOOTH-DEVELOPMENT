# Validation protocol

tests.py generates red, green, blue and yellow PNG fixtures and uses Playwright with a simulated webcam in an isolated profile. Each named assertion is a test ID. The assertion defines the expected outcome, and PASS records that condition was true. Failures halt execution. Compare images via pixel probes, decoded frame counts, PDF page dimensions and the screenshots in evidence. This is not a full visual regression baseline.

The public suite uses synthetic fixtures. Licensed reference cases are excluded.

## Pending suites

| ID | Scenario | Required evidence |
|---|---|---|
| W1 | Clean install, start and restart | Windows 10 and 11 x64, same path, sample count preserved |
| W2 | Upgrade, interruption, rollback and removal | Prior executable recoverable, export unchanged |
| W3 | Five resolutions × five native DPI settings | Screenshots of all states, keyboard, touch, focus and magnification |
| W4 | Licensed reference sessions | Record screen transitions, settings, exports, errors and parity per feature |
| H1 | Target USB cameras and disconnect | Device list, preview, recovery and unmirrored capture |
| H2 | Real printer | Paper size, clipping, color, margins, copies, offline and cancellation |
| D1 | Database and recovery | Anonymous schema, import integrity, crash injection, quota and concurrent tabs |
| P1 | Comparable load | Cold launch, CPU, memory, GPU, disk, gallery scale, render and spool timings |
| A1 | Access and security | Keyboard-only, screen reader, retention, kiosk escape and update verification |

For old-version continuity, run python upgrade_test.py using the same CHROME setting. It swaps 0.42.0 and the current HTML in one temporary path, compares saved records, then waits for the real 60-second guest review timeout. It does not install Windows software. The fixture is bundled.

Run python designer_test.py for editor interaction, setup persistence, invalid data, print rendering and green-screen color probes. The editor width checks use four effective browser viewports. Hardware touch and native scaling remain pending.

Use python layers_test.py for artwork, text, clean-profile transfer, identical JPEG output and the simulated Boomerang burst. This regenerates Camotes-Demo.json with synthetic assets. Use python stress_test.py for a disposable IndexedDB transaction abort, two-tab observation and a 1,001-print gallery. The fault injection is confined to the test page. It does not emulate disk exhaustion or an OS crash.

Run operations_test.py using the same Playwright environment. Print dialogs are intercepted. Test-folder files are created in a temporary Chromium origin using a Playwright route serving the same HTML. Only the picker is substituted for the directory test. No access to user photos is required. Run sharing_test.py with jsQR installed to independently decode the PNG, test invalid links, record network attempts and simulate cancelled native sharing. Verify folder selection from the actual Windows launch path, printer defaults and share destinations separately.

Run python native_test.py with GCC and GNU objdump on Linux. Require exact ticket identity, shared limits, reload persistence, correct colors and orientation, rejection of malformed files and centered page fitting. On Windows run both helpers with --check for launch only. For H1 include unsupported cameras, cancel, disconnection, full disk and one new JPEG per approved exposure. For H2 verify cancellation, wrong paper rejection, single and multiple copies and offline recovery. Record driver, media, queue ID, paper and measured margins.

Event acceptance uses event_test.py. Require exact JPEG equality, isolated names, preserved setup and pending counts, no mutations on verification, rejection of malformed or colliding data, and rollback of both stores after interruption. Chromium quota overrides on disposable test origins must reject a restore and a draft save, then permit a single successful retry. Physical disk exhaustion and machine power loss remain separate acceptance cases.

Gallery acceptance requires a Python ZIP reader to verify CRC, filenames and byte-for-byte JPEG order across pages. Exercise cancellation, blocked mixed events, Manila midnight, filtering, sorting, deletion, stale summaries, rebuild and overflow at 390, 768 and 1366 CSS pixels. For the paired benchmark, load one shared disposable database at the same path, count cursor values and get requests, and record first and repeat times separately. Require eight print gets and zero full-record cursor reads on all five indexed visits.

Run python creative_test.py in the Playwright environment. Require consistent masked output in JPEG, PDF and Windows packet pixels, exact transfer to a clean profile, valid XML bounds, crop history and relative focus. For silent video, use a moving synthetic source with red center and blue sides. Verify four decoded dimensions, color versus grayscale, white footer text, audio track absence, timed and manual stops and resource release. Hardware stability, native camera frame rate and thermal testing remain separate.

Run large_event_test.py on a disposable profile. Require a single file above 60 MB, independent verification of every JPEG and manifest, no unrelated records, no changes on cancel or damage, and all 1,300 prints, setup, pending ledger and derived summaries after recovery. Run camera_recovery_test.py to verify interrupted supervised sessions, delayed frames, stale callbacks, reconnect, review preservation, one successful save and operator exit.

Run guest_setup_test.py with a Playwright synthetic camera. Verify three timers for six printed slots, ordered cue text, zero override, startup and clean-profile transfer, manual discard, 15-second expiry, operator exit and invalid input rejection. Check diagnostic output, absence of capture or print requests and the forced storage failure path. Run guest_demo.py for an independent demo round trip.

Run queue_test.py for the actual packet reader and receipt serializer with synthetic queue IDs. Check matched IDs, conflict rollback, keyboard focus, duplicate handling, CSV and archive recovery. Run field_test.py to exercise the offline worksheet with disposable data. Windows-Checks.html maps nine acceptance suites to 38 pending manual observations, including 25 native resolution and scaling pairs. A passing worksheet test gives no credit to the manual observations.

W1 and W2 use setup.zig test names as case IDs. Run sh build_setup.sh. The Windows CI job separately stages the previous HTML beside the new build and calls CoveSetup.exe --check. It must exit zero after a disposable install, upgrade and rollback. Verify the actual dialogs and path separately, including cancellation and restart.

A1 uses accessibility_test.py with axe-core 4.10.3. Each named state must return zero violations under the WCAG 2.0 and 2.1 A and AA tags. Review incomplete rules and test Narrator, keyboard, zoom, focus and contrast manually.

F08 uses animation_test.py to decode exported frames independently in Pillow and compare all palette pixels for seeded noise. animation_compare.py loads the preceding tagged build and this build with the same synthetic inputs. Require equal decoded frames and metadata and a smaller file on this specific gradient fixture.

Run survey_test.py with a simulated camera and survey_recovery_test.py from a tagged clone. Verify exported rows, aborted saves, deletion and read-only predecessor recovery. On Windows, repeat with synthetic answers, touch input and screen reader. Check timer announcements, focus, cancellation and spreadsheet import.

Run response_test.py for two pages sharing one profile, missed notifications, changed ownership, print retention and 2,000 synthetic submissions. Repeat on Windows across real Edge tabs and after sleep.

Run attendant_test.py using Chromium with simulated devices. On Windows, test English and Filipino local voices offline, speaker volume, short countdown interruptions, speech cancellation and an F8 remote. Confirm standard keyboard navigation remains usable and survey answers stay private.

Run branding_test.py in a tagged checkout to regenerate the branded demo and test event transfer, rollback, logo rejection, camera wake and reset. Verify touch input, actual 30-second idle timing and F8 on a Windows display.

Run welcome_test.py with Chromium to test direct countdown, local background transfer and the 15-second return timer. Check physical touch and F8 controls on Windows at 100%, 125% and 150% scaling. Confirm text contrast and cropping on the target screen.

Run screen_layout_test.py to reproduce pointer drags, slider changes, undo, template validation and emulated touch activation. Repeat on the intended Windows touchscreen, including touch dragging, display scaling, cancellation and focus handling.

Run session_test.py with a simulated camera. Repeat on Windows using fictional answers and check touch controls, back navigation, expiry, save failure, retry, confirmation dismissal and transition to the next guest.

Run choices_test.py with a simulated camera and touch emulation. Repeat portrait, landscape, strips, grid, manual and automatic capture on Windows. Check filter previews, timeout, camera interruption, print orientation and return to Studio.

Run retakes_test.py using Chromium. Verify repeated-slot replacement on a physical print, cancel during countdown, disconnect the camera and check the review deadline with a real camera. Test all six looks on target hardware.

Run python adjustments_test.py with the same CHROME setting. On Windows, use Camotes-Tones.json with a real camera. Compare the review and saved JPEG with a physical print, check touch sliders at each display scale and allow the review timer to expire during editing.

Run python gif_progress_test.py with CHROME configured. On Windows, try large GIFs with approved local photos. Cancel during compression, retry and check playback, camera availability and responsiveness. Keep real photos out of Git.

Run python booth_audit_test.py. Recheck the interrupted session prompt in the target browser, including native refresh, wrong PIN, correct PIN, lost tab storage and camera reconnect. Verify visibility with a screen reader and on a touch display.

Run python polygon_test.py with CHROME configured. Check Camotes-Cutouts.json on a touchscreen. Print the same masked sheet from JPEG and PDF at actual size and compare both copies of pose 1. Inspect edges and the lower rectangular photo.

Run python video_test.py with CHROME configured. On target Windows equipment, compare framing and sound tracks in downloaded clips, record a 60-second take, interrupt a retake by disconnecting the camera, then restore and delete a disposable recovery copy. Confirm playback off the booth PC.

Run python camera_controls_test.py and python camera_recovery_test.py. For H1, follow CAMERA-GUIDE.md using each target camera. Record the actual negotiated format, test focus and exposure readback, disconnect during capture and verify reconnect behavior. Verify WIA and folder capture separately using disposable files.

Run python print_profile_test.py. For H2, print the calibration PDF at actual size and measure the end ticks. Compare test photos via browser and Windows helper. Record printer, driver, paper, orientation, offsets, measured size and clipped marks. Reconcile counts after cancellation and a controlled spooler interruption.

Run python delivery_test.py with jsQR installed. With synthetic data, verify the exported page and JPEG on the intended guest phone. If using a private host, test recipient permissions, expiration and revocation separately. Check offline retry after restart and withdrawal from a second tab.

Run python dashboard_test.py with synthetic events. On Windows, compare daily CSV rows with the print desk after partial fulfillment and confirm local midnight dates using the target spreadsheet application.

Run python closeout_test.py with the same browser settings as dashboard_test.py. Repeat with a physical partial print, an actual guest receipt and a second operator tab on Windows before field acceptance.

Run python preflight_test.py. On Windows, check the reported capacity against the actual drive, unplug the active camera, and verify a real calibration sheet on both printing routes. Confirm that Digital only skips the paper requirement.

Run python rehearsal_test.py with CHROME set and axe-core available. On Windows, try repeated practice rounds, check the banner at native scaling and verify that Studio releases the physical camera. Reconnect before a controlled live session using sample data.

Run python launch_test.py. On Windows, verify saved setup selection, camera permission cancellation, one complete rehearsal, reconnection and live capture with disposable data. Check that a pending print added during PIN entry returns the operator to review.

Run python monitor_test.py in a disposable Chromium profile. On Windows, verify a full minute of automatic locking, tab hiding and native display scaling. Verify the same draft after monitored review and compare counts with the physical print log.

Run python pause_test.py. On Windows, verify the camera indicator during a break, cancellation of a permission prompt, reconnection after equipment changes, privacy of the break screen, draft continuity and physical button behavior on the intended display.

M39 runs all discovered suites from a tagged clone with python regression.py. Use python release_smoke.py and python release_check.py --evidence afterward. A missing licensed fixture is logged as a skip. The hosted workflow runs without private vendor files. Run windows_install_test.ps1 only in a disposable Windows account with no existing Cove shortcut.

M40 adds diagnostics_test.py to automatic discovery. The Windows test must run with the exact packaged files. The browser fixture and native serialization tests cannot substitute for the Windows API calls or physical measurements.


## 0.43.0 print backup benchmark

Use an isolated Chromium process for each check and restore. The local fixture contained 156 synthetic 4×6 JPEG records (148,295,184 bytes of compact JSON), using a single sample image padded with JPEG comments and unique IDs. Sample summed browser-process RSS about every 30 ms and subtract the pre-selection baseline. Shared memory can be counted more than once and sampling can miss brief peaks. Each cell is a median of three runs. Times include file selection and validation.

| Operation | 0.42.0 RSS increase | 0.43.0 RSS increase | 0.42.0 time | 0.43.0 time |
| --- | ---: | ---: | ---: | ---: |
| Check | 421 MiB | 126 MiB | 0.80 s | 2.34 s |
| Restore | 442 MiB | 358 MiB | 0.91 s | 3.48 s |

Repeat with representative event photos on Windows. Distinct images, filesystem caching, background processes and browser versions can change results. Run backup_stream_test.py for the automated correctness checks.


## 0.44.0 forced browser shutdown

Run python restore_crash_test.py on an isolated test system with Playwright Chromium. The test starts a dedicated temporary profile, seeds one print and pauses a test-only copy of the worker inside the transaction after 25 of 36 records. It stops only the test browser, reopens the same profile and inspects both stores before Gallery can repair summaries. It repeats the shutdown after a completed save with the original application, then verifies counts, payloads, summary IDs and retry behavior. This does not simulate disk loss or machine power failure.


## 0.45.0 guest guard

Run profile_guard_test.py with disposable persistent Chromium storage. Verify live peer shielding, cold-tab database deferral, simulated tab marker inheritance, active session ownership, invalid PIN handling, cold browser recovery, authorized cleanup and rollback after storage denial. Repeat manually on the actual Windows booth profile. Browser restart evidence does not establish OS kiosk isolation or survival of a power failure.

## Studio 0.46.0

Run python studio_test.py for the six-step wizard, reversible archive, client exclusion, placement redo, 12 presets, local favorites, retake cap and 84 simulated display cases. Manually repeat on physical devices. Confirm printer and paper separately.

## 0.47.0 guest media

Run guest_video_test.py, creative_guest_test.py and guest_pages_test.py. Use disposable test data. Verify a silent WebM and both GIF modes, explicit save and delete, discard on timeout, guest boundary cleanup, drawing, physical PDF dimensions, JPEG density and a simulated system picker. Verify the OS picker and actual printed size separately in the field.
