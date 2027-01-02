"""Tests for take_compare. Run: python3 -m unittest -v"""

import math
import struct
import tempfile
import unittest
import wave
from pathlib import Path

import take_compare as tc

RATE = 16000


def write_wav(path: Path, samples: list[float]) -> None:
    frames = b"".join(
        struct.pack("<h", max(-32768, min(32767, int(s * 32767)))) for s in samples
    )
    with wave.open(str(path), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(RATE)
        wav.writeframes(frames)


def tone(seconds: float, amplitude: float = 0.3, freq: float = 220.0) -> list[float]:
    return [
        amplitude * math.sin(2 * math.pi * freq * i / RATE)
        for i in range(int(seconds * RATE))
    ]


class TakeCompareTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_healthy_take_scores_high(self):
        p = self.dir / "good.wav"
        write_wav(p, tone(2.0))
        m = tc.analyze(p)
        self.assertAlmostEqual(m.duration_s, 2.0, places=2)
        self.assertEqual(m.longest_silence_s, 0.0)
        self.assertGreaterEqual(m.score, 90.0)

    def test_long_silence_is_penalised_and_ranked_last(self):
        good = self.dir / "good.wav"
        bad = self.dir / "bad.wav"
        write_wav(good, tone(3.0))
        write_wav(bad, tone(1.0) + [0.0] * (2 * RATE) + tone(1.0))
        ranked = tc.rank([str(bad), str(good)])
        self.assertTrue(ranked[0].path.endswith("good.wav"))
        self.assertGreaterEqual(ranked[1].longest_silence_s, 1.9)
        self.assertLess(ranked[1].score, ranked[0].score)

    def test_clipping_is_penalised(self):
        p = self.dir / "clipped.wav"
        write_wav(p, [1.0 if i % 2 else -1.0 for i in range(RATE)])
        m = tc.analyze(p)
        self.assertGreater(m.clipped_ratio, 0.9)
        self.assertLess(m.score, 70.0)

    def test_expected_seconds_penalty(self):
        near = tc.score_take(
            silence_ratio=0.1, longest_silence_s=0.3, clipped_ratio=0.0,
            rms_dbfs=-20.0, duration_s=30.0, expected_seconds=30.0,
        )
        far = tc.score_take(
            silence_ratio=0.1, longest_silence_s=0.3, clipped_ratio=0.0,
            rms_dbfs=-20.0, duration_s=15.0, expected_seconds=30.0,
        )
        self.assertGreater(near, far)

    def test_trailing_silence_not_penalised(self):
        p = self.dir / "tail.wav"
        write_wav(p, tone(2.0) + [0.0] * (2 * RATE))
        m = tc.analyze(p)
        self.assertGreaterEqual(m.trailing_silence_s, 1.9)
        self.assertEqual(m.longest_internal_silence_s, 0.0)
        self.assertGreaterEqual(m.score, 90.0)

    def test_24bit_wav_supported(self):
        p = self.dir / "good24.wav"
        frames = b"".join(
            int(max(-1.0, min(1.0, s)) * 8388607).to_bytes(3, "little", signed=True)
            for s in tone(1.0)
        )
        with wave.open(str(p), "wb") as wav:
            wav.setnchannels(1); wav.setsampwidth(3); wav.setframerate(RATE)
            wav.writeframes(frames)
        m = tc.analyze(p)
        self.assertAlmostEqual(m.duration_s, 1.0, places=2)
        self.assertGreaterEqual(m.score, 90.0)

    def test_cli_json_exit_code(self):
        p = self.dir / "good.wav"
        write_wav(p, tone(1.0))
        self.assertEqual(tc.main([str(p), "--json"]), 0)

    def test_cli_missing_file_exit_code(self):
        self.assertEqual(tc.main([str(self.dir / "nope.wav")]), 2)


if __name__ == "__main__":
    unittest.main()
