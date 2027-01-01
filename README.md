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
  <img alt="master" src="https://img.shields.io/badge/master-1080p60%20h264%20%2B%20AAC-0e1418">
</p>

---

## One film, built by the skill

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

---

## Measured results

All numbers below come from real runs on the build machine: Windows 10 x64, Git Bash, LLVM 22.1.0
clang, NVIDIA RTX 3070, 16 threads, 40 GB RAM. Raw JSON is in
[`docs/media/the-quiet-interval/`](docs/media/the-quiet-interval/).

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

What the run does not prove is listed under [Limits](#limits).

### What the first runs caught (and how the film changed)

| First-run finding | Cause | Fix |
|---|---|---|
| Verifier: `motion[pop-in]` at frame 451 | The title rule began at zero width and first appeared one frame after the cut | Rule opens from a visible 6 pt seed on the cut frame |
| Verifier: `motion[jiggle]` ×10 | The pulse eased to a stop at each tick and restarted; title discs pulsed with a sharp reset | Pulse glides at one constant speed; title discs are static |
| Audio QA: `sof_chop` false | A loud tick at t = 0 sat in the 20 ms edge window (−10.64 dBFS RMS) | The film opens in silence; the first strike is beat 1; beat 16 is silent too |

After those fixes: verifier CLEAN with 0 findings and 0 warnings, audio QA 11/11, video QA passed.

---

## What BloodWeave adds

| Layer | Lives here | Notes |
|---|---|---|
| Plan contract | `film.json` + `tools/filmcheck` | Canvas and frame math, beat-grid cuts, shot tiling, read-hold rule, act/scene coverage, audio cue plan, quiet file edges, loudness range. Written in Blood with `std.json`; 9 VM tests; `--cuts` prints the plan's cut times for cue sync. |
| Launcher | `tools/bloodweave` | Syncs `films/<slug>/main.blood` into the engine checkout as `src/examples/studies/<name>/main.blood` and drives `verify`, `beats`, `stills`, `render`, `audio` and `qa` (video, audio, sync and cue QA). |
| Setup | `tools/setup.sh` | Clones Bloodshot at the researched commit, adds the Windows `mkdir -m` shim, runs `./scripts/bloodshot setup`. |
| Workflow | `SKILL.md` + `references/01`–`08` | Director pipeline from brief to delivery: plan, Blood for films, 2D stage, 3D map, sound, QA, long form, research notes. |
| Demo film | `films/the-quiet-interval/` | `film.json`, `main.blood`, `TREATMENT.md`, QA output (local). |
| Media kit | `docs/media/the-quiet-interval/` | Poster, contact sheet, six stills, 720p preview, QA JSON. |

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
│   ├── 04-scene3d.md            3D film path map (upstream API)
│   ├── 05-sound.md              Track, cues, mastering, loops, audio QA, cue sync
│   ├── 06-qa-delivery.md        verify → stills → render → qa, JSON fields, media kit, Windows notes
│   ├── 07-long-form.md          acts, scenes, shots, read time, range renders, chaptered delivery
│   └── 08-research-blood-and-bloodshot.md   what Blood and Bloodshot are, what we measured
├── films/the-quiet-interval/
│   ├── film.json                plan (the contract)
│   ├── main.blood               film source (namespace bloodshot.the_quiet_interval)
│   ├── TREATMENT.md             creative treatment + measured facts
│   └── out/                     local masters, WAV, QA JSON (git-ignored)
├── tools/
│   ├── bloodweave               launcher (bash)
│   ├── setup.sh                 engine setup helper (bash)
│   ├── win/mkdir                Git Bash `mkdir -m` shim
│   └── filmcheck/               Blood package: main.blood, filmcheck_tests.blood, package.blood
└── docs/media/the-quiet-interval/   poster, contact-sheet, stills/, preview-720p.mp4, QA JSON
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

- **No human playback review.** Six frames decoded from the master were reviewed visually (stills
  and contact sheet) and automated checks covered all 600 frames. No one watched the full 10 s with
  sound; the user should play `preview-720p.mp4` before calling the mix and pacing final.
- **Platform.** Everything here was run on Windows 10 x64 with Git Bash. Linux and macOS paths
  follow the upstream Bloodshot setup docs and were not run on this machine. Bloodshot on Windows
  needs LLVM/Clang and the `tools/win/mkdir` shim; `tools/bloodweave` handles the shim.
- **Upstream is moving.** Blood is pre-alpha and Bloodshot 0.1.0 promises no backward compatibility
  before 1.0. `tools/setup.sh` pins the commit this repo was built against. Newer `dev` commits
  may rename or change APIs.
- **Film-level warnings.** Video QA passes with 4 frozen-span warnings because the typographic
  layouts hold almost still between cuts. Audio QA passes all checks.
- **Cut-sync detector.** `qa --sync WAV` detected 0 picture cuts on these soft dark-to-dark cuts;
  cue sync is measured with `--cues`, which `bloodweave qa` runs from the plan's cut times (3/3,
  delta 1.0 ms). The `--sync` run is kept out of the repo; reproduce it with the command in the
  table above.
- **2D demo only.** The 3D reference is a map of Bloodshot's 3D API taken from upstream docs and
  source; no 3D film ships in this repo yet.
- **Master size.** `out/final.mp4` is 20.3 MB and stays out of git; the tracked preview is 720p
  (1.2 MB). The media kit was transcoded from the master with FFmpeg (libx264 CRF 17, AAC 160k).

---

## Credits and licence

MIT © 2026 takimdigital. Built on [Blood](https://github.com/anomalyco/blood) and
[Bloodshot](https://github.com/anomalyco/bloodshot) by Anomaly (MIT), and on the workflow of
[CineWeave](https://github.com/takimdigital/cineweave). See [`CREDITS.md`](CREDITS.md).
