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

## Three films, built by the skill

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

### Film 3 · One Clock (2D stage, 120 s long-form)

[![One Clock — end card](docs/media/one-clock/poster.jpg)](docs/media/one-clock/preview-720p.mp4)

**One Clock** · 120.0 s · 1920×1080 at 30 fps · 120 BPM · 240 beats · 60 bars · 24 shots ·
12 scenes · 4 acts · 23 cuts, every 10 beats (5, 10, … 115 s).

The first long-form film: the BloodWeave method shown at length in four 30 s acts — The Plan, The
Picture, The Sound, The Gates. Each 5 s shot makes one statement on screen and animates one
element (a pulse gliding on a 60-bar rule, a 60-dot dial turning, 24 tiles lighting in turn, a
meter filling to −19 LUFS); all type is on screen from the cut frame. The score has 285 cues — a
tick on every beat from beat 1 to beat 239, a riser and an impact on every cut — and opens and
closes in silence. A narrator speaks one line per shot: 24 text-to-speech lines generated through
the local FreeLLMAPI gateway, placed 0.4 s after each cut and mixed at −15 dB under the ticks.

- Preview (720p, 6.1 MB, CRF 20): [`docs/media/one-clock/preview-720p.mp4`](docs/media/one-clock/preview-720p.mp4)
- Contact sheet (24 hero frames from the master, 4×6): [`docs/media/one-clock/contact-sheet.jpg`](docs/media/one-clock/contact-sheet.jpg)
- Treatment and measured facts: [`films/one-clock/TREATMENT.md`](films/one-clock/TREATMENT.md)
- Source: [`main.blood`](films/one-clock/main.blood) · plan: [`film.json`](films/one-clock/film.json)
- QA data: [`docs/media/one-clock/`](docs/media/one-clock/) (`verify.json`, `qa-video.json`, `qa-audio.json`, `qa-sync.json`, `qa-cues.json`)

---

## Measured results

All numbers below come from real runs on the build machine: Windows 10 x64, Git Bash, LLVM 22.1.0
clang, NVIDIA RTX 3070, 16 threads, 40 GB RAM. Raw JSON is in
[`docs/media/the-quiet-interval/`](docs/media/the-quiet-interval/),
[`docs/media/amber-at-rest/`](docs/media/amber-at-rest/) and
[`docs/media/one-clock/`](docs/media/one-clock/).

### Film 1 · The Quiet Interval (2D stage)

| Gate | Command | Result |
|---|---|---|
| Plan | `./tools/bloodweave check the-quiet-interval` | **PASS** · 4 shots, 2 scenes, 3 cuts, 209 checks, 0 findings |
| filmcheck tests | `blood test --engine vm` in `tools/filmcheck` | **16 / 16 passed** (picked 16, executed 16, passed 16, refused 0; 9 tests when Film 1 shipped) |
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

### Film 3 · One Clock (2D stage, 120 s)

