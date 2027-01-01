# 05 · Sound

Sound in BloodWeave is synthesized in Blood with `audio.sfx.Track`, mastered in the same package,
written as a 48 kHz stereo WAV and handed to Bloodshot as an `AudioClip`. The picture and the sound
are built from one clock (the beat grid), so a cue lands where the cut lands.

Upstream detail: Bloodshot `references/sound.md`; Blood `pkg/audio/` (`sfx/track.blood`,
`core/buffer.blood`, mastering functions).

## 1. The Track API used by the demo

```blood
let track = audio.sfx.Track.new(DURATION_NS, 48000u32)
track.add_harmonic_tick(g.beat_s(i), hz, pan, level_db)   // (hit_s: f64, hz: f64, pan: f32, level_db: f32)
track.add_anticipation_riser(g.beat_s(8), 0.70, -26.0)    // (hit_s, lead_s, level_db)
track.add_cinema_impact(g.beat_s(8), 1.00, -15.0)         // (hit_s, pitch, level_db)
let buf = track.master_clean(-19.0, -2.0)                 // (target_lufs: f32, ceiling_dbtp: f32) -> audio.Buffer
bloodshot.write_wav_i16(wav, buf)?                        // 16-bit PCM stereo WAV
[bloodshot.AudioClip.single(wav)]
```

Other Track methods seen in the source: `Track.frames(tr)`, `Track.to_buffer(move tr)`,
`Track.master_loop(move tr, target_lufs, ceiling, preroll_ms)`,
`Track.mix_buffer(mut tr, src: audio.Buffer, start_ns, gain_db)`.

`AudioClip` accepts more than a plain path: `src_in_ns` (default 0), `src_out_ns` (`.None` = to
EOF), raised-cosine `fade_in_ns` / `fade_out_ns`, and `gain_keys: Vec<GainKey>` with `at_ns`
relative to the cue start and additive `gain_db` (`references/sound.md`).

### Wiring the WAV into the film

The film builds the track only when a WAV path is given, so silent commands skip synthesis:

```blood
let clips: Vec<bloodshot.AudioClip> = match path {
    .Some(wav) => { /* build track, write WAV */ [bloodshot.AudioClip.single(wav)] }
    .None => []
}
bloodshot.Scene<Sheet> { audio: clips, ... }
```

`run` checks `opts.uses_audio()`; if true it synthesizes to a temp file named with
`std.sys.Fs.temp_seed(...)` and removes it with `defer { std.sys.Fs.remove(wav) ?? () }`.
`--audio-out out/audio.wav` runs the film and saves the mastered WAV for QA.

## 2. The score of The Quiet Interval

Grid: 96 BPM, period 0.625 s, 16 beats. Nothing plays in the first 0.625 s or after beat 15.

| Element | Where | Sound | Level |
|---|---|---|---|
| Plain tick | beats 1, 2, 3, 5, 6, 7, 9, 10, 11, 13, 14, 15 | 587.33 Hz harmonic tick | −22 dB |
| Bar tick | beats 4, 8, 12 | 880 Hz harmonic tick | −14 dB |
| Pan | all ticks | −0.45 + 0.9 × (beat / 16): left to right with the pulse | — |
| Riser | into beats 4, 8, 12 | anticipation riser, lead 0.45 s / 0.70 s / 0.45 s | −30 / −26 / −30 dB |
| Impact | on beats 4, 8, 12 | cinema impact, pitch 0.80 / 1.00 / 0.88 | −21 / −15 / −17.5 dB |
| Master | whole film | `master_clean(-19.0, -2.0)` | −19 LUFS target, −2.0 dBTP ceiling |

Measured result (`qa-audio.json`): integrated −19.14 LUFS, max momentary −13.36 LUFS, true peak
−2.10 dBTP, LRA 2.85 LU, RMS −22.85 dBFS, crest 20.75 dB, stereo correlation 0.9262, DC offset
0.00032, clicks 0, clipped samples 0, first and last 20 ms about −90 dBFS.

### One Clock: a two-minute score (285 cues)

Grid: 120 BPM, 240 beats, 60 bars. One tick on every beat from beat 1 to beat 239; a riser and an
impact on every cut (every 10 beats, 23 cuts). The plan lists all 285 cues; the film synthesizes
them in one loop over the beats.

