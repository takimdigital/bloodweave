# 07 · Long form

The short demo films are 10 seconds (2D) and 4 seconds (3D). The first long film is **One Clock**
(`films/one-clock/`): 120.0 s, 1920×1080 @ 30 fps, 120 BPM, 240 beats, 60 bars, 4 acts, 12 scenes,
24 shots, 23 cuts, 285 audio cues, 24 narration lines. It went through the whole ladder on this
machine and is the measured reference for this reference page. `filmcheck` enforces the
long-form rules (acts, scenes, coverage, read-hold, holds, narration plan) with 16 VM tests.

> **Status.** Measured on One Clock (2D, 2 minutes, Windows 10 / RTX 3070): plan PASS (2221
> checks, 0 findings), verifier CLEAN (3600 frames, 668 ms), render 3600 frames in 320.1 s
> (~11.2 fps), audio 1.0 s (score + narration), QA 81 s, master 345.7 MB. Not measured: a 3D long
> film, chaptered multi-part rendering, human playback review of the full film, and listening
> tests of the narration.

## 1. When short stops

- **Up to 12 shots:** a plan may omit scenes. Acts are optional too.
- **More than 12 shots:** `filmcheck` requires `scenes` that cover every shot in order
  (`scenes.cover`). This is the point where a single sequence stops being one idea.
- **Past about 60 s:** split the film into acts. Each act has a job in the story, starts and ends
  on a bar line, and ends at the start of the next.

## 2. Structure: acts → scenes → shots

| Level | Size guide | What it holds | In `film.json` |
|---|---|---|---|
| Act | 20–60 s | A turn in the argument (setup / development / answer) | `acts[]`: `id`, `title`, `start_s`, `end_s`, `job` |
| Scene | 2–4 shots | One world, one location, one idea | `scenes[]`: `id`, `title`, `act`, `shots` `[first,last]`, `start_s`, `end_s`, `world`, `summary` |
| Shot | 1.0–8.0 s | One image, one change, one set of display lines | `shots[]`: beats, camera, lighting, story, seen, hero_s, text |

Measured examples:

- **One Clock, 120 s at 120 BPM:** 240 beats = 60 bars. 4 acts × 60 beats (30 s) = 12 scenes ×
  20 beats (10 s) = 24 shots × 10 beats (5 s). Cuts every 5 s; scene turns every 10 s; act turns
  at 30, 60 and 90 s. In the plan, every scene is a two-shot range `[1,2]`, `[3,4]`, … `[23,24]`.
  `duration_s = 240 × 60 / 120 = 120.0`.
- Smaller shape for a 100 s film: 200 beats = 50 bars, say 3 acts, 9 scenes, 29 shots.

`shots` in a scene is always two numbers, `[first, last]`; a scene may span 2, 3 or 4 shots. A
5 s shot is the easy case for the read-hold rule, but it needs 24 distinct ideas to stay alive.

## 3. Planning beats and cuts at length

- Choose the tempo and total beats so `beats × 60 / bpm = duration_s` is exact. Beat 0 is at t = 0.
- Put act and scene boundaries on bar lines. Put every cut on a whole beat; bar-line cuts are
  easiest to remember and to sync (ticks, risers, impacts). One Clock uses a cut every 10 beats:
  the scene turns (every 20 beats) land on bar lines, and the twelve shot cuts between them fall
  on beat 2 of a bar.
- `filmcheck` rules for scenes: `shots` is `[first, last]`; scene 1 starts at shot 1; each next
  scene starts one shot after the previous; the last ends at the final shot; `start_s` / `end_s`
  equal the first and last shot times; the scene sits inside its act; every shot is covered.
- Acts: first starts at 0, contiguous, last ends at `duration_s`, unique ids, each with `job`,
  `title` and `start_s < end_s`.
- Shot length stays 1.0–8.0 s. A long hold without a cut needs a written in-shot move in `camera`.

## 4. Read time and holds at length

