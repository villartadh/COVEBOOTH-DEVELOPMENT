# System and component boundaries

Original references are static evidence. Runtime relationships below the main program are hypotheses.

```mermaid
flowchart TD
App["Vendor x64 EXE"] --> Core["Core and localization"]
App --> UI["WPF and Forms"]
App --> Device["CameraControl and Webcam"]
App --> Data["SQLite and SQL CE references"]
App --> Print["System.Printing"]
Device -.-> Processing["Effects and layout"]
Processing -.-> Print
```

## Cove components and dependencies

```mermaid
flowchart TD
Studio --> Session
Gallery --> Store["IndexedDB transactions"]
Session --> Adapter["Camera or file input"]
Session --> Composer["Canvas compositor"]
Composer --> Encoders["JPEG, PDF and GIF"]
Encoders --> Store
Composer --> Paper["Print canvas"]
```

## Data flow

```mermaid
flowchart LR
Files["Photos and XML"] --> RAM["Decoded bitmaps"]
RAM --> Sheet["Print raster"]
Sheet --> DB["Saved JPEG"]
DB --> Export["JSON backup"]
```

## Capture sequence

```mermaid
sequenceDiagram
participant Guest
participant Studio
participant Camera
participant Store
Guest->>Studio: Capture
Studio->>Camera: Request frame after countdown
Camera-->>Studio: Frame or error
Studio-->>Guest: Review when poses filled
Guest->>Studio: Save event
Studio->>Store: Add unique print
Store-->>Studio: Commit or abort
```

## Lifecycle

```mermaid
stateDiagram-v2
[*] --> Ready
Ready --> Collecting
Collecting --> Review
Review --> Collecting: Retake
Review --> Saved: Commit
Saved --> Ready: Start over
Collecting --> Ready: Discard
```

## Modules

```mermaid
flowchart TD
draw --> layout
layout --> parseLayout
gallery --> tx
gallery --> render
capture --> draw
printPhoto --> Canvas
pdfPhoto --> Blob
```

## Deployment

```mermaid
flowchart TD
ZIP --> Folder
Folder --> Launcher["Optional PE launcher"]
Launcher --> HTML["Cove.html"]
HTML --> Browser["Local browser profile"]
Browser --> USB["Browser-visible camera"]
Browser --> Driver["Windows print dialog"]
Browser --> IndexedDB
```

The UI, encoders, transaction helpers and event handlers are grouped in one offline file. File decoding and transactions use asynchronous browser APIs. Rendering and GIF encoding run on the UI thread. Gallery scans rows sequentially and retains a summary plus the current page. The slideshow fetches by key. Video uses MediaRecorder and a temporary Blob URL. Guest mode clears the draft after saving or timing out. Use small test collections. A production host should isolate encoders and camera adapters, paginate results, preserve backups on schema upgrades, track actual spooler job states and keep diagnostics separate from guest media.

The designer clones slot geometry, keeps a bounded undo history in RAM and passes normalized XML through the existing parser on Apply. Studio and event presets share a validated configuration shape in the options store. Green-screen replacement works on a temporary raster per photo slot before color filtering. It adds CPU and memory costs proportional to rendered slot area. No foreground image leaves the browser.

For layered designs the working copy shares decoded bitmaps and snapshots only geometry and style during Undo. Closing the designer frees unused image bitmaps. Applying a change serializes a normalized XML document with separate image references. Setup export carries image pixels as PNG rather than filesystem paths. The 8-frame burst uses reduced-size canvases, a GIF encoder and a temporary preview URL released on close.

## Print requests and settlement

```mermaid
stateDiagram-v2
[*] --> Checking
Checking --> Rejected: Limit exceeded
Checking --> Pending: Commit local reservation
Pending --> Pending: Browser dialog or restart
Pending --> Confirmed: Operator counts output
Pending --> Cancelled: Operator reports zero
Confirmed --> [*]
Cancelled --> [*]
```

