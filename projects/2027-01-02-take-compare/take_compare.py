#!/usr/bin/env python3
"""take-compare: rank AI-generated voice takes by objective audio QC metrics.

Zero-dependency (Python standard library only). Reads PCM WAV files,
measures duration, peak/RMS level, silence and clipping, then scores each
take from 0-100 so you can pick the best of several generated takes
without listening to every one end to end.

This is a daily-lab experiment that prototypes a "compare takes" feature
for the wav-doctor flagship project.
"""

from __future__ import annotations

import argparse
import array
import json
import math
import sys
import wave
from dataclasses import asdict, dataclass
from pathlib import Path

SILENCE_DBFS = -45.0
FRAME_SECONDS = 0.02  # 20 ms analysis frames


@dataclass
class TakeMetrics:
    path: str
    duration_s: float
    sample_rate: int
    channels: int
    peak_dbfs: float
    rms_dbfs: float
    silence_ratio: float
    longest_silence_s: float
    longest_internal_silence_s: float
    leading_silence_s: float
    trailing_silence_s: float
    clipped_ratio: float
    score: float


def _dbfs(value: float) -> float:
    """Convert a linear amplitude in [0, 1] to dBFS (floor -120)."""
    if value <= 0:
        return -120.0
    return max(-120.0, 20.0 * math.log10(value))


def _read_mono_samples(path: Path) -> tuple[list[float], int, int]:
    """Read a PCM WAV file and return (mono samples in [-1, 1], rate, channels)."""
    with wave.open(str(path), "rb") as wav:
        channels = wav.getnchannels()
        width = wav.getsampwidth()
        rate = wav.getframerate()
        frames = wav.readframes(wav.getnframes())

    if width == 1:  # unsigned 8-bit
        raw = array.array("B", frames)
        samples = [(b - 128) / 128.0 for b in raw]
    elif width == 2:  # signed 16-bit
        raw = array.array("h", frames)
        if sys.byteorder == "big":
            raw.byteswap()
        samples = [s / 32768.0 for s in raw]
    elif width == 3:  # signed 24-bit, little-endian
        samples = [
            int.from_bytes(frames[i:i+3], "little", signed=True) / 8388608.0
            for i in range(0, len(frames) - 2, 3)
        ]
    elif width == 4:  # signed 32-bit
        raw = array.array("i", frames)
        if sys.byteorder == "big":
            raw.byteswap()
        samples = [s / 2147483648.0 for s in raw]
    else:
        raise ValueError(f"unsupported sample width: {width} bytes")

    if channels > 1:  # downmix by averaging channels
        mono = []
        for i in range(0, len(samples) - channels + 1, channels):
            mono.append(sum(samples[i : i + channels]) / channels)
        samples = mono
    return samples, rate, channels


def score_take(
    *,
    silence_ratio: float,
    longest_silence_s: float,
    clipped_ratio: float,
    rms_dbfs: float,
    duration_s: float,
    expected_seconds: float | None = None,
) -> float:
    """Score a take 0-100. Penalties are simple, documented heuristics."""
    score = 100.0
    # Long dead air is the classic generated-TTS failure mode.
    score -= min(40.0, max(0.0, longest_silence_s - 0.8) * 8.0)
    score -= min(25.0, max(0.0, silence_ratio - 0.25) * 60.0)
    # Clipping is unrecoverable.
    score -= min(30.0, clipped_ratio * 3000.0)
    # Healthy speech RMS is roughly -26..-14 dBFS.
    if rms_dbfs < -26.0:
        score -= min(20.0, (-26.0 - rms_dbfs) * 1.5)
    elif rms_dbfs > -14.0:
        score -= min(20.0, (rms_dbfs + 14.0) * 2.0)
    # Optional: penalise takes far from the expected script length.
    if expected_seconds and expected_seconds > 0:
        ratio = duration_s / expected_seconds
        if ratio < 0.8 or ratio > 1.25:
            score -= min(25.0, abs(math.log2(ratio)) * 30.0)
    return round(max(0.0, min(100.0, score)), 1)


