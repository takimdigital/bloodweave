# Amber, at Rest

**A 4-second 3D film in two bars.** Written in Blood, path-traced by Bloodshot.

| | |
|---|---|
| Slug | `amber-at-rest` |
| Length | 4.0 s · 120 frames |
| Canvas | 1920 × 1080 px at 30 fps (960 × 540 pt layout, 2× pixel ratio) |
| Tempo | 120 BPM · 4/4 · 8 beats · period 0.5 s |
| Structure | 2 acts · 2 scenes · 2 shots · 1 cut at beat 4 (2.0 s) |
| Picture | `Scene3D` path-traced plate (32 spp, 3 bounces, 3 denoise passes, 50 mm lens at f/4, 180° in-path shutter) with a 2D type overlay and `CinemaGrade` |
| Sound | `audio.sfx.Track`, mastered to −19 LUFS, ceiling −2.0 dBTP |
| Source | [`main.blood`](main.blood) · plan: [`film.json`](film.json) |
| Preview | [`docs/media/amber-at-rest/preview-720p.mp4`](../../docs/media/amber-at-rest/preview-720p.mp4) |

## Logline

A single glazed sphere holds its ground under one warm light while the camera arcs, then rolls
into the cyan interval and comes to rest.

## Idea

**One light, one weight, one interval.** A dark studio, a warm key and a cool rim sit still. A
glossy amber sphere sits left of a cyan floor disc. In the first two bars the camera arcs and
lifts, and nothing else moves: the film asks the viewer to look at the weight of the thing. On
the cut the camera jumps high and wide and the sphere rolls into the disc, stops on beat 6, and
the title lands in the dark upper third of the frame it has just reached.

This is BloodWeave's second demo film and its proof of Bloodshot's 3D path. It uses the same plan
contract, beat clock, verifier, render and QA gates as the 2D film, with `Scene3D` in place of
the 2D stage. A physical object, a moving camera, a soft shadow and a clearcoat highlight show
what the 2D film cannot: the sphere has to exist in a room, in metres, under real lights.

The type is a 2D overlay above the 3D plate. That keeps the words crisp, lets the verifier audit
them, and shows the supported mix: path-traced picture under, vector type over, `CinemaGrade`
on the lens and not on the ink.

## Look

| Role | Colour | Use |
|---|---|---|
| Ink | `#0B1117` | Suggested night plateau; the sweep albedo is linear `v(0.030, 0.040, 0.058)` |
| Paper | `#F2E9D8` | Title |
| Amber | `#FFB454` | **The weight**: the title kicker, the sphere palette anchor (glaze sRGB 214, 104, 28) |
| Cyan | `#5AD1E6` | **The interval**: the shot kickers, the floor disc (albedo sRGB 64, 128, 148) |
| Muted | `#98A2AA` | Supporting lines and small labels |

The sphere is the only warm object in the room; the floor disc is the only cyan one. The disc is
already in frame in shot 1: the viewer sees the interval before the sphere reaches it.

Type is one clean sans (semibold for display, regular for the subline) and one mono for labels.
Title at 64 pt; subline at 22 pt; kickers at 14 and 13 pt; footers and labels at 12 pt. Every
line is on screen on the first frame of its shot (`reveal_s` 0); the cut is declared in
`Scene.cuts`.

## Structure

| Act | Scene | Shot | Time | Beats | Title | Display text | What changes |
|---|---|---|---|---|---|---|---|
| 1 · The Weight | The Sphere | 1 | 0.000–2.000 s | 0–4 | The Weight | `01 / THE WEIGHT` · `120 BPM / 8 BEATS` · `AMBER, AT REST` · `01 / 02` | One amber sphere sits left of the cyan disc; the camera arcs 23° right around the sphere and lifts; small mono labels in the dark top band. |
| 2 · The Rest | The Interval | 2 | 2.000–4.000 s | 4–8 | The Rest | `02 / THE REST` · `120 BPM / 8 BEATS` · `A STUDY IN ONE LIGHT` · **AMBER, AT REST** · *one light. one weight. at rest.* · `A BLOODWEAVE 3D FILM` · `02 / 02` | The camera jumps high and wide; the sphere rolls from the left into the cyan disc, stops on beat 6 (3.0 s), and holds. |

Both shots are two beats long and the only cut is on the bar line (beat 4). The first shot is
the slow reveal; the second is the settle and the name.

## 3D setup

All lengths are SI metres. The shot 1 sphere centre is x = −0.46 m; it rests at x = +0.16 m in
shot 2, radius 0.36 m, with the disc centre at the same x.