The read, limit check and write run as one options-store transaction. No browser print call precedes reservation commit. Each requested sheet gets a separate 1200 × 1800 canvas. The browser dialog and OS spooler remain outside the transaction. Reopening Print log allows manual resolution. Closing the desk releases the print canvases.

A read-only directory monitor polls for new JPEGs, decodes stable candidates into the existing pose pipeline and stops on completion, errors or Gallery navigation. No directory handle is persisted. The QR generator is bundled locally. Native sharing uses file capability detection and an explicit user gesture. There is no built-in delivery service.

## Optional Windows processes

CovePrint has no browser database access. The operator matches the job ID and records paper delivery.

~~~mermaid
flowchart TD
  A[Render 4 × 6] --> B{Reserve sheets}
  B -->|Limit reached| C[Review log]
  B -->|Browser| D[Print dialog]
  B -->|Windows| E[Download job]
  E --> F{Validate and confirm}
  F -->|Approved| G[GDI queue]
  F -->|Cancelled| C
  G --> H[Check paper]
  D --> H
  H --> C
  C --> I[Settle actual count]
~~~

CoveCamera inspects WIA commands on the selected camera. Each approved exposure transfers only the item returned by ExecuteCommand. A same-folder rename publishes a new JPEG after SaveFile succeeds. Studio reads it through the directory adapter. The helper cannot know whether Studio accepted a pose.

## Event recovery

~~~mermaid
flowchart TD
  A[Choose archive] --> B{Digest and content valid}
  B -->|No| C[Keep existing data]
  B -->|Yes| D[Review counts]
  D -->|Close| C
  D -->|Restore| E{Any name or ID conflict}
  E -->|Yes| C
  E -->|No| F[Insert prints and options]
  F -->|Abort or quota| C
  F -->|Commit| G[Refresh gallery]
~~~

## Media composition

Print composition saves the canvas state per layer, clips the shape, crops the source, applies optional green replacement and the selected look, then restores state. JPEG, PDF and Windows print export share the rendered composition. Original camera mode records the existing silent stream directly. Framed WebM routes the video through a canvas targeting 24 frames per second with a centered crop, optional look and caption. Stopping releases canvas tracks and its timer while keeping the source camera available. Actual frame rate depends on hardware and browser scheduling.

## Large event recovery and camera lifecycle

A read transaction captures one consistent event. The binary writer separates JPEG bytes from metadata and constructs a Blob from individual parts. On review Cove checks lengths and hashes, decodes the JPEGs and validates their dimensions and event identity. The operator confirms before the existing transaction writes both stores. The browser holds reconstructed image data in memory until review ends. This is a bounded in-memory restore.

Track-ended callbacks compare the ending stream to the current stream. A late bitmap from an old source is closed without entering the session. Partial guest sessions are cleared. Completed guest reviews and existing Studio drafts remain available.

## Queue handoff

The helper creates an exclusive file keyed by request ID before StartDocW. A pre-existing file prevents submission in that directory. A successful EndDoc allows the helper to write and flush the receipt. A crash may leave an empty or partial marker. The operator imports receipts through the browser file picker. One ledger transaction verifies the event, request ID, route, sheet count and any previous link. It rolls the batch back on conflict. A linked number records submission and has no effect on reserved counts. Physical output is a separate operator decision.

CoveSetup.exe embeds Cove.html. On confirmation it locks the per-user setup folder, identifies the existing build and stages verified bytes in that folder. For a recognized upgrade, setup saves the prior application before replacing the target. Rollback validates the saved build and requires the active file to match the embedded version. Neither path opens IndexedDB.

F08 uses an in-browser GIF89a encoder with a global RGB332 palette. A per-frame LZW dictionary grows from 9 to 12 bits and resets at capacity. The encoder reuses compressed blocks for returning poses. Encoding runs synchronously. Large or noisy captures still need responsiveness and peak-memory checks on target hardware.
