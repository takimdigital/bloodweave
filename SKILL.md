---
name: bloodweave
description: Code-only film production in Blood, rendered by Bloodshot. Use when the user asks for a film, title sequence, kinetic type piece, explanatory short, 3D or 2D motion piece, or audio-synced animation that must be built from code with the Blood language and the Bloodshot engine: plan-first film.json, Blood film source, CPU verification, deterministic GPU render, procedural sound, QA and delivery.
---

# BloodWeave — Films in Blood, Rendered by Bloodshot

BloodWeave is a director workflow for films that are **written as programs in Blood** and **rendered
by Bloodshot**. One plan (`film.json`), one film source (`main.blood`), one clock, one mastered
soundtrack, and a gate ladder that checks the plan, the code, the frames, the sound and the file
before anything is called finished.

**Start here:**

1. Read [`references/08-research-blood-and-bloodshot.md`](references/08-research-blood-and-bloodshot.md)
   if you are new to Blood or Bloodshot. It explains the language, the engine and the model.
2. Read [`references/01-preproduction.md`](references/01-preproduction.md) before writing a plan.
3. Copy a demo film folder as a template: `films/the-quiet-interval/` (2D stage, 10 s),
   `films/one-clock/` (2D stage, 120 s long-form, acts and scenes) or `films/amber-at-rest/`
   (3D path, `Scene3D`).
4. Run `./tools/setup.sh` once, then `./tools/bloodweave doctor`.

This file is the operating manual. Open only the reference you need:

| Reference | Use it for |
|---|---|
| [`references/01-preproduction.md`](references/01-preproduction.md) | Brief → logline → beat sheet → `film.json`; the plan contract; the read-hold rule; `filmcheck` |
| [`references/02-blood-for-films.md`](references/02-blood-for-films.md) | Blood for film authors: modules, structs, `Option`, `fails`/`?`, services, closures, tests, JSON, the compiler errors you will meet |
| [`references/03-stage-2d.md`](references/03-stage-2d.md) | The 2D stage: `Scene<T>`, `Painter`, `Stage`, panels, type, layers, easing, beats, grade, and the 2D motion rules |
| [`references/04-scene3d.md`](references/04-scene3d.md) | The 3D path: `Scene3D` calls used by film 2, meshes, cameras, lights, materials, path tracing, text over 3D, simulation map, and what is measured |
| [`references/05-sound.md`](references/05-sound.md) | Sound: `audio.sfx.Track`, cue design, mastering, quiet edges, loops, audio QA, cue sync, TTS narration |
| [`references/06-qa-delivery.md`](references/06-qa-delivery.md) | The gate ladder: `verify`, stills review, render, `qa`, what each JSON field means, the media kit, Windows notes |
| [`references/07-long-form.md`](references/07-long-form.md) | Long films: acts → scenes → shots, read time, holds, audio sections, rendering in ranges, chaptered delivery; measured on One Clock (120 s) |
| [`references/08-research-blood-and-bloodshot.md`](references/08-research-blood-and-bloodshot.md) | Research notes: what Blood and Bloodshot are, what their authors are building, what we measured, what we did not use |

---

## 1. Non-negotiable rules

1. **One clock.** A film is a pure function from time to frame: `t_ns -> Frame`. Build the rig,
   assets and sound once; draw from `sample.t_ns`. Seed all variation. A seek, a verifier run and a
   shutter sample must agree.
2. **Write the plan first.** No film code before `film.json` passes `./tools/bloodweave check <slug>`.
   The plan names the canvas, tempo, acts, scenes, shots, display text and audio cues.
3. **Cut on whole beats.** Every cut sits on an integer beat; every cut has an audio cue within
   0.02 s. Shots tile the timeline with no gap. A shot is 1.0–8.0 s long.
4. **Text earns its read time.** Every display line of 22 pt or more must stay readable for at
   least `max(0.6, min(0.9 + chars/24, 0.62 × shot_duration))` seconds.
5. **Silence is the default.** No room tone, hiss or bed unless the brief asks for it. Both file
   edges stay quiet: no cue in the first or last 20 ms. Master once. Narration is opt-in: only
   when the brief asks for a narrator (plan `audio.voice`, reference 05 §7).
