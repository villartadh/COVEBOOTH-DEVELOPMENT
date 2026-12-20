# 0.40.0 · 2026-12-20

Added CoveDiagnostics.exe, paired report import, manual evidence preservation and warnings for mismatched builds, timestamps and package contents. Corrected the upgrade worksheet to use the supported 0.39.0 predecessor.

# 0.39.0 · 2026-12-20

Fixed delayed PIN clearing and added fresh-frame handling for framed recordings. The optional PowerShell installer refuses conflicting copies. Added a unified regression runner, evidence manifest and release verification. Native setup supports the original 0.38.0 predecessor. See the release audit for remaining acceptance work.

# 0.38.0 · 2026-12-20

Operators can pause from Event totals, release the camera and resume a guest draft with its remaining review time. Cancelling a pending camera request prevents late permission or playback from reopening the booth. The installer accepts the original 0.37.0 predecessor.

# 0.37.0 · 2026-12-20

Added an operator PIN prompt for live event totals. The monitor refreshes every five seconds and locks after one minute or when the tab is hidden. It pauses the remaining review time while open. The installer accepts the original 0.36.0 predecessor.

# 0.36.0 · 2026-12-20

Added Launch event in Studio. The guide rechecks setup before entering live mode and returns to review after rehearsal. Pending camera permission granted after the guide closes releases the acquired stream. The installer accepts the exact 0.35.0 predecessor.

# 0.35.0 · 2026-12-20

Added supervised guest rehearsal with a visible banner, sample survey flow, practice confirmation and an in-memory round count. Returning to Studio releases the camera. Live sessions require a separate start. The installer accepts the exact 0.34.0 predecessor.

# 0.34.0 · 2026-12-20

Setup check now compares an editable target with estimated browser capacity, checks the active preview, flags pending sheets and reached event limits, and separates digital output from paper testing. Saving the report runs fresh checks. Setup accepts the original 0.33.0 predecessor.

# 0.33.0 · 2026-12-20

Added event closeout, pending print review, direct delivery review and an operator report that checks local activity again before download. Setup accepts the original 0.32.0 predecessor.

# 0.32.0 · 2026-12-20

Gallery now includes an event dashboard with daily charts, print and delivery totals, summary and event-day exports. Older gallery summaries gain session information on demand. The installer supports the exact 0.31.0 predecessor.

# 0.31.0 · 2026-12-20

- Queue a saved photo after recording the guest’s permission. Review recent actions, retry manually and confirm receipt.
- Export a single-photo offline guest page or JPEG. Generate a QR for an existing HTTPS link.
- Check for changed permission before queued exports and remove linked history on print deletion.

# 0.30.0 · 2026-12-20

- Save local printer and paper profiles. Apply a uniform inset, position shifts and RGB gains to a print.
- Generate a 4 × 6 calibration PDF with alignment marks, a fixed 50 mm scale and color patches.
- Prepare pixels before reserving sheets. Retain an uncertain request for reconciliation if dispatch throws.

# 0.29.0 · 2026-12-20

- Save preferred resolution and frame rate. Show the active camera’s reported format.
- Offer supported focus, exposure, brightness, contrast and zoom controls. Report ignored or rejected changes.
- Keep a working preview during discovery errors and preserve an unavailable device selection during refresh.

# 0.28.0 · 2026-12-20

- Choose video-specific looks, brightness and contrast. Position a title and guest branding logo in any corner of a framed clip.
- Record up to 60 seconds. Keep the previous playable take when a recording is interrupted.
- Save one optional local recovery copy per event. Restore or delete it from Silent video settings.

# 0.27.0 · 2026-12-20

- Draw a 3–12 point polygon or enter its coordinates as percentages. Invalid outlines cannot be applied.
- Reset zoom and pan independently of the mask. Copy the selected mask and crop to all frames using that pose in a single undoable change.
- Include Camotes-Cutouts.json and preview, JPEG and PDF sample checks.

# 0.26.0 · 2026-12-20

- Require the operator PIN before opening Studio after a guest reload in the same tab.
- Separate basic guest readiness from optional tool checks. Report missing event names, unfinished Studio sessions and unavailable tab storage.
- Inventory startup controls and test eight additional button paths.

# 0.25.0 · 2026-12-20

- Compress photo GIFs and Boomerangs in a background worker. Show progress and allow cancellation before output.
- Reuse compressed frames during reverse playback. If a worker cannot start, compress locally in short batches.

# 0.24.0 · 2026-12-20

- Adjust each pose before saving the still print. Compare both versions or show only the result.
- Allow guests to change tone or also select looks. Guest editing defaults to off.
- Include Camotes-Tones.json, review tests and a simulated preview.

# 0.23.0 · 2026-12-20

Added individual pose retakes, guest-selectable custom layouts, Vivid, Soft light and Noir. Camotes-Island-Days.json includes two custom designs. Setup accepts the exact 0.22.0 predecessor for upgrade and recovery.

# 0.22.0 · 2026-12-20