The read-hold rule from reference 01 applies to every line of 22 pt or more:

```
required  = max(0.6, min(0.9 + chars / 24, 0.62 × shot_duration))
available = shot_duration − reveal_s + 0.05
```

Consequences for long films:

- In a 5 s shot the cap is 3.1 s and a 40-character line needs `0.9 + 40/24 = 2.57 s`. With
  `reveal_s = 0`, `available` is 5.05 s, so every One Clock line passes easily. A 2–3 s shot
  forces staggered reveals and short lines.
- Keep one big display line per shot in dense passages; move supporting lines to 12–20 pt labels
  (the read-hold rule starts at 22 pt).
- `reveal_s` buys nothing for the hold if the line is still on screen: the formula subtracts it.
  Reveal late only when the text leaves early or the shot is long. One Clock reveals all text at
  0 and moves the diagram instead.

**Holds (`holds[]`).** Video QA calls a run of ≥ 30 frames frozen when its cell-averaged MAD stays
≤ 0.0005, and passes with warnings. On a quiet 1080p typographic film, a moving dot, playhead or
22 px tile covers too little of the frame to lift MAD over that floor: One Clock first reported
23 frozen spans covering 3226 of 3600 frames (20 whole shots plus parts of shots 5, 13 and 24;
shot 3 had none), while passing. Declare the ranges that are truly still:

```json
"holds": [
  { "from_s": 25.0, "to_s": 30.0, "note": "shot 6 is a still panel" },
  { "from_s": 87.6, "to_s": 90.0, "note": "shot 18 holds after the fill lands" }
]
```

`filmcheck` checks `holds.range` (`to_s > from_s`, inside `[0, duration_s]`) and `holds.order`
(ascending, no overlap), prints the ranges with `--holds`, and `./tools/bloodweave qa` passes each
as `--hold FROM..TO` to the engine's picture QA. One Clock declared 4 holds (two still shots, the
last 2.4 s of shot 18, the last 4.4 s of the end card): warnings dropped 23 → 20, frozen frames
3226 → 2708, `passed` stayed true. The other 20 spans were in moving shots; they stay as advisory
warnings. Do not declare moving shots as holds to silence the metric.

## 5. Film structure at length

- **One `draw`, one shot switch.** One Clock keeps the whole film in one `Painter.draw`: corners
  and headline helpers draw the frame furniture, then `k = min(t_ns / SHOT_NS, 23)` selects a
  per-shot helper and passes `lt = t_ns − k × SHOT_NS` and `u = lt / 5 s`. Every helper takes `lt`
  or `u`, so each shot is still a pure function of time.
- **A small rig.** Measure text once in `build_scene` (title, subline, kicker, footer, counts,
  labels); the rig holds `f32` widths. One Clock stores the advance of each centred line (end-card
  kicker, title, subline and footer; the four QA gate labels), and centres each line with its own
  width (`480.0 - r.title_w * 0.5`).
- **Keyed loops.** Repeating elements take keys built from the loop index: `"vf$i"`, `"act$i"`,
  `"gate_ring$i"`, `"mini${col}_1_bar$j"`. The verifier then sees the same node across frames,
  and peak use stays at 69 quads.
- **Cuts list.** `Scene.cuts` lists every hard cut of the whole film, in order. One Clock pushes
  `i * 5_000_000_000` for `i` in `1..24` (23 values). The verifier uses them to reset the motion
  window.
- **Timeline.** `Seq` names the 12 scenes at 0, 10, … 110 s and seeks to `DURATION_NS`; cuts are
  separate.
- **Channel the code.** Use one small helper per shot (or per scene) and a dispatcher; the
  headlines come from a `texts(k)` table, so the text the plan lists and the text the film draws
  are edited together. At 24 shots the film source is about 800 lines.

## 6. Sound at length

