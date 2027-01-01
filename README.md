# BloodWeave

**A code-only film agent skill written in Blood and rendered by Bloodshot.** One director workflow
turns a brief into a finished, deterministic, audio-synced film: a plan-first `film.json` contract
checked by a Blood tool (`filmcheck`), a Blood film source built on Bloodshot's `Scene<T>` /
`Painter` model, a CPU verifier that checks every frame, a deterministic GPU render, procedural
sound mastered in Blood's audio package, Bloodshot's video and audio QA, and a media kit.

It is the successor to [CineWeave](https://github.com/takimdigital/cineweave) (Three.js + Canvas2D). BloodWeave keeps the
plan-first workflow and replaces the whole rendering stack with two upstream projects:

- [**Blood**](https://github.com/anomalyco/blood) — the language. Compiler, standard library and
  the `audio` package. Tested with Blood 0.0.29.
- [**Bloodshot**](https://github.com/anomalyco/bloodshot/tree/dev) — the film studio written in
  Blood. Film model, 2D UI and cinema-grade stack, 3D path tracer, sound tools, verifier, renderer
  and QA. Researched at `dev` commit `cecea40969d42a315b28e7c5cb88c9ad75d879b6` (Bloodshot 0.1.0).

Zero text-to-video. Zero generative pixels. Every frame and every sample comes from code.

<p>
  <a href="https://github.com/takimdigital/bloodweave"><img alt="repo" src="https://img.shields.io/badge/repo-takimdigital%2Fbloodweave-0e1418"></a>
  <a href="LICENSE"><img alt="licence" src="https://img.shields.io/badge/licence-MIT-5ad1e6"></a>
  <img alt="blood" src="https://img.shields.io/badge/blood-0.0.29-ffb454">
  <img alt="bloodshot" src="https://img.shields.io/badge/bloodshot-dev%20cecea40-f2e9d8">
  <img alt="master" src="https://img.shields.io/badge/master-1080p30%20%2F%2060%20h264%20%2B%20AAC-0e1418">
</p>

---

## Two films, built by the skill

### Film 1 · The Quiet Interval (2D stage)

[![The Quiet Interval — title card](docs/media/the-quiet-interval/poster.jpg)](docs/media/the-quiet-interval/preview-720p.mp4)

**The Quiet Interval** · 10.0 s · 1920×1080 at 60 fps · 96 BPM · 16 beats · 4 shots · 2 scenes ·
2 acts · 96 BPM pulse, cuts on beats 4 / 8 / 12.

A single amber pulse glides across a sixteen-beat rule. It lands on a tick exactly on every beat.
The film starts in silence; the clicks are the score. On the centre beat the interval opens across
the rule, and the title takes the frame.

- Preview (720p, 1.2 MB): [`docs/media/the-quiet-interval/preview-720p.mp4`](docs/media/the-quiet-interval/preview-720p.mp4)
- Contact sheet (six frames from the master): [`docs/media/the-quiet-interval/contact-sheet.jpg`](docs/media/the-quiet-interval/contact-sheet.jpg)
- Treatment and measured facts: [`films/the-quiet-interval/TREATMENT.md`](films/the-quiet-interval/TREATMENT.md)
- Source: [`main.blood`](films/the-quiet-interval/main.blood) · plan: [`film.json`](films/the-quiet-interval/film.json)
- QA data: [`docs/media/the-quiet-interval/`](docs/media/the-quiet-interval/) (`verify.json`, `qa-video.json`, `qa-audio.json`, `qa-cues.json`)

### Film 2 · Amber, at Rest (3D path, Scene3D)

[![Amber, at Rest — title frame](docs/media/amber-at-rest/poster.jpg)](docs/media/amber-at-rest/preview-720p.mp4)

**Amber, at Rest** · 4.0 s · 1920×1080 at 30 fps · 120 BPM · 8 beats · 2 shots · 2 scenes ·
2 acts · one cut on beat 4 (2.0 s).

A glossy amber sphere holds a dark studio sweep under a warm key and a cool rim while the camera
arcs and lifts. On the cut the camera jumps high and wide, the sphere rolls into a cyan floor disc,
stops on beat 6, and the title lands above it. The picture is a path-traced `Scene3D` plate
(32 spp, 3 bounces, 3 denoise passes, 50 mm lens at f/4, 180° in-path shutter); the type is a 2D
overlay.

- Preview (720p, 0.65 MB): [`docs/media/amber-at-rest/preview-720p.mp4`](docs/media/amber-at-rest/preview-720p.mp4)
- Contact sheet (six frames from the master): [`docs/media/amber-at-rest/contact-sheet.jpg`](docs/media/amber-at-rest/contact-sheet.jpg)
- Treatment and measured facts: [`films/amber-at-rest/TREATMENT.md`](films/amber-at-rest/TREATMENT.md)
- Source: [`main.blood`](films/amber-at-rest/main.blood) · plan: [`film.json`](films/amber-at-rest/film.json)
- QA data: [`docs/media/amber-at-rest/`](docs/media/amber-at-rest/) (`verify.json`, `qa-video.json`, `qa-audio.json`, `qa-sync.json`, `qa-cues.json`)

---

## Measured results

All numbers below come from real runs on the build machine: Windows 10 x64, Git Bash, LLVM 22.1.0
clang, NVIDIA RTX 3070, 16 threads, 40 GB RAM. Raw JSON is in
[`docs/media/the-quiet-interval/`](docs/media/the-quiet-interval/) and
[`docs/media/amber-at-rest/`](docs/media/amber-at-rest/).

### Film 1 · The Quiet Interval (2D stage)

| Gate | Command | Result |
|---|---|---|
| Plan | `./tools/bloodweave check the-quiet-interval` | **PASS** · 4 shots, 2 scenes, 3 cuts, 209 checks, 0 findings |
| filmcheck tests | `blood test --engine vm` in `tools/filmcheck` | **9 / 9 passed** (picked 9, executed 9, passed 9, refused 0) |
| Verifier | `./tools/bloodweave verify the-quiet-interval` | **CLEAN** · 600 frames, 0 findings, 0 warnings, 72 ms |
| Render | `render … --preset print` | 600 frames at 1920×1080 @ 60 fps in **51.3 s** (~11.6 fps), 8 shutter taps, Hann 180°, dedup 0/600 |
| Master | `out/final.mp4` | 20,297,624 bytes · H.264 1920×1080 @ 60 fps + AAC 48 kHz stereo · 10.000 s · 16.2 Mb/s |
| Video QA | `qa --video out/final.mp4 --json` | **passed** · peak general flashes 1/s, red 0, violations 0, black head/tail 0, warnings 4 (frozen spans on held layouts) |
| Audio QA | `qa --audio out/audio.wav --json` | **passed** · −19.14 LUFS, −2.10 dBTP, LRA 2.85 LU, clicks 0, clipped 0, edges quiet, 11/11 checks true |
| Cue sync | `./tools/bloodweave qa the-quiet-interval` → `out/qa-cues.json` (cut times from the plan: 2.5, 5.0, 7.5) | **passed** · 3/3 cues matched, delta 1.0 ms each (frames 150 / 300 / 450) |
| Cut detector | `./scripts/bloodshot qa --video out/final.mp4 --sync out/audio.wav --json` | passed, 0 picture cuts detected on these soft dark-to-dark cuts; cue sync is measured from the plan's cut times instead |

### Film 2 · Amber, at Rest (3D path, Scene3D)

| Gate | Command | Result |
|---|---|---|
| Plan | `./tools/bloodweave check amber-at-rest` | **PASS** · 2 shots, 2 scenes, 1 cut, 133 checks, 0 findings; `--cuts` prints `2.0` |
| Verifier | `./tools/bloodweave verify amber-at-rest` | **CLEAN** · 120 frames, 0 findings, 0 warnings, 21–22 ms |
| Lint | `./tools/bloodweave raw amber-at-rest --lint --json --from f0 --to f30` | clean · 30 frames, 0 defects, 21 ms |
| Render | `./tools/bloodweave render amber-at-rest` (`--preset print`) | 120 frames at 1920×1080 @ 30 fps in **104.6 s** (~1.1 fps), 1 trace per frame, 180° in-path shutter, dedup 0/120 |
| Master | `out/final.mp4` | 3,475,654 bytes · H.264 1920×1080 @ 30 fps + AAC 48 kHz stereo · 4.000 s · ~7.0 Mb/s |
| Video QA | `qa --video out/final.mp4 --json` | **passed** · peak general flashes 2/s, red 1/s, violations 0, black head/tail 0, warnings 1 (frozen span frames 89–119, the landing and rest hold) |
| Audio QA | `qa --audio out/audio.wav --json` | **passed** · −19.03 LUFS, −2.10 dBTP, LRA 0.01 LU, clicks 0, clipped 0, edges quiet, 11/11 checks true |
| Cut detector | `qa --video out/final.mp4 --sync out/audio.wav --json` | **passed** · 1 cut detected, 1 matched, median offset −1.00 ms (frame 60, cut 2.0000 s, onset 2.0010 s) |
| Cue sync | `./tools/bloodweave qa amber-at-rest` → `out/qa-cues.json` (cue `2.0`) | **passed** · 1/1 cue matched, delta 1.0 ms |

What the runs do not prove is listed under [Limits](#limits).

### What the first runs caught (and how the film changed)

| First-run finding | Cause | Fix |
|---|---|---|
| Verifier: `motion[pop-in]` at frame 451 | The title rule began at zero width and first appeared one frame after the cut | Rule opens from a visible 6 pt seed on the cut frame |
| Verifier: `motion[jiggle]` ×10 | The pulse eased to a stop at each tick and restarted; title discs pulsed with a sharp reset | Pulse glides at one constant speed; title discs are static |
| Audio QA: `sof_chop` false | A loud tick at t = 0 sat in the 20 ms edge window (−10.64 dBFS RMS) | The film opens in silence; the first strike is beat 1; beat 16 is silent too |

After those fixes: verifier CLEAN with 0 findings and 0 warnings, audio QA 11/11, video QA passed.

### What the 3D runs caught (and how the film changed)

| First-run observation | Cause | Change |
|---|---|---|
| Test stills: bottom-right count and footer were hard to read | Labels sat over the lit floor and the cyan disc; the contrast audit only sees the declared dark plate ground | All four small labels moved to the dark top band (y = 58 / 80 pt) |
| Test stills: subline nearly touched the sphere top glow | Shot 2 camera aim 0.60 m framed the sphere too high under the type | Aim raised to 0.64 m, eye lifted, title block moved up |
| 1:1 crop at spp 16 / 2 denoise passes: fine speckle on the sphere shadow side and disc edge | Low sample count | spp 32, denoise 3; render 59.0 s → 104.6 s; speckle gone at 1:1 |

The verifier reported no findings on the first build of the 3D film. Video QA passes with one
frozen-span warning on frames 89–119: the landing at 3.0 s and the rest hold to the end.

---

## What BloodWeave adds

| Layer | Lives here | Notes |
|---|---|---|
| Plan contract | `film.json` + `tools/filmcheck` | Canvas and frame math, beat-grid cuts, shot tiling, read-hold rule, act/scene coverage, audio cue plan, quiet file edges, loudness range. Written in Blood with `std.json`; 9 VM tests; `--cuts` prints the plan's cut times for cue sync. |
| Launcher | `tools/bloodweave` | Syncs `films/<slug>/main.blood` into the engine checkout as `src/examples/studies/<name>/main.blood` and drives `verify`, `beats`, `stills`, `render`, `audio` and `qa` (video, audio, sync and cue QA). |
| Setup | `tools/setup.sh` | Clones Bloodshot at the researched commit, adds the Windows `mkdir -m` shim, runs `./scripts/bloodshot setup`. |
| Workflow | `SKILL.md` + `references/01`–`08` | Director pipeline from brief to delivery: plan, Blood for films, 2D stage, 3D path (verified by film 2), sound, QA, long form, research notes. |
| Demo films | `films/the-quiet-interval/` · `films/amber-at-rest/` | 2D stage film and `Scene3D` 3D film, each with `film.json`, `main.blood`, `TREATMENT.md`, QA output (local). |
| Media kits | `docs/media/the-quiet-interval/` · `docs/media/amber-at-rest/` | Poster, contact sheet, six stills, 720p preview, QA JSON for each film. |

---

## Quick start

```sh
# 1. Engine: clone Bloodshot (dev, pinned commit) and run its setup
./tools/setup.sh                      # honors BLOODSHOT_DIR (default ~/.bloodweave/bloodshot)

# 2. Check the toolchain and paths
export BLOODSHOT_DIR=/path/to/bloodshot
./tools/bloodweave doctor

# 3. Run the demo film through the gates
./tools/bloodweave check the-quiet-interval                 # plan check (Blood tool)
./tools/bloodweave verify the-quiet-interval                # CPU verifier, all 600 frames
./tools/bloodweave stills the-quiet-interval f108,f258,f336,f464,f540
./tools/bloodweave render the-quiet-interval                # out/final.mp4, --preset print
./tools/bloodweave audio the-quiet-interval                 # out/audio.wav
./tools/bloodweave qa the-quiet-interval                    # video, audio, sync and cue QA JSON -> out/

# 4. Run the 3D demo film (Scene3D path)
./tools/bloodweave check amber-at-rest
./tools/bloodweave verify amber-at-rest
./tools/bloodweave render amber-at-rest                     # 120 frames at 1080p30, ~1.1 fps on the build machine
./tools/bloodweave audio amber-at-rest
./tools/bloodweave qa amber-at-rest
```

Requirements: Git, curl, tar, Clang 16+ (LLVM 22.1.0 was used here), a GPU host that Bloodshot
supports, and about 1.5 GB for the engine checkout and toolchain. On Windows, use Git Bash and add
LLVM's `bin` to `PATH` (or set `BLOOD_CC`). Engine setup compiles native hosts, so the first
`setup` or `verify` can take several minutes.

---

## Repository layout

```
bloodweave/
├── SKILL.md                     agent operating manual
├── README.md                    this file
├── CREDITS.md · LICENSE         attribution (Blood, Bloodshot, CineWeave are MIT) and MIT licence
├── references/
│   ├── 01-preproduction.md      film.json contract, read-hold rule, filmcheck
│   ├── 02-blood-for-films.md    Blood used by film and tool code
│   ├── 03-stage-2d.md           2D stage: Scene, Painter, Stage, panels, text, layers, grade
│   ├── 04-scene3d.md            3D film path: Scene3D API, measured results from film 2, limits
│   ├── 05-sound.md              Track, cues, mastering, loops, audio QA, cue sync
│   ├── 06-qa-delivery.md        verify → stills → render → qa, JSON fields, media kit, Windows notes
│   ├── 07-long-form.md          acts, scenes, shots, read time, range renders, chaptered delivery
│   └── 08-research-blood-and-bloodshot.md   what Blood and Bloodshot are, what we measured
├── films/the-quiet-interval/
│   ├── film.json                plan (the contract)
│   ├── main.blood               film source (namespace bloodshot.the_quiet_interval)
│   ├── TREATMENT.md             creative treatment + measured facts
│   └── out/                     local masters, WAV, QA JSON (git-ignored)
├── films/amber-at-rest/
│   ├── film.json                plan (3D film, cut on beat 4)
│   ├── main.blood               film source (namespace bloodshot.amber_at_rest, Scene3D)
│   ├── TREATMENT.md             creative treatment + measured 3D facts
│   └── out/                     local master, WAV, QA JSON (git-ignored)
├── tools/
│   ├── bloodweave               launcher (bash)
│   ├── setup.sh                 engine setup helper (bash)
│   ├── win/mkdir                Git Bash `mkdir -m` shim
│   └── filmcheck/               Blood package: main.blood, filmcheck_tests.blood, package.blood
├── docs/media/the-quiet-interval/   poster, contact-sheet, stills/, preview-720p.mp4, QA JSON
└── docs/media/amber-at-rest/        poster, contact-sheet, stills/, preview-720p.mp4, QA JSON
```

---

## The plan contract in one screen

`film.json` must state:

- **canvas**: even `width_px` / `height_px`, delivery `fps` (24/25/30/48/50/60), `duration_s`
- **tempo**: `bpm`, `beats_per_bar`, `beats`, with `duration_s = beats × 60 / bpm`
- **acts[]** and **scenes[]**: contiguous ranges over the shots (scenes are required above 12 shots)
- **shots[]**: `start_s`, `end_s`, whole `start_beat`, `end_beat`, `camera`, `lighting`, `story`,
  `seen`, `hero_s`, and every display line (`text`, `size_pt`, `reveal_s`)
- **audio**: `bpm`, `target_lufs` in −24..−12, `true_peak_dbtp` ≤ −1.0, and `cues[]`

`filmcheck` then enforces: shots tile `[0, duration]` with no gap; cuts on whole beats; shot length
1.0–8.0 s; read-hold for display lines of 22 pt or more; a cue within 0.02 s of every cut; no cue in
the first or last 20 ms; cue kinds from a fixed set; scenes inside acts and covering every shot.
Details: [`references/01-preproduction.md`](references/01-preproduction.md).

---

## Learn the workflow

Read [`SKILL.md`](SKILL.md) for the rules and the pipeline, then
[`references/08-research-blood-and-bloodshot.md`](references/08-research-blood-and-bloodshot.md)
for what Blood and Bloodshot are and why this skill is built on them.

Short version:

- **Blood** is a compiled systems language (pre-alpha, 0.0.29) with an ownership checker, a small
  standard library, first-class tests (`test "name" { ... }`) and a real audio package. Here it
  writes both the film and the plan checker.
- **Bloodshot** is a "code-first film studio written in Blood" (early 0.1.0, targets Blood 0.0.29).
  A film is a Blood program: `Scene<T>` is a pure `t_ns -> Frame`, drawn by `impl bloodshot.Painter`.
  It compiles to a native binary; every frame renders independently; it ships a CPU verifier and
  QA for picture, audio and photosensitivity.
- BloodWeave ties them together with a plan, a launcher, a demo film and this workflow.

---

## Limits

- **No human playback review.** For each film six frames decoded from the master were reviewed
  visually (stills and contact sheet), plus 960 × 540 test stills during look development and two
  1:1 crops for the 3D film. Automated checks covered all frames of both films. No one watched
  either film in full with sound; play the previews before calling the mix and pacing final.
- **Platform.** Everything here was run on Windows 10 x64 with Git Bash. Linux and macOS paths
  follow the upstream Bloodshot setup docs and were not run on this machine. Bloodshot on Windows
  needs LLVM/Clang and the `tools/win/mkdir` shim; `tools/bloodweave` handles the shim.
- **Upstream is moving.** Blood is pre-alpha and Bloodshot 0.1.0 promises no backward compatibility
  before 1.0. `tools/setup.sh` pins the commit this repo was built against. Newer `dev` commits
  may rename or change APIs.
- **Film-level warnings.** Video QA passes with 4 frozen-span warnings on the 2D film (held
  typographic layouts) and 1 on the 3D film (frames 89–119, the intended rest hold at the end).
  Audio QA passes all 11 checks on both films.
- **Cut-sync detector.** On the 2D film `qa --sync WAV` detected 0 picture cuts on the soft
  dark-to-dark cuts, so its sync is measured with `--cues` (3/3, delta 1.0 ms). On the 3D film the
  cut detector matched the single cut at frame 60 (offset −1.00 ms) and `--cues` matched the 2.0 s
  cue (delta 1.0 ms). The 2D `--sync` run is not tracked; the 3D `qa-sync.json` is.
- **3D demo scope.** Film 2 exercises the core `Scene3D` path on the Windows D3D12/wgpu host:
  mesh builders, scalar clearcoat material, 50 mm lens, two area lights, constant environment,
  in-path camera and object blur, 2D text overlay and `CinemaGrade`. Simulation, textures, HDRIs,
  grain/`rolling_sphere`, glTF and Linux/macOS 3D hosts are not exercised. The CPU verifier audits
  the text overlay and timeline only; it does not audit the 3D plate (its budget counters read 0
  triangles), so plate quality relies on stills, crops and video QA.
- **Master size.** `out/final.mp4` is 20.3 MB for the 2D film and 3.5 MB for the 3D film; both stay
  out of git. The tracked previews are 720p (1.2 MB and 0.65 MB). Media kits were transcoded from
  the masters with FFmpeg (libx264 CRF 17, AAC 160k).

---

## Credits and licence

MIT © 2026 takimdigital. Built on [Blood](https://github.com/anomalyco/blood) and
[Bloodshot](https://github.com/anomalyco/bloodshot) by Anomaly (MIT), and on the workflow of
[CineWeave](https://github.com/takimdigital/cineweave). See [`CREDITS.md`](CREDITS.md).
