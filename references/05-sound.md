# 05 · Sound

Sound in BloodWeave is synthesized in Blood with `audio.sfx.Track`, mastered in the same package,
written as a 48 kHz stereo WAV and handed to Bloodshot as an `AudioClip`. The picture and the sound
are built from one clock (the beat grid), so a cue lands where the cut lands. A film that needs a
narrator takes a second bus: TTS lines from the local FreeLLMAPI gateway, assembled into
`films/<slug>/voice/voice.wav` by `tools/voice.py` and mixed into the track before the master
(§7; proved on One Clock).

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

Measured (`qa-audio.json`, with the narration of §7): accepted on the first run of each mix,
11/11 checks; integrated −19.00 LUFS, max momentary −12.71 LUFS, true peak −2.10 dBTP, LRA
3.73 LU, RMS −22.48 dBFS, crest 20.38 dB, stereo correlation 0.9888, clicks 0, clipped 0, edges
−90.25 / −89.88 dBFS (5,760,000 frames, 23,040,044 bytes); `bloodweave audio` took 1.0 s. The
same score without narration measured −19.09 LUFS, max momentary −11.68 LUFS, LRA 3.29 LU, RMS
−22.26 dBFS, correlation 0.9208, edges −90.55 / −89.96 dBFS.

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
- **Voice sits above the score by gain, not by luck.** `master_clean` rescales the whole mix to the
  target LUFS, so the voice/score balance is the gain set before it
  (`Track.mix_buffer(voice, 0, gain_db)`); measure voice-active RMS against the tick-only master
  in the same windows (§7).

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
4. Narration (optional): list `audio.voice.lines` in the plan, run `./tools/bloodweave voice <slug>`
   (§7), then mix `voice.wav` into the track before mastering.
5. Master, export `out/audio.wav`, run `qa --audio`.
6. Render the master with audio, run `./tools/bloodweave qa <slug>` (video, audio, sync and cue
   QA). For a long film, `qa-cues.json` lists every cut; check the count and any cue whose
   `video_frame` is not the expected cut frame.
7. Listen to the compressed MP4 through speakers or headphones before delivery. Automated gates
   cannot hear masking or taste.

## 6. Mixing larger scores (upstream tools)

- `Score` for music composition and bouncing (`Score.bounce`, `Score.bounce_loop`).
- `MixGraph` for mixing: `MixGraph.new`, `room_tone_dbfs` (off by default), `add_voice` (aims for
  −18 dBFS active RMS, correction limited to ±18 dB), `add_music` (preserves dynamics, fades
  edges), with voice ducking of music and foley (`src/audio/mix.blood`, `references/sound.md`).
- For voice-over: feed unmastered music from `phrase()`, let the mixer balance the buses, then
  master once.
- BloodWeave's own narration flow (`tools/voice.py` + `Track.mix_buffer`) is in §7. It uses no
  `Score` or `MixGraph`; `MixGraph.add_voice` is the upstream alternative.

## 7. Voice-over with TTS (FreeLLMAPI)

Proved on One Clock (24 lines, 120 s). The flow adds a voice bus without changing the score:

1. **Plan it.** In `film.json`, `audio.voice` is optional: `provider` (informational),    optional `voice` / `model` (passed to the gateway), `gain_db` (records the mix gain the film
   applies; the film source sets the same number as `VOICE_GAIN_DB`, see step 4) and
   `lines[]`
   of `{ "at_s": seconds, "text": "..." }`. `filmcheck` checks `voice.lines` (not empty),
   `voice.text` (not empty), `voice.edge` (no line in the first or last 20 ms), `voice.order`
   (strictly ascending) and `voice.fit` (0.35 s lead + 1/14 s per character fits before the next
   line or the film end). Keep the numbers spelled as spoken: "Nineteen twenty by ten eighty",
   "thirty-six hundred", "minus nineteen LUFS".
2. **Generate it.** `./tools/bloodweave voice <slug>` (runs `tools/voice.py`). For each line it
   calls FreeLLMAPI `POST /v1/audio/speech` with `{input, response_format: "mp3"}` and the
   optional `model`/`voice`, and saves the raw reply as `films/<slug>/voice/line_NN.<ext>` (the
   gateway returned `audio/wav`, 24 kHz mono, from provider `google`). It needs `FREELLMAPI_KEY`
   (never written to disk) and the FreeLLMAPI app on the same machine; `FREELLMAPI_URL` overrides
   the default `http://127.0.0.1:31415/v1`.
   - The raw line is cached by the text hash in `voice/voice_meta.json`; reruns skip finished
     lines, `--force` asks the gateway again, `--no-tts` uses only cached lines (offline rebuild).
   - On HTTP 429 the tool waits 25–45 s and retries (6 attempts); the meta file is rewritten
     after every line, so a run that stops keeps its cache.
