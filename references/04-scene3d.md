# 04 · The 3D path (Scene3D)

> **Status in this repo.** Verified with real runs. The second demo film,
> [`films/amber-at-rest/`](../films/amber-at-rest/TREATMENT.md), is a 4.0 s 1920×1080 @ 30 fps
> film built on `Scene3D`: filmcheck PASS (133 checks), verifier CLEAN (120 frames, 0 findings,
> 21–22 ms), render 120 frames in 104.6 s (~1.1 fps), video/audio/sync/cue QA passed. Section 2 and
> Section 8 describe what that film actually uses; the rest of the API map comes from the
> upstream docs and source at commit `cecea40969d42a315b28e7c5cb88c9ad75d879b6` and is marked
> where the demo does not exercise it.

Bloodshot describes itself as a code-first film studio that combines 3D modeling, path tracing,
simulation, 2D motion graphics, compositing, editing and sound mixing in one codebase
(`README.md`). The starter 3D film upstream is `src/examples/flagship/celadon.blood`: a silent
2.0 s path-traced study of a turned ceramic cup with `FilmParams`. On this machine `celadon`
verified CLEAN (120 frames, 2 ms) and rendered a 960 × 540 still on the Windows D3D12/wgpu host
(4.3 s at 48 spp, 5 bounces, 3 denoise passes). The upstream tutorial walks through it in
`skills/bloodshot/references/first-film.md` (Lesson 2, "Turn a rim into a volume — Scene3D").

## 1. The same film model

A 3D film is still `Scene<T>` drawn from `sample.t_ns` through `impl bloodshot.Painter`. The
difference is inside the scene: the builder creates meshes, materials, lights, a camera and
environments once; `draw` updates camera or object transforms from time and submits the 3D scene
to the stage. Determinism is the same promise: build once, draw from `t_ns`, seed variation, and
any frame renders independently.

Two rules for 3D that the demo follows:

- 3D `Scene3D` stays at **1 outer shutter tap**; motion blur is in-path through
  `Scene3D.begin_shutter` and `moving_instance_trs` / `rolling_sphere`. The demo's 2D default
  shutter blur (8 taps) is not used; its render log reads `blur auto/hann 180deg (subframes 120,
  avg 1.0x)` — one trace per frame.
- Model in **SI metres** (`1.0` = 1 m) so lights, `ao_radius` and lens units agree.

The film's `Scene` differs from the 2D film in two fields: `geometry: move g` and a rig struct
that holds `bloodshot.MeshId` values beside the measured text widths. Everything else — harness,
`Seq`, `cuts`, `audio`, `FilmParams`, `run_scene_cli` — is the same as the 2D film.

## 2. What the demo uses (compiled and rendered)

From [`films/amber-at-rest/main.blood`](../films/amber-at-rest/main.blood):

