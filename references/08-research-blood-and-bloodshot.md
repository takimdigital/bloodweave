# 08 · Research notes: Blood and Bloodshot

These notes record what we learned from the two upstream repositories, what their authors appear
to be building, what we installed and measured on this machine, and what we chose to use or leave
out. They describe the state of the repositories at the commits named below. Both projects are
early and change quickly; check the current repository before relying on a detail.

| Project | URL | Version / commit studied | Licence |
|---|---|---|---|
| Blood | https://github.com/anomalyco/blood | 0.0.29 (`dev` branch, commit `76d6fa55…`) | MIT © 2026 Anomaly |
| Bloodshot | https://github.com/anomalyco/bloodshot/tree/dev | 0.1.0, `dev` commit `cecea40969d42a315b28e7c5cb88c9ad75d879b6` | MIT © 2026 Anomaly |

## 1. Blood: the language

Blood's README says: **"A stupidly fast language for building anything."** It warns that Blood is
early pre-alpha with no backward compatibility before 1.0 and that the ownership checker has known
gaps.

What the repository contains: a compiler, `std/` (the standard library), `pkg/` (packages such as
`audio`, `decimal`, `http`, `ui`), `skills/blood/` (an agent skill: `SKILL.md` plus
`references/language.md`), `docs/guide/` (the language guide), examples, editors support, releases
and the website.

Language features we used or met while writing this repo:

- **Bounds-checked, ownership-aware systems language.** Values move by default; `move` and `clone`
  make transfers explicit; read parameters cannot be moved out of. `let` bindings are mutable;
  `let mut` was removed.
- **Services as capabilities.** Functions declare what they need (`needs { std.sys.Stdio }`) and a
  `provide { std.sys.Host } { ... }` layer supplies it. A missing capability is a compile error
  (`service_wiring`).
- **Explicit failure rows.** `fails { ErrorType }` on the signature, `?` to propagate, `try/catch`
  to handle, `??` for a default. `test "..." { ... }` blocks may use `?` directly and fail the test
  with the error.
- **First-class tests with a VM engine.** `blood test --engine vm` runs test blocks without a C
  compiler. This is how `tools/filmcheck` is tested on a machine without a configured native
  toolchain.
- **Compile-free JSON.** `@derive(std.Json)` on a struct plus `std.json.decode<T>(text)` and
  `std.json.encode<T>(value)`. Optional fields and defaults are supported; missing required fields
  fail with `std.json.Bad`.
- **A real audio package.** `pkg/audio` includes `audio.sfx.Track` (harmonic ticks, anticipation
  risers, cinema impacts, clean master), mastering to LUFS/true-peak targets, mixing graphs, a
  sampler and a song/score engine, and QA analyzers (LUFS, true peak, clicks, DC, stereo
  correlation, seam, edge-chop). Bloodshot's sound tools are built on it, and the demo film uses it
  directly.

Toolchain on Windows: the release zip for Blood 0.0.29 runs as `blood.exe`.
`blood check` (parse, types, ownership, effects, service wiring) and `blood test --engine vm` work
without Clang. `blood build` needs Clang 16+ and the Windows SDK/MSVC libraries; with LLVM 22.1.0's
`clang.exe` on `PATH` and `BLOOD_CC` set, `blood build` produced `filmcheck.exe` and a probe
binary on this machine. `blood run` is native-only (it has no `--engine` flag).

## 2. Bloodshot: the film studio written in Blood

Bloodshot's README says: **"A code-first film studio written in Blood."** It warns that Bloodshot
is early (0.1.0) and will change a lot, with no backward compatibility before 1.0; it targets Blood
0.0.29. Each film compiles to a single native binary (about 5 MB; system frameworks on macOS,
`wgpu-native`, FFmpeg and system media/font libraries on Linux and Windows), and every frame
renders independently with deterministic output.

What its own README and skill say it contains:

- **3D modeling and textures:** lathes, sweeps, lofts, splines, subdivision, sparse SDF sculpting
  and booleans up to `1024³`, baked 16-bit procedural PBR textures and HDR environments, glTF/GLB
  import and export.
- **Path tracing and shading:** hardware-accelerated MetalRT on Apple Silicon plus headless Linux
  CPU/WGSL, OpenPBR materials, dispersion, subsurface scattering, wetness, hair fibers, physical
  cameras (depth of field, shutter motion blur), AgX/OCIO film-stock transforms.
- **2D motion graphics and type:** a UI view layer (`ui.View`), panels, text with system faces,
  layers, cinema grade, grain.
- **Simulation, editing, compositing, sound mixing, QA and rendering tools** (see the reference
  index below).

