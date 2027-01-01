# 02 · Blood for film authors

Blood is the language of everything in this repo: the film (`main.blood`) and the plan checker
(`tools/filmcheck`). This reference is a field guide for the parts you need. Upstream, more detail
lives in the Blood repository: `skills/blood/SKILL.md`, `skills/blood/references/language.md` and
`docs/guide/language.md`.

Tested version: **Blood 0.0.29** (pre-alpha; syntax can change).

## 1. Packages, namespaces, files

A package is a folder with `package.blood`:

```blood
Package {
    name: "filmcheck"
    version: "0.1.0"
    entry: "filmcheck.main"
}
```

- `entry` names the namespace and function that run: `filmcheck.main`.
- Every file starts with `namespace filmcheck` (or `namespace bloodshot.the_quiet_interval` for a
  film inside the Bloodshot checkout).
- `pub` exports an item; `priv` keeps it to the file and, by bare name, to other files of the same
  namespace and package. Write the access keyword explicitly.
- Tests live in `*_tests.blood` in the same namespace and call package functions.

In Bloodshot a film lives at `src/examples/studies/<name>/main.blood` with namespace
`bloodshot.<name>` (lowercase letters, digits, underscores; the name must start with a letter).
BloodWeave's launcher turns `the-quiet-interval` into `the_quiet_interval` and copies the file
there. You write `namespace bloodshot.the_quiet_interval` at the top of the film.

## 2. Bindings and functions

```blood
let x = 3.5            // locals are mutable; there is NO `let mut`
x = x + 1.0
let y = x              // moving a value
```

- **No `let mut`.** The compiler rejects it as old syntax: "`let mut` was removed; write `let`
  instead".
- **Parameters are read-only by default.** To return ownership, write `move` at the call site and
  `move p: T` on the parameter, or call `.clone()`.
- To mutate a receiver, declare the parameter `mut`: `priv fn Checker.expect(mut c: Checker, ...)`.
  Call it on a plain `let c = Checker { ... }`; the compiler borrows it mutably.
- Methods are free functions on a type: `Type.method(value, args)`, called as `value.method(args)`.
- Function signatures order: `fn name(params) -> Ret needs { services } fails { errors }` (either
  clause is optional).

## 3. Types you will use

### Structs

```blood
@derive(std.Json)
pub struct Shot {
    pub id: u64,
    pub title: str,
    pub text: Vec<TextLine>,
}

pub struct Report { pub slug: str, pub checks: u64, pub findings: Vec<Finding> }
```

- Struct literals: `Finding { rule: "json", detail: "..." }`; missing fields take their defaults
  (`pub accent: bool = false`). Update syntax exists too: `AudioQaConfig { allow_sof_hard_cut: true,
  ..opts.acfg }`.
- Derives used here: `@derive(std.Json)` for JSON codecs, `@derive(Eq, Show)` for equality and
  printing, `@derive(Copy)` for small value types copied by assignment.
- Fields without `pub` are private to the file; the film `Sheet` rig and checker structs are private.

### Options, results, enums

```blood
Some(wav)                      // Option<str>
let v: Option<str> = .None
if x is .Some(v) { ... }
match path { .Some(wav) => ..., .None => ... }
```

- `Option<T>` values are `.Some(x)` and `.None`.
- `match` copies enum payloads; `if x is .Some(v)` binds and tests.
- `Result`-like returns use `.Ok(x)` and `.Err(e)` in matches.

### Failure handling

A function that can fail declares `fails { ErrorType }`. The caller either propagates with `?` or
handles the failure:

```blood
// propagate (caller must also declare fails)
let film: Film = std.json.decode<Film>(text)?

// fallback for a default
let text = std.sys.Fs.read_text(args[0]) ?? ""

// handle here
let film: Film = try { std.json.decode<Film>(text)? } catch { std.json.Bad { .. } => {
    return json_bad()
} }
```

- Inside a `test "..." { ... }` block, `?` is allowed without a `fails` row; a failure fails the test.
- `eprintln` does not fail; do not write `eprintln(...)?`. `write_out` in the same probe build did
  require a fails row and `?`.
- Error payloads are accessed with fields (for example `e.detail` on Bloodshot errors).

### Services (`needs` / `provide`)

I/O is a capability passed explicitly:

```blood
pub fn main() -> u8 needs { std.sys.Stdio } fails { std.sys.IoError } {
    provide { std.sys.Host } {
        let args = std.os.args()
        std.sys.Stdio.write_out("hello\n")?
        0u8
    }
}
```