| Job | Call | Notes from the run |
|---|---|---|
| Mesh container | `let g = bloodshot.Geometry3D {}` · `g.add(mesh)` → `MeshId` | Build meshes in `build_scene`, store ids in the rig, pass `geometry: move g` to `Scene` |
| Meshes | `Mesh3D.cyclorama(40.0, 12.0, -7.5, 4.0, 14.0)` · `Mesh3D.sphere(0.36, 2u64)` · `Mesh3D.disc(0.52, 96u64)` · `Mesh3D.panel()` | `sphere(radius, subdivisions)`: subdivisions 2 = 3,968 tris. `disc(radius, segments)` is centred at the origin in XZ facing +Y. `panel()` feeds `area_light` |
| Colours | `bloodshot.v3(x, y, z)` (linear) · `bloodshot.V3.srgb(214u8, 104u8, 28u8)` | Material albedo is linear; `srgb` converts from 8-bit sRGB |
| Material | `bloodshot.Material3D { albedo, roughness, base_ior, clearcoat, coat_roughness, coat_ior }` | The glaze: roughness 0.28, clearcoat 0.70, coat_roughness 0.07, base_ior 1.46 |
| Camera | `bloodshot.Camera3D.photograph(eye, aim, focus, 0.024, 0.050, 4.0)` | Arguments: sensor height 0.024 m, focal 0.050 m, stop 4.0; same units as the scene |
| Static object | `s.instance(mesh, bloodshot.Transform3D {}, mat)` | Default transform is identity at the origin; `Transform3D.at(p)` places an object |
| Moving object | `s.moving_instance_trs(mesh, Transform3D.at(c_open), Transform3D.at(c_close), mat)` | Pose at shutter open and at shutter close; the tracer blurs in-path. Both poses must be orthonormal and shear-free |
| Light | `s.area_light(panel, center, target, up, width, height, radiance)` | Two lights share one `panel()` mesh: warm key 1.6 × 1.3 m, cool rim 0.8 × 1.2 m; radiance is an RGB vector |
| Shutter and trace | `s.begin_shutter(open, close, bloodshot.Trace3D { spp: 32u32, bounces: 3u32, sample_key: .Some(96u64), denoise_passes: 3u32, coverage_filter: 0.62, environment: v(0.030, 0.036, 0.045), exposure: 1.15 })` | Shutter is in-path: pass the camera at `t` and `t + stage.shutter_s` |
| Canvas | `bloodshot.CanvasSpec { fps: bloodshot.Fps(30u32), ..bloodshot.CanvasSpec.hd1080p60() }` | `Fps(30u32)` sets 30 fps on the 1080p spec; `shutter_samples` stays at the 1-tap default |
| Grade | `stage.set_cinema_grade(bloodshot.gpu.CinemaGrade { log_contrast: 1.03, bloom_threshold: 1.45, bloom_intensity: 0.042, bloom_radius_px: 18.0, vignette: 0.16 })` | Display ink and titles stay outside the lens |
| Text over 3D | `bloodshot.draw_text(mut v, mut stage, key, text, bloodshot.TextSpec { x, y, size_pt, face, ink })` plus `stage.plate_ground_full(ui.Color.srgb(20u8, 26u8, 33u8, 1.0))` | Draw inside the root `v.stack(...)` closure after `stage.scene3d`; `plate_ground_full` declares the dark plate tone behind the type for the contrast audit |

Shape of the draw function:

```blood
impl bloodshot.Painter for Sheet {
    fn draw(r: Sheet, sample: bloodshot.Sample, mut stage: bloodshot.Stage, mut v: ui.View<bloodshot.PreviewMsg>) {
        v.stack("still life", ui.Box { w: ui.Sizing.Fill, h: ui.Sizing.Fill }) { mut v =>
            let t = bloodshot.secs(sample.t_ns)
            let t_close = t + stage.shutter_s
            expose(r, mut stage.scene3d, camera(t), camera(t_close), t, t_close)
            stage.plate_ground_full(PLATE_GROUND)
            stage.set_cinema_grade(/* ... */)
            draw_overlay(r, mut v, mut stage, sample.t_ns)   // 2D text above the plate
        }
    }
}
```

`expose` calls `begin_shutter`, then `instance` (sweep, disc), `moving_instance_trs` (sphere)
and `area_light` (key, rim). The camera at `t` and `t + stage.shutter_s` keeps the in-path blur
continuous through pans; keep the camera function guarded at declared cuts so a shutter window
never straddles two shots (at 30 fps with a 180° shutter no frame window crosses a beat cut).

Motion choices that worked: a `Bezier { x1: 0.38, y1: 0.0, x2: 0.21, y2: 1.0 }` ease for both
camera moves, and a smoothstep for the sphere roll so it starts and stops with zero speed. The
CPU verifier reported 0 findings, 0 warnings, 0 defect counters and 0 audio findings on the first
build; `--lint --json --from f0 --to f30` was clean.

## 3. Geometry (upstream map, not all used by the demo)

From the upstream SKILL and `references/geometry.md`:

| Job | Tools named upstream |
|---|---|
| Build meshes | `Mesh3D` builders (lathes, sweeps, lofts, splines, subdivision), sparse SDF sculpting and booleans up to `1024³`, glTF/GLB import and export |
| Hard-surface detail | `Mesh3D.beveled(BevelOptions { width, segments, angle_deg })`, `Mesh3D.creased_normals(crease_deg)`, `Mesh3D.decimated(spec, part_ids)` |
| Other geometry | `QuadMesh`, ribbons, `KdTree3D`, `SdfGrid`, `DynamicMesh3D`, `Paint3D` |
| Hair, foliage, particles | grooms, growth and sphere clouds (`references/geometry.md`) |