How a film works (from `skills/bloodshot/SKILL.md` and `examples/copper_relay.blood`):

- A film is a Blood program. `Scene<T>` is a pure `t_ns -> Frame`. You build the rig, assets,
  simulation and soundtrack once, then draw from `sample.t_ns` inside
  `impl bloodshot.Painter`.
- Films live in `src/examples/<folder>/<name>.blood` or `<name>/main.blood` with namespace
  `bloodshot.<name>`. Folders include `flagship/`, `studies/`, `bgrep/` and `hex/`.
- `./scripts/bloodshot setup` installs the pinned Blood compiler and native dependencies
  (toolchain cached under `.toolchain/blood-0.0.29-<sha9>/`); `verify` builds if needed and runs a
  CPU verifier; `render` encodes the MP4; `qa` runs photosensitivity, picture-health and audio QA.

The repository layout: `src/` (engine modules, examples, CLI), `skills/bloodshot/` (`SKILL.md`,
19 reference files totalling 1,929 lines, and examples), `docs/` (setup, films, editing, style,
grade glossary, brand, tonemap), `scripts/` (`bloodshot` launcher, `shot`, `lib/`), `ARCHITECTURE.md`,
`perf/`, `assets/`, `tools/`. The skill states a hard repository rule: **the repo stays strictly in
Blood — every engine module, tool, generator, measurement and test is written in Blood.**

Reference index in `skills/bloodshot/references/` at this commit: `acting.md`, `camera.md`,
`direction.md`, `engine.md`, `first-film.md`, `footage.md`, `geometry.md`, `grade.md`, `graphics.md`,
`iteration.md`, `lighting.md`, `liquid.md`, `materials.md`, `qa.md`, `rendering.md`, `sim-limits.md`,
`simulation.md`, `sound.md`, `type-effects.md`.

Starter films at this commit: `copper_relay` (pin meets socket at 120 BPM, 2.5 s, 2D + sound) and
`celadon` (silent 2.0 s path-traced ceramic cup study, 3D). The launcher also accepts `bgrep/`,
`hex/` and `studies/` folders; only `flagship/` was populated in the checkout we studied.

Platforms (from `docs/setup.md`): macOS 15+ on Apple Silicon, Linux headless (x86-64-v3, Clang with
C23 `#embed`, `glslc`, FFmpeg), and Windows x64 headless via PowerShell setup (`scripts/windows-setup.ps1`)
staging native dependencies in `target/win`.

## 3. What the authors are doing with it

Read from what the repositories and their docs show:

- **One language for the whole studio.** Engine code, films, CLI tools, measurements and tests are
  all in Blood. The film is not a config file for an engine in another language; the film is a
  Blood program compiled against the studio.
- **Deterministic, inspectable pictures.** Every frame renders independently and identically
  anywhere; a CPU verifier checks layout, motion and text rules before any GPU time is spent; a
  lint pass collects defects in one run. QA covers photosensitivity (WCAG 2.3.1), picture health
  (black frames, frozen spans, low luma), audio (loudness, true peak, clicks, seam, edges) and
  cut sync.
- **A studio for agents and programmers.** The skill files, the reference index (19 files) and the
  `catalog` / `probe` / `inspect` / `scout` commands are built so an agent or a developer can find
  the right API, write a film, verify it and iterate quickly.
- **Ambitious full-pipeline scope.** Modeling, path tracing, simulation (cloth, liquids, dust),
  editing/tracking, compositing and sound are all inside the same codebase, with new Backends per
  platform. Bloodshot describes itself as early 0.1.0 and Blood as pre-alpha: the direction is a
  complete code-first film studio, still under active construction.

BloodWeave takes that base and adds the director layer it does not ship: a plan-first `film.json`
contract checked by a Blood tool (`filmcheck`), a launcher that syncs a repo film into the engine,
long-form structure rules (acts, scenes, read-hold), and a reference set written for a film brief →
delivery workflow. Bloodshot's own skill remains the authority for engine APIs.

## 4. What we installed and measured

Machine: Windows 10 x64, Git Bash (MSYS), NVIDIA RTX 3070, 16 threads, 40 GB RAM. Engine checkout
at `D:/bw_deps/bloodshot` (a copy of the `dev` checkout at `cecea409…`). LLVM 22.1.0 extracted to
`D:/bw_deps/llvm`.

Setup steps that worked:

1. Download the Blood 0.0.29 Windows zip; verify `blood new hello`, `blood check`,
   `blood test --engine vm` (`ok listed=0 picked=1 executed=1 passed=1 failed=0 skipped=0 refused=0`).