6. **Verify before you look, look before you render, QA before you deliver.** `verify` reaches
   `CLEAN`; stills are approved; the master passes video QA, audio QA and cue sync. Declare every
   intentional still range in the plan (`holds[]`) so freeze warnings mean something.
7. **Only Blood, with one helper.** Films, tools and tests are written in Blood. Shell scripts
   only glue commands together (`tools/setup.sh`, `tools/bloodweave`). The one exception is
   `tools/voice.py` (Python 3 with numpy, plus FFmpeg): it fetches TTS lines from FreeLLMAPI and
   assembles `voice.wav`; no film logic lives there.
8. **Say what you checked.** Report what ran, what passed, and what no one watched.

## 2. The pipeline

| Step | Department | Output | Gate |
|---|---|---|---|
| 1 | Plan | `films/<slug>/film.json` + `TREATMENT.md` | `bloodweave check <slug>` → PASS |
| 2 | Film code | `films/<slug>/main.blood` | `bloodweave verify <slug>` → CLEAN |
| 3 | Look | stills at hero frames | eyes on the frames |
| 4 | Sound | synthesized WAV (+ TTS narration when planned) through the film | audio QA → passed |
| 5 | Render | `out/final.mp4` (`--preset print`) | `bloodweave qa <slug>` → passed |
| 6 | Deliver | media kit in `docs/media/<slug>/` | checklist in §9 |

## 3. `film.json` — the plan contract

The plan is the film in words and numbers. `tools/filmcheck` (written in Blood) validates it. The
fields it requires:

- **meta**: `slug`, `title`, `logline`
- **canvas**: `width_px`, `height_px` (even), `fps` (24/25/30/48/50/60), `duration_s`
- **tempo**: `bpm`, `beats_per_bar`, `beats`; `duration_s` must equal `beats × 60 / bpm`
- **acts[]** (optional): `id`, `title`, `start_s`, `end_s`, `job`; contiguous, first starts at 0,
  last ends at the film end
- **scenes[]** (optional up to 12 shots, required above): `id`, `title`, `act`, `shots` `[first,last]`,
  `start_s`, `end_s`, `world`, `summary`; contiguous, cover every shot
- **holds[]** (optional): `from_s`, `to_s`, optional `note`; intentional still ranges in ascending
  order inside the film; `bloodweave qa` passes each as `--hold FROM..TO` to freeze QA
- **shots[]**: `id`, `title`, `start_s`, `end_s`, `start_beat`, `end_beat`, `camera`, `lighting`,
  `story`, `seen`, `hero_s`, `text[]` (`text`, `size_pt`, `reveal_s`)
- **audio**: `bpm` (same as tempo), `target_lufs` (−24..−12), `true_peak_dbtp` (≤ −1.0),
  `mastering`, `cues[]` (`t_s`, `kind`, optional `accent`, `note`), optional `voice` (`provider`,
  `gain_db`, `lines[]` of `at_s`, `text`; narration, checked by `voice.lines`, `voice.text`,
  `voice.edge`, `voice.order`, `voice.fit`)

Cue kinds: `tick`, `riser`, `impact`, `whoosh`, `chime`, `sweep`, `bed`. Unknown JSON keys are
ignored; a missing required field fails with a `json` finding.

Full details and a template: [`references/01-preproduction.md`](references/01-preproduction.md).

## 4. Film code pattern

Every film follows the same shape (2D short: `films/the-quiet-interval/main.blood`; 2D long:
`films/one-clock/main.blood`; 3D: `films/amber-at-rest/main.blood`):