| Gate | Command | Result |
|---|---|---|
| Plan | `./tools/bloodweave check one-clock` | **PASS** · 24 shots, 12 scenes, 23 cuts, 2221 checks, 0 findings; 4 holds, 24 voice lines, `--holds` prints `25.0..30.0,45.0..50.0,87.6..90.0,115.6..120.0` |
| filmcheck tests | `blood test --engine vm` in `tools/filmcheck` | **16 / 16 passed** (picked 16, executed 16, passed 16, refused 0) |
| Verifier | `./tools/bloodweave verify one-clock --json` | **CLEAN** · 3600 frames, 0 findings, 0 warnings, 668 ms (`max_shutter_step_px` 4.64, `max_frame_step_px` 74.22, `peak_quads` 69, `min_font_pt` 12.0); `verify.json` also holds `audio_qa` passed at −19.00 LUFS with the narration mixed in |
| Voice | `./tools/bloodweave voice one-clock` | 24 TTS lines (FreeLLMAPI → google), 87.4 s of speech → `voice/voice.wav` 5,760,000 frames, 48 kHz stereo 16-bit, 23,040,044 bytes; 21 lines tempo 1.000, lines 5 / 21 / 24 at 1.010 / 1.048 / 1.059; gateway 429s retried (25–45 s waits); raw lines cached in `voice/line_NN.wav` |
| Audio | `./tools/bloodweave audio one-clock` | 1.0 s → `out/audio.wav` 5,760,000 frames, 48 kHz stereo 16-bit, 23,040,044 bytes (reads `voice/voice.wav`, mixes at −15.0 dB, masters) |
| Render | `./tools/bloodweave render one-clock` (`--preset print`) | 3600 frames at 1920×1080 @ 30 fps in **320.1 s** (~11.2 fps), 8 shutter taps, Hann 180°, dedup 0/3600; verify re-check 696 ms |
| Range render | `render one-clock out/range_test.mp4 --from f600 --to f690` | 90 frames [600..690) in 8.3 s (~10.8 fps) |
| Determinism | two renders of [600..630), `ffmpeg -f framemd5` | decoded frame MD5 `b07d3cbe…` identical; 2,909,475 bytes each |
| Master | `out/final.mp4` | 345,658,724 bytes · H.264 1920×1080 @ 30 fps + AAC 48 kHz stereo · 120.000 s · 23.0 Mb/s (video 22.8 Mb/s, audio 255 kb/s; audio PCM matches `out/audio.wav`) |
| Video QA | `./tools/bloodweave qa one-clock` → `out/qa-video.json` | **passed** · peak general flashes 1/s, red 0, violations 0, black head/tail 0, low-luma 0, **warnings 20** (frozen spans; 2708 of 3600 frames) with 4 holds; 23 warnings / 3226 frames without holds |
| Audio QA | `qa --audio out/audio.wav --json` | **passed** · −19.00 LUFS, max momentary −12.71 LUFS, −2.10 dBTP, LRA 3.73 LU, RMS −22.48 dBFS, stereo corr 0.9888, clicks 0, clipped 0, edges −90.25 / −89.88 dBFS, 11/11 checks true |
| Cut detector | `qa --video out/final.mp4 --sync out/audio.wav --json` | passed but `cuts: 0`, `matched: 0`: the detector sees none of the 23 dark typographic cuts; not sync proof |
| Cue sync | `./tools/bloodweave qa one-clock` → `out/qa-cues.json` (23 cut times from the plan) | **passed** · 23/23 cues matched within ±150 ms; 20 at delta 1.0 ms, cues 55.0 and 65.0 at 0.0 ms, cue 20.0 at −32.33 ms (frame 601 picked; audio onset 20.001 s) |
| QA runtime | `./tools/bloodweave qa one-clock` (four passes) | 81 s wall clock |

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

### What the long-form run caught (and how the skill changed)

One Clock passed `filmcheck`, the verifier (3600 frames, CLEAN, 0 findings, 0 warnings) and audio QA
(11/11) on its first run. The long run exposed five things the short films never showed; the
narration added later brought four more, listed after them:

| Finding | Cause | Change |
|---|---|---|
| Video QA: 23 frozen-span warnings (3226 / 3600 frames = 90 %), `passed: true` | Freeze QA flags any run of ≥ 30 frames whose cell-averaged MAD stays ≤ 0.0005. On a quiet 1080p typographic frame a moving dot, playhead or 22 px tile covers too little area to lift MAD above the floor, so almost every moving shot counts as frozen | Declared the 4 genuinely still ranges in the plan (`holds[]`): `filmcheck` validates them, prints them with `--holds`, and `bloodweave qa` passes each as `--hold FROM..TO`. Warnings fell 23 → 20 (2708 frames); the rest are small-area motion, advisory only |
| `qa --sync`: `cuts: 0, matched: 0` | The cut detector needs a large luma step (MAD ≥ 0.08 over local contrast); ink-to-ink cuts are far below it | Cue sync stays the gate for 2D typographic films: `--cues` from the plan matched 23/23 cuts within ±150 ms |
| Cue 20.0 reports `video_frame: 601`, `delta_ms: −32.33`; 20 cues at 1.0 ms, cues 55.0 and 65.0 at 0.0 ms | `--cues` pairs the audio onset with the frame of the **strongest luma step** in ±150 ms. The 20.0 s cut has a soft step; the next frame's step was larger. Audio onset is 20.001 s (+1 ms) | No film change; documented: read `audio_ms` with `delta_ms` on soft cuts. A `video_frame` one frame after the cue is not a sync error |
| 720p preview at CRF 17 was 18.8 MB | The 4–10 s template bitrate does not fit a 120 s type-and-grain film | Long preview: CRF 20 slow, AAC 128k → 6.1 MB; CRF 22 → 3.6 MB |
| `filmcheck` could not carry intentional holds | Freeze QA already had `--hold`, but the plan and launcher had no holds field | Added `holds[]` (`from_s`, `to_s`, `note`) to plan, checker (`holds.range`, `holds.order`), `filmcheck --holds` and `bloodweave qa`; launcher prints `warnings=N`; 9 → 12 VM tests (16 after narration) |
| First voice mix (voice added at 0.0 dB): QA still 11/11, but ticks lost about 19 dB against the tick-only master (gap RMS −40.8 vs −21.7 dBFS; a plain tick peaked at −28.2 dBFS) | `master_clean` rescales the whole mix to −19 LUFS; with speech across 87.4 s (73 %) of the film the voice set the loudness | Mixed the voice bus at −15.0 dB under the unmastered score (`Track.mix_buffer(voice, 0, −15.0)`): speech windows read −21.65 dBFS RMS, the voice sits about 12 dB above the ticks while speaking, the ticks sit 11.1 dB below the tick-only master (plain tick peak −13.1 dBFS in the gaps), cut accents stay at the −2.1 dBTP ceiling |
| TTS pacing: 5 lines exceeded the 4.45 s window on the first generation (tempo up to 1.22); line 24 (seven fragments) needed 1.87× | The gateway voice lengthens at sentence breaks and commas | Rewrote lines 3, 5, 13, 20, 23 and 24 with fewer breaks; final: 21 lines tempo 1.000, line 5 1.010, line 21 1.048, line 24 1.059 |
| Gateway answered 429 on some TTS calls | Google keys are rate-limited and recover within a minute | `tools/voice.py` waits 25–45 s and retries (6 attempts) and saves `voice/voice_meta.json` after every line; reruns skip cached lines (`--no-tts` rebuilds offline) |
| `film.json` had no place for narration | The plan carried audio cues only | Added optional `audio.voice` (`provider`, `gain_db`, `lines[]`), filmcheck rules `voice.lines` / `voice.text` / `voice.edge` / `voice.order` / `voice.fit` and 4 VM tests (12 → 16); One Clock 2125 → 2221 checks |