def analyze(path: str | Path, expected_seconds: float | None = None) -> TakeMetrics:
    p = Path(path)
    samples, rate, channels = _read_mono_samples(p)
    duration = len(samples) / rate if rate else 0.0
    peak = max((abs(s) for s in samples), default=0.0)
    rms = math.sqrt(sum(s * s for s in samples) / len(samples)) if samples else 0.0
    clipped = (
        sum(1 for s in samples if abs(s) >= 0.999) / len(samples) if samples else 0.0
    )

    frame_len = max(1, int(rate * FRAME_SECONDS))
    silent_frames = 0
    total_frames = 0
    longest_run = 0
    current_run = 0
    silent_flags: list[bool] = []
    for start in range(0, len(samples), frame_len):
        chunk = samples[start : start + frame_len]
        if not chunk:
            continue
        frame_rms = math.sqrt(sum(s * s for s in chunk) / len(chunk))
        total_frames += 1
        is_silent = _dbfs(frame_rms) < SILENCE_DBFS
        silent_flags.append(is_silent)
        if is_silent:
            silent_frames += 1
            current_run += 1
            longest_run = max(longest_run, current_run)
        else:
            current_run = 0

    silence_ratio = silent_frames / total_frames if total_frames else 0.0
    longest_silence = longest_run * FRAME_SECONDS
    # Align with wav-doctor 0.1.1: leading/trailing silence (e.g. a reverb
    # tail) is reported but does not drive the score; internal dead air does.
    first = next((i for i, f in enumerate(silent_flags) if not f), len(silent_flags))
    last = next((i for i in range(len(silent_flags)-1, -1, -1) if not silent_flags[i]), -1)
    leading_silence = first * FRAME_SECONDS
    trailing_silence = (len(silent_flags) - 1 - last) * FRAME_SECONDS if last >= 0 else 0.0
    internal_flags = silent_flags[first:last+1] if last >= first else []
    longest_internal_run = run = 0
    for f in internal_flags:
        run = run + 1 if f else 0
        longest_internal_run = max(longest_internal_run, run)
    longest_internal = longest_internal_run * FRAME_SECONDS
    internal_silence_ratio = (sum(internal_flags) / len(internal_flags)) if internal_flags else 0.0
    rms_db = _dbfs(rms)
    return TakeMetrics(
        path=str(p),
        duration_s=round(duration, 3),
        sample_rate=rate,
        channels=channels,
        peak_dbfs=round(_dbfs(peak), 2),
        rms_dbfs=round(rms_db, 2),
        silence_ratio=round(silence_ratio, 4),
        longest_silence_s=round(longest_silence, 3),
        longest_internal_silence_s=round(longest_internal, 3),
        leading_silence_s=round(leading_silence, 3),
        trailing_silence_s=round(trailing_silence, 3),
        clipped_ratio=round(clipped, 6),
        score=score_take(
            silence_ratio=internal_silence_ratio,
            longest_silence_s=longest_internal,
            clipped_ratio=clipped,
            rms_dbfs=rms_db,
            duration_s=duration,
            expected_seconds=expected_seconds,
        ),
    )


def rank(paths: list[str], expected_seconds: float | None = None) -> list[TakeMetrics]:
    """Analyze every take and return them best-first."""
    return sorted(
        (analyze(p, expected_seconds) for p in paths),
        key=lambda m: m.score,
        reverse=True,
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Rank generated voice takes (WAV) by objective QC score."
    )
    parser.add_argument("takes", nargs="+", help="WAV files to compare")
    parser.add_argument(
        "--expected-seconds",
        type=float,
        default=None,
        help="expected script duration; takes far from it lose points",
    )
    parser.add_argument("--json", action="store_true", help="emit JSON")
    args = parser.parse_args(argv)

    try:
        results = rank(args.takes, args.expected_seconds)
    except (wave.Error, EOFError, ValueError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps([asdict(r) for r in results], indent=2))
    else:
        for i, r in enumerate(results, 1):
            print(
                f"{i}. {r.path}  score={r.score:.1f}  "
                f"dur={r.duration_s:.2f}s  rms={r.rms_dbfs:.1f}dBFS  "
                f"peak={r.peak_dbfs:.1f}dBFS  "
                f"longest_internal_silence={r.longest_internal_silence_s:.2f}s  "
                f"silence={r.silence_ratio:.0%}  clipped={r.clipped_ratio:.2%}"
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
