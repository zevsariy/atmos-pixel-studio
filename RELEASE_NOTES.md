# v0.2.0 — 200 animations and four languages

ATMOS Pixel Studio converts GIFs into 51 × 5 RGB animations for the VOICSKY ATMOS 87. This release adds **140 original animated presets**, bringing the library to **200**.

- 20 BTS / ARIRANG concert-inspired fan-art scenes: lightsticks, seven performers, lasers, purple waves, KL towers and confetti.
- 20 China scenes featuring Chengdu and Shanghai.
- 20 each: space, ocean, animals, retro arcade and abstract patterns.
- New scenes use moving pixel illustrations rather than scrolling text. Each has 48 frames at 80 ms.
- English by default, with Russian, Bahasa Melayu and Simplified Chinese. Language choice persists; switching preserves the current animation.
- Translated preset names, category filters and multilingual search.
- Exact RGB/timing comparison after GIF decoding, plus checks for distinct animations and visible pixel changes.

## Download and run

Download **atmos-pixel-studio-v0.2.0.zip**, extract it, install **Node.js 22+**, then double-click **start-windows.cmd**. Open **http://127.0.0.1:8787/** in desktop Chrome or Edge. On macOS/Linux, run `node server.mjs` from the extracted directory. No build or npm dependencies are required.

**new-140-presets.zip** contains only the new GIF/JSON/PNG presets; **atmos-200-presets.zip** contains the complete library. Neither preset-only archive is the runnable application. **SHA256SUMS.txt** contains archive checksums.

The BTS pack is original unofficial fan art, not concert footage or official album artwork. Motifs are stylized for a five-row screen. Large preview contact sheets are for browsing, not keyboard import.

Preview and editing do not write to the keyboard. Hardware upload remains a separate explicit action; it replaces the user animation and has no read-back backup. Firmware and TFT menus are not modified. The new presets were checked in software without uploading to hardware.