Read `references/geometry.md` in the engine checkout for signatures and the `///` contracts.

## 4. Materials and textures (upstream map)

Upstream `references/materials.md` lists:

- 20 OpenPBR recipes and shader-time weathering, ambient occlusion and triplanar mapping.
- `Tex2D` textures and text-to-texture, swatches, noise.
- Volume and medium types `Medium`, `Phase`, `Vol3D`, `Medium3D`.
- Direct, HDR and R16 textures; 23 `MaterialMasks3D` slots to pack maps.
- Recipes called out as holding up beside a photograph: silk, dust, sand, stone.

The demo uses only the scalar `Material3D` fields listed in section 2 (albedo, roughness, IOR,
clearcoat); no texture maps, no recipes, no volumes.

## 5. Lights, environment and atmosphere

Bloodshot's "Why 3D looks flat, dark or noisy" table gives the exact starting rig:

- **Key**: `Scene3D.area_light`, `Scene3D.aimed_silk` or `Scene3D.softbox`.
- **Fill**: `Scene3D.bounce_card` (may be negative).
- **Rim**: `Scene3D.silk`.
- **Environment**: `Trace3D.hdri` with `Environment3D { studio: true }` or `daylight: true`, or
  `bake_physical_sky` plus `Color2D.upload_env_hdr`.
- **Pools**: `Spot3D { door_x, door_y, gobo, .. }.irradiance_at_aim(irr)`.
- **Exposure**: raise linear `Trace3D.exposure` (`2.0` = +1 stop).

The demo uses two `area_light` panels and a constant `environment` colour as fill (no HDRI, no
bounce card, no gobo, no fog). More in `references/lighting.md`: soft-edged lights,
`specular_scale`, shadow `ignore` groups, soft `PointLight3D.radius`, `bake_physical_sky`,
`Trace3D.fog`, scrims and IES profiles.

## 6. Cameras

`references/camera.md` covers `CameraRig`, `MacroLens`, `Camera3D`, roll and shutter, depth of
field and focus moves. The `scripts/shot` calculator helps plan a framing; the CPU `scout` command
(`./scripts/bloodshot scout <example> --beat NAME`) reports subject framing, motion and review
picks as JSON before you spend GPU time.

The demo uses one lens for both shots (`Camera3D.photograph` with a 24 mm sensor height, 50 mm
focal length, f/4). Focus tracks the sphere: `length(aim - eye) - 0.10` m in front of the sphere
centre. At 2.4–3.3 m the depth of field is deep; no focus pull is needed.

## 7. Rendering and simulation

- **Tracing**: hardware path tracing (MetalRT on Apple Silicon), headless CPU/WGSL on Linux,
  wgpu on Windows. `Trace3D` holds tracing settings; `BLOODSHOT_SPP` sets samples per pixel;
  adaptive error and OIDN denoising (macOS arm64) are available; 19 AOVs can be written; remote
  render farm tools exist (`references/rendering.md`, `references/engine.md`).
- **Measured cost of the demo** (Windows 10 x64, RTX 3070 D3D12/wgpu host, 1920 × 1080 @ 30 fps,
  4 meshes, 2 area lights, 1 trace per frame): 120 frames in **59.0 s** (~2.0 fps) at spp 16 with
  2 denoise passes, and **104.6 s** (~1.1 fps) at spp 32 with 3 denoise passes. 1:1 crops at
  spp 16 showed mild speckle on the sphere shadow side and the disc edge; spp 32 with 3 denoise
  passes removed it. `denoise_passes` therefore runs on this Windows host inside the trace.
- **Simulation**: `Take<F>`, `Solver<F>`, `TimeMap`, `Events`, `Field`, `Collider`, `Emitter`,
  `Volume`, `DustSim` (`references/simulation.md`), plus the study shelf for rigid bodies, glass,
  debris and plumes; `references/liquid.md` covers jets, wet films, splash crowns and open sea;
  `references/sim-limits.md` lists solver limits and verification. Not used by the demo.
