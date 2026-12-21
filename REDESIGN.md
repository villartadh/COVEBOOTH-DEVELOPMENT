# Cove Booth • Interface review • 0.46.0

This engineering build uses the existing offline HTML application, IndexedDB stores and schema, media capture and rendering functions. The Windows launcher, camera and print helpers retain their existing interfaces. The installer and diagnostics are rebuilt for the new application. No device or service is marked ready by default.

## 0.47.0 additions

- [x] Offer guest silent WebM, four-pose GIF and boomerang with explicit local save and discard.
- [x] Customize headings and accents on eight additional guest screens.
- [x] Apply pen and sticker overlays with undo and redo.
- [x] Export selected sizes as PDF or JPEG with 300 dpi rasters.
- [x] Exercise supervised photo handoff to a simulated OS picker.
- [ ] Verify managed account isolation and external delivery. Complete full page editing and native paper support.

![Guest motion review with synthetic camera](evidence/guest-video.png)
![Drawing with synthetic camera](evidence/decorate.png)

## Before and after

Same 1366 × 768 Chromium viewport, sample event and synthetic test camera. The green frame is Chromium test video. No real guest photographs appear here.

| Area | 0.45.0 | 0.46.0 |
|---|---|---|
| Studio | ![Old workspace](evidence/BeforeStudio.png) | ![New workspace](evidence/studio.png) |
| Guest | ![Old rehearsal](evidence/BeforeGuest.png) | ![New rehearsal](evidence/AfterGuest.png) |

![Guided event setup](evidence/AfterWizard.png)
![Dark operator workspace](evidence/AfterDark.png)

## Workflow review and acceptance checklist

- [x] **Navigation.** A long configuration column made workflows hard to find. Home now groups event actions, aggregate activity and camera, output and quota shortcuts. Ten labeled navigation entries reach existing workflows. Studio retains direct controls for experienced users.
- [x] **Setup.** New event walks through details, experience, template, branding, camera and output, and launch checks. It creates a separate setup. Existing presets still open. Archive is reversible. The selected setup previews its branding and date. Dates and client names travel in setup exports and stay out of new photo records.
- [x] **Presentation.** Light, dark and custom operator accents, 12 starter welcome styles, existing logo, photo background, local cues, countdown and session prompts. Dark mode covers the workspace. Dialogs use light surfaces.
- [x] **Welcome editor.** At desktop width, placement controls, canvas and style properties appear side by side with welcome enabled. Preview portrait and landscape, drag title and button, align to center, toggle grid, undo, redo and transfer a design.
- [x] **Capture and review.** The guest stage fills the remaining viewport. Toggle mirrored preview and guides without altering output. Rehearsal discards the round. Set a retake budget, review timeout and discard confirmation. PIN controls remain available to staff. Motion preferences suppress new effects.
- [x] **Print layout.** The existing photo, artwork, mask, crop and text editor adds a nonprinting ⅛-inch safety guide. The output contract is still 1200 × 1800 or rotated, including twin strips on 4 × 6 paper. Actual alignment depends on the printer.
- [x] **Gallery.** Switch between grid, list and session groups, open a composition full screen, resize thumbnails, favorite saved compositions and filter by favorites. Existing search, reprint, archive, recovery and export remain available. Favorites are local metadata outside backups.
- [x] **Testing.** studio_test.py covers 21 simulated resolution and scale combinations in Studio, Welcome, live preview and review, plus setup, privacy, gallery, theme and retake checks. Chromium device scale and CSS viewport simulation cannot certify Windows DPI or finger interaction.
- [ ] Validate physical camera controls, autofocus, disconnection and reconnect behavior, printer queue behavior, paper margins and failed-job recovery on target devices. The browser has no reliable physical printer status.
- [ ] Verify Windows 100%, 125% and 150% scaling, Android tablets, supervised kiosk restrictions, assistive technology, extended load and five-minute onboarding with first-time operators.
- [ ] Add automatic configuration history and recovery of unfinished drafts with explicit privacy and retention choices. Existing recovery covers saved records and backups. Original camera frames are temporary.
- [ ] Extend the guest experience picker beyond photo layouts and looks. Multilingual UI, intro media, advanced artwork, AI effects and per-pose automatic approval remain open.
- [ ] Complete freeform editing across all guest pages, custom fonts, media, actions, layer locks, resize and rotation, global style transfer, rulers, zoom, presets and autosave history.
- [ ] Extend all rendering, backup validation, PDF and printer paths together for 5 × 7, 6 × 8, square, custom paper, independent strips, bleed and transparent output. Verify placement against physical results.
- [ ] Add secure self-service download and email delivery, guest print quantities, live job feedback, original preservation and automatic retention. Current sharing and printing require an operator. QR links require an existing reachable destination. Never assume delivery from opening a link.

The existing 38 field cases remain unverified. Follow the live issue for current build and CI evidence.
