# One Clock

**A two-minute film in sixty bars.** Written in Blood, rendered by Bloodshot.

| | |
|---|---|
| Slug | `one-clock` |
| Length | 120.0 s · 3600 frames |
| Canvas | 1920 × 1080 px at 30 fps (960 × 540 pt layout, 2× pixel ratio) |
| Tempo | 120 BPM · 4/4 · 240 beats · 60 bars · period 0.5 s |
| Structure | 4 acts · 12 scenes · 24 shots · 23 cuts, every 10 beats (5, 10, … 115 s) |
| Picture | 2D stage, 8 shutter sub-samples, `CinemaGrade.apple_dark`, per-frame grain |
| Sound | `audio.sfx.Track` score (285 cues) + 24 TTS narration lines (FreeLLMAPI → google), master −19 LUFS, ceiling −2.0 dBTP |
| Source | [`main.blood`](main.blood) · plan: [`film.json`](film.json) |
| Preview | [`docs/media/one-clock/preview-720p.mp4`](../../docs/media/one-clock/preview-720p.mp4) |

## Logline

A film is written as a plan, then as a picture and a score; sixty bars of one clock carry it from a
beat sheet to a finished frame.

## Idea

This is BloodWeave's first long-form film and its own method, shown at length. The Quiet Interval
asked what happens between two beats; **One Clock** asks what happens between a plan and a finished
film. It walks the whole pipeline in four 30-second acts:

1. **The Plan** — the grid, the shots, the beats, the cut, the shape and the plan check.
2. **The Picture** — one clock draws every frame, type is measured once, stills are approved.
3. **The Sound** — a cue on every cut, a tick on every beat from beat 1 to beat 239, quiet file
   edges, one master.
4. **The Gates** — the verifier, the four QA gates, the render, the rest.

Each shot is 5 seconds (10 beats) and makes one statement on screen. A narrator speaks one line
per shot: 24 text-to-speech lines, generated through the local FreeLLMAPI gateway and mixed into
the score under the tick track. Each line starts 0.4 s after its shot begins and ends before the
next cut. The cuts fall every 10 beats: the scene turns (every 20 beats) land on bar lines, and
the twelve shot cuts between them fall on beat 2 of a bar. The score marks every cut with a tick,
a riser and an impact. The film opens in silence and closes in silence, and the final title card
holds.

## Look

The palette and the type continue The Quiet Interval.

| Role | Colour | Use |
|---|---|---|
| Ink | `#0E1418` | Night-blue field behind everything |
| Paper | `#F2E9D8` | Headlines, footer, title |
| Amber | `#FFB454` | **The beat**: pulses, playheads, the growing fill |
| Cyan | `#5AD1E6` | **The check and the interval**: passes, cut lines, lit gates |
| Muted | `#98A2AA` | Subheads, unlit ticks, labels |

Every shot carries the same frame furniture: kicker at top left, `120 BPM / 240 BEATS` at top
right, `ONE CLOCK` at bottom left, shot count `NN / 24` at bottom right. A headline (64–88 pt)
sits above a 22 pt subline; the visual panel lives in the lower half. All display text is on
screen from frame 0 of its shot. Nothing fades or types on; the motion is in the diagram, not in
the type. The final card is the one exception: it has no furniture and holds the title.

## Structure

