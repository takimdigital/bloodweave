# 01 · Preproduction: from brief to `film.json`

The plan comes before the film code. A film that is planned in numbers is easy to check, cheap to
change and hard to break. `tools/filmcheck`, written in Blood, reads `film.json` and tells you in
one pass whether the plan can become the film you describe.

## 1. From brief to beat sheet

Answer three questions before you write a single field:

1. **Who wants what?** (the subject of the film: a pulse, a character, a product, an idea)
2. **What stands in the way?** (the tension: a gap, a distance, a missing piece)
3. **What changes?** (the turn the viewer should feel; if nothing changes, it is a loop or a mood
   piece — say so in the treatment)

Write a one-sentence **logline** from the answers. It goes into `film.json` (`logline`) and the
treatment. Demo: *"A single pulse crosses a sixteen-beat rule, and the silence between its beats
turns out to be the music."*

Then choose the clock:

```
duration_s = beats × 60 / bpm
```

| Tempo | Beats | Bars (4/4) | Duration |
|---|---|---|---|
| 120 BPM | 16 | 4 | 8.0 s |
| 120 BPM | 24 | 6 | 12.0 s |
| 120 BPM | 40 | 10 | 20.0 s |
| 96 BPM | 16 | 4 | 10.0 s |
| 96 BPM | 32 | 8 | 20.0 s |
| 90 BPM | 24 | 6 | 16.0 s |
| 120 BPM | 240 | 60 | 120.0 s (One Clock) |

`filmcheck` requires `duration_s` to equal `beats × 60 / bpm` (within 1 ms) and the beats to fill a
whole number of bars. Pick the tempo that fits the subject: 96 BPM (period 0.625 s) for a calm
piece, 120 BPM (0.5 s) for a tight one.

Next, split the beats into shots. For a 10 s film, four 2.5 s shots on bar lines (beats 0, 4, 8,
12, 16) give each idea room to be read. Each shot gets one job: a title, a position on the grid, a
change of layer scale, a return, a name.

## 2. The `film.json` contract

`filmcheck` decodes the plan with `std.json.decode<Film>`. Required fields must exist; unknown keys
are ignored (for example `palette` in the demo plan: it states the colour grammar for the
treatment and is not checked by `filmcheck`).

### meta

| Field | Type | Rule |
|---|---|---|
| `slug` | string | non-empty; matches the folder name under `films/` |
| `title` | string | non-empty |
| `logline` | string | non-empty, one sentence |

### canvas

| Field | Type | Rule |
|---|---|---|
| `width_px` | number | even, 320..=7680 |
| `height_px` | number | even, 180..=4320 |
| `fps` | number | 24, 25, 30, 48, 50 or 60 |
| `duration_s` | number | > 0 and ≤ 3600; `duration_s × fps` is a whole number of frames |

HD layout is 960 × 540 points at 2× pixel ratio (1920 × 1080 px). Write layout positions in points,
not pixels.

### tempo

| Field | Type | Rule |
|---|---|---|
| `bpm` | number | > 0 and ≤ 300 |
| `beats_per_bar` | number | whole number ≥ 1 |
| `beats` | number | whole number, ≥ one bar, fills whole bars |

`duration_s` must equal `beats × 60 / bpm`. In Blood, `bloodshot.BeatGrid.new(bpm)` gives
`beat_s(n) = n × 60 / bpm`, so beat 0 is at t = 0. Cuts at beats 4, 8, 12 land at 2.5, 5.0, 7.5 s
at 96 BPM.

### acts (optional)

`id`, `title`, `start_s`, `end_s`, `job`. When present: non-empty fields, `end_s > start_s`, the
first act starts at 0, each act starts where the previous one ends, the last ends at `duration_s`,
and ids are unique. Short films may omit acts.

### scenes (optional up to 12 shots, required above 12)

`id`, `title`, `act`, `shots` (`[first, last]`), `start_s`, `end_s`, `world`, `summary`.
When present: `shots` is a two-number range; the first scene starts at shot 1; each next scene
starts one shot after the previous scene ends; the last ends at the last shot; `start_s` and
`end_s` equal the first and last shot times; when acts exist, `act` names an existing act and the
scene sits inside it. Scenes must cover every shot.