3. **Fit and level each line.** The tool decodes the reply with FFmpeg to 48 kHz stereo, trims
   at −45 dBFS leaving 20 ms of pad, and compares the speech length with its window (it must end
   0.55 s before the next line starts, or 0.10 s before the film end). A longer line is refitted
   with FFmpeg `atempo` up to 1.30× — if that is not enough, shorten the text: on One Clock five
   lines needed 1.05–1.22× and one needed 1.87×, which led to rewriting six lines; the final mix
   has 21 lines at 1.000, lines 5 / 21 / 24 at 1.010 / 1.048 / 1.059. Then both ends get an 8 ms
   raised-cosine fade, the active speech (50 ms blocks above −45 dBFS) is levelled to −18.0 dBFS
   RMS with the gain limited to ±18 dB, and the peak is held at or below −1.0 dBFS.
4. **Assemble and mix.** All lines are placed at their `at_s` into one film-length track and
   written as `films/<slug>/voice/voice.wav` (48 kHz stereo 16-bit, deterministic TPDF dither,
   exactly the film duration, silent at both edges). The film reads it only when `BLOODWEAVE_VOICE`
   points at a file; the launcher sets it for `verify`, `audio`, `render` and `raw` whenever
   `films/<slug>/voice/voice.wav` exists (`stills` builds a silent scene; an engine command run
   directly needs the variable set by hand):

   ```blood
   if std.sys.Env.var("BLOODWEAVE_VOICE") is .Some(voice_path) && voice_path.len() > 0u64 {
       let voice = bloodshot.read_wav(voice_path)?     // 48 kHz stereo, same clock
       track.mix_buffer(voice, 0u64, VOICE_GAIN_DB)    // before the one master
   }
   bloodshot.write_wav_i16(wav, track.master_clean(-19.0, -2.0))?
   ```

   `build_scene` then needs `std.sys.Env` in its `needs` list (`std.sys.Fs` is already there).
   The film reads `BLOODWEAVE_VOICE` only; it does not parse `film.json` at run time. `gain_db`
   in the plan documents the constant `VOICE_GAIN_DB` the film applies — change both together
   (the checker does not read `gain_db`). `tools/bloodweave` sets `BLOODWEAVE_VOICE` itself;
   running the film binary directly needs the variable set by hand.
5. **The gain is the balance.** `master_clean` rescales the whole mix to the target LUFS, so
   `VOICE_GAIN_DB` does not set the voice loudness; it sets how far the voice sits above the
   score. Measured on One Clock at −19 LUFS:
   - voice mixed at **0.0 dB**: the 87.4 s of speech set the loudness and the ticks fell with it —
     in the gaps the master read −40.8 dBFS RMS against −21.7 dBFS for the tick-only master, and
     a plain tick peaked at −28.2 dBFS. QA passed 11/11, but the ding-dong was almost gone.
   - voice mixed at **−15.0 dB**, measured on the final master against a tick-only build: in
     the 87.4 s of speech the master reads −21.65 dBFS RMS (tick-only master in the same
     windows: −22.79 dBFS); the voice component sits at −22.0 dBFS RMS and the tick component
     at −33.9 dBFS RMS, so the voice is about 12 dB above the ticks while speaking. Line 1
     (0.4–4.27 s) reads −22.8 dBFS RMS (its first 0.4 s −17.6 dBFS); line 2 (5.6–6.5 s) reads
     −21.0 dBFS RMS. In the gaps the ticks sit 11.1 dB below the tick-only master: the plain
     440 Hz tick before the 5.0 s cut peaks at −13.1 dBFS (tick-only master there: −2.1 dBFS,
     held by the limiter); the 5.0 s cut window (4.9–5.2 s) reads −20.8 dBFS RMS against
     −17.5 dBFS tick-only. Cut accents still reach the −2.1 dBTP ceiling (QA true peak
     −2.10 dBTP). Master: −19.00 LUFS, max momentary −12.71 LUFS, LRA 3.73 LU, RMS −22.48 dBFS,
     stereo correlation 0.9888 (a mono-centre voice raised it from 0.9208), clicks 0, edges
     −90.25 / −89.88 dBFS, 11/11 checks.
   Measure your own balance by decoding the master and a tick-only build: RMS over voice-active
   windows, the tick level in quiet gaps (one constant offset from the tick-only master), and
   the peaks at cuts. QA's 11 checks do not measure masking.
6. **What the gates do not cover.** No audio QA check hears the voice. Listen through speakers
   or headphones, check pronunciation, and confirm the line text on screen matches what is said.
   The FreeLLMAPI voice is the gateway default unless `audio.voice.voice` names one.