| Act | Scene | Shot | Time | Beats | Title | Display text (headline · subline) | What moves |
|---|---|---|---|---|---|---|---|
| 1 · The Plan | The Grid | 1 | 0–5 s | 0–10 | One Clock | **ONE CLOCK** · *a film is a plan before it is a picture.* | Amber pulse rides a 60-bar rule; bar ticks light as it passes |
| 1 | The Grid | 2 | 5–10 s | 10–20 | The Grid | **60 BARS** · *four beats to a bar. one clock.* | An amber hand turns once around a 60-dot dial |
| 1 | The Plan | 3 | 10–15 s | 20–30 | The Plan | **24 SHOTS** · *each one named, timed and placed before code.* | 24 tiles light in order, two rows of twelve |
| 1 | The Plan | 4 | 15–20 s | 30–40 | The Cut | **WHOLE BEATS** · *every cut lands on the beat grid, not near it.* | A playhead crosses ten beats; a cut line arrives on the last frame |
| 1 | The Shape | 5 | 20–25 s | 40–50 | Four Acts | **FOUR ACTS** · *plan, picture, sound, gates. thirty seconds each.* | Four act bars light in turn, 1.15 s apart |
| 1 | The Shape | 6 | 25–30 s | 50–60 | Plan Pass | **PLAN PASS** · *every rule holds before a frame is drawn.* | Still panel: `PASS filmcheck`, 24 shots, 12 scenes, 4 acts, 23 cuts |
| 2 · The Picture | The Clock | 7 | 30–35 s | 60–70 | The Clock | **ONE CLOCK** · *a film is a pure function from time to frame.* | `t_ns -> Frame`; a playhead crosses 24 frame tiles |
| 2 | The Clock | 8 | 35–40 s | 70–80 | Drawn From Time | **DRAWN FROM TIME** · *no wall clock. the same frame every run.* | Three bodies orbit a shared centre at constant speeds |
| 2 | The Frame | 9 | 40–45 s | 80–90 | The Frame | **1920 x 1080** · *thirty frames a second on one canvas.* | A mini pulse crosses a rule inside a 16:9 frame |
| 2 | The Frame | 10 | 45–50 s | 90–100 | Measure Once | **MEASURE ONCE** · *text is measured before the first frame is drawn.* | Still specimen `Aa` with its measured bracket and the 768 pt column |
| 2 | The Look | 11 | 50–55 s | 100–110 | Look First | **LOOK FIRST** · *stills come before the full render.* | Three still cards; each frame turns cyan as it is approved |
| 2 | The Look | 12 | 55–60 s | 110–120 | On the Beat | **ON THE BEAT** · *a hard cut starts a new frame. say so in code.* | Two storyboard panels either side of a cyan cut line; a pulse glides right |
| 3 · The Sound | The Score | 13 | 60–65 s | 120–130 | A Cue Per Cut | **A CUE PER CUT** · *a tick, a riser and an impact, on the grid.* | A playhead crosses a 56-bar waveform |
| 3 | The Score | 14 | 65–70 s | 130–140 | One Tick Per Beat | **ONE TICK PER BEAT** · *the click is the score. silence is the default.* | Ten beat cells light one every 0.5 s |
| 3 | The Silence | 15 | 70–75 s | 140–150 | Quiet Edges | **QUIET EDGES** · *no sound in the first or last twenty milliseconds.* | An amber dot crosses a 120 s rule between end cards `first 20 ms` and `last 20 ms` |
| 3 | The Silence | 16 | 75–80 s | 150–160 | Anticipation | **ANTICIPATION** · *a riser lifts the ear into the cut.* | 24 bars rise and turn cyan; the impact disc brightens |
| 3 | The Master | 17 | 80–85 s | 160–170 | Master Once | **MASTER ONCE** · *one pass sets loudness and true peak.* | Three faders hold; the MASTER knob glides right |
| 3 | The Master | 18 | 85–90 s | 170–180 | The Meter | **-19 LUFS** · *and a true peak under minus two.* | Meter fills from the left to the −19 marker in 2.6 s, then holds |
| 4 · The Gates | The Check | 19 | 90–95 s | 180–190 | Check Every Frame | **CHECK EVERY FRAME** · *the CPU verifier reads all 3600 frames.* | 30 frame tiles turn cyan in order above `CLEAN` |
| 4 | The Check | 20 | 95–100 s | 190–200 | Four QA Gates | **FOUR QA GATES** · *picture, sound, detector and cue.* | Four rings (VIDEO, AUDIO, SYNC, CUES) close in turn |
| 4 | The Render | 21 | 100–105 s | 200–210 | 3600 Frames | **3600 FRAMES** · *rendered once, deterministic, at the print preset.* | A 24-segment bar fills to 100 % at constant speed |
| 4 | The Render | 22 | 105–110 s | 210–220 | Same Film Twice | **SAME FILM TWICE** · *same seed, same frames, same sound.* | Two identical columns RUN A / RUN B pulse in step |
| 4 | The Rest | 23 | 110–115 s | 220–230 | Every Gate Passed | **EVERY GATE PASSED** · *plan, verifier, picture, sound, sync and cues.* | Six gate rows light cyan in turn |
| 4 | The Rest | 24 | 115–120 s | 230–240 | Title | **ONE CLOCK** · *plan. picture. sound. gates. one clock.* | Centred title card; the rule opens from a seed in 0.6 s, then holds |

