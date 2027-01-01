#!/usr/bin/env python3
"""voice.py - generate the narration track for a BloodWeave film.

Usage: python tools/voice.py <slug> [--force] [--no-tts]

Reads films/<slug>/film.json -> audio.voice.lines (each { "at_s": s, "text": "..." }).
Calls FreeLLMAPI POST /v1/audio/speech for each line and keeps the raw reply in
films/<slug>/voice/line_NN.<ext> (cached by text hash). Then it trims the silence at both ends,
time-fits the line to its window, levels the active speech, and assembles
films/<slug>/voice/voice.wav: 48 kHz stereo 16-bit, exactly the film duration, silent at both
edges.

The film mixes voice.wav into its score when BLOODWEAVE_VOICE points at it; tools/bloodweave
sets that variable for `verify`, `audio`, `render` and `raw`. Provenance and timings are written
to films/<slug>/voice/voice_meta.json.

Options:
  --force   call the gateway again even when a cached line matches its text
  --no-tts  use only cached lines; fail if a line is missing

Environment:
  FREELLMAPI_KEY   unified key from the FreeLLMAPI app (never written to disk)
  FREELLMAPI_URL   gateway base URL (default http://127.0.0.1:31415/v1)
"""
import hashlib
import json
import math
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SR = 48000
TARGET_RMS_DBFS = -18.0           # active-speech RMS per line, before the film master
MAX_PEAK_DBFS = -1.0              # per-line peak ceiling, before the film master
MAX_TEMPO = 1.30                  # fastest time-fit the tool accepts
SILENCE_DBFS = -45.0              # trim and active-RMS floor
EDGE_PAD_S = 0.02                 # silence kept around the trimmed speech
FADE_S = 0.008                    # raised-cosine fade on both ends of a line
GAP_BEFORE_NEXT_S = 0.55          # a line ends this long before the next line starts
LAST_LINE_EDGE_S = 0.10           # the last line ends this long before the film ends
DEFAULT_GATEWAY = "http://127.0.0.1:31415/v1"


def die(msg: str) -> None:
    sys.stderr.write("voice: error: " + msg + "\n")
    sys.exit(1)


def say(msg: str) -> None:
    sys.stdout.write("voice: " + msg + "\n")


def text_hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def gateway_base() -> str:
    base = (os.environ.get("FREELLMAPI_URL") or DEFAULT_GATEWAY).rstrip("/")
    if not base.endswith("/v1"):
        base += "/v1"
    return base


def gateway_key() -> str:
    return os.environ.get("FREELLMAPI_KEY") or os.environ.get("FREELLMAPI_API_KEY") or ""


def gateway_error(code: int, body: bytes) -> str:
    detail = ""
    try:
        detail = json.loads(body.decode("utf-8", "ignore")).get("error", {}).get("message", "")
    except Exception:
        detail = body[:200].decode("utf-8", "ignore")
    if code == 401:
        return ("FreeLLMAPI rejected the key (401). Export FREELLMAPI_KEY from the FreeLLMAPI tray "
                "popover or Keys page, then run again.")
    if code == 429:
        return ("FreeLLMAPI is rate-limited or its monthly budget is spent (429). Retry later, or "
                "keep the cached lines with --no-tts.")
    if code == 503:
        return ("FreeLLMAPI has no speech model ready (503). Enable one in the FreeLLMAPI dashboard "
                "(Models -> Audio), or keep the cached lines with --no-tts.")
    return "FreeLLMAPI speech request failed (%d): %s" % (code, detail or "no detail")


def audio_container(data: bytes) -> str:
    if data[:4] == b"RIFF" and data[8:12] == b"WAVE":
        return "wav"
    if data[:4] == b"OggS":
        return "ogg"
    if data[:4] == b"fLaC":
        return "flac"
    if data[:3] == b"ID3" or (len(data) > 1 and data[0] == 0xFF and (data[1] & 0xE0) == 0xE0):
        return "mp3"
    if data[4:8] == b"ftyp":
        return "m4a"
    return ""


