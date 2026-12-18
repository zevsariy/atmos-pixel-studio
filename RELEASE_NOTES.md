# v0.2.1 — 240 presets, BTS logo, BT21 and SUGA

ATMOS Pixel Studio is a local GIF editor for the VOICSKY ATMOS 87's **51 × 5 RGB Pixel Grid**. This release adds **40 animations**, bringing the library to **240 presets**.

## New collections

- **BTS tour logo — 10:** the three red tour symbols with waves, parades, spotlights, assembly, glitch, lightsticks and sparks.
- **BT21 — 10:** KOYA, RJ, SHOOKY, MANG, CHIMMY, TATA, COOKY, VAN and group animations.
- **SUGA / Agust D / SHOOKY — 10:** symbolic pixel portraits, microphone and piano scenes, cookies and duo animations.
- **Animated names — 10:** SUGA, AGUST D, YOONGI and MIN YOONGI with scrolling text, light sweeps, hearts, stage effects and SHOOKY.

Each new preset contains 48 frames at 80 ms (a 3.84-second loop). The original 200 presets remain included. All new names and categories are translated into **English, Russian, Bahasa Melayu and Simplified Chinese**. English remains the default interface language.

## Download and run

Download **atmos-pixel-studio-v0.2.1.zip** for the complete application. Install **Node.js 22+**, extract the entire ZIP, double-click **start-windows.cmd**, and open **http://127.0.0.1:8787/** in desktop Chrome or Edge. On macOS/Linux, run `node server.mjs` in the extracted folder. No build, npm install, Python or account is required for normal use.

## Included archives

- **atmos-pixel-studio-v0.2.1.zip:** runnable local application, all 240 presets, documentation, tests and offline generators.
- **atmos-240-presets.zip:** complete GIF / JSON / PNG library.
- **bts-fandom-30-presets.zip:** tour logo, BT21 and SUGA collections together.
- **bts-logo-10-presets.zip**, **bt21-10-presets.zip**, **suga-10-presets.zip:** individual fan collections.
- **suga-names-10-presets.zip:** all 10 animated nameplates.
- **new-140-presets.zip:** the seven 20-animation packs introduced in v0.2.0.
- **SHA256SUMS.txt:** SHA-256 checksums for all eight ZIP archives.

Preset-only archives are not runnable applications. Open their JSON projects for exact RGB frames, or import individual GIFs. Enlarged preview GIFs are browsing galleries, not keyboard-import files.

## Validation and scope

All 240 projects pass the animation encoder tests. The 40 new GIFs were decoded and compared byte-for-byte to their RGB project frames and timing. Checks also cover distinct sequences, motion, multilingual names and category counts. The extracted application archive passes the same automated tests.

These are unofficial pixel interpretations of existing logos and characters. The tour-logo collection follows the user-supplied reference. Portraits are symbolic because the display is only five pixels high; there is no music, photography or concert footage in the packs.

Previewing and editing are local. Keyboard upload is a separate explicit action that replaces the user animation; read-back backup is not implemented. Firmware and TFT menus are not modified. No new keyboard write was performed for this release.