---

## What BloodWeave adds

| Layer | Lives here | Notes |
|---|---|---|
| Plan contract | `film.json` + `tools/filmcheck` | Canvas and frame math, beat-grid cuts, shot tiling, read-hold rule, act/scene coverage, intentional holds, audio cue plan, optional narration plan (`audio.voice`; rules `voice.lines`, `voice.text`, `voice.edge`, `voice.order`, `voice.fit`), quiet file edges, loudness range. Written in Blood with `std.json`; 16 VM tests; `--cuts` prints cut times and `--holds` prints hold ranges for QA. |
| Launcher | `tools/bloodweave` | Syncs `films/<slug>/main.blood` into the engine checkout as `src/examples/studies/<name>/main.blood` and drives `verify`, `beats`, `stills`, `render`, `voice` (TTS narration through `tools/voice.py`), `audio` and `qa` (video, audio, sync and cue QA; passes plan holds as `--hold`, prints `warnings=N`; sets `BLOODWEAVE_VOICE` when `voice/voice.wav` exists). |
| Setup | `tools/setup.sh` | Clones Bloodshot at the researched commit, adds the Windows `mkdir -m` shim, runs `./scripts/bloodshot setup`. |
| Workflow | `SKILL.md` + `references/01`–`08` | Director pipeline from brief to delivery: plan, Blood for films, 2D stage, 3D path (verified by film 2), sound, QA, long form, research notes. |
| Demo films | `films/the-quiet-interval/` · `films/amber-at-rest/` · `films/one-clock/` | 2D short, `Scene3D` 3D short and 2D long-form film, each with `film.json`, `main.blood`, `TREATMENT.md`, QA output (local). One Clock adds 24 TTS narration lines under `films/one-clock/voice/`. |
| Media kits | `docs/media/the-quiet-interval/` · `docs/media/amber-at-rest/` · `docs/media/one-clock/` | Poster, contact sheet, stills, 720p preview, QA JSON for each film. |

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