- `std.sys.Host` provides `std.sys.Stdio`, `std.sys.Fs`, `std.sys.Env`, etc.
- A helper that prints must declare `needs { std.sys.Stdio }` or the checker rejects the call with
  `service_wiring`.
- A film's `main` provides `bloodshot.FilmHost`; its `run` declares the needs it uses
  (`std.sys.Fs`, `std.sys.Process`, `std.sys.Env`, `std.sys.Stdio`, `std.sys.Clock`,
  `ui.WindowHost`, `bloodshot.Host`, `bloodshot.TextHost`).

## 4. Strings, numbers, collections

```blood
let name = "quiet"
let s = "beat $name is ${g.beat_s(4)} s"      // interpolation: $name, ${expr}
let long = """
{
  "slug": "$slug"
}
"""                                             // block string: newline after opener
out.push("line\n")                              // append to a str
let n = out.len()                               // u64
let copy = slug.clone()                         // owned copy instead of a move
```

- No `+` on strings. Build text with interpolation and `.push`.
- String comparison with `==`. Raw strings: `r"..."` or `r#"..."#`.
- Numeric literals: plain `2.5` is `f64`; integer literals need a suffix in loops and typed
  contexts: `0u64..n`, `8u8`, `48000u32`.
- Casts: `x.to_f64()`, `x.to_u64()`, `f.to_f32()`.
- Useful free functions: `std.f64.abs`, `std.f64.floor`, `std.f64.round`,
  `std.num.min<T>`, `std.num.max<T>`.
- Collections: `Vec<T>` with literals `[a, b]`, `[]`, `.push(x)`, `.len()`, indexing `v[i]`.
- Ranges: `0u64..n` (exclusive), `1..=16u64` (inclusive). Tuples: `let (a, b) = expr`.
- Closures: `{ mut v => ... }` or `{ x => x + 1 }` pass code to `v.stack(...)` and friends.

## 5. JSON in Blood

`std.json` gives compile-free decoding for any struct:

```blood
@derive(std.Json)
pub struct Cue { pub t_s: f64, pub kind: str, pub accent: bool = false, pub note: Option<str> }

@derive(std.Json)
pub struct Audio { pub bpm: f64, pub cues: Vec<Cue>, pub mastering: str = "" }

let a: Audio = try { std.json.decode<Audio>(text)? } catch { std.json.Bad { .. } => ... }
let back: str = std.json.encode<Audio>(a)
```

- Fields with defaults may be omitted in the JSON; `Option<T>` fields may be omitted and decode to
  `.None`; missing required fields fail with `std.json.Bad`.
- Unknown keys are ignored (so the checker can ignore extra keys in `film.json`).
- `std.json.encode_pretty` exists for reports.
- Numbers: use `u64` for integer JSON values (`"id": 1`) and `f64` for real values (`"start_s": 2.5`).

## 6. A CLI tool in Blood (`tools/filmcheck`)

```blood
namespace filmcheck

pub fn validate(text: str) -> Report { ... }          // never fails; bad JSON becomes a finding

pub fn report_text(rep: Report) -> str { ... }

pub fn main() -> u8 needs { std.sys.Stdio } fails { std.sys.IoError } {
    provide { std.sys.Host } {
        let args = std.os.args()
        if args.len() == 0u64 {
            std.sys.Stdio.eprintln("usage: filmcheck <film.json>")
            return 2u8
        }
        let text = std.sys.Fs.read_text(args[0]) ?? ""
        let rep = validate(text)
        std.sys.Stdio.write_out(report_text(rep))?
        if passed(rep) { 0u8 } else { 1u8 }
    }
}
```

- `std.os.args()[0]` is the first argument the user typed (not the program name).
- Return `u8` from `main` for the exit code: filmcheck returns 0 (PASS), 1 (findings or unreadable
  plan), 2 (usage).
- A helper that prints needs `needs { std.sys.Stdio }`; the CLI `run` and `main` both declare it.

Build and test:

```sh
blood check                 # parse, types, ownership, service wiring, effects
blood test --engine vm      # run test blocks without Clang
blood build                 # native binary in the package folder (needs Clang)
```