```blood
namespace bloodshot.the_quiet_interval

priv fn clock() -> bloodshot.BeatGrid { bloodshot.BeatGrid.new(96.0) }

@derive(Copy, Eq, Show)
priv struct Sheet { title_w: f32, /* measured text widths from exact_advance */ }

impl bloodshot.Painter for Sheet {
    fn draw(r: Sheet, sample: bloodshot.Sample, mut stage: bloodshot.Stage, mut v: ui.View<bloodshot.PreviewMsg>) {
        let t_ns = sample.t_ns
        let g = clock()
        v.stack("root", ui.Box { style: ..., w: ui.Sizing.Fill, h: ui.Sizing.Fill }) { mut v =>
            stage.set_cinema_grade(bloodshot.gpu.CinemaGrade.apple_dark().with_grain_frame(sample.frame, 0u64))
            // draw from t_ns only: panels, text, discs, layers
        }
    }
}

priv fn build_scene(path: Option<str>) -> bloodshot.Scene<Sheet> needs { std.sys.Fs, bloodshot.TextHost } fails { bloodshot.Error } {
    // Seq timeline, audio.sfx.Track -> WAV -> AudioClip.single
    bloodshot.Scene<Sheet> {
        title: "...", duration_ns: 10_000_000_000,
        tl: seq.compile_timeline()?, spec: bloodshot.CanvasSpec { shutter_samples: bloodshot.SubSamples(8u8), ..bloodshot.CanvasSpec.hd1080p60() },
        rig: Sheet { title_w: bloodshot.exact_advance("THE QUIET INTERVAL", 64.0, ui.FACE_SEMIBOLD) },
        cuts: [g.beat_ns(4), g.beat_ns(8), g.beat_ns(12)],
        auto_glide: true, audio: clips,
    }
}

pub fn main() -> u8 {
    provide { bloodshot.FilmHost } { run(std.os.args()) }
}
```

Rules inside `draw`:

- Measure text once (`bloodshot.exact_advance`) and store widths in the rig struct. Never measure in
  `draw`.
- Start every element on the cut frame with a visible seed; never grow from zero size into view.
- Prefer constant-speed glides for continuous motion; avoids `jiggle` findings from stop-start eases.
- Declare every hard cut in `Scene.cuts`.
- Advance grain every frame: `.with_grain_frame(sample.frame, 0u64)`.
- No `t`-dependent branching that changes a node's existence without a cut; a node that disappears
  mid-shot must fade to alpha 0 first.
- Long form: one `draw` picks the shot with `k = min(t_ns / SHOT_NS, 23)` and passes the local time
  `lt = t_ns − k × SHOT_NS` and progress `u` to a per-shot helper. Use keyed loops (`"vf$i"`,
  `"gate_ring$i"`) and declare still ranges under `holds[]`. `films/one-clock` keeps peak use at 69
  quads and verifies 3600 frames in 668 ms.
- Narration (optional): read `BLOODWEAVE_VOICE` (`std.sys.Env` in `build_scene`'s `needs`),
  `bloodshot.read_wav(voice_path)?`, then `track.mix_buffer(voice, 0u64, VOICE_GAIN_DB)` before
  `track.master_clean(target_lufs, ceiling)`. The launcher exports the variable when
  `films/<slug>/voice/voice.wav` exists (`films/one-clock/main.blood`, `VOICE_GAIN_DB = -15.0`).

For a 3D film (`films/amber-at-rest/main.blood`):

- Build meshes with `let g = bloodshot.Geometry3D {}` and `g.add(Mesh3D.…)`, store the returned
  `MeshId`s in the rig, and pass `geometry: move g` to `Scene`.
- In `draw`, call `stage.scene3d.begin_shutter(open, close, Trace3D { … })`, then `instance` for
  static meshes, `moving_instance_trs` for moving ones (pose at shutter open and close), and
  `area_light`; model in metres.
- Keep 1 outer shutter tap; blur is in-path. Use `CanvasSpec { fps: bloodshot.Fps(30u32), ..hd1080p60() }`
  for 30 fps.
- Type over the plate is ordinary `draw_text`; call `stage.plate_ground_full(color)` with the
  dark plate tone for the contrast audit, and keep labels on dark parts of the real picture.
- The verifier audits the text overlay, not the 3D plate: check plate quality on stills, 1:1
  crops and video QA.

## 5. Sound rules that pass QA

- Build the track once from the same `BeatGrid` the picture uses:
  `audio.sfx.Track.new(duration_ns, 48000u32)` → `add_harmonic_tick`, `add_anticipation_riser`,
  `add_cinema_impact` → `master_clean(target_lufs, ceiling)` → `bloodshot.write_wav_i16(path, buf)?`.
- No cue in the first 20 ms or the last 20 ms of the file (edge-chop check needs both edges quiet).
- Put a cue within 0.02 s of every cut.
- Target loudness between −24 and −12 LUFS (the demo uses −19.0), true peak at or below −1.0 dBTP.
- Verify with `bloodshot qa --audio out.wav --json` (all 11 checks true) and
  `bloodshot qa --video final.mp4 --audio out.wav --cues "t1,t2,t3" --json` for cut sync.
- Narration is optional: add `audio.voice` to the plan, run `./tools/bloodweave voice <slug>`
  (FreeLLMAPI TTS → `films/<slug>/voice/voice.wav`), mix with the film's `VOICE_GAIN_DB` (plan
  `audio.voice.gain_db`; −15.0 on One Clock) before the master. `master_clean` rescales the whole
  mix, so measure the tick/voice balance; QA does not hear the voice.
