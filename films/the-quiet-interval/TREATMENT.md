# The Quiet Interval

**A 10-second film in four bars.** Written in Blood, rendered by Bloodshot.

| | |
|---|---|
| Slug | `the-quiet-interval` |
| Length | 10.0 s · 600 frames |
| Canvas | 1920 × 1080 px at 60 fps (960 × 540 pt layout, 2× pixel ratio) |
| Tempo | 96 BPM · 4/4 · 16 beats · period 0.625 s |
| Structure | 2 acts · 2 scenes · 4 shots · cuts on beats 4, 8 and 12 |
| Picture | 2D stage, 8 shutter sub-samples, `CinemaGrade.apple_dark`, per-frame grain |
| Sound | `audio.sfx.Track`, mastered to −19 LUFS, ceiling −2.0 dBTP |
| Source | [`main.blood`](main.blood) · plan: [`film.json`](film.json) |
| Preview | [`docs/media/the-quiet-interval/preview-720p.mp4`](../../docs/media/the-quiet-interval/preview-720p.mp4) |

## Logline

A single pulse crosses a sixteen-beat rule, and the silence between its beats turns out to be the
music.

## Idea

Most motion pieces treat the beat as the event and the gap as empty time. This film says the
opposite: **the interval is the subject**. One amber disc glides along a measuring line at a steady
speed. It lands on a tick exactly on every beat. The clicks are the beats; what the film watches is
the space the disc crosses between them.

The film is also a compact statement of how BloodWeave works. One clock (the beat grid), one
picture function (time to frame), one sound source (the same beat grid), and a written plan that a
checker can test before a single frame renders.

## Look

| Role | Colour | Use |
|---|---|---|
| Ink | `#0E1418` | Night-blue field behind everything |
| Paper | `#F2E9D8` | Headlines, footer, title |
| Amber | `#FFB454` | **The beat**: the moving disc, the left end of the title rule |
| Cyan | `#5AD1E6` | **The interval**: the bar under the disc, the opening marks, the right end disc |
| Muted | `#98A2AA` | Supporting lines and unlit ticks |

Amber is always a point (one instant). Cyan is always a span (a length of time). Paper is the
voice of the film. The palette is in `film.json`, so the plan states the colour grammar.

Type is one clean sans (semibold for display, regular for the subline) and one mono for labels.
Display type rests at 88 pt; sublines at 22 pt; kickers at 13 pt; footers at 12 pt. Every line
enters on the cut frame itself, already visible, so nothing pops in one frame late.

## Structure

| Act | Scene | Shot | Time | Beats | Title | Display text | What changes |
|---|---|---|---|---|---|---|---|
| 1 · The Bar | The Bar | 1 | 0.000–2.500 s | 0–4 | The Beat | `01 / THE BEAT` · **A BEAT** · *one strike. then another.* | The rule and the pulse appear. The viewer learns the grid. |
| 1 · The Bar | The Bar | 2 | 2.500–5.000 s | 4–8 | The Gap | `02 / THE GAP` · **A GAP** · *what the silence does.* | The shot layer pushes in 5 %. The same motion now reads as a gap. |
| 2 · The Answer | The Answer | 3 | 5.000–7.500 s | 8–12 | The Return | `03 / THE RETURN` · **THE RETURN** · *the next beat hears the last.* | The centre tick lands. Cyan marks and a cyan line open along the rule, then the layer settles. |
| 2 · The Answer | The Answer | 4 | 7.500–10.000 s | 12–16 | Title | `A FILM IN FOUR BARS` · **THE QUIET INTERVAL** · `A BLOODWEAVE FILM` | A centred title card. A paper rule opens from its centre between an amber and a cyan disc, and holds. |

Every cut is on a bar line (a multiple of 4 beats). The first shot is flat and static so the grid
is learned before any camera move; the two middle shots move the layer (push-in, then settle) and
the last shot is a still title card held for 2.5 s.

## Motion rules used

- **The pulse glides, it never stops.** Between beats the disc moves at a constant 48 pt per beat.
  Earlier drafts eased the disc into each tick (`Ease.snap`); the verifier flagged 10 `jiggle`
  findings because the disc stopped and restarted at every beat. A constant glide lands on each
  tick on the beat, gives the same click, and passes the motion rules.
- **Nothing pops in.** An earlier title rule started at zero width, so it first appeared one frame
  after the cut and the verifier flagged a `pop-in`. The rule now opens from a visible 6 pt seed on
  the cut frame.
- **Rule marks open and fade with one ease.** Small cyan marks at the centre tick grow with
  `Ease.ExpoOut` and fade out; the cyan interval line opens across the rule with `Ease.CubicOut`.
- **Ticks light as the pulse passes.** Lit ticks stay paper; unlit ticks sit dim.

## Sound plan

The sound is built from the same 96 BPM grid (`audio.sfx.Track`, 48 kHz stereo).