All 24 shots cut on whole beats. Act turns fall at 30, 60 and 90 s (beats 60, 120 and 180), scene
turns at every 10 s, shot cuts at every 5 s. Every display line of 22 pt or more is revealed at
`reveal_s = 0` in a 5 s shot, so the read-hold rule passes with room: across the 51 lines of
22 pt or more, the required hold runs from 0.98 s (the 2-character `Aa`) to 2.98 s (a
50-character subline), against 5.05 s available.

## Motion rules used

- **Type is still; the diagram moves.** Every shot holds its layout steady and animates one element
  at a time (a pulse, a fill, a playhead, a hand). All motion is constant-speed or a single
  one-shot `CubicOut`/`ExpoOut` settle.
- **Visible seeds on the cut frame.** Every track, card and rule exists at visible size on frame 0
  of its shot; the only element that grows from small is the end-card rule, which starts at a
  visible 8 pt half-width seed and opens with `ExpoOut` in 0.6 s.
- **Keyed loops with stable names.** Repeating elements take keys built from the loop index
  (`"vf$i"`, `"act$i"`, `"gate_ring$i"`, `"mini${col}_1_bar$j"`), so the verifier sees the same node
  across frames.
- **Grain every frame.** `apple_dark().with_grain_frame(sample.frame, 0u64)`.
- **Long shot clock in `sample.t_ns`.** One `draw` computes `k = t_ns / SHOT_NS` (clamped to 23),
  the local shot time `lt = t_ns − k × SHOT_NS`, and normalised progress `u = lt / 5 s`; each shot
  helper draws from `lt` or `u` only.
- **Intentional holds are declared.** Four ranges are listed under `holds` in `film.json` (shots 6
  and 10 are still panels; shot 18 holds after its fill lands at 2.6 s; the end card holds after
  its rule opens at 0.6 s) and exempted from freeze QA.

## Sound plan

The score is built from the same 120 BPM grid (`audio.sfx.Track`, 48 kHz stereo, 285 cues in the
plan: 239 ticks, 23 risers, 23 impacts). The first tick is beat 1 (0.5 s); the last is beat 239
(119.5 s). Every cue lies inside the film, at least 0.5 s from both file edges.

| Cue | Beats | Detail |
|---|---|---|
| Plain tick | beats that are neither a bar line nor a cut (168 ticks) | 440 Hz harmonic tick, −25 dB, pan `−0.45 + 0.9 × beat/240` |
| Bar tick | bar lines (beats ÷ 4) that are not cuts (48 ticks) | 660 Hz, −19 dB |
| Cut tick | every 10th beat (23 cuts: 12 shot, 8 scene, 3 act) | 880 Hz; −15 dB at shot cuts, −14 dB at scene turns (every 20 beats), −12 dB at act turns (beats 60, 120, 180) |
| Riser | into every cut (12 / 8 / 3) | `add_anticipation_riser`: lead 0.35 s / 0.50 s / 0.80 s and −30 / −28 / −25 dB at shot / scene / act cuts |
| Impact | on every cut (12 / 8 / 3) | `add_cinema_impact`: pitch 0.72 / 0.82 / 1.00 and −22 / −19 / −15 dB at shot / scene / act cuts |
| Master | whole film | `master_clean(-19.0, -2.0)` |

### Narration