| Part | What the film uses |
|---|---|
| Geometry (4 meshes) | `Mesh3D.cyclorama(40.0, 12.0, -7.5, 4.0, 14.0)` sweep · `Mesh3D.sphere(0.36, 2u64)` (3,968 tris) · `Mesh3D.disc(0.52, 96u64)` · `Mesh3D.panel()` for both area lights |
| Materials | Sweep: albedo `v(0.030, 0.040, 0.058)`, roughness 0.66 · Disc: albedo sRGB(64, 128, 148), roughness 0.50 · Glaze: albedo sRGB(214, 104, 28), roughness 0.28, `base_ior` 1.46, `clearcoat` 0.70, `coat_roughness` 0.07, `coat_ior` 1.5 |
| Lens | `Camera3D.photograph(eye, aim, focus, 0.024, 0.050, 4.0)`: 24 mm sensor height, 50 mm focal length, stop f/4; focus on the sphere front (`length(aim - eye) - 0.10`) |
| Key | `area_light` at (−2.05, 2.30, 1.85) m aimed at (0, 0.36, 0) m, 1.6 × 1.3 m, radiance (210, 165, 112); warm |
| Rim | `area_light` at (1.45, 1.35, −1.55) m, 0.8 × 1.2 m, radiance (64, 106, 172); cool |
| Fill | `Trace3D.environment` = `v(0.030, 0.036, 0.045)` (no HDRI) |
| Trace | `Trace3D { spp: 32, bounces: 3, sample_key: Some(96), denoise_passes: 3, coverage_filter: 0.62, exposure: 1.15 }` |
| Shutter | `CanvasSpec` at 30 fps with 1 outer sample; `begin_shutter(open, close)` for the camera, `moving_instance_trs` (pose at open, pose at close) for the sphere; 180° in-path shutter |
| Grade | `CinemaGrade { log_contrast: 1.03, bloom_threshold: 1.45, bloom_intensity: 0.042, bloom_radius_px: 18.0, vignette: 0.16 }` |
| Overlay | `stage.plate_ground_full(ui.Color.srgb(20, 26, 33, 1.0))` declares the dark plate behind the type for the contrast audit; 4 `draw_text` calls in shot 1 and 7 in shot 2, all in the top band |

Motion: the camera is a `Bezier { x1: 0.38, y1: 0.0, x2: 0.21, y2: 1.0 }` ease over each shot.
In shot 1 the eye arcs from (−1.28, 0.62, 2.48) m to (−0.26, 0.86, 2.38) m while the aim follows
the sphere. In shot 2 the eye settles from (−0.34, 1.26, 3.34) m to (0.10, 1.16, 3.20) m with
the aim at y = 0.64 m, so the sphere sits in the lower half and the upper third stays dark for
the title. The sphere is still in shot 1; from beat 4 (2.0 s) to beat 6 (3.0 s) its x position
moves with a smoothstep (zero speed at both ends) into the disc, then holds to the end.

## Motion and layout rules used

- **3D is one outer tap; blur is in-path.** `begin_shutter(open, close)` gets the camera at
  `t` and at `t + stage.shutter_s`; the sphere gets `Transform3D.at` at the same two times via
  `moving_instance_trs`. The render log reports `blur auto/hann 180deg (subframes 120, avg 1.0x)`:
  one trace per frame, the blur is inside the trace.
- **Labels sit on the dark sweep.** Test stills showed the bottom-right count and the footer
  were lost when they sat on the lit floor and the cyan disc. All four corner labels moved to the
  dark top band (y = 58 and 80 pt); the bottom corners are empty.
- **The title needs its own air.** The first shot 2 camera aim (0.60 m) brought the sphere's top
  glow to within about 15 pt of the subline. Aim raised to 0.64 m, eye lifted, title block moved
  up (kicker 82 pt, title 104 pt, subline 180 pt); the gap is now about 30 pt.
- **The sphere starts off the disc.** It begins at x = −0.46 m, clearly left of the cyan disc,
  and rolls onto it; the roll starts on the cut and ends on beat 6.
- **No verifier findings.** The first build was already `CLEAN`; the layout changes above came
  from looking at stills, not from findings.

## Sound plan

The sound is built from the same 120 BPM grid (`audio.sfx.Track`, 48 kHz stereo).

| Cue | Beat | Time | Detail |
|---|---|---|---|
| Ticks (beats 1–7) | 1, 2, 3, 5, 7 | 0.5, 1.0, 1.5, 2.5, 3.5 s | 440 Hz, −23 dB, panned −0.19 to +0.19 across the film |
| Tick (cut) | 4 | 2.0 s | 880 Hz, −15 dB |
| Tick (rest) | 6 | 3.0 s | 660 Hz, −17 dB: the sphere comes to rest |
| Riser | into 4 | ends 2.0 s | `add_anticipation_riser`, lead 0.40 s, −28 dB |
| Impact | 4 | 2.0 s | `add_cinema_impact`, pitch 0.78, −19 dB |
| Master | whole film | | `master_clean(-19.0, -2.0)` |

Two rules shaped the score, the same as the 2D film:

1. **Silence is the default.** No room tone. The film opens in silence so the first strike is
   beat 1 (0.5 s), and beat 8 is silent too; both file edges stay near −90 dBFS.
2. **A cue lands on the cut.** Tick, riser and impact sit on beat 4 (2.0 s), the only cut.

## Measured results

From the real runs on this machine (Windows 10 x64, Git Bash, NVIDIA RTX 3070, 16 threads, 40 GB
RAM; Bloodshot `dev` at `cecea40`; engine checkout with the installed toolchain):