- **QA for 3D**: the same `verify` runs on the CPU with short sampling; `--lint --json` collects
  defects. See section 8 for what it does and does not audit.

## 8. Text over a 3D plate, and what the verifier sees

Text over 3D works the same way as 2D text: draw it with `draw_text` on the stage after the
`Scene3D` call, inside the root stack. `CinemaGrade` applies to the picture, not to the ink.

- **Declare the plate tone.** Call `stage.plate_ground_full(color)` (or `plate_ground` for a
  rect) with the tone the 3D plate shows behind the type. The contrast audit measures the type
  against that declared ground. It does **not** sample the rendered 3D pixels: in the first
  test stills, muted labels over the bright cyan disc passed the contrast audit but were hard to
  read. Keep type on the dark part of the plate, or check the real stills yourself.
- **The verifier audits the overlay, not the plate.** On the 3D film `verify --json` reports
  `clean: true`, 120 frames, 0 findings, 0 warnings, `min_font_pt: 12.0`, and budget counters
  `peak_tris: 0`, `peak_quads: 0`, `peak_strokes: 0`, `peak_shader_rects: 0`;
  `max_shutter_step_px` and `max_frame_step_px` are 0.0. The 3D meshes and in-path motion are
  not part of those counters. Plate quality, blur and motion rest on stills review, 1:1 crops
  and video QA.
- **Video QA sees the rendered plate.** On the demo, `qa --video` passed with peak general
  flashes 2/s, red flashes 1/s, 0 violations and 1 warning: a frozen span on frames 89–119
  (31 frames, max MAD 0.00046), the landing at 3.0 s and the intended rest hold to the end. The cut detector
  matched the one cut (frame 60, offset −1.00 ms) and cue QA matched the 2.0 s cue (delta
  1.0 ms).

## 9. When to use 3D in a BloodWeave film

Use 3D when the film needs:

- a physical object the camera moves around (a product, a cup, a mechanism),
- true optical effects (depth of field, reflections, refraction, dispersion, soft shadows),
- or light as the subject (a studio rim, a daylight shift, a pool of light).

Stay in 2D (reference 03) when the film is type, diagrams, UI, data, logos or flat illustration: 2D
verifies and renders faster, the type audit is stronger, and the look is fully predictable.

Write the plan the same way (`film.json`); in `camera` and `lighting` fields put real numbers —
lens focal length in millimetres, rig type, key/fill/rim colours or temperatures, environment.
`hero_s` picks the still that proves the material and light. Shots of 1.0–8.0 s and cuts on whole
beats apply equally. On the demo machine, 2D at 1080p60 with 8 shutter taps rendered at ~11.6 fps;
3D at 1080p30 with 32 spp rendered at ~1.1 fps. Budget 3D time per frame, not per second.

## 10. What is not verified

Measured here (film 2, Windows D3D12/wgpu host): `Geometry3D.add`, `Mesh3D.cyclorama`,
`Mesh3D.sphere`, `Mesh3D.disc`, `Mesh3D.panel`, scalar `Material3D` with clearcoat,
`Camera3D.photograph`, `Transform3D.at`, `Scene3D.begin_shutter`, `instance`,
`moving_instance_trs`, `area_light`, `Trace3D` with `spp` / `bounces` / `sample_key` /
`denoise_passes` / `coverage_filter` / `environment` / `exposure`, `CanvasSpec` with
`Fps(30u32)`, `CinemaGrade`, `plate_ground_full`, 2D text over the plate, the filmcheck plan
gates, the verifier and all four QA passes.

Not measured in this repo: simulation and liquids, `rolling_sphere` and grain materials, textures
and `Tex2D`, HDRIs and `Environment3D`, silk/bounce-card/joint lights, spot and gobo lights, SDF
sculpting and booleans, glTF import/export, volumes and fog, AOVs, adaptive error tracing, OIDN
(macOS arm64 only), render farm tools, `scout`/`inspect` on a 3D film, and 3D on Linux or macOS.
Upstream names beyond section 2 come from the SKILL, README and reference index at commit
`cecea40969d42a315b28e7c5cb88c9ad75d879b6`; signatures may differ in newer commits. Read the
upstream reference before using them.
