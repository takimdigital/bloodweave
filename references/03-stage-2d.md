# 03 · The 2D stage

A Bloodshot film is a Blood program. The engine builds the scene, the rig, the assets and the
soundtrack once, then draws each frame from the sample time. The film **is** a function
`t_ns -> Frame`.

This reference covers the 2D path used by The Quiet Interval (10 s) and One Clock (120 s), with code
from `films/the-quiet-interval/main.blood` and `films/one-clock/main.blood`. Upstream detail: Bloodshot
`skills/bloodshot/references/first-film.md`, `graphics.md`, `direction.md`, `grade.md`.

## 1. Scene, Painter, Sample

```blood
impl bloodshot.Painter for Sheet {
    fn draw(r: Sheet, sample: bloodshot.Sample, mut stage: bloodshot.Stage, mut v: ui.View<bloodshot.PreviewMsg>) {
        let t_ns = sample.t_ns
        // draw everything from t_ns; never from wall-clock time or unseeded randomness
    }
}
```

- `Sheet` is the **rig**: measured text widths and small constants computed once in `build_scene`.
  `@derive(Copy)` keeps it cheap to pass into `draw` and helper functions.
- `sample.t_ns` is the frame time in nanoseconds; `sample.frame` is the frame index (used for grain).
- `stage` is the cinema stage (grade, layers, 3D draws); `v` is the UI view (boxes, panels, text).
- Helper draw functions take `(r: Sheet, mut v: ui.View<bloodshot.PreviewMsg>, mut stage: bloodshot.Stage, ...)`.
  An `if` branch that draws a node must exist from the cut frame or fade from a visible state.

## 2. Layout and units

- HD layout is **960 × 540 points**; the canvas is 1920 × 1080 pixels at 2× pixel ratio
  (`bloodshot.CanvasSpec.hd1080p60()`). Write positions and sizes in points.
- The Quiet Interval margins: x = 96 to 864 (768 pt wide), kicker at y = 64, footer at y = 492,
  headline top y = 96 at 88 pt, subline y = 214 at 22 pt, rule at y = 340.
- Frame the type so that measured widths fit inside the 768 pt column. `hero` stills show if they
  do not. The verifier also reports `word_collisions`, `clip`, `overflow` and `overlap` counters.

## 3. Drawing primitives

### Panels (rectangles, bars, discs)

```blood
let _ = bloodshot.draw_panel(mut v, "rule", ui.Rect.new(X0, RULER_Y, SPAN, 2.0),
    bloodshot.PanelSpec { fill: DIM_BAR })

// a disc is a rounded panel with radius = half its size
let rect = ui.Rect.new(x - r, y - r, 2.0 * r, 2.0 * r)
let _ = bloodshot.draw_panel(mut v, key, rect, bloodshot.PanelSpec { radius: r, fill: ink })
```

- The second argument is a stable string key (use `"tick$i"` in a loop). Keys identify nodes across
  frames for the verifier; a key that appears mid-shot at visible size is a `pop-in`.
- `PanelSpec` fields seen here: `radius`, `fill`, `border`, `border_w`, `shadow_alpha`.
- The root box is a full-frame stack with a background style:
  `v.stack("root", ui.Box { style: ui.Style { bg: .Some(INK) }, w: ui.Sizing.Fill, h: ui.Sizing.Fill }) { mut v => ... }`.

### Text

```blood
bloodshot.draw_text(mut v, mut stage, "headline", headline, bloodshot.TextSpec {
    x: X0, y: 96.0, size_pt: 88.0, face: ui.FACE_SEMIBOLD, ink: PAPER
})
```

- Faces used: `ui.FACE_REGULAR`, `ui.FACE_MEDIUM`, `ui.FACE_SEMIBOLD`, `ui.FACE_BOLD`, `ui.FACE_MONO`.
- `TextSpec { x, y, size_pt, face, ink }`; the ink is a `ui.Color.srgb(r, g, b, a)` or
  `ui.Color.with_alpha(color, a)`.
- Measure text once in `build_scene` with `bloodshot.exact_advance(text, size_pt, face)` (needs
  `bloodshot.TextHost`, not available inside `draw`). Store widths in the rig and centre text with
  `480.0 - r.title_w * 0.5`.
- Display sizes in the demo: 88 pt semibold headline, 22 pt regular subline, 13/12 pt mono labels,
  64 pt semibold title, 14 pt mono kicker.

### Layers

```blood
if layered {
    stage.layer_begin(v, bloodshot.gpu.LayerTransform { anchor_x: 480.0, anchor_y: 270.0, sx: zoom, sy: zoom })
}
// ... draw the headline, subline, rule, ticks, marks, pulse ...
if layered {
    stage.layer_end(v)
}
```

- `layer_begin(v, LayerTransform { anchor_x, anchor_y, sx, sy })` starts a transform group around the
  frame centre; `layer_end(v)` closes it. Corner labels stay outside so they do not drift.
- The demo pushes in 5 % in shot 2 (`ExpoOut` over 2.5 s from beat 4) and settles from 4.5 % in shot 3
  (`CubicOut` over 2.4 s from beat 8).

