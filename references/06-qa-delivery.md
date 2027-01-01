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
| 5 | Audio | `./tools/bloodweave audio <slug>` then `./tools/bloodweave qa <slug>` | `passed: true`, all 11 checks true |
| 6 | Video QA | `./tools/bloodweave qa <slug>` → `out/qa-video.json` | `passed: true`, no flash violations |
| 7 | QA (sync, cues) | `./tools/bloodweave qa <slug>` → `out/qa-sync.json`, `out/qa-cues.json` | cues within ±150 ms |
| 8 | Eyes | view stills / contact sheet / preview | no visible defect |

The launcher syncs the film into the engine first (`src/examples/studies/<name>/main.blood`) so the
engine always builds the current source. `./tools/bloodweave qa <slug>` runs four passes and writes
`out/qa-video.json`, `out/qa-audio.json`, `out/qa-sync.json` (cut detector) and `out/qa-cues.json`
(cut times taken from `film.json` via `filmcheck --cuts`).

## 2. Plan gate (`filmcheck`)

Covered in reference 01. Demo result: 4 shots, 2 scenes, 3 cuts, 209 checks, 0 findings. The
checker's 9 tests run in the Blood VM: `cd tools/filmcheck && blood test --engine vm`.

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
  demo review used frames 108, 258, 336, 464 and 540 (plus f54 for the contact sheet).
- Check: display text matches the plan's `text` lines; centred lines sit centred; margins hold
  (96 pt left/right); muted text is readable on ink; the palette matches the treatment; the
  composition has one focus per shot.
- The engine can also render beat and midpoint stills:
  `./tools/bloodweave beats the-quiet-interval` (uses `scripts/bloodshot beats`).

## 5. Render

```sh
./tools/bloodweave render the-quiet-interval                            # out/final.mp4, --preset print
./tools/bloodweave render the-quiet-interval out/watch.mp4 --from f0 --to f60   # 1 s speed test
```

- `--preset print` keeps the authored canvas and shutter and encodes high-quality H.264 for dark
  gradients. Demo master: 600 frames, 1920×1080 @ 60 fps, 8 shutter taps, Hann 180°, dedup 0/600,
  **51.3 s** (~11.6 fps), 20,297,624 bytes, 16.2 Mb/s, H.264 + AAC 48 kHz stereo, 10.000 s. A
  60-frame range rendered in 4.6 s (~12.9 fps).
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

## 7. Audio QA and cue sync

Covered in reference 05. Demo:

- `qa --audio out/audio.wav --json` → `passed: true`, integrated −19.14 LUFS, true peak −2.10 dBTP,
  LRA 2.85 LU, clicks 0, clipped 0, edges quiet, 11/11 checks true.
- `./tools/bloodweave qa the-quiet-interval` derives the cues `2.5,5.0,7.5` from the plan and
  runs `qa --video out/final.mp4 --audio out/audio.wav --cues "2.5,5.0,7.5" --json` →
  `passed: true`, 3/3 cues matched, delta 1.0 ms, frames 150 / 300 / 450.
- `qa --video out/final.mp4 --sync out/audio.wav --json` → `passed: true` but `cuts: 0`,
  `matched: 0`: the cut detector found no hard picture cut. Say so; do not present it as sync proof.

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
| `qa --sync` shows `cuts: 0` | No hard cut detected | Measure with `--cues`; keep the `--sync` result as reported |
| `--stills` fails with missing font | Font not on this host | Upstream uses system fonts; check `references/engine.md` in the checkout |
| Render fails on a fresh checkout | Engine not set up or no GPU host | Run `./tools/setup.sh`; check `./scripts/bloodshot probe --json` |

## 11. Delivery checklist

- [ ] Plan PASS, verifier CLEAN, 0 findings
- [ ] Stills reviewed; contact sheet built from the final master
- [ ] Master rendered with `--preset print`; frame count, duration and size recorded
- [ ] `qa-video.json`, `qa-audio.json`, `qa-cues.json` saved; all `passed: true`
- [ ] Warnings (for example frozen spans) explained in the treatment
- [ ] What was not checked is written down
- [ ] Media kit copied to `docs/media/<slug>/`; master excluded from git
- [ ] README and TREATMENT numbers match the saved JSON