- Detailed guidance: [`references/05-sound.md`](references/05-sound.md).

## 6. Review loop

```sh
./tools/bloodweave check the-quiet-interval          # plan
./tools/bloodweave verify the-quiet-interval         # CPU verifier, all frames
./tools/bloodweave stills the-quiet-interval f108,f258,f336,f464,f540
./tools/bloodweave render the-quiet-interval films/the-quiet-interval/out/final.mp4 --from f0 --to f60   # 1 s watch test
./tools/bloodweave render the-quiet-interval         # full master, --preset print
./tools/bloodweave audio the-quiet-interval          # out/audio.wav
./tools/bloodweave qa the-quiet-interval             # video, audio, sync and cue QA JSON -> out/

./tools/bloodweave check amber-at-rest               # 3D film: plan (133 checks)
./tools/bloodweave verify amber-at-rest              # CPU verifier, all 120 frames
./tools/bloodweave stills amber-at-rest f30,f75,f99 --size 960x540 --scale 1
./tools/bloodweave render amber-at-rest              # full master, 1080p30, ~1.1 fps
./tools/bloodweave audio amber-at-rest               # out/audio.wav
./tools/bloodweave qa amber-at-rest                  # video, audio, sync and cue QA JSON -> out/

./tools/bloodweave check one-clock                   # 2D long film: plan (2221 checks, 4 holds, 24 voice lines)
./tools/bloodweave verify one-clock                  # CPU verifier, all 3600 frames (668 ms)
./tools/bloodweave stills one-clock f78,f375,f675,f978 --size 960x540 --scale 1
./tools/bloodweave render one-clock out/watch.mp4 --from f600 --to f690   # 90-frame range, 8.3 s
./tools/bloodweave voice one-clock                   # narration (FreeLLMAPI TTS), cached in voice/
./tools/bloodweave render one-clock                  # full master, 3600 frames, ~11 fps (5–6 min)
./tools/bloodweave audio one-clock                   # score + voice -> out/audio.wav (1.0 s)
./tools/bloodweave qa one-clock                      # four QA passes, ~81 s
```

Look at the stills before a full render. Look at the contact sheet after. Report what you saw.

## 7. QA gates — what "done" means