def call_tts(text: str, cfg: dict) -> tuple:
    """POST /v1/audio/speech. Returns (bytes, info dict). Never logs or saves the key."""
    key = gateway_key()
    if not key:
        return None, {"error": ("FREELLMAPI_KEY is not set. Export it from the FreeLLMAPI tray "
                                "popover or Keys page, or keep the cached lines with --no-tts.")}
    base = gateway_base()
    payload = {"input": text, "response_format": "mp3"}
    model = str(cfg.get("model") or "").strip()
    voice = str(cfg.get("voice") or "").strip()
    if model:
        payload["model"] = model
    if voice:
        payload["voice"] = voice
    last = None
    for attempt in range(1, 7):
        req = urllib.request.Request(base + "/audio/speech",
                                     data=json.dumps(payload).encode("utf-8"), method="POST")
        req.add_header("Authorization", "Bearer " + key)
        req.add_header("Content-Type", "application/json")
        req.add_header("Accept", "audio/*, application/json")
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                ctype = (r.headers.get("Content-Type") or "").split(";")[0].strip().lower()
                served_by = r.headers.get("X-Provider") or ""
                served_model = r.headers.get("X-Model") or r.headers.get("X-Routed-Via") or ""
                body = r.read()
            break
        except urllib.error.HTTPError as e:
            err = gateway_error(e.code, e.read())
            if e.code == 429 and attempt < 6:
                wait = 20.0 + 5.0 * attempt  # provider keys refresh within a minute
                say("gateway busy (429); waiting %.0f s (attempt %d of 6)" % (wait, attempt))
                time.sleep(wait)
                last = {"error": err}
                continue
            return None, {"error": err}
        except Exception as e:
            return None, {"error": ("FreeLLMAPI request failed at %s/audio/speech: %s. Is the "
                                    "FreeLLMAPI app running? Keep cached lines with --no-tts."
                                    % (base, getattr(e, "reason", e)))}
    else:
        return None, last or {"error": "FreeLLMAPI speech request failed"}
    if "json" in ctype or len(body) < 1000:
        return None, {"error": "FreeLLMAPI did not return audio: " + body[:240].decode("utf-8", "ignore")}
    container = audio_container(body)
    if not container:
        return None, {"error": "FreeLLMAPI returned bytes that are not a known audio file"}
    return body, {"served_by": served_by, "model": served_model, "container": container,
                  "content_type": ctype}


def ffmpeg_decode(path: Path, tempo: float = 1.0):
    """Decode any ffmpeg-readable file to 48 kHz stereo float64, optionally time-fitted."""
    import numpy as np
    cmd = ["ffmpeg", "-v", "error", "-i", str(path)]
    if abs(tempo - 1.0) > 0.002:
        cmd += ["-filter:a", "atempo=%.5f" % tempo]
    cmd += ["-f", "f32le", "-ac", "2", "-ar", str(SR), "-"]
    try:
        r = subprocess.run(cmd, capture_output=True)
    except FileNotFoundError:
        die("ffmpeg is not on PATH; install FFmpeg (7 or newer) and run again.")
    if r.returncode != 0:
        die("ffmpeg could not decode %s: %s" % (path.name, r.stderr.decode("utf-8", "ignore")[-300:]))
    a = np.frombuffer(r.stdout, dtype="<f4").astype(np.float64)
    if a.size < 2 or a.size % 2:
        die("ffmpeg decoded no stereo samples from %s" % path.name)
    return a.reshape(-1, 2)


def trim_silence(a, sr=SR, floor_dbfs=SILENCE_DBFS, pad_s=EDGE_PAD_S):
    import numpy as np
    thr = 10.0 ** (floor_dbfs / 20.0)
    env = np.max(np.abs(a), axis=1)
    idx = np.nonzero(env > thr)[0]
    if idx.size == 0:
        return None
    pad = int(round(pad_s * sr))
    first = max(0, int(idx[0]) - pad)
    last = min(len(a), int(idx[-1]) + 1 + pad)
    return a[first:last].copy()


