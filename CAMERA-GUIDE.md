# Cove Booth · Camera setup

Start with **Automatic** for resolution and frame rate. Connect once to grant permission, then open **Camera settings**. Compare the camera image and reported format with the result you need. For a different format, disconnect, change the preferences and reconnect.

## Choose a capture path

| What the device provides | How to use it | Verify on the actual device |
|---|---|---|
| Browser video input, including a DSLR exposed as a webcam | Refresh cameras, choose the input and connect. Use the on-screen preview for stills or video. | Actual stream size and rate, focus, crop, orientation and reconnect |
| Tethering utility writing JPEG files | Disconnect live capture. Start Watch camera folder in a dedicated empty local folder. Trigger the camera or its utility. | A new JPEG arrives once, existing files are ignored and each pose is filled in order |
| Windows WIA driver advertising Take Picture | Start folder watching. Run CoveCamera.exe separately, select the camera and choose the watched folder. | Confirm one shutter release and one transferred JPEG. Check camera storage before retrying a failed transfer. |
| No live input or verified tether path | Use Add photos for supported exported images. | Correct aspect ratio, orientation and resolution |

The Windows helper checks for an advertised shutter command and requests JPEG transfer. It does not provide a manufacturer-specific live view or a universal DSLR control panel. No camera model has been physically certified in this build.

## Adjust the live view

- Preferred formats range from 640 × 480 to 3840 × 2160, with 15, 24, 30 and 60 fps options. These are requests. The camera may return a different format. The displayed rate comes from its settings.
- The panel lists controls exposed by the browser. Use the displayed ranges and increments. Where mode selectors appear, choose manual focus or exposure to enable the corresponding numeric field.
- Choose **Apply camera changes**. Review the returned values and take a test photo. An unchanged value can mean the driver declined that combination. Try one setting at a time.
- Save preferences with **Save settings** or a named event setup. Check live controls again after connecting. The app does not store the selected hardware identifier in the setup.

## Recover before the next session

If permission was denied, allow camera access. If the camera is busy, close competing applications. If it disappears, reconnect the cable, refresh the list and explicitly select the intended camera. Confirm the preview before restarting. Studio retains captured poses. An interrupted guest sequence clears the incomplete set.

For an event rehearsal, save a disposable print, inspect the full JPEG and repeat after a disconnect. For video, verify a downloaded clip too. Keep real photos, serial numbers and driver logs out of shared engineering reports.

### Checking startup without a device

Run `CoveCamera.exe --check` to verify that the program starts and exits
without opening the Windows camera dialog. Exit code 0 indicates startup
succeeded. Unknown arguments return 2. Launch without arguments for interactive
capture. Only a completed capture on the target camera verifies the WIA driver
and JPEG transfer. Keep the matching CoveDiagnostics.exe with the updated helper.
