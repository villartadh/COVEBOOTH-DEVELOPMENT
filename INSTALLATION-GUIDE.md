# Windows 10/11 x64 preview

1. Extract the entire ZIP into a stable user folder. Verify published hashes with Get-FileHash.
2. Open Cove.html in Edge or Chrome. Cove.exe is an optional unsigned x64 launcher using the default HTML handler. The launcher has only been cross-built and inspected.
3. For the native setup and rollback path, follow the next section. The optional first-install and shortcut script for PowerShell, where permitted, runs `.\Install.ps1` from the extracted directory. It copies the HTML to LocalAppData under CoveBooth and creates a Start menu shortcut. It does not install a browser or driver.
4. Before updating, close other tabs, export the gallery and record settings. The PowerShell script refuses to overwrite a different file. Use the native upgrade and rollback instructions below. Verify the same profile and path, reopen and compare gallery counts.
5. To remove the shortcut run `.\Install.ps1 -Remove`. This leaves local files and browser data for recovery. Remove those separately only after validating the backup.

No automatic updates. Windows installation, file association, upgrade, rollback and removal remain untested. Changing path or browser may change storage visibility.

## Native setup and recovery from 0.45.0

1. Use a disposable Windows profile with synthetic photos. Verify the ZIP contents against SHA256SUMS.txt. Export gallery data, presets and print logs separately. Close every booth tab.
2. Run CoveSetup.exe from the extracted folder and confirm only after backup. Setup installs only Cove.html under `%LOCALAPPDATA%\CoveBooth`. Open that file in the same browser profile. Existing shortcuts to that path continue to work. Native setup creates no shortcut. Leave the helper programs in the extracted folder.
3. A matching 0.46.0 installation is unchanged. Setup accepts only the exact 0.45.0 predecessor for upgrade. It keeps Cove-0.45.0.recovery.html beside the application. A missing or modified predecessor cannot provide rollback. If setup reports a conflict, preserve both files and verify their versions. Do not use the legacy script to override the refusal.
4. Check settings, Gallery counts and sample output. For rollback, export current data, close tabs and run Rollback.cmd beside CoveSetup.exe. Confirm the prompt and reopen the original Cove.html path. This restores program bytes only. It cannot undo browser data changes. If verification fails, keep the backups and check for file changes, low space or another setup process.
5. For removal, back up first and close tabs. Remove any legacy shortcut as above. Move the installation folder to an offline backup location. Browser data remains in the profile. Verify the backup before discarding anything.

## Manual portable update

Export the print backup with the old build first. Save the old HTML outside the installation directory, close all booth tabs and replace the file at its previous path. Use the same browser and profile. Confirm the existing gallery and startup settings before making new prints. Use Event setups → Export JSON to protect new presets separately. The browser upgrade test used an unchanged path and a disposable profile. It did not validate the Windows installer or arbitrary file moves.

Keep v0.3.0 backups separate. New CoveText elements require v0.4.0. To prepare for rollback, export the layered event first, then select a plain built-in layout and save the startup settings before opening an older version. Rollback testing covered prior data only.

Print limits and counters are stored per browser profile. Before moving to another profile export the print log for each event and settle outstanding requests. Restoring a gallery does not transfer its counters. The intended use is a single station under operator supervision.

The two experimental helpers stay in the extracted folder even when using Install.ps1. Open them manually from there. Both are unsigned. Keep browser printing available as a fallback. No driver is bundled. Export the print log separately before an upgrade. Preserve pending jobs until reconciled.

Save older setups before upgrading. Earlier versions may ignore Cove shape, crop and movie options when rendering or editing a new layout. Keep the v0.9.0 setup and a finished JPEG separately before rollback. Startup defaults for older events are centered rectangular crops, Original camera and 15 seconds.

After upgrading, open Setup check before connecting devices. Connect a test camera and rerun the check. Older builds ignore guest-specific timing and prompts. Retain the new setup JSON and test the display after rollback.

Use the CovePrint.exe included in this release. Earlier helpers do not create queue receipts. Install.ps1 installs only the main HTML and shortcut. Open Windows-Checks.html and the helpers from the extracted directory. Use a private writable folder for packets and receipts. Retain field reports outside the installation directory.

Keep the 0.46.0 event setup JSON before rollback. Exit guest mode before rolling back. Download wanted WebMs and remove sensitive recovery copies before rollback. The 0.45.0 worksheet cannot resume reports from this version. Finish any in-memory draft before rollback. End any active guest session with the operator PIN before rollback. Resolve outstanding deliveries and remove sensitive records before rollback. Avoid deleting or replacing queued prints in an older version. Export your finished JPEGs and event settings first. Before rollback, keep the current exports and save a separate setup with a built-in layout, Natural look and Guest choices disabled. Keep an exported copy of each new setup. Close every other booth tab before using that version. Export responses separately for each event before rollback. CSV cannot be restored in Cove. Avoid editing settings or deleting prints in the older version. For an installed 0.44.0 build, use the 0.45.0 installer first and confirm the Gallery before upgrading again.

## Windows diagnostic evidence

Use Cove-0.46.0-Windows-Field-Guide.md in the preview folder. Run CoveDiagnostics.exe beside the extracted files. Attach its JSON and the Studio Setup check JSON to Windows-Checks.html. Keep the files from each test PC together. The utility and worksheet remain in the extracted folder even after installation.
