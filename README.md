# ATMOS Pixel Studio

**Turn GIFs into animations for the VOICSKY ATMOS 87's 51 × 5 RGB Pixel Grid.** A local editor with frame painting, GIF timing conversion, previews and **240 ready-made animated presets**.

**English · Русский · Bahasa Melayu · 中文** — switch languages in the header. English is the default; your choice is saved in this browser. [Инструкция на русском](docs/README.ru.md).

![Original BTS concert-inspired pixel scenes](public/presets/bts-preview-1.gif)

## Run locally in a minute

1. Install [Node.js 22 or newer](https://nodejs.org/en/download).
2. Download **atmos-pixel-studio-v0.2.1.zip** from the [latest release](https://github.com/zevsariy/atmos-pixel-studio/releases/latest).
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

## 240 animations

Version 0.2.1 adds **40 fan animations**: 10 BTS tour-logo animations, 10 BT21 character scenes, 10 SUGA / Agust D / SHOOKY scenes and 10 animated nameplates using SUGA, AGUST D, YOONGI and MIN YOONGI. All four collections have their own category filters.

| New collection | Download |
| --- | --- |
| BTS tour logo | [10 presets](public/presets/bts-logo-10-presets.zip) |
| BT21 characters | [10 presets](public/presets/bt21-10-presets.zip) |
| SUGA / Agust D / SHOOKY | [10 presets](public/presets/suga-10-presets.zip) |
| Animated SUGA names | [10 presets](public/presets/suga-names-10-presets.zip) |

[Logo + BT21 + SUGA bundle: 30 presets](public/presets/bts-fandom-30-presets.zip) · [Collection details and animated galleries](docs/FANDOM-PACKS.md)

![Animated SUGA names](public/presets/suga-names-preview.gif)

The original 60 presets remain included. Version 0.2.0 added **140 original, text-free animations**, 20 in each category:

| Pack | Visual themes | Download |
| --- | --- | --- |
| BTS / ARIRANG fan art | Lightstick waves, seven performers, lasers, purple stadium lights, KL towers, confetti | [20 presets](public/presets/bts-20-presets.zip) |
| China: Chengdu & Shanghai | Pandas, bamboo, tea, Sichuan masks, skyline, maglev, Huangpu boats | [20 presets](public/presets/china-20-presets.zip) |
| Space | Rockets, planets, satellites, meteors, aurora, starships | [20 presets](public/presets/space-20-presets.zip) |
| Ocean | Fish, whales, jellyfish, turtles, coral, surf, treasure | [20 presets](public/presets/ocean-20-presets.zip) |
| Animals | Cats, foxes, rabbits, birds, butterflies, elephants, fireflies | [20 presets](public/presets/animals-20-presets.zip) |
| Retro arcade | Aliens, ships, gems, ghosts, bouncing balls, falling blocks | [20 presets](public/presets/arcade-20-presets.zip) |
| Abstract | Plasma, helixes, diamonds, rain, ripples, woven ribbons | [20 presets](public/presets/abstract-20-presets.zip) |

[All 240 presets](public/presets/atmos-240-presets.zip) · [New 140 only](public/presets/new-140-presets.zip)

![Chengdu and Shanghai pixel scenes](public/presets/china-preview-1.gif)

The BTS, BT21 and SUGA collections are **unofficial pixel fan art**. The tour-logo pack adapts the three-symbol reference supplied for this project; existing logo and character designs belong to their respective owners. Portraits are symbolic five-row interpretations, not photographic likenesses. There is no concert footage, music or photography in the packs. Some collections intentionally use animated names or other lettering. Fine landmark, flag and character details are simplified for this resolution. Large `*-preview*.gif` contact sheets are galleries, not keyboard-import files.

Character reference: [official BT21](https://bt21.com/character?mode=characters). SUGA / Agust D reference: [BIGHIT MUSIC — D-DAY](https://ibighit.com/legacy/suga/d-day-en.html).

## Optional keyboard upload

Connect the ATMOS 87 by USB cable and close AETHER. **Connect keyboard** requests browser permission and reads model information and the frame limit. **Upload to Pixel Grid** is a separate, explicit action that replaces the user animation. Do not disconnect during upload.

One earlier upload was confirmed working by an ATMOS 87 owner. **The 40 presets added in v0.2.1 have been verified in software, not uploaded to hardware.** Animation read-back/backup is not implemented. Firmware flashing and TFT menu translation are not provided. This is an independent project, not an official VOICSKY product.

## Development and verification

```sh
node --test tests/*.test.mjs
```

Tests cover RGB encoding, packet boundaries, timing, project validation, mocked HID acknowledgements/timeouts, all 240 presets and four-language completeness. No connected device is used by tests. See [validation notes](docs/VALIDATION.md) and [protocol notes](docs/PROTOCOL.md).

Optional asset regeneration requires Python 3.12+ and Pillow:

```sh
python -m pip install -r requirements-presets.txt
python scripts/generate_presets.py
python scripts/generate_malaysia40.py
python scripts/generate_expansion140.py
python scripts/generate_bts_fandom30.py
python scripts/generate_suga_names10.py
```

Run all five generators in this order to rebuild the complete library. The expansion and fan-pack generators decode every saved GIF and checks exact RGB frames, timing, animation uniqueness and motion. Each pack includes GIF, JSON and PNG files. Generated validation metrics go to ignored `test-results/`.

Create a release archive from tracked files with `python scripts/package_release.py`. The archive excludes firmware research, device captures and personal files.