# 5. Run the long-form demo film (120 s, 3600 frames at 1080p30)
./tools/bloodweave check one-clock                      # 24 shots, 12 scenes, 4 acts, 24 voice lines, 2221 checks
./tools/bloodweave verify one-clock                     # 3600 frames, CLEAN, 668 ms
./tools/bloodweave render one-clock out/watch.mp4 --from f600 --to f690   # 90-frame range, ~8 s
./tools/bloodweave voice one-clock                      # narration TTS (FreeLLMAPI), cached in voice/; --no-tts rebuilds offline
./tools/bloodweave audio one-clock                      # score + narration -> out/audio.wav
./tools/bloodweave render one-clock                     # full master, 3600 frames, ~5.3 min at ~11 fps (346 MB)
./tools/bloodweave qa one-clock                         # four QA passes, ~81 s
```

Requirements: Git, curl, tar, Clang 16+ (LLVM 22.1.0 was used here), a GPU host that Bloodshot
supports, and about 1.5 GB for the engine checkout and toolchain. On Windows, use Git Bash and add
LLVM's `bin` to `PATH` (or set `BLOOD_CC`). Engine setup compiles native hosts, so the first
`setup` or `verify` can take several minutes. `./tools/bloodweave voice` also needs Python 3 with
numpy and FFmpeg on `PATH`; all other commands need only the tools above.

---

## Repository layout

```
bloodweave/
├── SKILL.md                     agent operating manual
├── README.md                    this file
├── CREDITS.md · LICENSE         attribution (Blood, Bloodshot, CineWeave are MIT) and MIT licence
├── references/
│   ├── 01-preproduction.md      film.json contract, read-hold rule, narration plan, filmcheck
│   ├── 02-blood-for-films.md    Blood used by film and tool code
│   ├── 03-stage-2d.md           2D stage: Scene, Painter, Stage, panels, text, layers, grade
│   ├── 04-scene3d.md            3D film path: Scene3D API, measured results from film 2, limits
│   ├── 05-sound.md              Track, cues, mastering, loops, audio QA, cue sync, TTS narration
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
├── films/one-clock/
│   ├── film.json                plan (120 s, 24 shots, 12 scenes, 4 acts, 4 holds, 285 cues, 24 voice lines)
│   ├── main.blood               film source (namespace bloodshot.one_clock, 2D stage, voice mix)
│   ├── voice/                   TTS narration: line_01..24.wav + voice_meta.json (voice.wav is git-ignored)
│   ├── TREATMENT.md             creative treatment + measured long-form facts
│   └── out/                     local master, WAV, QA JSON (git-ignored)
├── tools/
│   ├── bloodweave               launcher (bash)
│   ├── setup.sh                 engine setup helper (bash)
│   ├── voice.py                 TTS narration helper (Python 3 + numpy + FFmpeg): FreeLLMAPI -> voice/voice.wav
│   ├── win/mkdir                Git Bash `mkdir -m` shim
│   └── filmcheck/               Blood package: main.blood, filmcheck_tests.blood, package.blood
├── docs/media/the-quiet-interval/   poster, contact-sheet, stills/, preview-720p.mp4, QA JSON
├── docs/media/amber-at-rest/        poster, contact-sheet, stills/, preview-720p.mp4, QA JSON
└── docs/media/one-clock/            poster, contact-sheet (24 frames), 12 stills, preview-720p.mp4, QA JSON
```

---

## The plan contract in one screen

`film.json` must state:

- **canvas**: even `width_px` / `height_px`, delivery `fps` (24/25/30/48/50/60), `duration_s`
- **tempo**: `bpm`, `beats_per_bar`, `beats`, with `duration_s = beats × 60 / bpm`
- **acts[]** and **scenes[]**: contiguous ranges over the shots (scenes are required above 12 shots)
- **holds[]** (optional): intentional still ranges `from_s`, `to_s` (ascending, inside the film),
  passed to picture QA as `--hold`
- **shots[]**: `start_s`, `end_s`, whole `start_beat`, `end_beat`, `camera`, `lighting`, `story`,
  `seen`, `hero_s`, and every display line (`text`, `size_pt`, `reveal_s`)
- **voice** (optional): narration plan `provider`, `gain_db`, `lines[]` (`at_s`, `text`)
- **audio**: `bpm`, `target_lufs` in −24..−12, `true_peak_dbtp` ≤ −1.0, and `cues[]`

`filmcheck` then enforces: shots tile `[0, duration]` with no gap; cuts on whole beats; shot length
1.0–8.0 s; read-hold for display lines of 22 pt or more; a cue within 0.02 s of every cut; no cue in
the first or last 20 ms; cue kinds from a fixed set; scenes inside acts and covering every shot;
holds ordered and inside the film; narration lines inside the film, in ascending order and inside
their time window (`voice.edge`, `voice.order`, `voice.fit`).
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

- **No human playback review.** From the masters, 6 frames per short film were reviewed visually.
  For One Clock, 24 hero frames decoded from the master at 480 × 270 in the contact sheet, eight
  960 × 540 review stills and two 720p preview frames were viewed; the 12 full-size kit stills
  were exported from the master but not opened one by one. Test stills during look development
  and two 1:1 crops for the 3D film were also viewed. Automated checks covered all frames of all
  three films. No one watched or listened to any film in full; play the previews before calling
  the mix and pacing final. No one has heard One Clock's narration: the 24 TTS lines were checked
  by numbers only (text, line windows, levels, speech duration, master balance), so voice choice,
  pronunciation and masking are not judged by ear.
- **Platform.** Everything here was run on Windows 10 x64 with Git Bash. Linux and macOS paths
  follow the upstream Bloodshot setup docs and were not run on this machine. Bloodshot on Windows
  needs LLVM/Clang and the `tools/win/mkdir` shim; `tools/bloodweave` handles the shim.
- **Upstream is moving.** Blood is pre-alpha and Bloodshot 0.1.0 promises no backward compatibility
  before 1.0. `tools/setup.sh` pins the commit this repo was built against. Newer `dev` commits
  may rename or change APIs.
- **Film-level warnings.** Video QA passes with 4 frozen-span warnings on The Quiet Interval,
  1 on Amber, at Rest (frames 89–119, the rest hold) and 20 on One Clock (23 before 4 declared
  holds; 2708 of 3600 frames). Freeze QA calls a run of ≥ 30 frames frozen when cell-averaged MAD
  stays ≤ 0.0005; on a quiet 1080p typographic film, small moving elements do not lift it. The
  warnings are advisory and the gate passes, but `--strict-health` would fail. Declare true still
  ranges in `holds[]`. Audio QA passes all 11 checks on all three films.
- **Cut-sync detector.** On both 2D films `qa --sync WAV` detected 0 picture cuts on the soft
  dark-to-dark cuts, so sync is measured with `--cues` (3/3 at 1.0 ms; One Clock 20 at 1.0 ms,
  cues 55.0 and 65.0 at 0.0 ms, one soft cut at −32.33 ms). On the 3D film the cut detector
  matched the single cut at frame 60 (offset −1.00 ms) and `--cues` matched the 2.0 s cue (delta
  1.0 ms). On soft cuts `--cues` can pair the audio with the next frame (One Clock cue 20.0:
  frame 601, delta −32.33 ms, audio onset 20.001 s); read `audio_ms` with `delta_ms`.
- **Long form is proven on 2D only.** One Clock is 120 s, 1920×1080 @ 30 fps, 8 shutter taps:
  3600 frames verify CLEAN in 668 ms, render in 320.1 s (~11.2 fps), master 345.7 MB at
  `--preset print`, `qa` 81 s, audio 1.0 s (score + narration). No 3D film has been made longer
  than 4 s.
- **TTS narration.** One Clock's narration needs FreeLLMAPI (`FREELLMAPI_KEY`, local gateway at
  `http://127.0.0.1:31415/v1`); the voice is the gateway default (routed to `google`), and the
  gateway answered 429 on some calls during generation (the tool retries after 25–45 s). 21 lines
  play at tempo 1.000 and 3 are time-fitted at 1.010–1.059×. Only the raw lines
  (`voice/line_NN.wav`, 24 kHz mono) and `voice_meta.json` are tracked; `voice.wav` is rebuilt by
  `./tools/bloodweave voice one-clock --no-tts`. No other film has narration, and the film builds
  without `voice.wav` (tick score only).
