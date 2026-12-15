#!/usr/bin/env python3
"""Measure a short PipeWire playback run with its input staged in RAM."""

import argparse
from array import array
import math
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import tempfile
import wave


STAGING_ROOT = Path("/dev/shm")
RATE = 48000
SAMPLES = 18


def stop(signum, _frame):
    sys.exit(128 + signum)


def make_tone(path):
    def tone(frequency, length):
        period = array("h", (
            round(750 * math.sin(math.tau * frequency * index / RATE))
            for index in range(RATE // math.gcd(RATE, frequency))
        ))
        frames = (period * math.ceil(length / len(period)))[:length]
        if sys.byteorder == "big":
            frames.byteswap()
        return frames.tobytes()

    with wave.open(str(path), "wb") as output:
        output.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
        output.writeframes(tone(880, RATE // 2))
        output.writeframes(tone(440, 25 * RATE))


def playback_errors(report, node):
    errors = []
    for row in report.splitlines():
        fields = row.split()
        if len(fields) >= 10 and fields[0] == "R" and fields[-1] == node:
            errors.append(int(fields[8]))
    return errors


def check_playback(tone, node, env):
    with subprocess.Popen(
        ["pw-play", "--properties", f"node.name={node}", str(tone)], env=env
    ) as playback:
        try:
            report = subprocess.run(
                ["pw-top", "-b", "-n", str(SAMPLES)],
                env=env, check=True, capture_output=True, text=True, timeout=35,
            ).stdout
            print(report, end="")
            if playback.poll() is not None:
                raise RuntimeError(f"Test playback ended early (status {playback.returncode})")
        finally:
            if playback.poll() is None:
                playback.terminate()
                try:
                    playback.wait(timeout=4)
                except subprocess.TimeoutExpired:
                    playback.kill()

    errors = playback_errors(report, node)
    if len(errors) < SAMPLES - 2:
        raise RuntimeError(f"Expected an active playback stream, got {len(errors)} samples")
    # This node is new for each run, so its first observed ERR can also be counted.
    total = max(errors)
    print(f"Playback samples {len(errors)}, playback ERR {total}")
    return int(total > 0)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("wav", nargs="?", type=Path, help="optional PCM WAV of at least 22 seconds")
    args = parser.parse_args()
    env = dict(os.environ, LC_ALL="C")
    filesystem = subprocess.check_output(
        ["findmnt", "-n", "-o", "FSTYPE", "--target", str(STAGING_ROOT)],
        text=True, env=env,
    ).strip()
    if filesystem != "tmpfs":
        raise RuntimeError(f"{STAGING_ROOT} must be on tmpfs")

    with tempfile.TemporaryDirectory(prefix="velqora-audio-", dir=STAGING_ROOT) as staging:
        staged_tone = Path(staging) / "probe.wav"
        if args.wav is None:
            make_tone(staged_tone)
        else:
            if not args.wav.is_file():
                raise RuntimeError("Supply a PCM WAV file")
            shutil.copyfile(args.wav, staged_tone)
            with wave.open(str(staged_tone), "rb") as audio:
                if audio.getnframes() < 22 * audio.getframerate():
                    raise RuntimeError("Use a PCM WAV of at least 22 seconds")
        return check_playback(staged_tone, Path(staging).name, env)


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, stop)
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        sys.exit(130)
    except (OSError, RuntimeError, ValueError, EOFError, wave.Error, subprocess.SubprocessError) as error:
        print(f"Audio check failed: {error}", file=sys.stderr)
        sys.exit(2)
