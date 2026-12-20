# Persistent data

| Field | Type and constraint | Meaning |
|---|---|---|
| prints.id | UUID string, primary key | New per save, stable on restore |
| date | ISO UTC text | Save time, displayed locally |
| image | JPEG data URL | Flattened 1200×1800 or reverse. Original poses excluded |
| prefs.eventName | String, 50 characters maximum in UI | Nonblank on save, searchable |
| prefs.layout | single, wide, grid, strips or custom | Composition selector |
| prefs.custom | null or XML text | Layout definition, no external artwork bytes |
| prefs.caption | String up to 50 | Optional footer |
| prefs.look | Browser filter string from selection | Raster effect |
| prefs.delay | 0, 3, 5 or 10 as text | Capture countdown seconds |
| options[studio] | Preferences object | Explicitly saved defaults including supported artwork |
| Backup | JSON version 1, prints array | Up to 150 MB and 5,000 incoming rows. No separate options store |

Gallery JPG uses Cove plus UUID. Studio download uses a timestamp. CSV columns are ID, UTC, Event and Layout. UTF-8, comma delimiters and quoted values. Print exports contain browser-encoded JPEG with JFIF density 300 by 300. Artwork requires sidecar PNG or JPEG names matching ImagePath. XML export preserves imported source or emits preset slot geometry. PDF embeds a JPEG on a zero-margin physical page.

## Added fields and transfer formats

| Field | Values | Use |
|---|---|---|
| keyMode | off, 80, 45 or 25 as text | Green dominance threshold |
| keyColor | Six-digit hex color including # | Replacement color |
| options event/… | Valid settings object | Reusable setup keyed by normalized name |
| Cove-event.json | format CoveEvent, version 1, setup | One configuration with optional embedded PNG artwork, separate from the print archive |
| Editor document | XML Template and Photo elements | Dimensions, paper color, coordinates, pose and drawing order |

A gallery backup still contains print records only. Named presets and startup settings are not included. Export setups individually.

## Layered setup extension

The version 1 CoveEvent object optionally carries setup.artwork, an array of unique filename and PNG data URL pairs named name and data. Every ImagePath in the XML must have a matching asset. The print snapshot omits the embedded assets. CoveText is a local XML extension with Value, Size, Color, Family, Bold and Opacity plus geometry and ZIndex. Photo, Image and CoveText share page coordinates. Only Photo counts toward the capture sequence. Older Cove releases do not support the new text element.

| Local field | Meaning |
|---|---|
| prints.session | Optional session UUID for reprints |
| options desk/… | Event name, eventMax, sessionMax and jobs |
| job.id, job.session | Generated request identifier and associated session |
| job.date, job.resolved | ISO UTC reservation and optional settlement timestamps |
| job.requested | Integer from 1 to 10 |
| job.actual | Null pending, zero cancelled or operator-confirmed count up to requested |
| Cove-print-log.csv | Job, Session, RequestedUTC, Sheets, Confirmed, ResolvedUTC, Status |

The directory handle, QR destination and shared JPEG file are transient. The app does not store recipient details.

Print jobs add route with values browser or windows. Absent route means browser. CSV retains its previous layout and full request ID.

| .coveprint offsets | Meaning |
|---|---|
| 0–7 | ASCII COVEPR01 |
| 8 | Unsigned sheets 1 through 10 |
| 9–44 | Lowercase ASCII UUID |
| 45–48 | Little-endian FNV-1a 32 over bytes 0–44 then pixel payload |
| 49–63 | Reserved zeros |
| 64–6480063 | 1200 × 1800 packed BGR, top row first |

The CoveEvent1 JSON envelope contains format, body and sha256. The digest covers the UTF-8 bytes of JSON.stringify(body) in original property order. Body contains name, created (UTC ISO timestamp), setup (saved preset with embedded PNG artwork or null), ledger (limits and job array or null) and prints (1–1,000 gallery rows). Maximum encoded file size is 60,000,000 bytes.

Optional Photo XML attributes CoveShape (rect, round, oval, diamond), CoveZoom (100–300), CovePanX and CovePanY (0–100) are omitted at defaults rect, 100, 50 and 50. These are Cove extensions. Preferences add movieFrame (raw, square, tall, wide) and movieLength (string values 3, 5, 10, 15). Raw and 15 are the defaults. Existing record keys and IndexedDB version stay unchanged.

## Cove binary event format, revision 2

| Bytes | Encoding |
|---|---|
| 0–7 | ASCII COVEARC2 |
| 8–11 | Unsigned little-endian manifest length N |
| 12–75 | Lowercase ASCII SHA-256 hex of the exact manifest bytes |
| 76 through 75 + N | UTF-8 JSON containing name, created, setup, ledger and ordered entries |
| 76 + N onward | Concatenated JPEG bytes in entry order without padding |

Each entry contains record (the print row without image), size in bytes and sha256 of the JPEG. A reader requires an exact total length, at most 3,000 entries, 180,000,000 file bytes, 24,000,000 manifest bytes and 12,000,000 bytes per JPEG. The binary envelope is independent of the database version. Earlier JSON files still use the original reader.

Guest configuration adds welcome (64 characters), startLabel (28), theme (fern, ocean or plum), reviewTime (15, 30, 60 or 90 seconds) and eight waitN and cueN pairs. Wait values are decimal strings 0 through 10 or empty for the session default. Cue text is limited to 48 characters. Older configurations default to Fern, 60 seconds, empty text and inherited delays. PIN values are excluded.

CoveQueue1 is a UTF-8 JSON submission receipt limited to 1,024 bytes. Fields are format, id (request UUID), sheets (1–10), queue (positive integer up to 2,147,483,647) and submitted (UTC ISO timestamp). A matching Windows ledger job stores queue and submitted together. Older jobs can omit both. Pending output retains a null actual count until the operator settles. Queue CSV includes Job, Sheets, QueueID, SubmittedUTC, Actual, ResolvedUTC and Status.

Studio preferences and event setups store four optional string fields. gifSize accepts regular, large or square. gifOrder accepts forward or bounce. gifDelay accepts 100, 200, 300, 400, 600, 800, 1000 or 1500 ms. burstDelay accepts 60, 80, 120, 160, 200 or 300 ms. Missing fields default to regular, forward, 600 and 120 respectively. Invalid imported values reject the setup before writing. No database version change.