| Element | Beats | Sound | Level |
|---|---|---|---|
| Plain tick | 168 beats that are neither a bar line nor a cut | 440 Hz harmonic tick | −25 dB |
| Bar tick | 48 bar lines (beats ÷ 4) that are not cuts | 660 Hz | −19 dB |
| Cut tick | 23 cuts (every 10th beat: 12 shot, 8 scene, 3 act) | 880 Hz | −15 dB shot cuts; −14 dB scene turns (every 20 beats); −12 dB act turns (60, 120, 180) |
| Riser | into every cut (12 / 8 / 3) | anticipation riser, lead 0.35 / 0.50 / 0.80 s at shot / scene / act cuts | −30 / −28 / −25 dB |
| Impact | on every cut (12 / 8 / 3) | cinema impact, pitch 0.72 / 0.82 / 1.00 at shot / scene / act cuts | −22 / −19 / −15 dB |
| Pan | all cues | `−0.45 + 0.9 × beat / 240` | left to right over the film |
| Master | whole film | `master_clean(-19.0, -2.0)` | −19 LUFS target, −2.0 dBTP ceiling |

Measured (`qa-audio.json`): accepted on the first run, 11/11 checks; integrated −19.09 LUFS, max
momentary −11.68 LUFS, true peak −2.10 dBTP, LRA 3.29 LU, RMS −22.26 dBFS, crest 20.16 dB,
stereo correlation 0.9208, clicks 0, clipped 0, edges −90.55 / −89.96 dBFS. Synthesis took 2.774 s
(5,760,000 frames, 23,040,044 bytes).

## 3. Rules that keep audio QA green

Bloodshot's `qa --audio <wav> --json` evaluates 11 checks. All must be true.

| Check | What it measures | Pass rule / default | Demo |
|---|---|---|---|
| `lufs` | Integrated loudness (BS.1770-4) | inside `[min_lufs, max_lufs]`; plan range −24..−12 | −19.14 (target −19) |
| `true_peak` | True peak | ≤ gate limit; plan ≤ −1.0 dBTP | −2.10 |
| `clipping` | Clipped samples | ≤ `max_clipped` | 0 |
| `dc` | DC offset per channel | ≤ `max_dc_offset` (default 0.005) | 0.00032 |
| `clicks` | Sample-step discontinuities | ≤ `max_clicks` (default 0) | 0 |
| `stereo_corr` | L/R correlation | ≥ `min_stereo_corr` (default 0.15) | 0.9262 |
| `sub_side` | < 120 Hz side energy | ≤ `max_sub_side_db` (0.0 = permissive) | −66.81 dB |
| `seam` | Loop wrap step | only for `--loop`; `seam_ok` | 0.00000 (not a loop) |
| `sof_chop` | First 20 ms: RMS and peak | both ≤ −45 dBFS | −90.55 dBFS RMS → quiet |
| `eof_chop` | Last 20 ms: RMS and peak | both ≤ −45 dBFS | −90.10 dBFS RMS → quiet |
| `hf_floor` | HF noise-floor steps in quiet frames | no step over limit | 0.00 dB, no steps |

### Quiet edges: the rule that changed the score

Cue times must stay out of the first and last 20 ms (`film.json` rule `audio.edge`). The first
audio draft struck a tick at t = 0; QA failed `sof_chop` with the start window at −10.64 dBFS RMS.
The fix was a design change: **the film opens in silence**. Beat 0 is the still start line of the
rule; the first strike is beat 1 at 0.625 s; beat 16 (the film end) is silent as well. That made
both edges quiet and is the convention Bloodshot's own `copper_relay` example uses (its first cue
is on beat 1).

### Other sound rules

- **Silence is the default.** No room tone, hiss or bed unless the brief asks for it. `MixGraph`
  keeps `room_tone_dbfs` off (`.None`) by default so an empty bounce is bit-silent.
- **A cue on every cut.** Plan rule: within 0.02 s. QA with `--cues` allows ±150 ms.
- **Master once.** Target one loudness with a single mastering pass (`master_clean`); avoid
  single-pass dynamic `loudnorm` (upstream rule).