A 120 s film with 24 shots needs 12 scenes (one range per two shots):
`"scenes": [{ "id": "the-grid", "title": "The Grid", "act": "act-1", "shots": [1, 2], ... }, ...]`.
`shots` is always two numbers, first and last; a scene may span 2–4 shots.

### holds (optional)

`from_s`, `to_s`, optional `note`. Intentional still ranges, for example a still panel or a rest
hold at the end. Rules: `to_s > from_s`; `0 ≤ from_s` and `to_s ≤ duration_s`; ranges ascend and
do not overlap (`holds.range`, `holds.order`). `filmcheck --holds` prints them as `FROM..TO`
comma-separated, and `./tools/bloodweave qa` passes each as `--hold FROM..TO` to Bloodshot's
picture QA, which exempts those frames from frozen-span warnings. Do not list moving shots: the
holds are a statement that the picture is still there on purpose.

```json
"holds": [
  { "from_s": 25.0, "to_s": 30.0, "note": "shot 6 is a still panel" },
  { "from_s": 115.6, "to_s": 120.0, "note": "end card holds after its rule opens" }
]
```

### shots

| Field | Type | Rule |
|---|---|---|
| `id` | integer | runs 1..N in order |
| `title` | string | non-empty |
| `start_s`, `end_s` | number | first starts at 0; each starts where the last ended; last ends at `duration_s`; length 1.0–8.0 s |
| `start_beat`, `end_beat` | number | whole beats; equal `start_s × bpm / 60` and `end_s × bpm / 60` (1 ms tolerance); `start_beat < end_beat`; within the film |
| `camera` | string | non-empty; prose or settings (lens, rig, move) |
| `lighting` | string | non-empty |
| `story` | string | non-empty; what changes in this shot |
| `seen` | string | non-empty; what the viewer actually sees — concrete enough to audit |
| `hero_s` | number | inside `[start_s, end_s)`; the frame you will review |
| `text[]` | array | at least one line; each line has `text`, `size_pt` (8..=200), `reveal_s` in `[0, shot length)` |

### The read-hold rule

Every display line of **22 pt or more** must stay on screen long enough to read:

```
required  = max(0.6, min(0.9 + chars / 24, 0.62 × shot_duration))   seconds
available = shot_duration − reveal_s + 0.05
pass if   available + 1e-9 ≥ required
```

- `0.9 + chars / 24`: a 0.9 s base plus 1/24 s per character.
- `0.62 × shot_duration`: the line may take at most 62 % of the shot; the rest is for looking.
- `0.6`: never require less than 0.6 s.
- `reveal_s` is when the line starts to appear; `+0.05` credits the last 50 ms of a fade.

Demo: `one strike. then another.` is 22 pt, 22 characters, in a 2.5 s shot with `reveal_s` 0.
Slow = 0.9 + 22/24 = 1.817 s; cap = 0.62 × 2.5 = 1.55 s; required = 1.55 s; available = 2.55 s → pass.
A 22 pt line revealed at 1.0 s in a 2.0 s shot would have available 1.05 s and required
max(0.6, min(1.817, 1.24)) = 1.24 s → fail with `text.hold`.

Lines under 22 pt (kickers, footers, labels) only need a non-empty `text` and a valid `size_pt` and
`reveal_s`.

### audio

| Field | Type | Rule |
|---|---|---|
| `bpm` | number | equals `tempo.bpm` |
| `target_lufs` | number | −24..=−12 |
| `true_peak_dbtp` | number | ≤ −1.0 |
| `mastering` | string | optional note |
| `voice` | object | optional narration plan: `provider` (informational), optional `voice`, `model`, `gain_db`, `lines[]` |
| `cues[]` | array | at least one; each `t_s` inside `[0, duration_s]`, non-decreasing; `kind` in `tick`, `riser`, `impact`, `whoosh`, `chime`, `sweep`, `bed`; optional `accent`, `note` |