| Gate | Pass condition | Evidence in this repo (Quiet Interval 10 s · Amber, at Rest 4 s · One Clock 120 s) |
|---|---|---|
| Plan | `PASS filmcheck ... 0 findings` | 209 checks · 133 checks · 2221 checks (24 shots, 12 scenes, 4 acts, 4 holds, 24 voice lines), 0 findings each |
| Verifier | `CLEAN (N frames, 0 findings)` | 600 frames, 72 ms · 120 frames, 21–22 ms · 3600 frames, 668 ms |
| Render | exit 0, expected frame count and size | 600 f 1080p60, 51.3 s · 120 f 1080p30, 104.6 s · 3600 f 1080p30, 320.1 s (~11.2 fps) |
| Video QA | `passed: true`, no flash violations, no black head/tail | passed, 4 frozen warnings · passed, 1 frozen warning (frames 89–119) · passed, 20 frozen warnings (23 before 4 holds); 0 flash violations |
| Audio QA | `passed: true`, all 11 checks true | −19.14 · −19.03 · −19.00 LUFS; −2.10 dBTP each; 0 clicks each; One Clock voice mixed at −15.0 dB under the ticks |
| Cue sync | `passed: true`, cues within ±150 ms | 3/3, 1.0 ms · 1/1, 1.0 ms · 23/23 (20 at 1.0 ms, 2 at 0.0 ms, one soft cut at −32.33 ms) |
| Cut detector (`--sync`) | `passed: true` | 0 cuts · 1 cut, −1.00 ms · 0 cuts detected (use `--cues`) |
| Eyes | stills and contact sheet reviewed | 6 + 6 + 24 hero frames from the masters; 8 review stills + 2 preview frames for One Clock; 1:1 crops for 3D |

Details and field-by-field reading: [`references/06-qa-delivery.md`](references/06-qa-delivery.md).

## 8. Commands

`tools/bloodweave` is the short path. It syncs `films/<slug>/main.blood` into the engine checkout
as `src/examples/studies/<name>/main.blood` and runs the upstream script with the current checkout.

| Command | What it does |
|---|---|
| `./tools/bloodweave doctor` | Print engine path, compiler path, host and films |
| `./tools/bloodweave check <slug>` | Build `tools/filmcheck` with Blood and check `film.json` |
| `./tools/bloodweave verify <slug>` | Sync, build, run the CPU verifier (and audio QA; mixes `voice/voice.wav` when present) |
| `./tools/bloodweave stills <slug> [frames] [flags]` | Render chosen stills to `out/stills/` |
| `./tools/bloodweave render <slug> [out] [flags]` | Render the master (`--preset print`), default `out/final.mp4` |
| `./tools/bloodweave audio <slug> [wav]` | Export the mastered WAV (score + `voice/voice.wav` when present), default `out/audio.wav` |
| `./tools/bloodweave voice <slug> [--force\|--no-tts]` | Generate narration from `audio.voice.lines` through FreeLLMAPI into `films/<slug>/voice/voice.wav` (needs `FREELLMAPI_KEY`; cached lines let `--no-tts` rebuild offline) |
| `./tools/bloodweave qa <slug>` | Video, audio, sync and cue QA JSON into `out/`; cut times come from `film.json` through `filmcheck --cuts`, intentional holds through `filmcheck --holds` (passed as `--hold`); prints `warnings=N` |
| `./tools/bloodweave beats <slug> [dir]` | Beat and midpoint stills from the engine |
| `./tools/bloodweave raw <slug> [flags]` | Run the built film binary with any of its flags |

Environment: `BLOODSHOT_DIR` points at the engine checkout (default `$HOME/.bloodweave/bloodshot`);
`BLOOD_BIN` overrides the Blood compiler. On Windows, `tools/bloodweave` sources the engine's
`target/win/env.sh`, adds `tools/win` to `PATH` (an `mkdir -m` shim for Git Bash) and uses `.exe`
suffixes. Tests for the filmcheck tool: `cd tools/filmcheck && blood test --engine vm` (16 tests).
`filmcheck --holds <film.json>` prints the plan's hold ranges for QA (`25.0..30.0,...`).
`FREELLMAPI_KEY` (and the FreeLLMAPI app at `http://127.0.0.1:31415/v1`; override with
`FREELLMAPI_URL`) is needed only for `voice`. The launcher sets `BLOODWEAVE_VOICE` for `verify`,
`audio`, `render` and `raw` when `films/<slug>/voice/voice.wav` exists.

## 9. Delivery checklist

