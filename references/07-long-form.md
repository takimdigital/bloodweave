# 07 · Long form

The 2D demo film is 10 seconds and the 3D demo is 4 seconds. The plan contract and the engine both scale to long films (minutes),
but a long film needs more structure in the plan and a more careful rendering plan. This reference
describes how to structure one and what is and is not proven in this repo.

> **Status.** `filmcheck` enforces the long-form rules (acts, scenes, scene coverage, read-hold)
> and its tests cover scene coverage failures. No long film has been produced in this repo yet, so
> the workflow below is a plan, not a measured result. Prove it step by step: plan → filmcheck →
> verify → stills → range renders → full render → QA.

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

Example for a 100 s film at 120 BPM: 200 beats = 50 bars. Say 3 acts, 9 scenes, 29 shots. Each act
covers 16–17 bars; each scene covers 2–4 shots and 5–6 bars; each shot lasts 2–4 s and cuts on a
whole beat. `duration_s = 200 × 60 / 120 = 100.0`.

CineWeave's long-form demo The Long Echo used exactly this shape (100 s, 3 acts, 9 scenes, 29 shots,
read-hold 54/54). BloodWeave's `film.json` carries the same hierarchy so the plan stays readable at
that size.

## 3. Planning beats and cuts at length

- Choose the tempo and total beats so `beats × 60 / bpm = duration_s` is exact. Beat 0 is at t = 0.
- Put act and scene boundaries on bar lines. Put every cut on a whole beat; bar-line cuts are
  easiest to remember and to sync (ticks, risers, impacts).
- `filmcheck` rules for scenes: `shots` is `[first, last]`; scene 1 starts at shot 1; each next
  scene starts one shot after the previous; the last ends at the final shot; `start_s` / `end_s`
  equal the first and last shot times; the scene sits inside its act; every shot is covered.
- Acts: first starts at 0, contiguous, last ends at `duration_s`, unique ids, each with `job`,
  `title` and `start_s < end_s`.
- Shot length stays 1.0–8.0 s. A long hold without a cut needs a written in-shot move in `camera`.

## 4. Read time at length

The read-hold rule from reference 01 applies to every line of 22 pt or more:

```
required  = max(0.6, min(0.9 + chars / 24, 0.62 × shot_duration))
available = shot_duration − reveal_s + 0.05
```

Consequences for long films:

- A 3.0 s shot can carry a 30-character line revealed at 0 s (available 3.05, required
  min(0.9 + 1.25, 1.86) = 1.86). Two long lines in one shot need either a longer shot or staggered
  reveals that still leave each line its hold.
- Keep one big display line per shot in dense passages; move supporting lines to 12–20 pt labels
  (the read-hold rule starts at 22 pt).
- `reveal_s` buys nothing for the hold if the line is still on screen: the formula subtracts it.
  Reveal late only when the text leaves early or the shot is long.

## 5. Film structure at length

- **One world per scene.** Give each scene a build function (or one `build_scene` with a match on
  scene id) and a shared rig of measured text widths. Reuse `TEXTS` constants rather than
  repeating literals between film and plan.
- **Keep the rig small.** Measure text once per distinct line; store widths by key or compute
  alignment offsets in the rig.
- **Cuts list.** `Scene.cuts` must list every hard cut of the whole film, in order. The verifier
  uses it to reset the motion window.
- **Timeline.** `Seq` names beats and seeks; add one `seq.beat(...)` per shot or act boundary so
  layout tools and `--dump-layout` show where you are.
- **Chapter the code.** Use `if t_ns < g.beat_ns(32) { ... } else if ...` blocks at act boundaries, or
  separate draw helpers per scene. The demo switches at beat 12 exactly this way.

## 6. Sound at length

- **Sections over a constant grid.** Let the beat grid run the whole film; change orchestration
  per act: ticks only in act 1, add impacts and risers in act 2, open to the full pulse in act 3.
  Plan the cue list with `accent: true` at act turns.
- **Density.** Keep risers and impacts for real turns; one cue per cut plus ticks is enough. The
  demo's levels (−22 dB plain ticks, −14 dB bar ticks, risers −30..−26, impacts −21..−15 before
  mastering) are a tested starting balance for a −19 LUFS target.
- **Master once** for the whole film; run audio QA once on the full WAV. Long silences or quiet
  edges at the head and tail still apply (first and last 20 ms quiet).
- **Cue sync** at length: `qa --video … --audio … --cues "t1,t2,…"` accepts a list of cue times or
  `name:sec` entries (`references/sound.md`). Pick the major cuts (act and scene turns) and check
  them all; the window is ±150 ms.
- For music and voice, the upstream `Score` and `MixGraph` tools exist (reference 05, §6). Not used
  in this repo yet.

## 7. Rendering and reviewing in ranges

- Render short ranges while developing: `bloodweave render <slug> out/watch.mp4 --from f120 --to f180`
  (end exclusive). A 60-frame range on the demo took 4.6 s.
- Review stills at every `hero_s` per shot and at each scene's first and last frame:
  `bloodweave stills <slug> f108,f258,...`.
- Render the full master once, with `--preset print`, from a state that passed `verify`.
- The full render is linear in frames: on the demo machine 600 frames at 1080p60 took 51.3 s
  (~11.6 fps). A 100 s film at 60 fps is 6,000 frames; estimate from a measured range, not from
  hope. Render chapter ranges separately if a long render is risky, then join the encoded parts
  (upstream `scripts/bloodshot movie join`) or render the full film in one run.
- Watch memory and disk: `target/` and `out/` grow; keep masters out of git.

## 8. Delivery at length

- `TREATMENT.md` gets one section per act and a shot table for the whole film.
- Media kit: poster, one contact sheet per act (6–9 frames each), a scene map table (act / scene /
  shots / time / beats / job), the full QA JSON, and the 720p preview.
- `README.md` results table lists the film's total shots, scenes, acts, read-hold checks passed
  and the QA numbers actually measured.
- Keep the master out of git; the 720p preview (1–10 MB) and stills are enough for the repo.

## 9. What is proven, what is not

| Part | Status |
|---|---|
| `film.json` acts / scenes / shot coverage / read-hold rules | Implemented in `filmcheck`; missing scene coverage is covered by a VM test; the 10 s demo exercises 2 acts, 2 scenes, 4 shots |
| Scene / act checks on a long plan | Not yet exercised on a real long plan in this repo — run `bloodweave check` early |
| Rendering in ranges | Exercised: 60-frame and 10-frame ranges on the demo |
| Full 600-frame render and QA | Measured on the 10 s demo |
| Multi-minute film render, memory and disk | Not measured; estimate from range renders |
| Music `Score`, `MixGraph`, voice-over, loops | Upstream tools; not used in this repo yet |

Treat the long film as a sequence of proven short steps: a plan that passes `filmcheck`, every
range verified CLEAN, stills approved, then one master and one QA run.