`audio.voice` in `film.json` lists 24 lines (`at_s`, `text`), one per shot at shot start + 0.4 s.
`./tools/bloodweave voice one-clock` (`tools/voice.py`) calls FreeLLMAPI `POST /v1/audio/speech`
for each line, keeps the raw reply in `voice/line_NN.wav`, trims the silence at −45 dBFS, fades
both ends over 8 ms, levels the active speech to −18.0 dBFS RMS (peak ≤ −1.0 dBFS), time-fits a
line with FFmpeg `atempo` when it runs past its window, and places the line in `voice/voice.wav`
(48 kHz stereo 16-bit, 5,760,000 frames, 23,040,044 bytes). 87.4 s of the 120 s carry speech; the
texts run 32–57 characters (6–10 words). 21 lines play at tempo 1.000; lines 5 (1.010),
21 (1.048) and 24 (1.059) were lightly fitted. The film reads `BLOODWEAVE_VOICE` (set by the
launcher when `voice/voice.wav` exists) with `bloodshot.read_wav`, mixes it into the track with
`Track.mix_buffer(voice, 0, −15.0)`, and masters once with `master_clean(-19.0, -2.0)`. The
−15.0 dB voice gain sets the balance, not the loudness: `master_clean` rescales the whole mix to
−19 LUFS. Measured on the final master against a tick-only build: across the 87.4 s of speech
the master reads −21.65 dBFS RMS (tick-only master in the same windows: −22.79 dBFS), and the
voice sits about 12 dB above the tick component while speaking; line 1 reads −22.8 dBFS RMS and
line 2 −21.0 dBFS RMS. In the gaps the ticks sit 11.1 dB below the tick-only master: the plain
440 Hz tick before the 5.0 s cut peaks at −13.1 dBFS. The 5.0 s cut window reads −20.8 dBFS RMS
against −17.5 dBFS tick-only; the cut accents still reach the −2.1 dBTP ceiling.

| Voice element | Detail |
|---|---|
| Lines | 24, one per shot, `at_s` 0.4 … 115.4 s; text 32–57 characters, 6–10 words |
| Provider | FreeLLMAPI gateway `POST /v1/audio/speech`, routed to `google`; `response_format: mp3` asked, 24 kHz mono WAV returned |
| Raw line | `voice/line_NN.wav`, cached by text hash in `voice/voice_meta.json` |
| Level | active speech RMS −18.0 dBFS per line, peak ≤ −1.0 dBFS, 8 ms raised-cosine fades |
| Mix | `Track.mix_buffer(voice, 0, −15.0)` before `master_clean(-19.0, -2.0)` |
| Window | a line ends at least 0.55 s before the next line starts and at least 0.10 s before the film end |

## Measured results

From the real runs on this machine (Windows 10 x64, Git Bash, LLVM 22.1.0, NVIDIA RTX 3070,
16 threads, 40 GB RAM; Blood 0.0.29; Bloodshot at the pinned commit):

| Check | Command | Result |
|---|---|---|
| Plan | `./tools/bloodweave check one-clock` | PASS · 24 shots, 12 scenes, 23 cuts, 2221 checks, 0 findings (4 holds, 24 voice lines) |
| filmcheck tests | `blood test --engine vm` in `tools/filmcheck` | 16 / 16 passed (picked 16, executed 16, passed 16, refused 0) |
| Verifier | `./tools/bloodweave verify one-clock --json` | CLEAN · 3600 frames, 0 findings, 0 warnings, 668 ms (`verify.json`, includes `audio_qa` passed at −19.00 LUFS); render re-check 696 ms |
| Stills | `./tools/bloodweave stills one-clock f78,…,f3540 --size 960x540 --scale 1` | 24 hero stills; 4×6 contact sheet and 8 review stills viewed; 12 kit stills decoded from the master |
| Voice | `./tools/bloodweave voice one-clock` | 24 lines, 87.4 s of speech → `voice/voice.wav` 5,760,000 frames, 48 kHz stereo 16-bit, 23,040,044 bytes; 21 lines tempo 1.000, lines 5 / 21 / 24 at 1.010 / 1.048 / 1.059; gateway 429s retried (waits 25–45 s); raw lines cached in `voice/line_NN.wav` |
| Audio | `./tools/bloodweave audio one-clock` | 1.0 s → `out/audio.wav` 5,760,000 frames, 48 kHz stereo 16-bit, 23,040,044 bytes (reads `voice/voice.wav`, mixes, masters) |
| Render | `./tools/bloodweave render one-clock` | 3600 frames 1920×1080 @ 30 fps in 320,097 ms (5 min 20 s, ~11.2 fps); 8 shutter taps, Hann 180°, dedup 0/3600; verify re-check 696 ms |
| Range render | `render one-clock out/range_test.mp4 --from f600 --to f690` | 90 frames [600..690) in 8,286 ms (~10.8 fps) |
| Determinism | two renders, [600..630), `ffmpeg -f framemd5` | decoded frame MD5 `b07d3cbe…` identical in A and B (2,909,475 bytes each) |
| Master | `out/final.mp4` | 345,658,724 bytes · H.264 1920×1080 @ 30 fps + AAC 48 kHz stereo · 120.000 s · 23.0 Mb/s (video 22.8 Mb/s, audio 255 kb/s) |
| Video QA | `./tools/bloodweave qa one-clock` → `qa-video.json` (holds passed as `--hold`) | passed · peak general flashes 1/s, red 0, violations 0, black head/tail 0, low-luma 0, **warnings 20** (frozen spans; 2708 of 3600 frames) |
| Audio QA | `qa --audio out/audio.wav --json` | passed · −19.00 LUFS, max momentary −12.71 LUFS, true peak −2.10 dBTP, LRA 3.73 LU, RMS −22.48 dBFS, stereo corr 0.9888, clicks 0, clipped 0, edges −90.25 / −89.88 dBFS, 11/11 checks true |
| Cut detector | `qa --video final.mp4 --sync audio.wav --json` | passed but `cuts: 0, matched: 0` — the detector sees no cut in these dark typographic frames; not sync proof |
| Cue sync | `./tools/bloodweave qa one-clock` → `qa-cues.json` (23 cut times from the plan) | passed · 23/23 cues matched within ±150 ms; 20 at 1.0 ms, cues 55.0 and 65.0 at 0.0 ms, cue 20.0 at −32.33 ms (max abs delta 32.33 ms) |
| QA runtime | `./tools/bloodweave qa one-clock` (4 passes, 3600 frames each on video) | 81 s wall clock |

