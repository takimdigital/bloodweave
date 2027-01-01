# 04 · The 3D path (Scene3D)

> **Status in this repo.** The demo film is 2D. This reference is a map of Bloodshot's 3D API taken
> from the upstream docs and source at the researched commit. No 3D film ships here yet, so nothing
> in this file was measured on this machine. Treat it as a reading guide: open the upstream
> references named in each section before writing 3D code.

Bloodshot describes itself as a code-first film studio that combines 3D modeling, path tracing,
simulation, 2D motion graphics, compositing, editing and sound mixing in one codebase
(`README.md`). The 3D half is what separates it from a pure 2D motion tool. The starter 3D film is
`src/examples/flagship/celadon.blood`: a silent 2.0 s path-traced study of a turned ceramic cup with
`FilmParams`. The upstream tutorial walks through it in
`skills/bloodshot/references/first-film.md` (Lesson 2, "Turn a rim into a volume — Scene3D").

## 1. The same film model

A 3D film is still `Scene<T>` drawn from `sample.t_ns` through `impl bloodshot.Painter`. The
difference is inside the scene: the builder creates meshes, materials, lights, a camera and
environments once; `draw` updates camera or object transforms from time and submits the 3D scene to
the stage. Determinism is the same promise: build once, draw from `t_ns`, seed variation, and any
frame renders independently.

Bloodshot's own SKILL adds two rules for 3D:

- 3D `Scene3D` stays at **1 outer shutter tap** and blurs in-path via `Scene3D.begin_shutter` and
  `moving_instance_trs` (2D default shutter blur does not apply the same way).
- Model in **SI metres** (`1.0` = 1 m) so lights, `ao_radius` and lens units agree.

## 2. Geometry

From the upstream SKILL and `references/geometry.md`:

| Job | Tools named upstream |
|---|---|
| Build meshes | `Mesh3D` builders (lathes, sweeps, lofts, splines, subdivision), sparse SDF sculpting and booleans up to `1024³`, glTF/GLB import and export |
| Hard-surface detail | `Mesh3D.beveled(BevelOptions { width, segments, angle_deg })`, `Mesh3D.creased_normals(crease_deg)`, `Mesh3D.decimated(spec, part_ids)` |
| Other geometry | `QuadMesh`, ribbons, `KdTree3D`, `SdfGrid`, `DynamicMesh3D`, `Paint3D` |
| Hair, foliage, particles | grooms, growth and sphere clouds (`references/geometry.md`) |

Read `references/geometry.md` in the engine checkout for signatures and the `///` contracts.

## 3. Materials and textures

Upstream `references/materials.md` lists:

- 20 OpenPBR recipes and shader-time weathering, ambient occlusion and triplanar mapping.
- `Tex2D` textures and text-to-texture, swatches, noise.
- Volume and medium types `Medium`, `Phase`, `Vol3D`, `Medium3D`.
- Direct, HDR and R16 textures; 23 `MaterialMasks3D` slots to pack maps.
- Recipes called out as holding up beside a photograph: silk, dust, sand, stone.

## 4. Lights, environment and atmosphere

Bloodshot's "Why 3D looks flat, dark or noisy" table gives the exact starting rig:

- **Key**: `Scene3D.area_light`, `Scene3D.aimed_silk` or `Scene3D.softbox`.
- **Fill**: `Scene3D.bounce_card` (may be negative).
- **Rim**: `Scene3D.silk`.
- **Environment**: `Trace3D.hdri` with `Environment3D { studio: true }` or `daylight: true`, or
  `bake_physical_sky` plus `Color2D.upload_env_hdr`.
- **Pools**: `Spot3D { door_x, door_y, gobo, .. }.irradiance_at_aim(irr)`.
- **Exposure**: raise linear `Trace3D.exposure` (`2.0` = +1 stop).

More in `references/lighting.md`: soft-edged lights, `specular_scale`, shadow `ignore` groups, soft
`PointLight3D.radius`, `bake_physical_sky`, `Trace3D.fog`, scrims and IES profiles.

## 5. Cameras

`references/camera.md` covers `CameraRig`, `MacroLens`, `Camera3D`, roll and shutter, depth of
field and focus moves. The `scripts/shot` calculator helps plan a framing; the CPU `scout` command
(`./scripts/bloodshot scout <example> --beat NAME`) reports subject framing, motion and review
picks as JSON before you spend GPU time.

## 6. Rendering and simulation

- **Tracing**: hardware path tracing (MetalRT on Apple Silicon), headless CPU/WGSL on Linux, wgpu on
  Windows. `Trace3D` holds tracing settings; `BLOODSHOT_SPP` sets samples per pixel; adaptive error
  and OIDN denoising (macOS arm64) are available; 19 AOVs can be written; remote render farm tools
  exist (`references/rendering.md`, `references/engine.md`).
- **Simulation**: `Take<F>`, `Solver<F>`, `TimeMap`, `Events`, `Field`, `Collider`, `Emitter`,
  `Volume`, `DustSim` (`references/simulation.md`), plus the study shelf for rigid bodies, glass,
  debris and plumes; `references/liquid.md` covers jets, wet films, splash crowns and open sea;
  `references/sim-limits.md` lists solver limits and verification.
- **QA for 3D**: the same `verify` runs on the CPU with short sampling; `--lint --json` collects
  defects. `references/rendering.md` covers measuring two pictures (SSIM, ΔE), relight diffs and
  audits.

## 7. When to use 3D in a BloodWeave film

Use 3D when the film needs:

- a physical object the camera moves around (a product, a cup, a mechanism),
- true optical effects (depth of field, reflections, refraction, dispersion, soft shadows),
- or light as the subject (a studio rim, a daylight shift, a pool of light).

Stay in 2D (reference 03) when the film is type, diagrams, UI, data, logos or flat illustration: 2D
verifies and renders faster, the type audit is stronger, and the look is fully predictable.

Write the plan the same way (`film.json`); in `camera` and `lighting` fields put real numbers —
lens focal length in millimetres, rig type, key/fill/rim colours or temperatures, environment.
`hero_s` picks the still that proves the material and light. Shots of 1.0–8.0 s and cuts on whole
beats apply equally.

## 8. What we did not verify

No 3D film was built, verified or rendered for BloodWeave. The names above come from the upstream
SKILL, README and reference index at commit `cecea40969d42a315b28e7c5cb88c9ad75d879b6`; signatures
may differ in newer commits. Read the upstream reference before use, start from `celadon.blood`, and
expect longer setup and render times than the 2D demo.
