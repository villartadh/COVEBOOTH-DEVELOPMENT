# Rules and test cases

| Rule | Pseudocode and example | Basis |
|---|---|---|
| Pose identity | require numbers 1 through max, count = max. Slots 1,2,3,1,2,3 use three images | Repeated XML numbers observed. Cove ordered pixels tested |
| Center crop | scale = max(slotW/imageW,slotH/imageH). Center the source rectangle sized slot/scale | Cove choice. A 400×300 image in a square loses 50 px per side. Original crop unverified |
| Layer order | sort ascending by ZIndex, draw opacity/100 | Attribute observed, two synthetic overlays checked. Aspect, fonts and rounding unresolved |
| Output | pixels = inches × 300. PDF points = inches × 72 | 1200×1800 and 1800×1200 observed. Cove JFIF and both PDF boxes verified |
| Caption | reserve 120 px at bottom and scale both axes by (height − 120)/height, then center horizontally | A 600 px square remains square. Leave blank for original coordinates |
| GIF | center crop each distinct pose. Defaults are 480×360 and 600 ms | Cove choice. Three colors verified |
| Save | if name.trim empty reject, else create UUID and commit flattened JPEG | Cove blank name and repeat save tests |
| Restore | validate all first, reject repeated incoming IDs, add only unknown IDs in one transaction | Cove corruption and restore tests |

Original print maxima and countdown labels indicate possible constraints, not exact formulas. Payment, tax, discounts, approval, rounding, inventory and numbering behavior have no verified examples. Do not infer them from labels.

## Independent editor and color choices

The designer stores page coordinates in pixels. Move clamps left to 0 through page width minus slot width, with an analogous vertical bound. Rotate maps a slot (x,y,w,h) to (pageHeight−y−h,x,h,w). Bring to front moves an element to the end of the drawing list. Poses start at 1 without gaps. At most 32 slots and eight distinct poses are accepted. Duplicating a slot preserves its pose. Overlap is allowed.

For green replacement, compute green minus the larger of red and blue. Below the selected threshold preserve the source. Above it blend toward the selected color across 35 levels, capped at full replacement. For pure green at threshold 45 the result is the chosen color. For a red-dominant foreground there is no replacement. Color filtering follows this step. These are Cove choices without verified vendor equivalence.

## Layer and burst rules

Draw elements in ascending ZIndex. Every applied layer receives a sequential index. A non-photo object has no pose number. Interpolate alpha as opacity divided by 100. Draw text centered, clipped to the layer, with font size capped at 85 percent of its height. The designer supports up to 48 elements including at most 32 photo slots. Artwork and text bypass the photo look. Generic typefaces may resolve differently across operating systems.

The burst order is frames 1 through 8 followed by 7 down to 2, giving 14 frames at a default of 120 ms each. Endpoint frames do not repeat across the loop. This rule is independent of the selected photo GIF delay.

## Local print policy

For each request count actual if supplied, otherwise requested. Sum all rows for the normalized event and separately for the session ID. Reject if either nonzero maximum would be exceeded. No partial approval. Event limit 4 and session limit 3 permit a request for three sheets. While pending, the same session cannot request a fourth. Confirming two releases one. Confirmed rows cannot be settled twice. Zero means unlimited in the limit fields only.

The installer resources mention event and session maxima. Accounting for pending reservations, manual confirmation, session identity, per-request cap and limit checks are independent implementation choices.

## Cove photo framing

For a source W × H and a slot A × B, scale is max(A/W, B/H) multiplied by zoom/100. Read a source region A/scale by B/scale. Multiply the leftover width and height by each position percentage divided by 100 to find the source origin. The clip applies only to that layer. A rounded frame uses corner radii of 12% of each dimension. These are independent Cove rules. The reference application's crop semantics are unverified.

## Supervised pose timing

Index the countdown and cue by the next distinct capture number. An explicit zero skips that countdown. Otherwise use the configured seconds or the main delay when empty. The existing 700 ms transition separates poses in an automatic sequence. Review expiry clears a draft without saving. An operator-selected time applies to the whole review and is not a per-pose timer.

F08. Use the pose count from the layout. For N ≥ 2, return mode appends poses N−1 through 2, so the frame count is 2N−2. Forward mode uses N frames. Loop duration in milliseconds equals frame count × selected delay. Store the selected delay divided by 10 as GIF centiseconds. The square crop, 300 ms four-frame cycle and 80 ms burst are verified in animation_test.py. These are Cove rules. Original endpoint and rounding behavior remain unknown.