- **Sections over a constant grid.** Let the beat grid run the whole film; change accent level per
  boundary. One Clock uses `audio.sfx.Track` with 285 cues: 239 ticks (one per beat, beats 1..239:
  168 plain, 48 bar, 23 cut), 23 risers and 23 impacts (one pair per cut: 12 shot, 8 scene, 3 act).
- **Measured balance** (One Clock, 120 BPM, pre-master levels): plain ticks 440 Hz at −25 dB, bar
  ticks 660 Hz at −19 dB, cut ticks 880 Hz at −15 dB (−14 dB at scene cuts every 20 beats, −12 dB
  at act turns on beats 60, 120 and 180); risers into cuts with lead 0.35 / 0.50 / 0.80 s at
  −30 / −28 / −25 dB; impacts on cuts with pitch 0.72 / 0.82 / 1.00 at −22 / −19 / −15 dB;
  pan `−0.45 + 0.9 × beat/240`; `master_clean(-19.0, -2.0)` once. Full WAV with narration:
  −19.00 LUFS, −2.10 dBTP, 11/11 audio QA checks; `bloodweave audio` 1.0 s. The tick-only score
  measured −19.09 LUFS, −2.10 dBTP, 11/11.
- **Narration at length.** One Clock carries 24 TTS lines, one per shot (87.4 s of speech), listed
  in `audio.voice.lines` and built by `./tools/bloodweave voice one-clock` into
  `voice/voice.wav` (23,040,044 bytes). The film mixes that track at −15.0 dB before the master:
  speech windows read −21.65 dBFS RMS (tick-only master −22.79 dBFS), the voice sits about 12 dB
  above the ticks while speaking, and the ticks sit 11.1 dB below the tick-only master (plain
  tick peak −13.1 dBFS in the gaps). Lines start 0.4 s after each cut and end before the next
  cut; 21 of
  24 needed no time-fit, three needed 1.010–1.059×. Flow and measured balance: reference 05, §7.
- **Quiet edges.** First cue on beat 1 (0.5 s), last on beat 239 (119.5 s); first narration line
  at 0.4 s, last ends at 119.872 s; edges −90.25 and −89.88 dBFS. No cue or voice in the first or
  last 20 ms.
- **Cue sync** at length: `--cues` accepts the whole comma list. One Clock passes 23 cut times from
  `filmcheck --cuts`: 23/23 matched within ±150 ms. 20 cues report delta 1.0 ms, cues 55.0 and
  65.0 report 0.0 ms, and cue 20.0 reports frame 601 (20.033 s) and delta −32.33 ms because QA
  pairs the onset with the frame of the strongest luma step in ±150 ms, and that cut's step is
  soft; the audio onset is 20.001 s. Check `audio_ms` before you change a mix. The `--sync` cut
  detector found **0** of the 23 cuts: these ink-to-ink cuts are far below its luma-step floor.
  Report it as `cuts: 0`, not as proof.
- For music, the upstream `Score` and `MixGraph` tools exist (reference 05, §6). Not used in this
  repo yet. Narration uses BloodWeave's own flow (`tools/voice.py` + `Track.mix_buffer`, reference
  05, §7), not `MixGraph`.

## 7. Rendering and reviewing in ranges

- Render short ranges while developing: `bloodweave render <slug> out/watch.mp4 --from f600 --to f690`
  (end exclusive). Measured on One Clock: 90 frames in 8.3 s (~10.8 fps); a 30-frame range in 3.6 s.
- Review stills at every `hero_s` per shot: 24 hero frames at 960×540 were enough for a contact
  sheet, then 8 full-size previews to check detail. One Clock's hero frames are listed in its
  `film.json`.
- Render the full master once, with `--preset print`, from a state that passed `verify`.
- Cost: 3600 frames at 1920×1080 @ 30 fps with 8 shutter taps took **320.1 s** (5 min 20 s,
  ~11.2 fps) on the RTX 3070; dedup 0/3600; the master is 345,658,724 bytes (23.0 Mb/s). The
  render is linear in frames: 600 frames at 1080p60 on the demo took 51.3 s (~11.6 fps). Estimate
  from a range on your own machine.