| Cue | Beats | Detail |
|---|---|---|
| Ticks (beats 1–15) | every beat except beat 0 | 587.33 Hz on plain beats at −22 dB, 880 Hz on bar beats (4, 8, 12) at −14 dB, panned −0.39 to +0.39 left-to-right with the pulse |
| Risers | into beats 4, 8 and 12 | `add_anticipation_riser`, lead 0.45 s / 0.70 s / 0.45 s, level −30 / −26 / −30 dB |
| Impacts | on beats 4, 8 and 12 | `add_cinema_impact`, pitch 0.80 / 1.00 / 0.88, level −21 / −15 / −17.5 dB |
| Master | whole film | `master_clean(-19.0, -2.0)` |

Two rules shaped the score:

1. **Silence is the default.** No room tone, no hiss, no bed. The film starts in silence, so the
   first strike is on beat 1 (0.625 s); beat 0 is the still start line of the rule. An earlier
   draft struck a tick at t = 0; audio QA failed `sof_chop` because the first 20 ms measured
   −10.64 dBFS RMS. Moving the first strike to beat 1 made both file edges quiet (start and end
   windows measure about −90 dBFS) and audio QA passes.
2. **A cue lands on every cut.** The plan lists a tick, a riser and an impact near 2.5 s, 5.0 s and
   7.5 s. QA with `--cues 2.5,5.0,7.5` measured each cut at video frame 150 / 300 / 450 and each
   audio onset within 1 ms of the cue.

## Measured results

From the real runs on this machine (Windows 10 x64, Git Bash, NVIDIA RTX 3070, 16 threads, 40 GB
RAM; engine checkout with the installed Bloodshot toolchain):

| Check | Command | Result |
|---|---|---|
| Plan | `./tools/bloodweave check the-quiet-interval` | PASS · 4 shots, 2 scenes, 3 cuts, 209 checks, 0 findings |
| Verifier | `./tools/bloodweave verify the-quiet-interval` | CLEAN · 600 frames, 0 findings, 0 warnings, 72 ms |
| Render | `./scripts/bloodshot render the_quiet_interval out.mp4 --preset print` | 600 frames, 1920 × 1080 @ 60 fps, 51.3 s (~11.6 fps), 8 shutter taps, Hann 180°, dedup 0/600 |
| Video QA | `./scripts/bloodshot qa --video out/final.mp4 --json` | passed · peak general flashes 1/s, red 0, violations 0, black head/tail 0, warnings 4 (frozen spans on held layouts) |
| Audio QA | `./scripts/bloodshot qa --audio out/audio.wav --json` | passed · −19.14 LUFS, true peak −2.10 dBTP, LRA 2.85 LU, clicks 0, clipped 0, edges quiet, all 11 checks true |
| Cue sync | `./tools/bloodweave qa the-quiet-interval` (cues 2.5, 5.0, 7.5 from the plan) | passed · 3/3 cues matched, delta 1.0 ms each |
| Master | `out/final.mp4` | 20,297,624 bytes · H.264 1920×1080 @ 60 fps + AAC 48 kHz stereo · 10.000 s |

The raw QA JSON is tracked in [`docs/media/the-quiet-interval/`](../../docs/media/the-quiet-interval/).

**Not verified:** no human watched the full 10 s playback with sound, and the 600 frames were not
reviewed one by one. Visual review covered six frames decoded from the master (the contact sheet
and stills) and automated checks covered all 600 frames.

## What the verifier and QA taught us

| Finding (first run) | Cause | Fix |
|---|---|---|
| `motion[pop-in]` ×1 at frame 451 | Title rule had zero width on the cut frame and appeared one frame later | Rule starts at a visible 6 pt width and opens from there |
| `motion[jiggle]` ×10 | Pulse eased to a stop at every tick, then restarted; title discs pulsed with a sharp reset | Pulse glides at constant speed; title discs are static |
| Audio QA `sof_chop` false (first audio draft) | A loud tick at t = 0 in a 20 ms edge window measured −10.64 dBFS | Open in silence; first strike on beat 1; last beat is silent too |
| `qa --sync WAV` reported 0 cuts detected | The cut detector sees no hard picture cut between two dark typographic frames | Used `--cues` to measure the three cut times directly; the `--cues` run is tracked as `docs/media/the-quiet-interval/qa-cues.json`, the `--sync` run (passed, 0 cuts) is not tracked |

## How to rebuild

```sh
export BLOODSHOT_DIR=/path/to/bloodshot
./tools/bloodweave check the-quiet-interval
./tools/bloodweave verify the-quiet-interval
./tools/bloodweave render the-quiet-interval
./tools/bloodweave audio the-quiet-interval
./tools/bloodweave qa the-quiet-interval
```

## What we would do next

- Add one more bar (beats 16–19) with a second pulse answering in cyan, if the film grows to 12.5 s.
- Try a 3D version only if the story needs depth; the 2D stage carries this one.
- Let a composer replace the synthesized ticks with recorded clicks at the same six-figure grid and
  compare LUFS / true peak in QA.
