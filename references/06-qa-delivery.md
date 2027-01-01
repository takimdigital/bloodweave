# 06 · QA and delivery

A film is finished when every gate says so and a person has looked. This reference lists the
gates in order, what each one reads and writes, and how the media kit is built.

## 1. The gate ladder

| # | Gate | Command (from `bloodweave/`) | Pass condition |
|---|---|---|---|
| 1 | Plan | `./tools/bloodweave check <slug>` | `PASS filmcheck ... 0 findings` |
| 2 | Verifier | `./tools/bloodweave verify <slug>` | `CLEAN (N frames, 0 findings)` |
| 3 | Stills | `./tools/bloodweave stills <slug> f108,f258` | a person approves the look |
| 4 | Render | `./tools/bloodweave render <slug>` | exit 0, expected frame count and size |
| 5 | Audio | `./tools/bloodweave voice <slug>` (narration, when planned), `./tools/bloodweave audio <slug>`, then `./tools/bloodweave qa <slug>` | `passed: true`, all 11 checks true |
| 6 | Video QA | `./tools/bloodweave qa <slug>` → `out/qa-video.json` | `passed: true`, no flash violations |
| 7 | QA (sync, cues) | `./tools/bloodweave qa <slug>` → `out/qa-sync.json`, `out/qa-cues.json` | cues within ±150 ms; `--sync` reported as it is |
| 8 | Eyes | view stills / contact sheet / preview | no visible defect |

The launcher syncs the film into the engine first (`src/examples/studies/<name>/main.blood`) so the
engine always builds the current source. `./tools/bloodweave qa <slug>` runs four passes and writes
`out/qa-video.json`, `out/qa-audio.json`, `out/qa-sync.json` (cut detector) and `out/qa-cues.json`
(cut times taken from `film.json` via `filmcheck --cuts`). When the plan declares `holds[]`, the
launcher reads them with `filmcheck --holds` and passes each range as `--hold FROM..TO` to the
three picture passes. Its summary prints the video warning count, e.g.
`video: "passed":true warnings=20`, and one `holds:` line when holds were passed.

When the plan has `audio.voice` and `films/<slug>/voice/voice.wav` exists, the launcher exports
`BLOODWEAVE_VOICE` so `verify`, `audio`, `render` and `raw` include the narration;
`./tools/bloodweave voice <slug>` builds that file (reference 05, §7). `stills` never uses it.

## 2. Plan gate (`filmcheck`)

Covered in reference 01. Results: The Quiet Interval — 4 shots, 2 scenes, 3 cuts, 209 checks, 0
findings; Amber, at Rest — 2 shots, 2 scenes, 1 cut, 133 checks, 0 findings (`--cuts` prints
`2.0`); One Clock — 24 shots, 12 scenes, 23 cuts, 2221 checks, 0 findings, 4 holds, 24 voice
lines (`--holds` prints `25.0..30.0,45.0..50.0,87.6..90.0,115.6..120.0`). The checker's 16 tests
run in the Blood VM: `cd tools/filmcheck && blood test --engine vm`.

## 3. Verifier gate

`./scripts/bloodshot verify <film>` builds the film if needed and runs the CPU verifier across
every frame. On the demo: build a few seconds the first time, then

```
CLEAN (600 frames, 0 findings, 72 ms)
```

`--json` returns `clean`, `frames`, `elapsed_ms`, `max_shutter_step_px`, `max_frame_step_px`,
`audit` (text and budget counters) and `findings` by family:

- **motion**: `pop-in` (a node appears mid-shot at visible size), `jiggle` (stop-start velocity),
  oscillation. Cuts declared in `Scene.cuts` reset the motion window.
- **type**: `word_collisions`, `clip`, `overflow`, `overlap`, `contrast`, `text_jitter`, missing
  fonts, tiny type (`min_font_pt`).
- **budget**: `gpu_cap`, `dropped`; audit reports `peak_tris`, `peak_quads`, `peak_strokes`,
  `peak_shader_rects` (demo: 0 / 25 / 0 / 0).
- **pad**, **zero**, **blur_strobe**, **blur_snap**, **osc**, **audio**.