- Determinism: two renders of frames 600–629 decoded to the same frame MD5
  (`b07d3cbe…`) and the same file size (2,909,475 bytes). A re-render of a range is safe.
- Render chapter ranges separately only if a long render is risky, then join with the upstream
  `scripts/bloodshot movie join`. One Clock was rendered in one run; joined chapters are not yet
  measured here.
- Disk: the 2-minute master is 346 MB; `out/` and the engine `target/` grow. Keep masters out of
  git.

## 8. Delivery at length

- `TREATMENT.md`: header table, logline, idea, look, scene map and shot table for the whole film,
  motion rules, sound plan, measured results, what QA taught, rebuild commands, what was not
  checked. See [`films/one-clock/TREATMENT.md`](../films/one-clock/TREATMENT.md).
- Media kit in `docs/media/one-clock/`: `poster.jpg` (end card, 1920×1080), `contact-sheet.jpg`
  (24 hero frames from the master, 4×6 at 480×270), 12 stills at 1920×1080, `preview-720p.mp4`,
  and `verify.json`, `qa-video.json`, `qa-audio.json`, `qa-sync.json`, `qa-cues.json`.
- Preview bitrate: FFmpeg scale 1280×720 Lanczos, libx264 preset slow. CRF 17 gave 18.8 MB for
  120 s (template CRF for 4–10 s clips); **CRF 20, AAC 128k gave 6,099,862 bytes (6.1 MB)**,
  CRF 22 gave 3.6 MB. Stay under ~10 MB; lower the bitrate, not the resolution.
- `README.md` results table lists shots, scenes, acts, checks and the QA numbers actually
  measured. Keep the master out of git.

## 9. What is proven, what is not

| Part | Status |
|---|---|
| `film.json` acts / scenes / shot coverage / read-hold rules | Implemented in `filmcheck`; exercised by One Clock (4 acts, 12 scenes, 24 shots, 2221 checks, 0 findings) and 16 VM tests |
| Scene / act checks on a long plan | Measured: One Clock passed on first run |
| Intentional holds (`holds[]`, `--holds`, `--hold`) | Implemented in `filmcheck` (3 new VM tests) and `bloodweave qa`; measured on One Clock: 23 → 20 freeze warnings |
| Narration plan (`audio.voice`, `voice.*`) | Implemented in `filmcheck` (4 VM tests); measured on One Clock: 24 lines, 0 findings, 2221 checks |
| TTS narration track at length (`tools/voice.py`, FreeLLMAPI) | Measured on One Clock: 24 lines, 87.4 s speech, `voice.wav` 23,040,044 bytes, 3 lines time-fitted ≤ 1.059×, `bloodweave audio` 1.0 s; not listened to |
| Verifier at length | Measured: 3600 frames, CLEAN, 0 findings, 0 warnings, 668 ms (`audio_qa` passed) |
| Rendering in ranges | Measured on 2D long film: 90 frames in 8.3 s; 30 frames in 3.6 s; decoded frames deterministic |
| Full 3600-frame render, audio and QA | Measured on One Clock: 320.1 s render, 1.0 s audio, 81 s QA, 346 MB master |
| Cue sync at length | Measured: 23/23 cues within ±150 ms; cut detector sees 0 cuts on these 2D typographic cuts |
| Frozen-span warnings on quiet 2D type | Measured: 23 warnings (3226 / 3600 frames) before holds, 20 (2708) after; advisory, `--strict-health` would fail |
| Multi-minute 3D film, memory and disk in one run | Not measured; 3D is verified only on the 4 s film |
| Chaptered render + `movie join` | Not measured on a long film |
| Music `Score`, `MixGraph`, loops | Upstream tools; not used in this repo yet |

Treat the long film as a sequence of proven short steps: a plan that passes `filmcheck`, every
frame verified CLEAN, stills approved, then one master and one QA run.