Raw data is tracked in [`docs/media/one-clock/`](../../docs/media/one-clock/) (`verify.json`,
`qa-video.json`, `qa-audio.json`, `qa-sync.json`, `qa-cues.json`).

**Not verified:** no human watched or listened to the full 2-minute playback, and the 3600 frames
were not reviewed one by one. Visual review covered 24 hero frames decoded from the master at
480×270 in the contact sheet, eight 960×540 review stills and two 720p frames decoded from the
preview; the 12 full-size kit stills were exported from the master but not opened one by one.
The narration was checked by numbers only (text, line windows, levels, speech duration, master
balance): no one heard the 24 TTS lines, so the voice choice, pronunciation (for example `LUFS`)
and masking under speech are not judged by ear. Automated checks covered all 3600 frames and all
5,760,000 audio frames. The cut detector gave no independent confirmation of sync (see above);
cue sync rests on the `--cues` run.

## What the verifier and QA taught us

| Finding (first run) | Cause | Change |
|---|---|---|
| Verifier: CLEAN on the first run (3600 frames, 0 findings, 0 warnings) | Type and panels hold still; each shot animates one element with a constant-speed glide, a lighting step or one settle; all text exists on frame 0; all 23 cuts declared in `Scene.cuts` | — |
| Audio QA: passed 11/11 on the first run | Score built from the same beat grid; first tick on beat 1, last on beat 239 | — |
| Video QA: 23 frozen-span warnings (3226 / 3600 frames), passed | The checker calls a span frozen when cell-averaged MAD stays ≤ 0.0005 for ≥ 30 frames. On a quiet 1080p typographic frame, a moving dot, playhead or 22 px tile covers too little area to lift MAD over that floor, so 23 of the 24 shots had a frozen span even though each one moves (shot 3 had none) | Accepted as advisory; the 4 genuinely still ranges were declared under `holds` and passed as `--hold`. Warnings fell 23 → 20 (2708 frames). The 20 that remain are moving shots with small-area motion |
| `qa --sync`: `cuts: 0, matched: 0` | Cut detector needs a large luma step (MAD ≥ 0.08 plus local contrast); dark ink-to-ink cuts are far below it | Sync is measured with `--cues` from the plan's 23 cut times; `qa-sync.json` is kept and reported as it is |
| `qa-cues`: cue 20.0 shows `video_frame: 601` (20.033 s) and `delta_ms: −32.33`; the other cues: 20 at 1.0 ms, 55.0 and 65.0 at 0.0 ms | QA picks the frame with the strongest luma step inside ±150 ms, not the frame at the cue time. The 20.0 s cut (shot 2 → 3) has a soft luma step; the next frame's step was larger, so the report paired the audio at 20.001 s with frame 601 | No film change: audio onset is 20.001 s (+1 ms) and the cue is inside the ±150 ms window. Read `audio_ms` and `delta_ms` together on soft cuts |
| Preview at CRF 17 was 18.8 MB (720p, 120 s) | The template CRF suits 4–10 s clips; long type-and-grain films need more bits | The tracked 720p preview uses CRF 20 slow, AAC 128k → 6,099,862 bytes (6.1 MB) |
| First voice mix (voice added at 0.0 dB): ticks lost about 19 dB against the tick-only master | `master_clean` rescales the whole mix to −19 LUFS; with speech across 87.4 s (73 %) of the film the voice set the loudness and the ticks fell with it (gap RMS −40.8 vs −21.7 dBFS; a plain tick peaked at −28.2 dBFS) | Mixed the voice bus at −15.0 dB under the unmastered score: speech windows read −21.65 dBFS RMS, the voice sits about 12 dB above the ticks while speaking, the ticks sit 11.1 dB below the tick-only master (plain tick peak −13.1 dBFS in the gaps), cut accents stay at the −2.1 dBTP ceiling |
| TTS pacing: 5 lines exceeded the 4.45 s window on the first generation (tempo up to 1.22); line 24 (seven fragments) needed 1.87× | The gateway voice lengthens at sentence breaks and commas, and the first text for line 24 had seven stops | Rewrote lines 3, 5, 13, 20, 23 and 24 with fewer breaks; final tempos: 21 lines 1.000, line 5 1.010, line 21 1.048, line 24 1.059 |
| Gateway answered 429 on some TTS calls | Google keys are rate-limited and recover within a minute | `voice.py` waits 25–45 s and retries (up to 6 attempts), and writes `voice_meta.json` after every line so a stopped run keeps its cache; reruns skip finished lines |
| `film.json` had no place for narration | The plan carried audio cues only | Added optional `audio.voice` (`provider`, `gain_db`, `lines[]` with `at_s`, `text`), filmcheck rules `voice.lines`, `voice.text`, `voice.edge`, `voice.order`, `voice.fit`, and 4 VM tests (12 → 16); One Clock checks 2125 → 2221 |
| `filmcheck` had no way to declare intentional holds | Freeze QA accepts `--hold FROM..TO`, but the plan and launcher never carried holds | Added `holds[]` (`from_s`, `to_s`, optional `note`) to the plan contract, `filmcheck` validation (`holds.range`, `holds.order`), `filmcheck --holds`, and `bloodweave qa` passes each range as `--hold`; the launcher also prints `warnings=N` |