| Check | Command | Result |
|---|---|---|
| Plan | `./tools/bloodweave check amber-at-rest` | PASS · 2 shots, 2 scenes, 1 cut, 133 checks, 0 findings; `--cuts` prints `2.0` |
| Verifier | `./tools/bloodweave verify amber-at-rest` | CLEAN · 120 frames, 0 findings, 0 warnings, 21–22 ms; audio QA inside the JSON passed |
| Lint, 30 frames | `./tools/bloodweave raw amber-at-rest --lint --json --from f0 --to f30` | clean · 30 frames, 0 defects, 21 ms |
| Render (first pass) | 120 frames, spp 16, denoise 2 | 59.0 s (~2.0 fps), dedup 0/120, 1 trace per frame |
| Render (final) | `./tools/bloodweave render amber-at-rest` | 120 frames, 1920 × 1080 @ 30 fps, **104.6 s** (~1.1 fps), dedup 0/120, 1 trace per frame, 180° in-path shutter |
| Master | `out/final.mp4` | 3,475,654 bytes · H.264 1920 × 1080 @ 30 fps + AAC 48 kHz stereo · 4.000 s · ~7.0 Mb/s |
| Video QA | `./scripts/bloodshot qa --video out/final.mp4 --json` | passed · peak general flashes 2/s, red 1/s, violations 0, black head/tail 0, warnings 1 (frozen span frames 89–119) |
| Audio QA | `./scripts/bloodshot qa --audio out/audio.wav --json` | passed · −19.03 LUFS, true peak −2.10 dBTP, LRA 0.01 LU, clicks 0, clipped 0, edges quiet, 11/11 checks true |
| Cut detector | `qa --video out/final.mp4 --sync out/audio.wav --json` | passed · 1 cut detected, 1 matched, median offset −1.00 ms (frame 60, cut 2.0000 s, onset 2.0010 s) |
| Cue sync | `./tools/bloodweave qa amber-at-rest` (cue `2.0` from the plan) | passed · 1/1 cue matched, delta 1.0 ms, video frame 60 (luma delta 0.0499) |
| Preview | FFmpeg transcode of the master | 1280 × 720, libx264 CRF 17, AAC 160k, 653,371 bytes |

The raw QA JSON is tracked in [`docs/media/amber-at-rest/`](../../docs/media/amber-at-rest/)
(`verify.json`, `qa-video.json`, `qa-audio.json`, `qa-sync.json`, `qa-cues.json`).

**What was checked:** six frames decoded from the master (f30, f52, f60, f75, f99, f119), 1:1
crops of f30 and f90, 960 × 540 test stills during look development, and the automated checks
over all 120 frames and the WAV. **What was not:** no human watched the full 4 s playback with
sound, and the 120 frames were not reviewed one by one. The CPU verifier audits the text overlay
and timeline; it does not audit the 3D plate (its budget counters read 0 triangles for this
film), so plate motion and image quality rest on the stills, the 1:1 crops and video QA. Only
the Windows D3D12/wgpu host was run.

## What the runs taught us

| Observation | Cause | Change |
|---|---|---|
| 960 × 540 stills: bottom-right count and footer were hard to read | Labels sat over the lit floor and the cyan disc; contrast audit passed only because the declared plate ground is dark | All four small labels moved to the dark top band (y = 58 / 80 pt) |
| 960 × 540 stills: subline nearly touched the sphere top glow | Shot 2 camera aim 0.60 m framed the sphere too high under the type | Aim raised to 0.64 m, eye lifted, title block moved up; gap about 30 pt |
| 960 × 540 stills: sphere base overlapped the disc edge in shot 1 | Start x = −0.34 m sat on the disc rim | Start moved to −0.46 m (roll distance 0.62 m) |
| 1:1 crop of f90 at spp 16 / denoise 2: fine speckle on the sphere shadow side and disc edge | Low sample count | spp 32, denoise 3; render time 59.0 s → 104.6 s; speckle gone at 1:1 |
| Video QA: frozen span frames 89–119 (31 frames, max MAD 0.00046) | The film is about coming to rest: the span starts at frame 89 (2.967 s) and covers the landing at 3.0 s and the hold to the end | Intended hold; warning only, the gate passes |

The verifier reported no findings on the first build; the earlier 2D film's findings (pop-in,
jiggle, edge chop) did not occur here because the type is static per shot and the score follows
the 2D film's quiet-edge rules.

## How to rebuild

```sh
export BLOODSHOT_DIR=/path/to/bloodshot
./tools/bloodweave check amber-at-rest
./tools/bloodweave verify amber-at-rest
./tools/bloodweave stills amber-at-rest f30,f75,f99 --size 960x540 --scale 1
./tools/bloodweave render amber-at-rest
./tools/bloodweave audio amber-at-rest
./tools/bloodweave qa amber-at-rest
```

## What we would do next

- Give the sphere a subtle grain or rotational marker and use `rolling_sphere` so the roll reads
  in the texture as well as the silhouette.
- Try a 4-bar version with a real bounce card for a warmer floor wash, and compare samples per
  frame and render time on the same machine.
- Test the same film on a Linux CPU/WGSL host to compare trace time and denoise behaviour.
