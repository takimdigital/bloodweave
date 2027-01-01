# Credits

BloodWeave is a director workflow for films written in Blood and rendered by Bloodshot. It stands
on two upstream projects and on the earlier CineWeave skill. All three are MIT licensed.

| Project | Author | Licence | What BloodWeave uses |
|---|---|---|---|
| [Blood](https://github.com/anomalyco/blood) | Anomaly | MIT | The language, compiler, standard library, and the `audio` package (`audio.sfx.Track`, mastering, WAV output). Tested with Blood 0.0.29. |
| [Bloodshot](https://github.com/anomalyco/bloodshot) (`dev`) | Anomaly | MIT | The film model (`Scene<T>`, `Painter`, `Sample`, `Stage`), the 2D UI and cinema-grade stack, the 3D path tracer, the audio direction tools, the CPU verifier, the renderer, the image tools, and QA (`verify`, `render`, `qa`, `beats`, `stills`, `sheet`). Researched at commit `cecea40969d42a315b28e7c5cb88c9ad75d879b6`. |
| [CineWeave](https://github.com/takimdigital/cineweave) | takimdigital | MIT | The director workflow, the plan-first `film.json` idea, the read-hold rule, the QA-first delivery mindset, and the documentation style. CineWeave renders with Three.js and Canvas2D; BloodWeave replaces that stack with Blood and Bloodshot. |

## Narration voice

**One Clock** carries 24 narration lines (about 87 s) generated as text-to-speech by
`tools/voice.py` through the owner's local FreeLLMAPI gateway (`POST /v1/audio/speech`, routed by
the gateway to a Google speech service, the gateway's default voice). The raw WAV lines
(`voice/line_01.wav` … `voice/line_24.wav`) and `voice/voice_meta.json` are stored under
`films/one-clock/voice/`; the film mixes the assembled track under its own tick score. No other
film uses generated voice.

## What is original to BloodWeave

- The `film.json` plan contract and its validator, `tools/filmcheck`, written in Blood with `std.json`.
- The `tools/bloodweave` launcher that syncs a film into a Bloodshot checkout and drives the engine commands.
- The demo film **The Quiet Interval** (`films/the-quiet-interval/main.blood`, `film.json`, `TREATMENT.md`).
- The 3D demo film **Amber, at Rest** (`films/amber-at-rest/main.blood`, `film.json`, `TREATMENT.md`).
- The narration flow of **One Clock**: `audio.voice` in the plan, `tools/voice.py`, and the
  `Track.mix_buffer` mix in `films/one-clock/main.blood`.
- The reference documents in `references/`.

BloodWeave does not vendor Blood or Bloodshot source. `tools/setup.sh` clones Bloodshot from its
public repository. Bloodshot itself fetches the Blood compiler and its toolchain during
`./scripts/bloodshot setup`.

## Third-party names

Blood, Bloodshot, CineWeave and all product names belong to their owners. They are used here only
to name the tools this skill builds on.