- **3D demo scope.** Film 2 exercises the core `Scene3D` path on the Windows D3D12/wgpu host:
  mesh builders, scalar clearcoat material, 50 mm lens, two area lights, constant environment,
  in-path camera and object blur, 2D text overlay and `CinemaGrade`. Simulation, textures, HDRIs,
  grain/`rolling_sphere`, glTF and Linux/macOS 3D hosts are not exercised. The CPU verifier audits
  the text overlay and timeline only; it does not audit the 3D plate (its budget counters read 0
  triangles), so plate quality relies on stills, crops and video QA.
- **Master and preview size.** `out/final.mp4` is 20.3 MB (The Quiet Interval), 3.5 MB (Amber, at
  Rest) and 345.7 MB (One Clock); masters stay out of git. Tracked previews are 720p: 1.2 MB,
  0.65 MB and 6.1 MB. Media kits were transcoded from the masters with FFmpeg: libx264 CRF 17 and
  AAC 160k for the short films, CRF 20 slow and AAC 128k for the 120 s film (CRF 17 gave 18.8 MB;
  CRF 22 gave 3.6 MB).

---

## Credits and licence

MIT © 2026 takimdigital. Built on [Blood](https://github.com/anomalyco/blood) and
[Bloodshot](https://github.com/anomalyco/bloodshot) by Anomaly (MIT), and on the workflow of
[CineWeave](https://github.com/takimdigital/cineweave). See [`CREDITS.md`](CREDITS.md).