- [ ] `film.json` passes `bloodweave check`
- [ ] `main.blood` passes `bloodweave verify` (CLEAN, zero findings)
- [ ] `TREATMENT.md` lists the measured results, including what was not checked
- [ ] Stills reviewed; contact sheet built from the final master
- [ ] `out/final.mp4` rendered with `--preset print`; frame count and duration match the plan
- [ ] `bloodweave qa` saved `qa-video.json`, `qa-audio.json`, `qa-sync.json` in `out/` (3D films: plate checked on stills and 1:1 crops; verifier does not audit it)
- [ ] Every intentional still range is listed in `film.json` `holds[]`; remaining freeze warnings are explained
- [ ] Cue sync measured with `--cues` (or explain why not)
- [ ] Narration (if planned): lines heard by a person; text matches the plan; balance checked in gaps and speech
- [ ] `docs/media/<slug>/` holds poster, contact sheet, stills, 720p preview and QA JSON
- [ ] README and treatment state only observed results
- [ ] `films/<slug>/out/` stays out of git (`.gitignore`)

## 10. Compatibility and limits

- Upstream: Blood 0.0.29; Bloodshot `dev` at commit `cecea40969d42a315b28e7c5cb88c9ad75d879b6`
  (Bloodshot 0.1.0 warns it will change before 1.0; Blood is pre-alpha).
- Verified on this machine: Windows 10 x64 with Git Bash, LLVM 22.1.0 clang, NVIDIA RTX 3070
  (D3D12/wgpu host), 16 threads, 40 GB RAM. Linux and macOS paths follow the upstream setup docs
  and were not run here.
- Three films ship here: the 2D stage film The Quiet Interval (10 s), the `Scene3D` film Amber,
  at Rest (4 s) and the 2D long-form film One Clock (120 s, 3600 frames, 4 acts, 12 scenes, 24
  shots). The 3D path is verified on Windows only; simulation, textures, HDRIs,
  grain/`rolling_sphere`, glTF and macOS/Linux 3D hosts are not exercised. No 3D film has been made
  at long-form length.
- The CPU verifier does not audit the 3D plate (budget counters read 0 triangles for the 3D film);
  plate quality and motion rest on stills, 1:1 crops and video QA.
- On both 2D films `qa --sync WAV` found 0 picture cuts (the cut detector needs a large luma step;
  dark typographic cuts are below it), so cue sync is measured with `--cues` from the plan's cut
  times. On the 3D film the cut detector matched the single cut (frame 60, −1.00 ms) and `--cues`
  matched the 2.0 s cue (1.0 ms). `bloodweave qa` runs both.
- `--cues` picks the frame with the strongest luma step inside ±150 ms, not always the cue frame:
  on One Clock 20 of 23 cues pair at 1.0 ms, cues 55.0 and 65.0 at 0.0 ms, and cue 20.0 s pairs
  with frame 601 (20.033 s) and shows −32.33 ms while the audio onset is 20.001 s. Read `audio_ms`
  with `delta_ms` on soft cuts.
- Video QA reports frozen-frame warnings on all three films: 4 (Quiet Interval), 1 (Amber, at
  Rest, frames 89–119) and 20 on One Clock (23 before 4 declared holds). On a quiet 1080p
  typographic shot, small moving elements do not lift cell-averaged MAD above 0.0005, so nearly
  every shot counts as frozen (2708 of 3600 frames on One Clock). The gate passes; `--strict-health`
  would fail. Declare true stills in `holds[]` and explain the rest.
- The frames of no film were reviewed one by one; automated checks covered all of them. For One
  Clock, 24 hero frames (the contact sheet built from the master), eight 960×540 review stills and
  two 720p preview frames were viewed; the 12 full-size kit stills were exported but not opened.
  No one watched or listened to the full 2-minute playback. No one heard One Clock's 24 TTS lines:
the narration was checked by numbers only (text, line windows, levels, speech duration, master
balance), so voice choice, pronunciation and masking are not judged by ear.
- 3D render cost scales with samples: 120 frames at 1080p30 took 59.0 s at spp 16 / 2 denoise
  passes and 104.6 s at spp 32 / 3 denoise passes (~1.1 fps). 2D long form cost: 3600 frames at
  1080p30 with 8 shutter taps took 320.1 s (~11.2 fps); the master is 345.7 MB at `--preset print`;
  `qa` took 81 s. The 120 s 720p preview uses CRF 20 (6.1 MB; CRF 17 was 18.8 MB).
