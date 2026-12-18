# ATMOS Pixel Studio

**Turn GIFs into animations for the VOICSKY ATMOS 87's 51 × 5 RGB Pixel Grid.** A local editor with frame painting, GIF timing conversion, previews and **200 ready-made animated presets**.

**English · Русский · Bahasa Melayu · 中文** — switch languages in the header. English is the default; your choice is saved in this browser. [Инструкция на русском](docs/README.ru.md).

![Original BTS concert-inspired pixel scenes](public/presets/bts-preview-1.gif)

## Run locally in a minute

1. Install [Node.js 22 or newer](https://nodejs.org/en/download).
2. Download **atmos-pixel-studio-v0.2.0.zip** from the [latest release](https://github.com/zevsariy/atmos-pixel-studio/releases/latest).
3. Extract the entire ZIP. On Windows, double-click **start-windows.cmd**.
4. Open **http://127.0.0.1:8787/** in desktop Chrome or Edge. Keep the server window open.

No build, `npm install`, Python, Git or account is needed to use the app. On macOS/Linux, or from a terminal in the extracted folder, run:

```sh
node server.mjs
```

Stop with `Ctrl+C`. The server binds to `127.0.0.1` only. Image processing happens in your browser; files are not uploaded to external services. Opening `public/index.html` directly will not work: use the local server.

Alternatively, clone the source:

```sh
git clone https://github.com/zevsariy/atmos-pixel-studio.git
cd atmos-pixel-studio
node server.mjs
```

## Preview, import and edit

- Pick a category or search by name in any of the four languages. Hover over a preview, or focus its Select button, to see motion. Reduced-motion preferences are respected.
- **Select** loads a preset into the editor; **Play** starts the large preview. Neither action communicates with the keyboard.
- **Open GIF or image** imports GIF, PNG, JPEG or WebP. Choose fitting, resampling, brightness and optional start/end times; then **Apply to source**.
- The display uses one frame interval. GIF pauses are preserved by repeating or skipping frames. New packs use 48 frames at 80 ms: a 3.84-second loop.
- Click pixels to paint, duplicate or delete frames, and **Save project** to keep editable RGB data. Reapplying the source replaces manual edits.
- **GIF** links download individual animations. **Project** links download exact JSON frames. These are Studio projects, not AETHER preset files.

## 200 animations

The original 60 presets remain included. Version 0.2 adds **140 original, text-free animations**, 20 in each category:

| Pack | Visual themes | Download |
| --- | --- | --- |
| BTS / ARIRANG fan art | Lightstick waves, seven performers, lasers, purple stadium lights, KL towers, confetti | [20 presets](public/presets/bts-20-presets.zip) |
| China: Chengdu & Shanghai | Pandas, bamboo, tea, Sichuan masks, skyline, maglev, Huangpu boats | [20 presets](public/presets/china-20-presets.zip) |
| Space | Rockets, planets, satellites, meteors, aurora, starships | [20 presets](public/presets/space-20-presets.zip) |
| Ocean | Fish, whales, jellyfish, turtles, coral, surf, treasure | [20 presets](public/presets/ocean-20-presets.zip) |
| Animals | Cats, foxes, rabbits, birds, butterflies, elephants, fireflies | [20 presets](public/presets/animals-20-presets.zip) |
| Retro arcade | Aliens, ships, gems, ghosts, bouncing balls, falling blocks | [20 presets](public/presets/arcade-20-presets.zip) |
| Abstract | Plasma, helixes, diamonds, rain, ripples, woven ribbons | [20 presets](public/presets/abstract-20-presets.zip) |

[All 200 presets](public/presets/atmos-200-presets.zip) · [New 140 only](public/presets/new-140-presets.zip)

![Chengdu and Shanghai pixel scenes](public/presets/china-preview-1.gif)

The BTS pack is **unofficial original fan art**, inspired by the ARIRANG tour and Malaysia. It contains no concert footage, photographs, audio or copied album artwork. [Live Nation Malaysia's event guide](https://www.livenation.my/bts2026-kl-eventguide) lists the Kuala Lumpur concerts on 12–13 December 2026. All scenes are strongly stylized for five rows; landmarks, flags and figures cannot reproduce fine details at this resolution. The new packs avoid scrolling text; some legacy presets include lettering. The large `*-preview-*.gif` contact sheets are for browsing, not for keyboard import.

## Optional keyboard upload

Connect the ATMOS 87 by USB cable and close AETHER. **Connect keyboard** requests browser permission and reads model information and the frame limit. **Upload to Pixel Grid** is a separate, explicit action that replaces the user animation. Do not disconnect during upload.

One earlier upload was confirmed working by an ATMOS 87 owner. **The 140 new presets have been verified in software, not uploaded to hardware.** Animation read-back/backup is not implemented. Firmware flashing and TFT menu translation are not provided. This is an independent project, not an official VOICSKY product.

## Development and verification

```sh
node --test tests/*.test.mjs
```

Tests cover RGB encoding, packet boundaries, timing, project validation, mocked HID acknowledgements/timeouts, all 200 presets and four-language completeness. No connected device is used by tests. See [validation notes](docs/VALIDATION.md) and [protocol notes](docs/PROTOCOL.md).

Optional asset regeneration requires Python 3.12+ and Pillow:

```sh
python -m pip install -r requirements-presets.txt
python scripts/generate_presets.py
python scripts/generate_malaysia40.py
python scripts/generate_expansion140.py
```

Run all three generators in this order to rebuild the complete library. The expansion generator decodes every saved GIF and checks exact RGB frames, timing, animation uniqueness and motion. Each pack includes GIF, JSON and PNG files. Generated validation metrics go to ignored `test-results/`.

Create a release archive from tracked files with `python scripts/package_release.py`. The archive excludes firmware research, device captures and personal files.
