# CoveBooth v1

IndexedDB on the current browser profile. The upgrade callback in Cove.html creates prints with keyPath id and options with external key studio. No secondary indexes. A save inserts one record. A backup reads all prints in one transaction. Restore validates first, reads existing keys and adds missing records in one read-write transaction. There is no cloud sync or automatic retention.

```mermaid
erDiagram
PRINT ||--|| SETTINGS_SNAPSHOT : embeds
PRINT {
 string id PK
 string date
 string image
}
SETTINGS_SNAPSHOT {
 string eventName
 string layout
 string caption
 string look
 string delay
 string custom
}
OPTIONS {
 string key PK
 object studio
}
```

The snapshot is embedded, not a separate object store. Multiple prints can share a label with different settings. Preferences do not cascade. The sample database is a logical export in Sample.json. Generate with sample.py and restore in a disposable profile.

## Migration

No direct original DB importer. Preserve a read-only original backup, inventory schema and data types on a separate copy, reconcile anonymous row counts and image hashes, then design a version-specific converter with rejected-row reporting. Test duplicate IDs, interrupted writes and rollback in an empty profile. For now only authorized images and supported XML can be imported. Future IndexedDB changes require an explicit version upgrade with a prior export and an old-build recovery test.

## Event presets in v0.3.0

The options store now holds named setups alongside the existing studio key. Every setup has a separate event/ key with the normalized, trimmed lowercase name. Add enforces uniqueness. Rename adds the new key and removes the old key in one read-write transaction. Conflicting adds abort the transaction. Snapshots embedded in prints remain historical. There is no schema version bump. Older preferences use green screen off and a white replacement color. The upgrade fixture tests existing prints and startup settings, not opening newer designs in an older application.

## Version 0.4.0

Database version stays at 1. The startup preferences and named setups can embed artwork. Print records retain rendered JPEGs and settings without the artwork array. An import validates references and decodes image data before any setup insert. Gallery backup and event export remain separate operations. The settings list scans records sequentially to retain only names. Do not open a new text-bearing default in an old application version.

## Print log in version 0.5.0

The database stays at version 1. Each options key beginning with desk/ contains a normalized event's log and limits. Reads, checks, append and settlement use a single read-write transaction per operation. A new print stores its session UUID with the gallery row. Previous print records fall back to the row ID. Deleting a gallery row does not release printed sheets. Printed counts are local to the browser profile and separate from print-image archives. Export CSV separately. There is no automatic log retention or deletion policy.

## Event archive in 0.7.0

The IndexedDB schema remains at version 1. A single read transaction snapshots both stores. Restore verifies the file before requesting an exclusive write transaction on both stores. That transaction checks both option keys and scans print names again. Insert-only records preserve unrelated data. A duplicate ID or any write error aborts the entire transaction. No pending job is dispatched. The old print-only merge remains independent.

## Derived gallery summaries in 0.8.0

IndexedDB stays at version 1. Each options entry under card/ followed by a print UUID contains id, date and prefs with eventName and layout. No pixels are duplicated. Save, merge, event recovery and deletion change both stores in one transaction. Earlier builds ignore this namespace. Do not count summaries as setups or print jobs.

On Gallery entry, Cove compares all print keys with all summaries. It removes orphan summaries and fills missing ones. If most are missing, it uses a cursor. Otherwise it reads individual missing rows. Quota failure can fall back to a read-only scan. Rebuild rereads the authoritative rows. A same-ID replacement by older software can evade key comparison. Rebuild before reporting after rollback. Full backups remain independent of summaries.

## Survey data in 0.15.0

The setup field survey is a JSON string containing an ordered question array, defaulting to []. The options store uses answer/<print ID> for a response with id, date, name and answers. Each answer holds title, kind and value. Guest completion adds this record in the print transaction. No schema upgrade is required. Photo backup excludes these keys.

In 0.16.0 the viewer checks matching response IDs with prints.getKey. Unlinked responses are excluded from display and CSV but included in confirmed event deletion. The readwrite transaction compares each current record to the confirmed copy before deletion. Notifications carry only a refresh signal.

## Optional video recovery

The existing options store holds one video/webm Blob under `clip/` plus the trimmed, NFC-normalized, lowercase event name. Explicit save replaces the blob in a single transaction. Deletion affects only this key. The record does not travel with event setups, print backups or event archives. No schema version change is required.

## Local printer profiles

The options store uses printer/ followed by the trimmed NFC-normalized lowercase profile name. Each record holds key, name, inset, shiftX, shiftY, gainR, gainG and gainB. Values are millimeters and percentages. Profiles stay outside event exports and the print ledger. The desk keeps a copy of applied values until closed.

## Delivery records

The options key delivery/ plus print ID stores the print ID, capture date, event name, consent timestamp, state, revision, change time and last 50 actions. Each queued action checks the current print and prior revision in one transaction. Deleting a Gallery print removes the associated record. Queue records stay outside event and print backups.

## M32 summary migration

The dashboard fills missing session fields in card/ summaries from saved compositions. It retries read-only on quota errors. Reports are calculated in memory without a new store. A first report over an older gallery can read every saved composition.