## 4. Time, beats and easing

```blood
let g = bloodshot.BeatGrid.new(96.0)        // period 0.625 s; beat 0 at t = 0
g.beat_ns(4)                                // 2.5 s in ns
g.beat_s(8)                                 // 5.0 s
g.period_s()                                // 0.625

let prog = bloodshot.ramp(t_ns, start_ns, bloodshot.ms(540))          // 0..1 clamp ramp
let grow = bloodshot.ease_at(bloodshot.Ease.ExpoOut, prog)            // ease the ramp
let open = bloodshot.ramp(t_ns, g.beat_ns(8), bloodshot.ms(950))      // 0..1 over 950 ms
```

- `bloodshot.ramp(t_ns, start_ns, duration_ns)` returns a clamped progress in 0..1.
- `bloodshot.ease_at(ease, u)`: `Ease.ExpoOut` for fast start and soft landing, `Ease.CubicOut` for
  a gentler settle. Other eases exist; keep `Smoothstep` and `smoother` off position, scale and
  camera glides (upstream rule).
- `bloodshot.mix_color(a, b, u)` blends two colours; `ui.clamp01(x)` clamps a float.
- Beat position for continuous motion:

```blood
let beat_pos = t_s / g.period_s()
let beat_floor = std.f64.floor(beat_pos)
let land = std.num.min<u64>(std.num.max<u64>(beat_floor.to_u64(), 0u64), BEATS)
let frac = ui.clamp01((beat_pos - beat_floor).to_f32())
let dot_x = X0 + STEP * (land.to_f32() + frac)     // constant speed, lands on each tick on the beat
```

- `Seq` names the beats shown in the timeline and lays out cuts:

```blood
let seq = bloodshot.Seq.new()
let _ = seq.beat("Bar")
seq.seek(g.beat_ns(4))
let _ = seq.beat("The Gap")
seq.seek(g.beat_ns(8))
let _ = seq.beat("The Return")
seq.seek(g.beat_ns(12))
let _ = seq.beat("Title")
seq.seek(g.beat_ns(16))
// Scene { tl: seq.compile_timeline()?, cuts: [g.beat_ns(4), g.beat_ns(8), g.beat_ns(12)], ... }
```

- `Scene.cuts` declares every hard cut. The verifier uses it to exempt the cut transition from
  motion rules; without it, every change across a cut is judged as continuous motion. One Clock
  passes all 23 cuts (`i * 5_000_000_000` for `i` in `1..24`).
- **Long form: one `draw`, a switch on the shot.** One Clock computes `k = min(t_ns / SHOT_NS, 23)`
  and `lt = t_ns − k × SHOT_NS`, draws the shared frame furniture, then calls a helper per shot
  with `lt` or `u = lt / 5 s`. Keys inside loops use the index (`"vf$i"`, `"act$i"`,
  `"gate_ring$i"`, `"mini${col}_1_bar$j"`); the verifier tracks the same node across frames.

## 5. Grade, grain and canvas

```blood
stage.set_cinema_grade(bloodshot.gpu.CinemaGrade.apple_dark().with_grain_frame(sample.frame, 0u64))
```

- `CinemaGrade.apple_dark()` gives the filmic dark grade with its contrast, warmth and vignette.
- `.with_grain_frame(sample.frame, 0u64)` advances the grain each frame (`0u64` = non-looping film).
  A constant grain seed leaves the grain frozen; the verifier warns about it.
- `CanvasSpec { shutter_samples: SubSamples(8u8), ..CanvasSpec.hd1080p60() }`: 60 fps HD with 8
  shutter sub-samples. The render log reports `blur 8x/hann 180deg`. For 30 fps: `CanvasSpec { fps:
  Fps(30), shutter_samples: SubSamples(8), ..hd1080p60() }` (One Clock).
- For dark or saturated gradients upstream recommends `CanvasSpec { deep: true, .. }` (16-bit float
  compositing) and `--preset print`. The demo uses the default canvas with `--preset print`; its
  video QA passes.
- More 2D tools upstream (not used by the demo): `TextReveal`, `ShapePath`, `Stage.surface`,
  `InkWater`, `OpticalBeam`; see `skills/bloodshot/references/graphics.md` and `type-effects.md`.

## 6. What the verifier checks on 2D films

`./scripts/bloodshot verify <film> --json` samples the film on the CPU (all 600 frames, ~70 ms on
the demo) and returns `clean`, `frames`, `elapsed_ms`, `max_shutter_step_px`, `max_frame_step_px`,
an `audit` block and a `findings` block.

Audit counters seen on the demo (clean run): `word_collisions 0`, `pill_crowding 0`,
`pill_text_collisions 0`, `min_font_pt 12.0`, `max_pad_asymmetry_pt 0.0`, `peak_tris 0`,
`peak_quads 25`, `peak_strokes 0`, `peak_shader_rects 0`. Demo step metrics: `max_shutter_step_px`
5.08 px, `max_frame_step_px` 81.33 px (the cut jump between headline layouts, allowed by `cuts`).