2. Clone Bloodshot `dev`, then run `./scripts/bloodshot setup` with LLVM's `bin` on `PATH` and
   `BLOOD_CC='D:\bw_deps\llvm\bin\clang.exe'`. Before the `mkdir` shim, MSYS `mkdir -m` failed with
   "cannot change permissions … Permission denied"; prepending a small shim that drops `-m` flags
   let setup finish ("Environment ready"; generated `target/win/env.sh`, verified DelayImport,
   Blood 0.0.29, avcodec, wgpu).
3. Sizes after setup: toolchain ~210 MB; `target/` ~0.8 GB.

Measurements:

| What | Result |
|---|---|
| `verify copper_relay` (engine's own 150-frame 120 BPM 2D film) | built `bloodshot.copper_relay.main`; `CLEAN (150 frames, 0 findings, 1 warnings, 19 ms)` — the warning: frozen grain (`with_grain_frame` not used in that example) |
| `verify the_quiet_interval` (600 frames) | `CLEAN (600 frames, 0 findings, 72 ms)`; first build of a new film takes longer (compile + link) |
| Stills at 960×540 (`--size 960x540 --scale 1`, 1×) | 5 frames: engine open 0.48 s, total 1.40 s; per-frame read 19–33 ms after the first (first 705 ms); PNG write 14–17 ms each |
| `verify celadon` (engine's own 3D study, 120 frames) | build ~20 s; `CLEAN (120 frames, 0 findings, 2 ms)` |
| Celadon still (`--at f30 --size 960x540 --scale 1 --json`; spp 48, bounces 5, denoise 3) | rendered on the D3D12/wgpu host: engine open 0.47 s, trace + read 3.80 s, elapsed 4.33 s; 4 meshes, 10,111 vertices, 19,110 triangles |
| `verify amber_at_rest` (3D demo, 120 frames) | `CLEAN (120 frames, 0 findings, 21–22 ms)`; `--lint --json --from f0 --to f30` clean, 30 frames, 21 ms |
| 3D test stills (960 × 540, 1×, spp 16, denoise 2) | 4 frames in 8.4 s including build (~1.3 s per frame after open) |
| 3D render, first pass (1080p30, spp 16, denoise 2) | 120 frames in 59.0 s (~2.0 fps), dedup 0/120, 1 trace per frame |
| 3D render, final (`--preset print`; 1080p30, spp 32, denoise 3) | 120 frames in 104.6 s (~1.1 fps); master 3,475,654 bytes, ~7.0 Mb/s; H.264 + AAC 48 kHz stereo, 4.000 s |
| `qa` on the 3D film | video passed (1 frozen-span warning, frames 89–119); audio passed 11/11 (−19.03 LUFS, −2.10 dBTP); sync: 1 cut matched, −1.00 ms; cue sync 1/1, 1.0 ms |
| `filmcheck` on the 3D plan | PASS: 2 shots, 2 scenes, 1 cut, 133 checks, 0 findings; `--cuts` prints `2.0` |
| First render after edits | D3D12/wgpu + FFmpeg sink works on Windows |
| 60-frame range render (1.0 s) | 60 frames in 4.64 s, ~12.9 fps (1080p60, 8 taps), H.264 + AAC 48 kHz stereo |
| 600-frame full render (`--preset print`) | 600 frames in 51.3 s, ~11.6 fps, 8 shutter taps Hann 180°, dedup 0/600; 20,297,624 bytes |
| Audio export (`--audio-out`) | 480,000 frames @ 48 kHz stereo 16-bit PCM (10.000 s) in a moment |
| `qa --video` | passed; 1 general flash/s peak, 0 red, 0 violations, 4 frozen-span warnings |
| `qa --audio` | passed; −19.14 LUFS, −2.10 dBTP, 0 clicks, 11/11 checks |
| `qa --cues "2.5,5.0,7.5"` | passed; 3/3, delta 1.0 ms |
| `qa --sync out/audio.wav` | passed, 0 picture cuts detected |
| `filmcheck` native binary (Blood 0.0.29 + clang) | PASS on the demo plan: 209 checks; `--cuts` prints `2.5,5.0,7.5`; 9/9 VM tests at that run (12/12 today, after holds support) |
| `bloodweave qa the-quiet-interval` | 4 passes: video passed, audio passed, sync passed (0 cuts detected), cue QA passed (cues `2.5,5.0,7.5`) |
| `bloodweave beats the-quiet-interval` | 8 stills (4 beats + 4 midpoints) at 1080p in 2.2 s |
| `raw the-quiet-interval --lint --json --from f0 --to f30` | clean, 30 frames, 0 defects, 45 ms; audio QA inside the report passed |

## 5. What we used and what we left out

Used: Blood's `std.json`, `std.sys` (Host, Fs, Stdio), `std.num`, `std.f64`, tests with the VM
engine, native build; Blood's `audio.sfx.Track` (ticks, risers, impacts, `master_clean`);
Bloodshot's 2D stage (`ui.View`, `Stage`, `draw_panel`, `draw_text`, `layer_begin`/`layer_end`,
`CinemaGrade.apple_dark`, `with_grain_frame`), `BeatGrid`, `Seq`, `Scene` with `cuts` and
`auto_glide`, `FilmParams` CLI harness, `verify`, `render`, `qa`, `stills`, `beats` (beat stills;
the demo's media stills were taken from the rendered master with FFmpeg instead).

Used on the 3D path (film 2, `amber-at-rest`): `Geometry3D.add`, `Mesh3D.cyclorama`, `sphere`,
`disc` and `panel`, scalar `Material3D` with clearcoat, `Camera3D.photograph`, `Transform3D.at`,
`Scene3D.begin_shutter`, `instance`, `moving_instance_trs` and `area_light`, `Trace3D` (`spp`,
`bounces`, `sample_key`, `denoise_passes`, `coverage_filter`, `environment`, `exposure`),
`CanvasSpec` with `bloodshot.Fps(30u32)`, `CinemaGrade`, `stage.plate_ground_full`, 2D text
over the plate, and the same `FilmParams` / `run_scene_cli` harness as the 2D film.

Left out for now (still unmeasured in this repo): simulation and liquids, `rolling_sphere` and
grain materials, textures and `Tex2D`, HDRIs and `Environment3D`, silk/bounce-card/joint/spot
lights, SDF sculpting and booleans, glTF import/export, volumes and fog, AOVs, OIDN denoise
(macOS arm64 only), remote render farm, tracking and the footage CLI, the project render CLI,
`Score`/`MixGraph` music tools, `MixGraph.add_voice` (BloodWeave's narration uses `tools/voice.py`
and `Track.mix_buffer` instead), loops, `--draft`/`--previs` modes, and macOS/Linux hosts.

## 6. Gotchas worth remembering

- **Upstream is a moving target.** Pin a commit (`tools/setup.sh` does). APIs such as
  `PanelSpec`, `TextSpec`, `CanvasSpec` and `CinemaGrade` are from the researched commit.
- **Qt-free, but C is not optional.** Bloodshot builds native hosts with Clang; setup needs LLVM
  and the Windows SDK (on Windows, Visual Studio Build Tools with the C++ workload and Windows SDK).
- **Git Bash quirks.** `mkdir -m` needs the shim; Windows paths in `.sh`-sourced env files come
  from the generated `env.sh`.
- **Soft cuts and the sync detector.** `qa --sync` looks for hard picture cuts; dark-to-dark
  typographic cuts gave 0 detections. Use `--cues` for measured sync on such films.
- **Edge-chop QA is strict.** The first and last 20 ms of the audio must stay under −45 dBFS. A
  cue at t = 0 fails; start the sound on beat 1.
- **Frozen spans are warnings.** Static typographic holds trigger them; they do not fail the
  picture gate.
- **Verifier findings are cheap to fix early.** Run `verify` after every change to `draw`.
- **Type contrast over 3D uses a declared ground.** `plate_ground_full` sets the tone behind
the text; the verifier does not sample the rendered plate. Labels over the bright cyan disc on
the 3D film passed the audit but were hard to read in the still. Keep type on the dark sweep and
check real stills.
- **The 3D plate is outside the CPU verification.** Audit counters read 0 triangles and step
metrics read 0.0 on the 3D film. Budget 3D render time by samples: 120 frames at 1080p30 took
59.0 s at spp 16 / 2 denoise passes and 104.6 s at spp 32 / 3 denoise passes. Raise samples when
1:1 crops show speckle.
- **3D is one outer tap.** Use `begin_shutter(open, close)` for the camera and
`moving_instance_trs` for moving objects; the render log shows `subframes 120, avg 1.0x`. Guard
the camera at cuts so a shutter window never straddles two shots.

## 7. Where to read more

- Blood: `README.md`, `skills/blood/SKILL.md`, `skills/blood/references/language.md`,
  `docs/guide/language.md`, `pkg/audio/`, `std/`.
- Bloodshot: `README.md`, `ARCHITECTURE.md`, `docs/setup.md`, `docs/films.md`, `docs/editing.md`,
  `skills/bloodshot/SKILL.md`, the 19 files in `skills/bloodshot/references/`, and the examples
  `skills/bloodshot/examples/copper_relay.blood` and `src/examples/flagship/celadon.blood`.
- Upstream setup guides: `docs/setup.md` (macOS, Linux, Windows) and `scripts/windows-setup.ps1`.