Added optional guest selection of layouts, live camera looks and multi-pose capture modes. Operator choices travel with event setups. The picker times out after 60 seconds. Camotes-Mix.json enables every option. Native setup accepts the exact 0.21.0 predecessor.

# 0.21.0 · 2026-12-20

Added four editable session screens and Camotes-Fiesta.json. Confirmation is optional and appears after a successful save. It clears on timeout, dismissal or tab hiding. A confirmation display failure leaves the saved print intact. The installer recognizes the exact 0.20.0 predecessor.

# 0.20.0 · 2026-12-20

Added movable welcome titles and start buttons, three layout presets, keyboard sliders, undo and portable screen templates. Automatic layouts keep the original whole-screen tap. Manually positioned screens use the visible button for pointer activation. Native setup recognizes the exact 0.19.0 predecessor.

# 0.19.0 · 2026-12-20

Added four welcome screen styles, custom image backgrounds, crop position, heading, alignment, typography, idle timer choices and an optional direct countdown. Added Camotes-Afterglow.json. Native setup supports the exact 0.18.0 predecessor.

# 0.18.0 · 2026-12-20

Added per-event guest branding with a PNG or JPEG logo, host name, contrast adjustment and an optional welcome screen. Added Camotes-Branded.json. Setup supports upgrade and recovery from the exact 0.17.0 build.

# 0.17.0 · 2026-12-20

Added optional local English or Filipino speech, review and saved messages, and a choice of Space, F8 or no guest start shortcut. Earlier setups default to text only and Space. Native setup accepts the exact 0.16.0 build.

# 0.16.0 · 2026-12-20

The response viewer checks for linked prints, refreshes across supported tabs and rereads storage on export. Operators can delete the confirmed set of event responses while retaining photos. Setup recognizes the exact 0.15.0 build.

# 0.15.0 · 2026-12-20

Added optional guest surveys with validation, a 90-second deadline, draft cancellation, event response review and CSV export. Saving a print and its response is atomic. Setup supports the exact 0.14.0 predecessor.

# 0.14.0 · 2026-12-20

Added photo GIF preview, three animation sizes, return playback, separate Boomerang timing and saved preferences. Added dictionary compression and reused encoded frames. Native setup now accepts the exact 0.13.0 build for upgrade and recovery.

# 0.13.0 · 2026-12-20

Added unsigned per-user setup, verified 0.12.0 recovery, Windows CI lifecycle checks and automated accessibility scans. Named the PIN, slideshow, loop and composed print previews for assistive technology.

# 0.12.0 · 2026-12-20

Added Windows queue receipts, same-folder submission guard, atomic receipt import, keyboard search, queue CSV and a resumable manual Windows checklist.

# 0.11.0 · 2026-12-20

Added pose timers, guest prompts and themes, configurable review expiry, explicit discard, a Camotes guest preset and local setup diagnostics.

# 0.10.0 · 2026-12-20

Added checked binary event backups, cancellable preparation and verification, and camera interruption handling for Studio and supervised guest sessions.

# 0.9.0 · 2026-12-20

Added per-pose shape, zoom and crop settings, framed silent WebM, caption overlays and configurable recording timers. Extended regression checks and kept older archive content intact.

# 0.8.0 · 2026-12-20

Added persistent gallery summaries, exact event selection, local date filtering, ordering, summary rebuild and numbered JPEG ZIP delivery. Preserved version 1 storage and recovery paths.

# 0.7.0 · 2026-12-20

Added single-event transfer, read-only archive checking, atomic recovery, quota guidance and 26 event checks. Preserved the print-only backup format.

# 0.6.0 · 2026-12-19

Added Windows print export with shared reservations, standalone GDI submission and WIA camera capture helpers. Added 18 checks. Windows execution and hardware acceptance remain pending.

# 0.5.0 · 2026-12-19

Added the print desk, session and event copy allowances, manual settlement and CSV reports. Added watched-folder JPEG intake, offline QR generation for existing links and optional device file sharing. Included QR library terms and independent decoder tests.

# 0.4.0 · 2026-12-19

Editable artwork and text, portable setup artwork, Camotes sample, burst GIFs, clean-profile transfer tests and gallery stress tests.

# 0.3.0 · 2026-12-19

Added the photo-slot designer, reusable named event setups, separate JSON import and export, and solid-color green-screen replacement for prints. Preserved database version 1. The print archive is still separate from configuration exports.

# 0.2.0 · 2026-12-19

Added supervised guest sessions, automatic pose sequences, cancellation, retakes, a 60-second review limit, silent WebM recording, gallery paging and cursor backups. Corrected caption distortion and blocked guest entry until a video preview is discarded. Database version remains 1. Guest PIN is a temporary interface guard.

# 0.1.0 · 2026-12-19

First independent engineering preview. Added offline photo sessions, repeated slots, XML and sidecar artwork, GIF, PDF, JPEG, browser printing, local saved prints, reports, slideshow, backup merge, sample data, Windows launcher, setup script and automation. Fixed intermittent print geometry during regression testing. No stable production predecessor.
