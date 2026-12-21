# Cove Booth 0.47.0 · engineering preview

## Guest media and additional paper sizes

Choose **Guest animation** and **Guest video** in Studio. Both start off. Rehearse with sample media. Open **Gallery → Guest videos & GIFs** to review, download or delete recordings saved for the host. Export these separately before clearing browser data. **Print sizes** creates a JPEG or PDF for a finished Studio composition.

See the [interface checklist and screenshots](REDESIGN.md) for limits. Use the system share menu only on a supervised device with isolated accounts and contacts.

[Interface checklist and before-and-after screenshots](REDESIGN.md)

Choose **New event** to configure a booth in six steps. Use **Launch Booth** for preflight and rehearsal. Dashboard activity covers the local collection. The printer indicator describes operator checks only.

[Live milestones and remaining work](https://github.com/villartadh/COVEBOOTH-DEVELOPMENT/issues/1)

Offline photo and silent video booth with a Windows x64 launcher. Open Cove.html directly in Edge or Chrome. See [Installation](INSTALLATION-GUIDE.md), [Operator guide](USER-MANUAL.md) and [current status](HANDOFF-README.md). Run only with test photos until acceptance.

![Cove studio](evidence/studio.png)

The app is self-contained. Cove.exe opens the adjacent HTML through the Windows file association. Keep the pair together. The browser provides camera, storage and print services. Cove is independently implemented and includes an MIT-licensed QR encoder. See THIRD-PARTY-NOTICES.txt. No vendor binaries, templates or artwork are distributed.

## Supervised guest sessions

Keep the operator PIN available until guest mode ends. Studio stays covered in tabs sharing the same browser storage. End guest mode in the active tab. After a restart, use the same PIN in the original browser profile. Keep staff present. Other profiles, cleared storage and Windows controls are outside this guard.

## Recovering after an interruption

Open Gallery in the same browser profile. The latest photo restore receipt shows the time and numbers added and skipped. If no completion was recorded, check for another active restore, then use **Check backup** before retrying. A restore never resumes automatically.

## Photo backup recovery

Standard Cove photo JSON is checked in 256 KiB chunks. Cancel during validation to leave the gallery unchanged. Restore runs in a browser worker that adds prints and summaries together in one transaction. Keep the tab open while saving. Legacy files with reordered properties may still need whole-file parsing.

## Gallery recovery

Gallery saves a checkpoint every 64 missing summaries. Return to Studio to pause. Reopen Gallery to resume. Select **Check backup** to inspect a prints-only JSON file without writing any records. Review existing IDs before using Restore backup. Existing IDs are skipped even when a photo differs.

## Large event delivery

Choose one event in Gallery and select **Split JPEGs**. Each numbered ZIP holds up to 100 photos and 50 MB including ZIP headers. The plan keeps only photo references and fingerprints in memory between downloads. Choose each part separately and verify all files before sharing. The event backup workflow is unchanged.

## Build and test

From the project directory on Linux with x86-64 GCC and GNU binutils supporting i386pep, run `bash build.sh`. Install Python packages playwright, Pillow and pymupdf in an isolated test environment. Run `python -m playwright install chromium`, then `python tests.py`, `python designer_test.py`, `python layers_test.py` and `python stress_test.py`. Alternatively set CHROME to the browser executable. The suite uses a temporary profile, synthetic images and a simulated camera. Run `python sample.py` to regenerate Sample.json. See TEST-PLAN.md for licensed fixture handling.

Private research, raw logs and licensed test data are excluded. Run the test suites to regenerate screenshots and logs locally.

Run python operations_test.py for the print desk and simulated directory access. The independent QR test needs Node with jsQR. Install the development dependency with npm install --ignore-scripts --no-save jsqr@1.4.0 and run python sharing_test.py. No Node runtime or npm download is needed for the preview. The engineering archive includes the unminified QR library within Cove.html and its license.

## Windows helpers

With Zig 0.13.0 on PATH, run bash native/build.sh from the project root to cross-compile CovePrint.exe and CoveCamera.exe. Set ZIG to override the executable path. Use GNU objdump, GCC and the browser test environment to run python native_test.py. Follow the operator guide with disposable photos. Windows acceptance remains pending.

For single-event transfer, use Gallery → Event archive. See the operator guide for recovery steps. Run python event_test.py with Chromium and Playwright to test isolated event recovery, interrupted writes and reduced browser quotas.

Gallery supports exact or partial event names, local dates, sorting and single-event JPEG ZIP delivery. Run python gallery_test.py for functional coverage. Run python gallery_benchmark.py to reproduce the paired benchmark.

Use Design layout for independent pose masks and crop positioning. Silent video settings offers original, square, vertical and wide WebM recording. Run python creative_test.py for synthetic print and video acceptance.

For events larger than the standard JSON backup, choose Gallery → Event archive → Large event backup. Run python large_event_test.py and python camera_recovery_test.py with the browser test environment. The large-event fixture needs additional temporary disk space and memory.

Use Camotes-Guest.json for a three-pose guest demonstration. The operator guide covers timing, themes, supervised review and the local setup check. Run python guest_setup_test.py for synthetic acceptance and python guest_demo.py to regenerate and reimport the demo.

CovePrint reserves a local receipt beside each job. Import it in Printing and confirm physical output separately. Use Windows-Checks.html for guided manual acceptance. Run python queue_test.py and python field_test.py for portable serializer, browser integration and manual worksheet checks.

## Native setup and accessibility

With Zig 0.13.0 on Linux, run `sh build_setup.sh` to export the original 0.46.0 fixture, test the shared setup code and cross-build CoveSetup.exe. Set ZIG to an absolute compiler path if needed. Keep Cove.html in LF format. Running the installer and running the portable launcher use different locations.

Install axe-core@4.10.3 alongside jsqr@1.4.0 as test dependencies and run `python accessibility_test.py`. The engine runs only in the test page.

Open GIF & Boomerang settings in Studio to set the frame size, playback order and separate frame delays. Run `python animation_test.py` for output checks and `python animation_compare.py` for a paired comparison with 0.13.0.

## Guest surveys

In Studio, choose Guest survey to add questions. Use synthetic data only. Responses are stored separately from photo backups. Run `python survey_test.py` and `python survey_recovery_test.py`.

Run `python response_test.py` for multi-tab deletion, stale export protection and the synthetic 2,000-response case.

## Virtual attendant

Open Virtual attendant & triggers in Studio. Use Test voice before starting guest mode. Speech is optional and requires a matching local browser voice. Run `python attendant_test.py` for simulated speech and keyboard tests.

## Guest branding

Import Camotes-Branded.json in Event setups in a clean profile. Open the setup, connect a camera and enter Guest mode. Use Guest branding to customize the logo, name, accent and idle screen. Run `python branding_test.py` to regenerate the sample.

## Welcome screen editor

Import Camotes-Afterglow.json for a direct countdown demo. Open Guest branding and choose Welcome screen under Between sessions. Run `python welcome_test.py` with a simulated camera to regenerate the exported sample.

## Welcome layout designer

In Guest branding, select Welcome screen, then Import template and open Camotes-Lagoon-Screen.json. Apply branding and save the event. Run `python screen_layout_test.py` with Chromium to reproduce the layout checks and generate the sample template.

## Session screens

Open **Session screens** to configure countdown, survey, review and optional thank-you screens. Import Camotes-Fiesta.json in Event setups to try the full flow. Run `python session_test.py` with Chromium to regenerate the example and exercise failed saves, retry and session reset.

## Guest choices

Import Camotes-Mix.json using Event setups and open Camotes Mix to try four layouts, three looks and two ways to trigger multi-pose sessions. Open Guest choices to limit the available combinations. Run `python choices_test.py` with Chromium to reproduce the simulated guest tests and rebuild the sample.

## Individual pose retakes and custom layouts

Import Camotes-Island-Days.json under Event setups. The example offers six looks and two extra designs. Choose Twin memories, capture both poses, finish the optional question and retake pose 1. Both top slots should change together. Run `python retakes_test.py` to reproduce the simulated checks and regenerate this sample.

## Photo adjustments

Import Camotes-Tones.json for a three-pose guest session with Natural and Black & white options. Select Adjust photos during review. Run `python adjustments_test.py` to regenerate the sample and test the saved JPEG.

## GIF export

Run `python gif_progress_test.py`. The test measures timer activity while compressing four deterministic 960 × 720 inputs and verifies worker, fallback, cancellation and retry behavior.

## Booth audit and recovery

Read M26-AUDIT.md for the inventory, evidence and priorities. Run `python booth_audit_test.py` with Chromium to regenerate the inventory and recovery checks. Complete a supervised guest rehearsal before an event.

## Custom masks

Import Camotes-Cutouts.json in Event setups. The two top frames use the same pose and custom mask. The lower rectangle uses pose 2. Run `python polygon_test.py` to rebuild the example and verify the preview, JPEG and PDF with deterministic inputs.

## Video retakes

Import Camotes-Motion.json under Event setups for a silent square video with a title, logo and caption. Edit the title and branding for your event. Run `python video_test.py` to exercise recovery, including a real-time 60-second recording from a synthetic camera.

## Camera controls

See CAMERA-GUIDE.md for live capture and DSLR options. Run `python camera_controls_test.py` for synthetic capability tests. Verify the actual camera, driver and browser before use.

## Manual print calibration

Open Printing with an event name and choose Printer profiles. Start with Cove-Calibration-4x6.pdf at actual size. A saved profile lives in the local browser. Apply it inside the print desk for each photo. Run `python print_profile_test.py` to generate the neutral reference PDF and exercise the print routes.

## Offline delivery

Select **Deliver** on a saved Gallery photo to record permission and prepare the guest page. See DELIVERY-GUIDE.md. Run `python delivery_test.py` with jsQR installed for the isolated page, queue and QR checks.

Open Gallery → Event dashboard to review local activity. Run python dashboard_test.py with CHROME set and axe-core available through Node. See USER-MANUAL.md for CSV layout and counting rules.

For closeout, select a single event under Gallery → Event dashboard and choose All dates. Run python closeout_test.py with the dashboard test dependencies.

Use Setup check to review the live camera, storage target and output before an event. Run python preflight_test.py with CHROME set to a Chromium executable. The test simulates camera and quota conditions.

To practice with the current Studio setup, connect the camera and choose Rehearse. Finish a round to discard photos and answers. Use Operator and the temporary PIN to return to Studio. Run python rehearsal_test.py with the browser and accessibility test dependencies.

Choose Launch Booth in Studio to load an event, connect a camera, review checks, rehearse or start live guest mode. The direct Studio tools remain available. Run python launch_test.py with the same Chromium and axe-core setup as rehearsal_test.py.

In live guest mode, select Event totals and enter the operator PIN for a read-only current-event summary. Run python monitor_test.py with the same browser dependencies as launch_test.py.

In live guest mode, open Event totals with the operator PIN and choose Pause booth. Resume booth reconnects the camera after PIN verification. Run python pause_test.py with the monitor test dependencies.

## Release validation

Read Cove-0.47.0-Windows-Field-Guide.md before field testing. Clone this repository and install the dependencies above. Run python regression.py for automatic test discovery. The default is sequential. The local audit used python regression.py --jobs 4. Run python release_smoke.py for additional media compatibility checks and python release_check.py --evidence for package and evidence verification. The optional --compare-head flag checks Windows executables against the current commit while excluding the COFF timestamp.

Build the diagnostic executable last with sh build_diagnostics.sh and Zig 0.13.0. It includes fingerprints of the launcher, setup, two helpers, Cove.html and Windows-Checks.html. Rebuild it after any of those six files changes. For the serializer test set COVE_FIXTURE_DIR to a new empty temporary directory before building and run python verify_probe.py with the same environment. Windows CI uses windows_diagnostics_test.ps1 to check an intact staged copy and a missing worksheet.

### Running checks without Git history

The compatibility suites and installer build read thirteen compressed HTML releases from
`ci-fixtures`. The filenames identify the original engineering tags. The helper
`ci_fixture.py` checks the uncompressed SHA-256 before returning any bytes.
Keep these files with the project when exporting a source snapshot. A shallow
clone supports `python release_check.py --compare-head`. Use
`python release_check.py` in a source archive without a Git repository.