`blood build` needs a C compiler. On Windows set `BLOOD_CC` to `clang.exe` (the engine's
`target/win/env.sh` does this and adds LLVM's `bin` to `PATH`). `blood run` is native-only; it has no
`--engine` flag.

## 7. The film harness

A Bloodshot film is a package inside the engine checkout. The demo film's skeleton:

```blood
namespace bloodshot.the_quiet_interval

priv fn clock() -> bloodshot.BeatGrid { bloodshot.BeatGrid.new(96.0) }

priv struct Sheet { title_w: f32, /* widths measured once */ }

impl bloodshot.Painter for Sheet {
    fn draw(r: Sheet, sample: bloodshot.Sample, mut stage: bloodshot.Stage, mut v: ui.View<bloodshot.PreviewMsg>) {
        let t_ns = sample.t_ns
        // pure draw from t_ns
    }
}

priv fn build_scene(path: Option<str>) -> bloodshot.Scene<Sheet> needs { std.sys.Fs, bloodshot.TextHost } fails { bloodshot.Error } { ... }

pub fn run(args: Vec<str>) -> u8 needs { ... } {
    let params = try { bloodshot.FilmParams.parse(args)? } catch { u => return cli.report(u) }
    try {
        params.apply_cli_overrides()?
        let .Some(opts) = params.finish()? else { return 0u8 }
        if !opts.uses_audio() { return bloodshot.run_scene_cli(build_scene(.None)?, opts) }
        // synthesize WAV to a temp file, then run with audio
        bloodshot.run_scene_cli(build_scene(.Some(wav.clone()))?, opts)
    } catch { e => { std.sys.Stdio.eprintln("...: ${e.detail}"); 1u8 } }
}

pub fn main() -> u8 {
    provide { bloodshot.FilmHost } {
        run(std.os.args())
    }
}
```

This pattern comes from Bloodshot's `skills/bloodshot/examples/copper_relay.blood`. `FilmParams`
gives the film Bloodshot's standard CLI (`--stills`, `--at`, `--audio-out`, `--lint`, `-o`, …);
`run_scene_cli` does the work. Silent commands skip the WAV because `opts.uses_audio()` is false.
Read `copper_relay.blood` in the engine checkout for the full version,
`films/the-quiet-interval/main.blood` in this repo for the 2D short film version,
`films/one-clock/main.blood` for the 2D long-form version (one `draw` with a shot switch and 24
shot helpers), and `films/amber-at-rest/main.blood` for the 3D (`Scene3D`) version.

## 8. Compiler messages met while building this repo

| Message (short) | Meaning | Fix |
|---|---|---|
| `old_syntax: let mut was removed; write let instead` | Old mutation syntax | `let out = ""` |
| `moved_read_param: cannot move out of read parameter 'rule'` | A read parameter's value was moved into a struct | `rule.clone()` (or `move rule: str` on the parameter and `move` at each call) |
| `` `?` needs a call that can fail `` | `eprintln(...)?` — this call does not fail | Drop the `?` |
| `service_wiring: this call needs std.sys.Stdio ...` | Missing `needs { std.sys.Stdio }` | Add `needs { std.sys.Stdio }` to the function and its callers, or provide at the root |
| `unhandled_failure: std.json.decode raises std.json.Bad` | `?` without a `fails` row | `try { ...? } catch { std.json.Bad { .. } => ... }`, `?? fallback`, or add `fails { std.json.Bad }` and `?` |
| `unknown flag '--engine'` (from `blood run`) | `--engine vm` is a `blood test` flag only | Use `blood test --engine vm` for tests; `blood build` for a binary |
| `could not start clang.exe` | No C compiler for a native build | Install LLVM, put `clang` on `PATH` or set `BLOOD_CC`; or use `blood test --engine vm` |
| `untyped_literal: the float literal has no type from its slot: suffix the first element ([0.0f32, ..])` | A list of plain float literals in an `f32` slot, e.g. `[124.0, 316.0]` passed to a parameter of type `[f32]` | Suffix the first element: `[124.0f32, 316.0, 480.0]` (or annotate `let xs: [f32] = [...]`). Seen in One Clock's `stat`, `act`, `gate` and orbit position lists |
| `the literal has no type` on `0.25 + 0.75 * x` (or on the result before `.to_u64()`) | A literal-only expression keeps an open numeric type until it is stored or passed to a typed call | Annotate the binding: `let a: f32 = 0.25 + 0.75 * value`; for nanosecond times pass typed values (`bloodshot.ms(3900)`, `bloodshot.ramp(lt, start_ns, span_ns)`) instead of bare numbers |

## 9. Further reading upstream

- `skills/blood/SKILL.md` — short language manual with a std table.
- `skills/blood/references/language.md` — full syntax and semantics (ownership, services, tests).
- `docs/guide/language.md` — the tutorial-style guide.
- `pkg/audio/` — `audio.sfx.Track` and the mastering functions used by the film.
- `std/` — JSON, filesystem, stdio, numeric helpers.
