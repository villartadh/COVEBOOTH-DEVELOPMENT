# Cove Booth 0.26.0 · Operator and guest workflow audit

**Decision** — Keep the engineering preview supervised. Test same-tab recovery on the actual booth PC before using it at an event.

## What changed

| Finding | Correction and evidence | Remaining exposure |
|---|---|---|
| High · Refreshing during a guest session opened Studio | Defer database startup and hide Studio until the operator supplies the temporary PIN. Wrong PIN, Escape, invalid marker, normal exit and recovery passed in Chromium. | Fresh tabs, cleared storage, browser controls and Windows access remain outside the guard. Unsaved poses are lost. |
| Medium · Setup check could overlook a blank event name or unavailable tab storage | Show basic guest checks separately from optional tools. Flag a missing name, unfinished Studio work and unavailable storage. Confirmed at 375, 1024 and 1366 CSS pixels. | Camera quality, actual printing and storage capacity require separate checks. |
| Medium · Eight buttons lacked direct identifier references in the Python tests | Verified the file pickers for screen imports, artwork, event setups, print receipts and event archives. Tested archive cancellation without writes, Studio series capture and leaving the guest picker. | File selection checks verify routing. Device and file compatibility need separate tests. |

## Scope

The startup snapshot in evidence/studio-controls.csv contains 150 buttons, 67 inputs, 49 selectors and six disclosure controls. All 20 dialogs had naming references and the startup document had no duplicate IDs. The inventory includes hidden controls. It excludes controls created later and does not certify every interaction or accessible name. The automated suites cover simulated capture, editing, saving, gallery, recovery, animation, sharing and queue workflows. See TEST-RESULTS.md in the engineering archive.

The comparison register contains 14 partial groups, two implemented pending comparison, three blocked and one missing. No original runtime comparison has passed. The blocked areas are accounts, migration and device management. Payment behavior remains unspecified. Obtain licensed reference sessions and anonymized fixtures before claiming compatibility.

## Priorities

1. **Before unattended use** — verify OS kiosk restrictions, storage policy, restart behavior and screen-reader navigation. Test W1–W4 and A1 on isolated Windows equipment.
2. **Before live printing** — verify camera disconnects, print queue interruptions and recovery with actual paper. Reconcile every pending receipt. Run H1, H2, D1 and P1, including disk exhaustion and large-event load.
3. **Next software batch, proposed M27** — audit custom masks and crop placement across repeated poses. Compare preview, downloaded JPEG and PDF geometry using known fixtures. Preserve source templates and test undo and recovery before extending editing.
