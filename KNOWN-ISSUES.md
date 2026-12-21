# Outstanding findings

| ID | Severity | Impact and mitigation |
|---|---|---|
| D01 | High, corrected in Chromium | Print geometry was intermittent. Retest both orientations physically before use |
| D02 | High, mitigated | Repeat gallery opens fetch the current page plus all keys and summaries. Initial indexing, rebuilds and backups can still read the full collection. Test with production-sized samples before deployment. |
| D03 | Corrected | Uniform scaling preserves square geometry in the caption test |
| D04 | Medium | Browser profile and path determine storage. Unsaved frames are volatile, backup omits standalone preferences and original files |
| D05 | Medium | Only a subset of XML attributes is interpreted. Aspect, overlap and vendor rendering semantics may differ. Check preview |
| D06 | High | Shared-storage tabs and persistent Chromium restarts were tested. A different profile, older build or cleared storage can expose Studio. Do not deploy unattended |

Major missing workflows and unresolved acceptance gates are tracked in FEATURE-PARITY-MATRIX.md and TEST-PLAN.md. No release clearance.

## v0.4.0 limits

The editor normalizes supported photo geometry and does not retain arbitrary XML metadata after applying a design. Keep source XML. Artwork can be moved and resized. It may stretch when changing the aspect ratio. Event presets exclude gallery prints. Text uses generic fonts and is not backward compatible with older editors. Simultaneous edits of the same setup from multiple tabs are untested. Avoid green clothing and test lighting before relying on color replacement. No automatic subject recognition is used.

## Print operations and sharing

Print counts are operator-entered estimates of output. Browser copies, exported files and other profiles are outside the controls. The event log is stored as one growing record per event and may slow down at high volume. A manual profile reset loses local limits. Two matching file observations cannot guarantee a slow transfer is complete. Directory selection and Web Share require supported browser features. QR generation is offline and cannot verify link availability or permissions.

## Windows helper limits

Both helpers are cross-built only. Paper selection, duplex settings, margins and driver behavior require operator inspection. Reopening a packet can duplicate output. Reconnect after WIA failure and review the folder and camera before another exposure.

## Large events and hardware

The 180 MB and 3,000-print ceilings are input limits. The largest automated round trip used 1,300 synthetic prints in a 68,964,417-byte file. Verification and restore can consume substantially more memory than the file size. No multipart fallback exists. A browser track-ended simulation does not verify the timing or behavior of USB drivers, WIA devices, hardware power loss or camera permission prompts.

Receipt creation, filesystem permissions and repeat-submission blocking require a real Windows test. Queue numbers are printer-local and can repeat. The receipt stores no printer name. No live spooler polling or remote cancellation is implemented.

## Survey limits

Use fictional data only. Responses are readable in the browser profile and exported CSV. Matching event names share one response list. The viewer scans all response keys and values and retains matching records. Live refresh depends on BroadcastChannel in the same browser profile. Use Refresh after edits from older versions. CSV reflects the storage snapshot at export time. Already downloaded files are independent. Earlier builds can leave orphan responses when deleting prints. No retention scheduler, CSV restore, or production consent workflow is provided.

## Attendant playback

Local voice availability, pronunciation and playback depend on the browser and Windows installation. The app selects only voices reported as local. A missing voice or blocked audio leaves text controls available. New cues interrupt earlier ones. A zero-second countdown can cut off speech. Use short prompts and test the actual booth. Hardware remote buttons and audio have not been verified.

## Guest branding

The welcome screen hides the preview while the camera remains connected. This feature provides no physical camera shutoff or operating system lock. Earlier versions may discard branding when resaving setups. Keep an exported setup. Two Camotes samples share an event name and need separate profiles for independent tests.

The preview and final screen may crop backgrounds differently depending on aspect ratio. Guest background images are embedded in event setups. Avoid sensitive images. An older booth can discard the extra screen options when resaving a setup. Timers and keyboard shortcuts still need testing on the actual Windows booth.

## Welcome layouts

The heading and title move as one group. Long text may wrap, shrink or shift when space is limited. Physical Windows touch dragging remains unverified. During rollback, 0.19.0 ignores manual placements and allows a tap anywhere on the welcome screen.

## Session screens

The editor uses sample prompts and progress values. Screen text is separate from spoken attendant cues. Check all labels, speech timing and contrast on the intended display. The thank-you screen confirms a local save only. It does not verify paper output or delivery.

## Guest choices

The guest menu offers four built-in and up to three additional custom layouts. To keep the current Studio layout fixed, leave built-ins unselected and remove the additional layouts. The menu controls still photos only. Previews show the mirrored camera with the selected look, without final framing, overlays or background replacement. Check camera performance, display scaling and physical input on the actual booth.

Retake thumbnails show the source poses with the active look. They omit template artwork and final slot cropping. Verify camera recovery and performance with all six previews on the target computer. The review deadline remains active during a replacement attempt.

## Photo review

The comparison uses reduced resolution. Check fine detail in the exported JPEG and print a sample before an event. Saved JPEGs contain the applied changes. Cove cannot recover original frames from a saved print.

## GIF responsiveness

Frame drawing and pixel readback still use the main browser thread. Devices that block workers use short local compression batches. Cancellation can take effect between batches. Test a large loop on the booth computer before an event.

## Custom mask limits

Polygon masks use straight edges and integer percentages. They apply to still print frames. Source XML is normalized on apply. Keep a copy before editing. The editor shows the outline and the captured review shows the actual crop. Verify alignment on paper before use.

## Video retention and playback

Studio take recovery is operator-only. Guest retakes discard the previous take. The app records silent WebM. Playback and timing depend on the browser, camera and available resources. A first-frame decode check cannot guarantee playback of every frame. Keep the tab visible and verify the downloaded clip. Reusing an event name reuses its local recovery slot. Clearing browser data can permanently remove it.

## Camera control limits

The browser and driver determine which values appear and which combinations work. Reported frame rate is a track setting, not a measured throughput guarantee. A camera can ignore changes. Driver behavior after disconnect varies. Verify exposure and focus after reconnecting. Physical WIA shutter and DSLR compatibility remain unresolved.

## M30 print profiles

Profiles use manual RGB gains and geometric adjustments. They do not generate ICC profiles, change printer drivers, identify the connected printer or guarantee borderless output. Physical dimensions, color accuracy and queue behavior require real prints. Gallery files and ordinary JPEG and PDF downloads retain original colors and framing. Calibration settings apply to the print desk proof, browser print pages and Windows job only.

## Offline delivery limits

The queue tracks operator actions. Cove cannot verify browser download completion, whether a recipient opened a file, or whether a URL belongs to the displayed photo. Delivery requires a manual handoff. The standalone page contains the photo and may be blocked by some mail clients. Use the JPEG if needed. No automatic upload, email, SMS, link expiration or hosted revocation is configured.

## Studio preview

[Redesign checklist](REDESIGN.md) lists limitations. Guided setup saves a named configuration. Device and output choices apply to the current check. Favorite flags and archived state are local. Older versions may show archived events or reject newer background styles.

## Guest media and paper

Synthetic capture cannot verify camera drivers. Live guest video and GIF require no survey. Guest clips have separate manual export and deletion. They are excluded from backups and photo activity totals. Browser storage loss or pressure can remove them. External print sizing does not change the native queue. System sharing requires compatible browser support, operator supervision and a private device configuration.