### voice (optional narration)

A film with a narrator lists its lines under `audio.voice`; `tools/voice.py` turns them into
`voice/voice.wav` and the film mixes that track under its score (reference 05, §7). One Clock
carries 24 lines, one per shot:

```json
"voice": {
  "provider": "freellmapi",
  "gain_db": -15.0,
  "lines": [
    { "at_s": 0.4, "text": "One Clock. A plan before a picture." },
    { "at_s": 5.4, "text": "Sixty bars. Four beats to a bar." }
  ]
}
```

Rules: `voice.lines` is not empty; every line has non-empty `text` (`voice.text`); `at_s` sits in
`[0.02, duration_s − 0.02]` (`voice.edge`); `at_s` strictly ascends (`voice.order`); and
`0.35 + chars / 14` seconds must fit between `at_s` and the next line's `at_s` (or
`duration_s − 0.02`) (`voice.fit`). The estimate is a plan check only: `tools/voice.py` measures
the real TTS length and refuses a line that cannot fit even after a 1.30× time-fit. Optional
`voice` / `model` are passed to the gateway. `gain_db` records the voice mix gain the film
applies (One Clock: −15.0); the film source owns that number as `VOICE_GAIN_DB` and the checker
does not read `gain_db` — keep the plan and the film equal.

Two cue rules come from the sound QA that will run later:

- **Quiet edges.** No cue in the first 20 ms or the last 20 ms (`t_s` must be ≥ 0.02 and
  ≤ `duration_s − 0.02`). Bloodshot's audio QA measures the first and last 20 ms and fails
  `sof_chop` / `eof_chop` when either edge is above −45 dBFS. A cue at t = 0 breaks this rule.
- **A cue on every cut.** Every shot after the first has a cue within 0.02 s of its `start_s`.

Demo: the first cue is the beat-1 tick at 0.625 s; the last is the beat-15 tick at 9.375 s. Cuts at
2.5, 5.0 and 7.5 s each have tick + riser + impact.

## 3. Template

This plan passes `filmcheck` as written (it is the same shape the tool's own tests use: 120 BPM,
two 2.0 s shots, cut at beat 4 = 2.0 s).

```json
{
  "slug": "my-film",
  "title": "My Film",
  "logline": "One sentence: who wants what, and what stands in the way.",
  "canvas": { "width_px": 1920, "height_px": 1080, "fps": 60, "duration_s": 4.0 },
  "tempo": { "bpm": 120, "beats_per_bar": 4, "beats": 8 },
  "shots": [
    {
      "id": 1, "title": "One", "start_s": 0.0, "end_s": 2.0, "start_beat": 0, "end_beat": 4,
      "camera": "flat 2D stage, static", "lighting": "key on ink field",
      "story": "The subject is introduced.", "seen": "Large type reads A BEAT on a dark field.",
      "hero_s": 1.0,
      "text": [ { "text": "A BEAT", "size_pt": 88, "reveal_s": 0.0 } ]
    },
    {
      "id": 2, "title": "Two", "start_s": 2.0, "end_s": 4.0, "start_beat": 4, "end_beat": 8,
      "camera": "flat 2D stage, static", "lighting": "key on ink field",
      "story": "The answer lands.", "seen": "Large type reads A GAP on a dark field.",
      "hero_s": 3.0,
      "text": [ { "text": "A GAP", "size_pt": 88, "reveal_s": 0.0 } ]
    }
  ],
  "audio": {
    "bpm": 120,
    "target_lufs": -19.0,
    "true_peak_dbtp": -2.0,
    "mastering": "audio.sfx.Track.master_clean, no room tone",
    "cues": [
      { "t_s": 0.5, "kind": "tick" },
      { "t_s": 2.0, "kind": "tick", "accent": true, "note": "cut: Two" },
      { "t_s": 3.0, "kind": "tick" }
    ]
  }
}
```

