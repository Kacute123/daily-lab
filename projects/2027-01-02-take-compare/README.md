# Take Compare

Rank several AI-generated voice takes by objective audio QC metrics, so you
can pick the best one without listening to every take end to end.

Generated TTS takes fail in predictable ways: long dead-air pauses, clipped
peaks, far-too-quiet levels, or a duration that does not match the script.
Take Compare measures each WAV file and scores it 0–100.

## What it measures

- Duration, sample rate, channels
- Peak and RMS level (dBFS)
- Silence ratio and longest silence (20 ms frames below −45 dBFS)
- Clipped-sample ratio
- Optional penalty when the duration is far from `--expected-seconds`

Scoring heuristics (documented in `score_take`): long silence and clipping
cost the most; healthy speech RMS is roughly −26 to −14 dBFS.

## Run

No dependencies — Python 3.10+ standard library only. PCM WAV
(8/16/32-bit, mono or multi-channel) is supported.

```bash
python3 take_compare.py take1.wav take2.wav take3.wav
python3 take_compare.py take1.wav take2.wav --expected-seconds 30
python3 take_compare.py take1.wav take2.wav --json
```

Example output:

```text
1. take2.wav  score=98.0  dur=29.84s  rms=-19.3dBFS  peak=-2.1dBFS  longest_silence=0.42s  silence=12%  clipped=0.00%
2. take1.wav  score=71.5  dur=34.10s  rms=-21.0dBFS  peak=-1.4dBFS  longest_silence=3.86s  silence=31%  clipped=0.00%
```

## Test

```bash
python3 -m unittest -v
```

## Inspiration

Weekend experiment day in daily-lab. New-year tech coverage keeps returning
to one theme — AI tools entering their "prove the value" phase — and the
most practical version of that for generated voice is verifying each take
before shipping it. This experiment also prototypes a "compare takes"
feature for the wav-doctor flagship project (generated-audio QC).

Part of [daily-lab](https://github.com/Kacute123/daily-lab), a daily
experiment series. Written with AI assistance (AI-collaborative daily
experiment); code is original.