- **Loops**: bounce with `Score.bounce_loop`, verify a doubled WAV (`loop + loop`) using
  `qa --audio loop2x.wav --loop`; never judge a loop from a single pass.
- **Balance**: ticks sit between −22 and −14 dB before mastering; risers are support (−30..−26),
  impacts carry the cut (−21..−15).

## 4. Measuring cut sync

Two QA forms exist:

```sh
# 1. Cue sync (worked on the demo): give explicit cue times
./scripts/bloodshot qa --video out/final.mp4 --audio out/audio.wav --cues "2.5,5.0,7.5" --json
# {"passed": true, "cues": [
#   {"name":"2.5","cue_ms":2500.0,"video_frame":150,"video_ms":2500.0,"video_luma_delta":0.0018,
#    "audio_ms":2501.0,"audio_onset":0.12373,"delta_ms":1.0}, ... ]}

# 2. Detector sync: let QA find picture cuts and match audio onsets
./scripts/bloodshot qa --video out/final.mp4 --sync out/audio.wav --json
# {"passed": true, "sync": {"window_ms":150.0,"cuts":0,"matched":0,"median_offset_ms":null,...}}
```

- `--cues` requires both picture and audio inputs (`--video FILE --audio FILE.wav`).
  `./tools/bloodweave qa <slug>` runs it automatically: it reads the cut times from `film.json`
  through `filmcheck --cuts` and writes `out/qa-cues.json` beside the video, audio and sync reports.
- **What the cue report picks.** For each cue QA scans ±150 ms, takes the frame `fi` with the
  **largest** luma step `|luma[fi] − luma[fi−1]|` (not the frame at the cue time), and the
  strongest audio onset in the window; `delta_ms = audio_ms − video_ms`. On a hard cut that is the
  cut frame. Demo: frames 150 / 300 / 450 at 2500 / 5000 / 7500 ms; onsets within **1.0 ms**.
- **Soft cuts can pick the next frame.** One Clock (23 cues): 23/23 matched within ±150 ms; 22
  cues show `delta_ms: 1.0` at the cut frame, and cue `20.0` shows `video_frame: 601`
  (`video_ms: 20033.3`), `audio_ms: 20001.0`, `delta_ms: -32.33`. The 20.0 s cut has a soft luma
  step and the next frame's step was larger, so QA paired the audio with frame 601. The audio is
  +1 ms, not −32 ms. Read `audio_ms` beside `delta_ms`; one frame (33.3 ms at 30 fps) of apparent
  offset is normal on soft cuts and stays well inside the ±150 ms window.
- The `--sync` detector found **0 picture cuts** on the demo and **0 of 23** on One Clock (the cuts
  are dark-to-dark typographic changes, below the detector's luma-step floor; it passed with
  `cuts: 0, matched: 0`), so it cannot confirm sync on 2D typographic films. Report that honestly;
  use `--cues`.

## 5. Sound workflow

1. Watch the picture still. Mark the source of each sound, the first visible cause, the intended
   audible onset and when quiet should return (`references/sound.md` opening question).
2. List cues on the beat grid, in `film.json` first (`t_s`, `kind`, `accent`, `note`).
3. Build the track in `build_scene`: ticks first, then risers/impacts, then anything extra. Keep
   the first and last 20 ms empty.
4. Master, export `out/audio.wav`, run `qa --audio`.
5. Render the master with audio, run `./tools/bloodweave qa <slug>` (video, audio, sync and cue
   QA). For a long film, `qa-cues.json` lists every cut; check the count and any cue whose
   `video_frame` is not the expected cut frame.
6. Listen to the compressed MP4 through speakers or headphones before delivery. Automated gates
   cannot hear masking or taste.

## 6. Mixing larger scores (upstream tools)

- `Score` for music composition and bouncing (`Score.bounce`, `Score.bounce_loop`).
- `MixGraph` for mixing: `MixGraph.new`, `room_tone_dbfs` (off by default), `add_voice` (aims for
  −18 dBFS active RMS, correction limited to ±18 dB), `add_music` (preserves dynamics, fades
  edges), with voice ducking of music and foley (`src/audio/mix.blood`, `references/sound.md`).
- For voice-over: feed unmastered music from `phrase()`, let the mixer balance the buses, then
  master once.