For acts, scenes and a palette in context, read `films/the-quiet-interval/film.json` (2D),
`films/amber-at-rest/film.json` (3D, one cut, 133 checks) or `films/one-clock/film.json` (long
form: 4 acts, 12 scenes, 24 shots, 4 holds, 285 cues, 24 voice lines, 2221 checks).

## 4. Running `filmcheck`

```sh
./tools/bloodweave check the-quiet-interval
# PASS filmcheck: the-quiet-interval - 4 shots, 2 scenes, 3 cuts, 209 checks, 0 findings
```

The launcher builds `tools/filmcheck` with the Blood compiler (`$BLOOD_BIN`, `blood` on `PATH`, or
the engine's own compiler), then runs it on the plan. Direct use:

```sh
cd tools/filmcheck
blood build
./filmcheck ../../films/the-quiet-interval/film.json   # filmcheck.exe on Windows
blood test --engine vm                                  # 16 VM tests
./filmcheck --cuts ../../films/the-quiet-interval/film.json   # 2.5,5.0,7.5
./filmcheck --holds ../../films/one-clock/film.json     # 25.0..30.0,45.0..50.0,87.6..90.0,115.6..120.0
```

Exit codes: `0` pass, `1` findings (or an unreadable plan, reported as a `json` finding), `2`
usage. With `--cuts`, the tool prints the cut times of shots 2..N as a comma list (the demo prints
`2.5,5.0,7.5`); `./tools/bloodweave qa` uses this for cue sync, and `--cuts` exits 1 when the plan
does not decode or has no cut. With `--holds`, it prints the plan's hold ranges as `FROM..TO`
comma-separated, or nothing when the plan declares none. A failing run prints one line per finding:

```
FAIL filmcheck: my-film - 1 findings across 209 checks
  [text.hold] shot 2 text 1 ("A GAP") holds 0.25 s but needs 1.15 s at 24 chars/s and at most 62 percent of the shot
```

Rule tags you may see: `json`, `meta.*`, `canvas.*`, `tempo.*`, `acts.*`, `shots.*`, `text.*`,
`scenes.*`, `holds.*`, `audio.*`, `voice.*` (with `voice` present), `voice.text`, `voice.edge`,
`voice.order`, `voice.fit`.

The tool's 16 VM tests cover: a clean two-shot plan passes; a late reveal triggers `text.hold`; a
cue at t = 0 triggers `audio.edge`; a cut without a nearby cue triggers `audio.cue`; a loudness
target outside the range triggers `audio.loudness`; a cut off the beat grid triggers `shots.beats`;
uncovered scenes trigger `scenes.cover`; bad JSON becomes one `json` finding; `cut_times` returns
`2.0` for the clean plan and `""` for bad JSON; valid holds pass and `hold_ranges` returns
`1.5..3.0,3.2..3.8`; a reversed or out-of-film hold triggers `holds.range`; overlapping holds
trigger `holds.order`; a clean voice plan passes; a voice line at 0 s triggers `voice.edge`; a
voice line that runs into the next line triggers `voice.fit`; two lines at the same time trigger
`voice.order`.

## 5. Preproduction checklist

- [ ] Logline is one sentence and says what changes
- [ ] Duration, tempo, bars and beats agree (`duration_s = beats × 60 / bpm`)
- [ ] Every cut is on a whole beat (bar lines for a short film)
- [ ] Every shot has `story`, `seen`, `hero_s` and at least one display line
- [ ] Every line of 22 pt or more passes the read-hold rule
- [ ] Acts and scenes tile the shots (scenes required above 12 shots)
- [ ] Intentional still ranges are listed in `holds[]` (ascending, inside the film)
- [ ] Narration, when planned: `audio.voice.lines` passes `voice.edge`, `voice.order`, `voice.fit`;
      numbers are spelled as spoken; `tools/voice.py` reports every line inside its window
- [ ] Audio has a cue on every cut, no cue in the first or last 20 ms, loudness −24..−12 LUFS,
      true peak ≤ −1.0 dBTP
- [ ] `./tools/bloodweave check <slug>` prints PASS