One Clock (clean, 3600 frames, narration mixed in): `CLEAN`, 0 findings, 0 warnings, 668 ms;
`min_font_pt` 12.0, `peak_quads` 69 (limit 4096), `peak_tris` 0, `word_collisions` 0, `max_pad_asymmetry_pt`
133.62, `max_shutter_step_px` 4.64 px, `max_frame_step_px` 74.22 px. The verifier cost is about
0.2 ms per frame: length does not strain the CPU verifier.

Finding families in the verifier summary: `motion` (including `pop-in`, `jiggle`, oscillation),
`pad`, `dropped`, `gpu_cap`, `missing_font`, `clip`, `clip_close`, `overflow`, `overlap`, `zero`,
`contrast`, `text_jitter`, `osc`, `blur_strobe`, `blur_snap`, `audio`. The film binary's
`--lint --json` reports the same families under its own key names (`missing_scene_font`,
`clip_close_race`, `oscillations`, `blur_strobe_risk`, `blur_snap_ghost`); read the `findings`
block for the exact names. On the demo, `--lint --json --from f0 --to f30` was clean: 30 frames,
0 defects, 45 ms. The first run of this film reported:

- `motion[pop-in]` at frame 451: title rule grew from zero half-width and first appeared one frame
  after the cut → start from a visible seed (6 pt).
- `motion[jiggle]` ×10: pulse eased to a stop at every tick and restarted; title discs pulsed with a
  sharp reset → constant-speed glide, static discs.

Budget limits from upstream: 4,096 each of UI triangles, quads and strokes per frame; 256 shader
rects per pass. Verify JSON reports the peaks so you can see the headroom.

## 7. Design lessons that keep 2D films clean

1. **Exist on the cut frame.** Any node in the new shot must be drawn at the cut frame (visible
   seed), or not exist at all until it fades in from alpha 0.
2. **Constant speed beats ease-to-stop for repeated motion.** Stop-start motion at every beat reads
   as a jiggle to the verifier and as a stutter to the eye.
3. **Declare cuts.** `Scene.cuts` keeps legitimate jumps between shots out of the motion audit.
4. **Advance the grain.** `.with_grain_frame(sample.frame, 0u64)`.
5. **Hold still understandably, and declare holds.** The demo's static layouts make video QA
   report four frozen-span warnings (it still passes). On a quiet 1080p typographic film the
   moving elements are small, so nearly every shot can count as frozen even while it moves: One
   Clock reported 23 spans covering 3226 of 3600 frames before holds. List the truly still ranges
   in the plan's `holds[]`, which `bloodweave qa` passes as `--hold`; One Clock's 4 holds cut the
   warnings to 20 (2708 frames). If a hold is not intentional, move more area (a full-width layer
   drift or a filling bar) or shorten it. `--strict-health` fails on frozen spans.
6. **Measure at rest.** Long headlines must fit the column with margins; `seen` and `text` in the
   plan should match what the still shows.
7. **Check contrast.** Muted text on ink must stay readable; the verifier has a `contrast` family.

## 8. Minimal 2D film skeleton

```blood
namespace bloodshot.my_film

priv fn clock() -> bloodshot.BeatGrid { bloodshot.BeatGrid.new(120.0) }

@derive(Copy)
priv struct Sheet { priv w: f32 }

impl bloodshot.Painter for Sheet {
    fn draw(r: Sheet, sample: bloodshot.Sample, mut stage: bloodshot.Stage, mut v: ui.View<bloodshot.PreviewMsg>) {
        let t_ns = sample.t_ns
        let st = v.style(ui.Style { bg: .Some(ui.Color.srgb(14u8, 20u8, 24u8, 1.0)) })
        v.stack("root", ui.Box { style: st, w: ui.Sizing.Fill, h: ui.Sizing.Fill }) { mut v =>
            stage.set_cinema_grade(bloodshot.gpu.CinemaGrade.apple_dark().with_grain_frame(sample.frame, 0u64))
            let a = bloodshot.ramp(t_ns, clock().beat_ns(0), bloodshot.ms(500))
            bloodshot.draw_text(mut v, mut stage, "title", "MY FILM", bloodshot.TextSpec {
                x: 480.0 - r.w * 0.5, y: 220.0, size_pt: 72.0, face: ui.FACE_SEMIBOLD,
                ink: ui.Color.with_alpha(ui.Color.srgb(242u8, 233u8, 216u8, 1.0), a)
            })
        }
    }
}

// build_scene: rig w = bloodshot.exact_advance("MY FILM", 72.0, ui.FACE_SEMIBOLD),
// Scene { cuts: [], auto_glide: true, ... }
```

A text node that fades in from alpha 0 exists at every frame (alpha 0 at t = 0), so no pop-in.

For a long-form 2D film, copy `films/one-clock/main.blood`: one `draw` with a shot index and local
shot time, one helper per shot, a `texts(k)` table, measured widths in the rig, and `holds[]` in
the plan.