The first demo run had 11 findings (1 pop-in, 10 jiggle). Both causes and fixes are in
[`TREATMENT.md`](../films/the-quiet-interval/TREATMENT.md). Reach CLEAN before rendering.

3D film (Amber, at Rest): build once, then `CLEAN (120 frames, 0 findings, 22 ms)` (re-runs print
21 ms); `--lint --json --from f0 --to f30` clean in 21 ms. The 3D film reported 0 findings, 0 warnings and 0 in every
defect family on its first build. Its `audit` counters read `min_font_pt: 12.0` and
`peak_tris: 0`, `peak_quads: 0`, `peak_strokes: 0`, `peak_shader_rects: 0`, with
`max_shutter_step_px: 0.0` and `max_frame_step_px: 0.0`: the verifier audits the text overlay and
timeline, **not** the 3D plate. Plate quality and in-path motion rest on stills, 1:1 crops and
video QA.

One Clock (2D, 120 s, 3600 frames): `CLEAN (3600 frames, 0 findings)` with 0 warnings in 668 ms
(`bloodweave verify one-clock --json > verify.json`, which also runs audio QA: `audio_qa` passed at
−19.00 LUFS with the narration mixed in; the render's own re-check printed 696 ms).
`max_shutter_step_px` 4.64, `max_frame_step_px` 74.22 (the declared cut jumps), `peak_quads` 69
of 4096, `min_font_pt` 12.0, `max_pad_asymmetry_pt` 133.62. The verifier audits all 3600 frames of
a 2D film and builds the soundtrack before checking it; the 668 ms shows CPU verification is not
the bottleneck at length. `verify` includes the narration only when the launcher exports
`BLOODWEAVE_VOICE` (it does when `films/one-clock/voice/voice.wav` exists).

`./scripts/bloodshot verify <film> --json`, `./scripts/bloodshot inspect <film> f34` (layout JSON),
`./scripts/bloodshot scout <film>` and `./target/<film> --lint --json` are the upstream inspection
tools for digging into a finding.

## 4. Stills review

```sh
./tools/bloodweave stills the-quiet-interval f108,f258,f336,f464,f540
# -> films/the-quiet-interval/out/stills/f108.png ... at 1920x1080
./tools/bloodweave stills the-quiet-interval f108 --size 960x540 --scale 1   # 1x review stills
```

- Pick the plan's `hero_s` frames plus the first and last frame of each shot when in doubt. The
  2D review used frames 108, 258, 336, 464 and 540 (plus f54 for the contact sheet).
- Check: display text matches the plan's `text` lines; centred lines sit centred; margins hold
  (96 pt left/right); muted text is readable on ink; the palette matches the treatment; the
  composition has one focus per shot.
- 3D film review: five 960 × 540 1× stills during look development (f15, f52, f79, f105 and
  earlier drafts), then six master frames (f30, f52, f60, f75, f99, f119) and 1:1 crops of f30 and
  f90. For 3D, check label contrast on the **real** plate (the contrast audit measures the type
  against the declared `plate_ground_full` colour, not the rendered pixels), give large type air
  above the subject, and inspect 1:1 crops for path-tracing speckle before the full render.
- The engine can also render beat and midpoint stills:
  `./tools/bloodweave beats the-quiet-interval` (uses `scripts/bloodshot beats`).

## 5. Render

```sh
./tools/bloodweave render the-quiet-interval                            # out/final.mp4, --preset print
./tools/bloodweave render the-quiet-interval out/watch.mp4 --from f0 --to f60   # 1 s speed test
```

- `--preset print` keeps the authored canvas and shutter and encodes high-quality H.264 for dark
  gradients. 2D master: 600 frames, 1920×1080 @ 60 fps, 8 shutter taps, Hann 180°, dedup 0/600,
  **51.3 s** (~11.6 fps), 20,297,624 bytes, 16.2 Mb/s, H.264 + AAC 48 kHz stereo, 10.000 s. A
  60-frame range rendered in 4.6 s (~12.9 fps).
- 3D master (`render amber-at-rest`): 120 frames, 1920×1080 @ 30 fps, **104.6 s** (~1.1 fps),
  dedup 0/120, `blur auto/hann 180deg (subframes 120, avg 1.0x)` — one trace per frame with
  in-path blur, 3,475,654 bytes, ~7.0 Mb/s, H.264 + AAC 48 kHz stereo, 4.000 s. Trace settings in
  the film: spp 32, bounces 3, denoise passes 3, 4 meshes, 2 area lights. An earlier run at
  spp 16 / denoise 2 took 59.0 s (~2.0 fps) but showed mild speckle in 1:1 crops. Render time
  scales with samples per pixel, not with shutter taps.
- One Clock master (2D long form, `render one-clock`): 3600 frames, 1920×1080 @ 30 fps, 8 shutter
  taps, Hann 180°, dedup 0/3600, **320.1 s** (5 min 20 s, ~11.2 fps), 345,658,724 bytes,
  23.0 Mb/s (video 22.8 Mb/s, AAC audio 255 kb/s), H.264 + AAC 48 kHz stereo, 120.000 s. The
  master decodes to 5,760,000 audio frames; decoded PCM matches `out/audio.wav` (correlation
  1.0000 in speech). A 90-frame range [600..690) took 8.3 s (~10.8 fps); a 30-frame range 3.6 s.
  Two 30-frame renders of [600..630) decoded to the same frame MD5 (`b07d3cbe…`) and the same size
  (2,909,475 bytes).
- `--from fA --to fB` end is exclusive. Ranges are the fastest way to check motion and audio on a
  section before the full render.
- Upstream modes not used here: `--draft` (960×540, 30 fps, 1 tap, no audio) and `--previs`
  (12 fps) for fast layout passes. Check `render --help` on your engine commit for exact flags.

## 6. Video QA

```sh
./scripts/bloodshot qa --video out/final.mp4 --json > out/qa-video.json
```

The report has `passed` at the top and a `picture` object. Fields on the demo:

| Field | Demo value | Meaning |
|---|---|---|
| `passed` | true | all picture gates pass |
| `width`, `height`, `fps`, `frames` | 1920, 1080, 60.0, 600 | decoded geometry |
| `wcag_window` | 639 × 360 | analysis window for local flashes |
| `peak_general_flashes_per_s` | 1 | peak general flashes in any sliding second (aim ≤ 2, never > 3) |
| `peak_red_flashes_per_s` | 0 | saturated-red flashes |
| `flash_violations`, `flash_warnings` | 0, 0 | WCAG 2.3.1 failures and near misses |
| `flash_area_limit`, `peak_flash_area_frac` | 0.25, 0.0000 | large-area flash guard |
| `black_head_frames`, `black_tail_frames` | 0, 0 | black frames at head/tail of the film |
| `low_luma_spans` | [] | sustained dark passages |
| `frozen_spans` | 4 spans | held layouts with tiny motion (warnings, not failures) |
| `warning_count` | 4 | number of warnings |

Demo frozen spans: frames 0–149 (max MAD 0.00017), 160–299 (0.00048), 303–449 (0.00048),
453–599 (0.00046). Why: the typographic layouts hold still between cuts and only the pulse moves,
which is a small part of the frame. The film still passes. If a frozen warning is not intended, add
slow motion or shorten the hold.

3D film values: `passed: true`, 1920 × 1080, 30.0 fps, 120 frames, peak general flashes 2/s, red
1/s, violations 0, warnings 0, black head/tail 0, `warning_count: 1` with one frozen span on
frames 89–119 (31 frames, max MAD 0.00046) — the landing at 3.0 s and the rest hold to the end.
That hold is the point of the film; the gate passes.

**Long film (One Clock, 3600 frames):** with the plan's 4 holds passed as `--hold`,
`passed: true`, peak general flashes 1/s, red 0, violations 0, flash warnings 0, black head/tail
0, `low_luma_spans: []`, `warning_count: 20`, 20 frozen spans covering 2708 frames. Without the
holds the same film reported 23 spans covering 3226 frames: 20 whole shots plus parts of shots 5,
13 and 24 (shot 3 had none). What freeze QA measures: a span is frozen when the
cell-averaged linear-RGB MAD between consecutive frames is ≤ 0.0005 for ≥ 30 frames. On a quiet
1080p typographic shot the moving element (a dot, a 2 px playhead, a 22 px tile) changes too few
cells to lift MAD above the floor, so a shot that visibly moves still counts as frozen. This is
advisory: `passed` stays true, `warnings` does not fail, and `--strict-health` would turn black
head/tail, crushed low-luma and frozen spans into failures.

- **`--hold FROM..TO`** (seconds, repeatable; `27s..30s` also works) exempts every frame in
  `[FROM, TO)` from freeze spans and splits spans at hold edges. Holds come from the plan's
  `holds[]` (see reference 07); `bloodweave qa` passes them. Use holds only for ranges that are
  truly still (still panels, rest holds); do not mark moving shots to quiet the metric.
- To reduce warnings in honest moving shots, move more area (a full-width layer drift, a filling
  bar) or shorten the hold.

## 7. Audio QA and cue sync

Covered in reference 05. Demo:

- `qa --audio out/audio.wav --json` → `passed: true`, integrated −19.14 LUFS, true peak −2.10 dBTP,
  LRA 2.85 LU, clicks 0, clipped 0, edges quiet, 11/11 checks true.
- `./tools/bloodweave qa the-quiet-interval` derives the cues `2.5,5.0,7.5` from the plan and
  runs `qa --video out/final.mp4 --audio out/audio.wav --cues "2.5,5.0,7.5" --json` →
  `passed: true`, 3/3 cues matched, delta 1.0 ms, frames 150 / 300 / 450.
- `qa --video out/final.mp4 --sync out/audio.wav --json` → `passed: true` but `cuts: 0`,
  `matched: 0`: the cut detector found no hard picture cut. Say so; do not present it as sync proof.

3D film (Amber, at Rest):

- `qa --audio out/audio.wav --json` → `passed: true`, integrated −19.03 LUFS, true peak −2.10 dBTP,
  LRA 0.01 LU, RMS −22.41 dBFS, clicks 0, clipped 0, edges quiet, 11/11 checks true.
- `./tools/bloodweave qa amber-at-rest` derives the cue `2.0` from the plan → `passed: true`, 1/1
  cue matched, delta 1.0 ms, video frame 60 (luma delta 0.0499), audio onset 2.001 s.
- `qa --video out/final.mp4 --sync out/audio.wav --json` → `passed: true`, `cuts: 1`,
  `matched: 1`, median offset −1.00 ms (worst frame 60, cut 2.0000 s, onset 2.0010 s). The 3D
  film has a bright-frame cut the detector can see; its `qa-sync.json` is tracked.

One Clock (2D long form, 3600 frames, 285 cues, 24 narration lines):

- `qa --audio out/audio.wav --json` → `passed: true`, integrated −19.00 LUFS, max momentary
  −12.71 LUFS, true peak −2.10 dBTP, LRA 3.73 LU, RMS −22.48 dBFS, crest 20.38 dB, stereo
  correlation 0.9888, sub/side −71.35 dB, clicks 0, clipped 0, edges −90.25 / −89.88 dBFS, 11/11
  checks true. `bloodweave audio` (decode `voice/voice.wav`, mix, master, write) took 1.0 s; the
  WAV is 5,760,000 frames (23,040,044 bytes). The same score before narration measured −19.09
  LUFS, max momentary −11.68 LUFS, LRA 3.29 LU, RMS −22.26 dBFS, crest 20.16 dB, correlation
  0.9208, edges −90.55 / −89.96 dBFS. QA's 11 checks do not measure voice/score balance or
  masking; the balance measurements are in reference 05, §7.
- `./tools/bloodweave qa one-clock` → `qa-cues.json`: `passed: true`, 23/23 cues matched in
  ±150 ms. 20 cues report `delta_ms: 1.0` at the exact cut frame, cues `55.0` and `65.0` report
  `0.0`; cue `20.0` reports
  `video_frame: 601`, `video_ms: 20033.3`, `audio_ms: 20001.0`, `delta_ms: -32.33`. Cause: `--cues`
  does not take the frame at the cue time; for each cue it scans the ±150 ms window and picks the
  frame `fi` with the **largest** `|luma[fi] − luma[fi−1]|`. At 20.0 s the cut's luma step is soft
  and the next frame's step was larger, so the report paired the audio onset with frame 601. The
  audio is 1 ms late, not 32 ms. Always read `audio_ms` beside `delta_ms`, and expect up to one
  frame (33.3 ms at 30 fps) of apparent offset on soft cuts.
- `qa --video out/final.mp4 --sync out/audio.wav --json` → `passed: true`, `cuts: 0`,
  `matched: 0`. None of the 23 ink-to-ink cuts reaches the detector's luma-step floor. Keep the
  JSON, report `cuts: 0`, and do not present it as sync proof.
- QA wall time for the four passes on 3600 frames: 81 s.

## 8. Media kit

Tracked in `docs/media/<slug>/` (the master itself stays out of git):

| File | How it was made (demo) |
|---|---|
| `poster.jpg` | 1920×1080 JPEG (q 2) of the title-card hero frame f540, decoded from the master |
| `contact-sheet.jpg` | six master frames (f54, f108, f258, f336, f464, f540) tiled 3×2 at 640×360 each |
| `stills/f*.jpg` | the six frames at full size |
| `preview-720p.mp4` | FFmpeg transcode of the master: scale 1280×720 Lanczos, libx264 CRF 17 slow, AAC 160k, faststart → 1.23 MB |
| `verify.json` | `./scripts/bloodshot verify <film> --json` |
| `qa-video.json` | `./scripts/bloodshot qa --video out/final.mp4 --json` |
| `qa-audio.json` | `./scripts/bloodshot qa --audio out/audio.wav --json` |
| `qa-cues.json` | `./tools/bloodweave qa <slug>` (runs `qa --video … --audio … --cues "2.5,5.0,7.5" --json` with cut times from `film.json`) |

3D film media kit (`docs/media/amber-at-rest/`): `poster.jpg` 1920 × 1080 (q 3) of f99; contact
sheet six master frames (f30, f52, f60, f75, f99, f119) tiled 3×2 at 640 × 360; the same six
stills at 1920 × 1080; `preview-720p.mp4` 1280 × 720, libx264 CRF 17, AAC 160k → 653,371 bytes;
`verify.json`; `qa-video.json`; `qa-audio.json`; `qa-sync.json` (1 cut matched, −1.00 ms);
`qa-cues.json` (1/1, 1.0 ms).

Long film media kit (`docs/media/one-clock/`): `poster.jpg` 1920 × 1080 of the end card f3540;
`contact-sheet.jpg` 24 hero frames decoded from the master, tiled 4×6 at 480 × 270 (1920 × 1620);
12 stills at 1920 × 1080 (one per scene); `preview-720p.mp4` 1280 × 720, libx264 preset slow
**CRF 20**, AAC 128k → 6,099,862 bytes, rebuilt from the narrated master (the tick-only cut at
CRF 20 gave 6,097,816 bytes; CRF 17 gave 18.8 MB; CRF 22 gave 3.6 MB); `verify.json` (includes
`audio_qa` at −19.00 LUFS); `qa-video.json`; `qa-audio.json`; `qa-sync.json` (0 cuts);
`qa-cues.json` (23/23; 20 at 1.0 ms, 2 at 0.0 ms, 1 at −32.33 ms).

Keep `films/<slug>/out/` in `.gitignore` (masters, WAV, QA working files, test ranges).

## 9. Windows notes (Git Bash)

What worked on this machine (Windows 10 x64, Git Bash, LLVM 22.1.0, RTX 3070):

1. **Clang is required.** Bloodshot's setup and builds need `clang.exe`. Install LLVM, put its
   `bin` on `PATH` or set `BLOOD_CC` to the full path of `clang.exe`, then run setup.
2. **`mkdir -m` shim.** MSYS `mkdir -m` fails on some NTFS mounts, which breaks upstream scripts.
   `tools/win/mkdir` drops `-m` flags; `tools/bloodweave` and `tools/setup.sh` put it first on
   `PATH` on Windows.
3. **`target/win/env.sh`.** Bloodshot's Windows setup writes this file with `PATH`, `BLOOD_BIN`,
   `BLOOD_STD_STORE`, `BLOOD_CC`, `INCLUDE`, `LIB`, `WGPU_HOME` and `BLOODSHOT_NATIVE_ROOT`. The
   launcher sources it automatically. By hand: `cd "$BLOODSHOT_DIR" && source target/win/env.sh`.
4. **Short engine path.** Use a path without spaces (for example `D:/bw_deps/bloodshot`).
5. **Sizes.** After setup: toolchain ~210 MB, `target/` ~0.8 GB. Keep the checkout on a drive with
   room for renders.

## 10. Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| `Bloodshot engine not found at …` | `BLOODSHOT_DIR` unset or wrong | `export BLOODSHOT_DIR=/path/to/bloodshot` or edit `~/.bloodweave/bloodshot` |
| `Blood compiler not found` | No `blood` on `PATH`, no engine toolchain | Run setup first; or set `BLOOD_BIN` |
| `filmcheck build failed` | Clang missing or `BLOOD_CC` wrong | Install LLVM, put `clang` on `PATH` or set `BLOOD_CC` |
| `motion[pop-in]` in verify | Node first appears after the cut frame | Draw it from the cut frame with a visible seed, or fade from alpha 0 |
| `motion[jiggle]` in verify | Stop-start glides or sharp resets | Use constant-speed glides; make decorative pulses static or smooth |
| Audio QA `sof_chop` / `eof_chop` false | Sound in the first/last 20 ms | Move the first cue to beat 1 or later; end before the last 20 ms |
| `qa --cues requires both picture and audio` | Only one input given | Pass `--video FILE --audio FILE.wav --cues "…"` |
| `qa --sync` shows `cuts: 0` | No hard cut detected (typical for dark typographic cuts) | Measure with `--cues`; keep the `--sync` result as reported |
| Frozen warnings in most shots of a quiet 2D film | Small moving areas stay under the 0.0005 MAD floor | Declare truly still ranges in `holds[]`; accept the rest as advisory, or move more area |
| `--cues` shows `video_frame` one frame after the cue and `delta_ms` ≈ −33 ms | Soft cut: QA picked the frame with the strongest luma step in ±150 ms | Check `audio_ms`; no fix needed if the onset is on the cue |
| 720p preview is 15–20 MB | Template CRF 17 does not fit a long type-and-grain film | Use CRF 20 slow (half the size) or CRF 22; keep 720p |
| `--stills` fails with missing font | Font not on this host | Upstream uses system fonts; check `references/engine.md` in the checkout |
| `tools/voice.py` stops after 6 attempts on HTTP 429 | FreeLLMAPI rate limit (Google keys) | Wait a minute and rerun: cached lines are kept; `--no-tts` rebuilds `voice.wav` from cached lines only |
| `voice.py`: a line does not fit even at 1.30× | Text too long for its window | Shorten the text (fewer commas, one colon) and rerun; `voice.fit` catches most cases at plan time |
| With narration, ticks are nearly inaudible after mastering | Voice mixed at 0 dB; `master_clean` rescales the whole mix to −19 LUFS | Set the film's `VOICE_GAIN_DB` (and plan `audio.voice.gain_db`) negative (One Clock: −15.0) and compare gaps against a tick-only build (reference 05, §7) |
| Render fails on a fresh checkout | Engine not set up or no GPU host | Run `./tools/setup.sh`; check `./scripts/bloodshot probe --json` |

## 11. Delivery checklist

- [ ] Plan PASS, verifier CLEAN, 0 findings
- [ ] Stills reviewed; contact sheet built from the final master
- [ ] Master rendered with `--preset print`; frame count, duration and size recorded
- [ ] `qa-video.json`, `qa-audio.json`, `qa-cues.json` saved; all `passed: true`
- [ ] Intentional still ranges listed in `film.json` `holds[]`; remaining warnings (for example
      frozen spans) explained in the treatment
- [ ] What was not checked is written down (no human playback; narration not heard; cut detector limits)
- [ ] Media kit copied to `docs/media/<slug>/`; master excluded from git
- [ ] README and TREATMENT numbers match the saved JSON
