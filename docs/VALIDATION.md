# Validation — v0.2.0, 18 December 2026

- `node --test tests/*.test.mjs`: 12/12 passed. Covers RGB byte order, packet boundaries, frame limits, GIF timeline resampling, fitting, malformed project data, mocked HID acknowledgements/timeouts, all 200 presets and four complete language dictionaries.
- All seven new categories contain exactly 20 animations. Every one of the 200 entries has English, Russian, Malay and Chinese names.
- All 140 generated GIFs were decoded with Pillow and compared byte-for-byte with their RGB JSON projects, including frame duration and infinite looping. Each project contains 48 frames at 80 ms (3.84 seconds).
- The 140 new animation sequences have distinct SHA-256 hashes and at least 12 distinct frames. Mean changed pixels across 480 ms range from 16.5 to 255 out of 255. This is a software movement metric, not a hardware visibility measurement.
- Chrome: default English renders correctly. Switching through Russian, Malay and Chinese preserves a manually duplicated animation (49 frames), current frame and timing. Chinese preference survives reload. Restored English afterwards.
- Chrome: search for a Russian panda name returns matching presets while the UI is English. BTS category selection and playback work.
- Chrome: the sample GIF's three source frames with 100/300/100 ms delays produce five output frames and 0.50 seconds at a 100 ms interval.
- Chrome: no JavaScript errors observed during these checks. Keyboard upload remains disabled without a connection.
- Visual contact-sheet review: BTS and China motifs are legible as simplified five-row pixel illustrations. Fine cultural and flag details cannot be represented literally at this resolution.

## Hardware scope

An earlier Malaysia flag upload was confirmed working by the owner. The new 140 presets were not uploaded to the keyboard, and no new hardware write or firmware operation was performed for this release. Compatibility of every scene with every hardware revision has not been tested. Read-back backup is not implemented. macOS/Linux hardware access was not tested.

## Reproduce

Run `node --test tests/*.test.mjs`. To regenerate assets and repeat GIF validation, install `requirements-presets.txt`, then run `generate_presets.py`, `generate_malaysia40.py`, and `generate_expansion140.py` from `scripts/`, in that order. The last generator writes detailed metrics to ignored `test-results/expansion140-validation.json`.

## v0.2.1 — 240 presets

The four additional 10-animation collections cover the BTS tour emblem, BT21 characters, SUGA / SHOOKY, and animated SUGA / AGUST D / YOONGI / MIN YOONGI nameplates. All 40 saved GIFs decode exactly to their JSON frames and 80 ms timing, with at least 12 distinct frames and unique sequence hashes. Movement is verified across 480 ms samples. The complete 240-entry manifest has four-language names and all referenced files.

Run `node --test tests/*.test.mjs` for all 12 tests. Regenerate in order: base presets, Malaysia 40, expansion 140, fandom 30, SUGA names 10. The last two scripts are `scripts/generate_bts_fandom30.py` and `scripts/generate_suga_names10.py`. This release performs no keyboard write.
