# Cove Booth 0.47.0 | Windows field guide

**Engineering preview.** Use a disposable Windows account and sample images. Keep the booth supervised. Use New event and Launch Booth for guided setup. Verify the PIN, review timing and touch targets on the actual display. It does not certify the equipment.

## Collect the two reports on one PC

1. Extract the complete Windows preview ZIP to a writable local folder. Keep the files together. Check the contents against SHA256SUMS.txt before opening programs. The executable files are unsigned. Follow the PC's software approval rules.
2. Open **CoveDiagnostics.exe** from the extracted folder. It writes a new **Cove-Windows-….json** file beside the executable. It does not install software, open the camera or submit a print job.
3. Open **Cove.html** in Chrome or Edge. In Studio, enter a test event and connect your camera. Select **Setup check**. Choose the output route and a storage target. Confirm a paper test only after inspecting an actual sheet. Select **Save report** to download **Cove-check.json**.
4. Open **Windows-Checks.html** from the same package. Select your Windows version and describe the browser and test devices. Use **Attach Windows JSON** and **Attach setup JSON** to select the two reports.
5. Review file warnings, camera status and times. The worksheet cannot establish that two reports came from the same PC. If the displayed environment differs, verify the source before continuing.
6. Perform the manual cases and enter notes. Use **Blocked** with an explanation when equipment or a licensed reference is unavailable. Choose **Save progress** and reopen the downloaded JSON with **Resume report** to verify your observations.

## Interpret the results

| Finding | Action |
|---|---|
| Missing or changed files | Stop using the affected copy. Check the source ZIP and extract a fresh copy to another folder. Do not mix versions. |
| Default printer reported | Verify the intended device, driver, paper and printed output separately. A virtual printer can also be the default. |
| Default printer unconfirmed | Check Windows printer settings and availability. This result alone does not establish that no printer is installed. |
| Camera needs review | Check the live Studio preview, permissions and connection. Run Setup check again. |
| Unexpected display values | The utility reads primary screen metrics and system DPI. The browser reports viewport size and pixel ratio. Zoom and secondary monitors can change these readings. |
| Report rejected | Use reports for 0.47.0-eng.1 and the matching worksheet. Original reports from earlier builds remain separate. |
| Upgrade test | Back up first. The native setup accepts the exact original 0.46.0 installation. Test rollback on a disposable copy. |

**Privacy.** The utility records build numbers, time, primary display values, a default-printer indication and six file comparison results. It does not collect device names, user names, serial numbers, images or printer queue names. The worksheet retains structured fields and check statuses, omitting free-form browser diagnostic details. Your own test description and observation notes are included. Avoid names, credentials and private paths.

## Release assessment

On the target PC, start a supervised rehearsal and open the same file in another tab. Confirm Studio is covered and the second tab cannot end the running session. Restart the browser and verify the same PIN is required. Exit with the PIN and verify the next restart opens Studio. Do not clear local data. Record any browser differences.

All 38 manual cases remain pending until an operator records results. Hosted checks cannot verify physical equipment, accessibility acceptance, Windows kiosk settings or reference parity.

## Compare a retest

1. Keep the earlier field JSON. Open Windows-Checks.html and use Resume report to load the latest report. For a new retest, review each check again before recording its result. Previously entered observations remain until you edit them.
2. Under Compare a retest, choose the earlier field JSON. Use the same build, Windows selection and setup description. Confirm that both reports refer to the same PC. Matching text alone cannot establish that.
3. Review checks that stopped passing first. Select a change to jump to the corresponding observation. Pending and Blocked are distinct from Fail. Only status changes appear here.
4. Save progress for your complete local record. Export results only creates a separate JSON with the build, check IDs and paired statuses. It excludes notes, dates, diagnostic data and setup descriptions. It cannot resume a worksheet or certify a device.

The earlier report is used for this session only. Clear comparison removes it without affecting your edits. Resuming another worksheet also clears the comparison. Keep Windows-Checks.html and CoveDiagnostics.exe from the same ZIP together.

## Additional field observations

On a dedicated test device, rehearse each guest recording option. Verify that a discarded take and a canceled share do not reach the next guest. Use a test event to save and download clips. Check actual playback, then remove local test clips. Keep device sharing off on a personal profile. Use calibration marks and a ruler to check the new exported paper sizes at actual scale. Record driver scaling, edge losses and paper orientation. The original 38 field cases remain separate.
