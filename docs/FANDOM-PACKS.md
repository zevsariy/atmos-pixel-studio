# BTS logo, BT21 and SUGA add-on

30 additional GIF animations for the 51 × 5 RGB display. Each has 48 frames at 80 ms, looping for 3.84 seconds. Together with the 10 animated nameplates below, these collections are included in v0.2.1 and bring the complete library to 240 presets.

| Collection | Contents | Download |
| --- | --- | --- |
| BTS tour logo | 10 variations of the three red symbols in the user-supplied reference: wave, parade, white stage, spotlight, assembly, glitch, pulse, lightsticks, sparks, curtain | [10 GIFs and projects](../public/presets/bts-logo-10-presets.zip) |
| BT21 | KOYA, RJ, SHOOKY, MANG, CHIMMY, TATA, COOKY, VAN, friends parade and heart relay | [10 GIFs and projects](../public/presets/bt21-10-presets.zip) |
| SUGA / Agust D | Symbolic portraits, microphone performance, piano, SHOOKY cookies and duo scenes | [10 GIFs and projects](../public/presets/suga-10-presets.zip) |

[All 30 new animations](../public/presets/bts-fandom-30-presets.zip) · [Complete library of 230](../public/presets/atmos-230-presets.zip)

These are unofficial pixel interpretations of existing logos and characters. At five pixels high, portraits are symbolic rather than photographic likenesses. No music, photographs or concert footage is included. Names and categories are available in English, Russian, Malay and Simplified Chinese.

![Tour logo overview](../public/presets/bts-logo-preview.gif)
![BT21 overview](../public/presets/bt21-preview.gif)
![SUGA overview](../public/presets/suga-preview.gif)

The overview GIFs above are enlarged galleries. Import individual 51 × 5 GIFs, or open their JSON projects for exact RGB data. Previewing is local. No keyboard write was performed for this add-on.

Validation: all 30 GIFs decode to exactly the corresponding RGB project frames and timing, have distinct sequence hashes, and have at least 12 distinct frames. Mean changed pixels across 480 ms range from 35.0 to 135.7 out of 255. All 230 projects pass the animation encoder tests. These are software checks, not a physical display test.

Regenerate after the three base-library generators with `python scripts/generate_bts_fandom30.py`. Rerunning the base generators restores their 200 presets; rerun the add-on generator afterwards to restore all 230.

Character reference: [official BT21 characters](https://bt21.com/character?mode=characters). SUGA / Agust D reference: [BIGHIT MUSIC — D-DAY](https://ibighit.com/legacy/suga/d-day-en.html). Tour emblem reference: the image supplied by the user in this chat.

## Animated SUGA nameplates

An additional 10 name animations use **SUGA, AGUST D, YOONGI and MIN YOONGI**: neon sweeps, stage flames, hearts, a scrolling full name, SHOOKY pairings, a mint equalizer, and alternating stage names. The v0.2.1 library contains **240** presets.

[Download the 10 nameplates](../public/presets/suga-names-10-presets.zip) · [Animated overview](../public/presets/suga-names-preview.gif) · [All 240 presets](../public/presets/atmos-240-presets.zip)

Regenerate these last with `python scripts/generate_suga_names10.py`, after the fandom add-on. All ten saved GIFs were decoded and compared to their JSON frames and timing. All 240 projects pass the encoder tests. No keyboard write was performed.