def level_line(a, sr=SR, target_dbfs=TARGET_RMS_DBFS, peak_dbfs=MAX_PEAK_DBFS):
    """Level active speech to target_dbfs RMS, cap the peak, and fade both ends."""
    import numpy as np
    block = int(0.05 * sr)
    n = len(a) // block
    floor = 10.0 ** (SILENCE_DBFS / 20.0)
    if n == 0:
        rms = float(np.sqrt(np.mean(a ** 2)))
    else:
        blocks = a[: n * block].reshape(n, block, 2)
        r = np.sqrt(np.mean(blocks ** 2, axis=(1, 2)))
        active = r > floor
        if not active.any():
            return None, 0.0
        rms = float(np.sqrt(np.mean(blocks[active] ** 2)))
    if rms <= 0.0 or not math.isfinite(rms):
        return None, 0.0
    gain = 10.0 ** (target_dbfs / 20.0) / rms
    gain = min(max(gain, 10.0 ** (-18.0 / 20.0)), 10.0 ** (18.0 / 20.0))
    peak = float(np.max(np.abs(a))) * gain
    cap = 10.0 ** (peak_dbfs / 20.0)
    if peak > cap:
        gain *= cap / peak
    out = a * gain
    pad = min(int(round(FADE_S * sr)), len(out) // 2)
    if pad > 0:
        ramp = 0.5 * (1.0 - np.cos(np.linspace(0.0, math.pi, pad)))
        out[:pad] *= ramp[:, None]
        out[-pad:] *= ramp[::-1][:, None]
    return out, 20.0 * math.log10(gain)


def write_wav_i16(path: Path, samples, sr=SR, seed=0xB100D) -> None:
    """Write float64 stereo [-1, 1] as 16-bit PCM with deterministic TPDF dither."""
    import numpy as np
    rng = np.random.default_rng(seed)
    x = samples * 32767.0
    dither = rng.random(x.shape) - rng.random(x.shape)
    q = np.clip(np.round(x + dither), -32768.0, 32767.0).astype("<i2")
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(q.tobytes())


def load_meta(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}


def main(argv) -> int:
    import numpy as np
    args = [a for a in argv if not a.startswith("-")]
    flags = {a for a in argv if a.startswith("-")}
    if len(args) != 1 or "--help" in flags or "-h" in flags:
        say("usage: python tools/voice.py <slug> [--force] [--no-tts]")
        return 0 if ("--help" in flags or "-h" in flags) else 2
    slug = args[0]
    force = "--force" in flags
    no_tts = "--no-tts" in flags
    film_dir = ROOT / "films" / slug
    plan_path = film_dir / "film.json"
    if not plan_path.is_file():
        die("no plan at %s" % plan_path)
    try:
        plan = json.loads(plan_path.read_text(encoding="utf-8"))
    except Exception as e:
        die("film.json is not valid JSON: %s" % e)
    dur = float(plan.get("canvas", {}).get("duration_s", 0.0))
    if dur <= 0.0:
        die("film.json has no canvas.duration_s")
    voice = (plan.get("audio") or {}).get("voice")
    if not voice or not voice.get("lines"):
        die("%s has no audio.voice.lines in film.json; add a voice plan first" % slug)
    lines = voice["lines"]
    voice_dir = film_dir / "voice"
    voice_dir.mkdir(parents=True, exist_ok=True)
    meta_path = voice_dir / "voice_meta.json"
    old_meta = load_meta(meta_path)
    old_lines = old_meta.get("lines") if isinstance(old_meta.get("lines"), list) else []

    # Validate the plan shape before any work.
    prev_at = -1.0
    for i, ln in enumerate(lines):
        at = float(ln.get("at_s", -1.0))
        txt = str(ln.get("text", "")).strip()
        if not txt:
            die("voice line %d has no text" % (i + 1))
        if at < 0.02 or at > dur - 0.02:
            die("voice line %d at %.2f s sits in the first or last 20 ms; keep both file edges quiet"
                % (i + 1, at))
        if at <= prev_at:
            die("voice line %d at %.2f s does not start after line %d at %.2f s"
                % (i + 1, at, i, prev_at))
        prev_at = at

    total_frames = int(round(dur * SR))
    mix = np.zeros((total_frames, 2), dtype=np.float64)
    out_lines = []
    speech_total = 0.0
    path_bytes = 0
    missing = []
    for i, ln in enumerate(lines):
        n = i + 1
        at = float(ln["at_s"])
        text = str(ln["text"]).strip()
        h = text_hash(text)
        prev = old_lines[i] if i < len(old_lines) and isinstance(old_lines[i], dict) else {}
        cached_file = voice_dir / str(prev.get("file", "")) if prev.get("file") else None
        use_cache = (not force and prev.get("sha256") == h and cached_file is not None
                     and cached_file.is_file() and cached_file.stat().st_size > 1000)
        info = {}
        if use_cache:
            src = cached_file
            info = {"served_by": prev.get("served_by", ""), "model": prev.get("model", ""),
                    "container": prev.get("container", src.suffix.lstrip("."))}
            state = "cached " + src.name
        else:
            if no_tts:
                missing.append(n)
                continue
            body, info = call_tts(text, voice)
            if body is None:
                die("line %d (\"%s\"): %s" % (n, text, info.get("error", "TTS failed")))
            src = voice_dir / ("line_%02d.%s" % (n, info["container"]))
            src.write_bytes(body)
            state = "tts -> %s (via %s)" % (src.name, info.get("served_by") or "gateway")
        raw = ffmpeg_decode(src)
        raw_s = len(raw) / SR
        trimmed = trim_silence(raw)
        if trimmed is None:
            die("line %d (%s) is silent after trimming" % (n, src.name))
        speech_s = len(trimmed) / SR
        if i + 1 < len(lines):
            limit_s = float(lines[i + 1]["at_s"]) - GAP_BEFORE_NEXT_S
        else:
            limit_s = dur - LAST_LINE_EDGE_S
        available = limit_s - at
        fit_avail = available - 0.03  # leave room for frame rounding and fades
        if fit_avail <= 0.2:
            die("line %d at %.2f s has only %.2f s before the next line; move it earlier"
                % (n, at, available))
        tempo = 1.0
        fit = trimmed
        if speech_s > fit_avail:
            tempo = speech_s / fit_avail
            if tempo > MAX_TEMPO:
                die("line %d needs %.2f s but has %.2f s (tempo %.2f > %.2f); shorten the text: \"%s\""
                    % (n, speech_s, available, tempo, MAX_TEMPO, text))
            tempo = math.ceil(tempo * 1000.0) / 1000.0
            fit = trim_silence(ffmpeg_decode(src, tempo=tempo))
            if fit is None:
                die("line %d is silent after time-fitting" % n)
        leveled, gain_db = level_line(fit)
        if leveled is None:
            die("line %d (%s) has no active speech to level" % (n, src.name))
        start = int(round(at * SR))
        end = start + len(leveled)
        if end > total_frames:
            die("line %d ends at %.2f s, past the film end %.2f s; shorten the text"
                % (n, end / SR, dur))
        if end > int(round(limit_s * SR)) + 1:
            die("line %d ends at %.2f s, past its window %.2f s; shorten the text"
                % (n, end / SR, limit_s))
        mix[start:end] += leveled
        speech_total += len(leveled) / SR
        out_lines.append({
            "n": n, "at_s": at, "text": text, "sha256": h, "file": src.name,
            "served_by": info.get("served_by", ""), "model": info.get("model", ""),
            "container": info.get("container", src.suffix.lstrip(".")),
            "raw_s": round(raw_s, 3), "speech_s": round(len(leveled) / SR, 3),
            "tempo": tempo, "end_s": round(end / SR, 3),
            "gain_db": round(gain_db, 2),
        })
        say("line %02d at %6.2f s  end %6.2f s  speech %5.2f s%s  %s"
            % (n, at, end / SR, len(leveled) / SR,
               ("  tempo %.3f" % tempo) if tempo != 1.0 else "", state))
        # Save after every line so an interrupted run (rate limit, closed lid) keeps its cache.
        meta_path.write_text(json.dumps({
            "slug": slug, "provider": voice.get("provider", "freellmapi"),
            "voice": voice.get("voice", ""), "model": voice.get("model", ""),
            "complete": False, "lines": out_lines,
        }, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")

    if missing:
        die("offline mode (--no-tts) and no cached audio for line(s) %s; run without --no-tts"
            % ", ".join(str(m) for m in missing))

    wav_path = voice_dir / "voice.wav"
    write_wav_i16(wav_path, mix)
    path_bytes = wav_path.stat().st_size
    meta = {
        "slug": slug,
        "provider": voice.get("provider", "freellmapi"),
        "voice": voice.get("voice", ""),
        "model": voice.get("model", ""),
        "complete": True,
        "target_rms_dbfs": TARGET_RMS_DBFS,
        "sample_rate": SR,
        "channels": 2,
        "frames": total_frames,
        "duration_s": dur,
        "lines": out_lines,
        "speech_total_s": round(speech_total, 3),
        "voice_wav": wav_path.name,
        "voice_wav_bytes": path_bytes,
    }
    meta_path.write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n",
                         encoding="utf-8", newline="\n")
    say("%d lines, %.1f s of speech -> %s (%d bytes, %.1f s)"
        % (len(out_lines), speech_total, wav_path, path_bytes, dur))
    say("meta -> %s" % meta_path)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