## How to rebuild

```sh
export BLOODSHOT_DIR=/path/to/bloodshot
./tools/bloodweave check one-clock
./tools/bloodweave verify one-clock
./tools/bloodweave stills one-clock f78,f375,f675,f978 --size 960x540 --scale 1
./tools/bloodweave render one-clock out/watch.mp4 --from f600 --to f690   # range test
./tools/bloodweave voice one-clock                      # narration: FreeLLMAPI TTS -> voice/voice.wav
./tools/bloodweave audio one-clock                      # score + voice -> out/audio.wav
./tools/bloodweave render one-clock                     # full master, 5–6 min on an RTX 3070
./tools/bloodweave qa one-clock
```

`voice` needs `FREELLMAPI_KEY` and the FreeLLMAPI app on this machine. `--no-tts` rebuilds
`voice.wav` from the cached lines in `voice/line_NN.wav` with no gateway call; `--force` asks the
gateway again. The launcher sets `BLOODWEAVE_VOICE` for `verify`, `audio`, `render` and `raw`
whenever `films/<slug>/voice/voice.wav` exists; without that file the film builds its tick score
alone.

The preview in `docs/media/one-clock/` was made from the master with
`ffmpeg -i out/final.mp4 -vf "scale=1280:720:flags=lanczos" -c:v libx264 -preset slow -crf 20 -c:a aac -b:a 128k -movflags +faststart`
→ 6,099,862 bytes.

## What we would do next

- Listen to the preview from start to finish: judge the narration voice, its pronunciation and
  the balance against the ticks; the numbers cannot hear masking or taste. Pick a voice on
  purpose (`audio.voice.voice`) instead of the gateway default.
- Let the cut detector see these cuts, or replace it with a plan-aware cut check. `--cues` works,
  but it tests the audio against the plan, not the picture against the plan.
- Add larger-area motion (a full-width layer drift or a filling bar) to a few held shots if the
  remaining 20 freeze warnings should drop below the advisory threshold.
- A 3D long-form film would test the `Scene3D` path at length; that path was not used here.
