"""Run from a fresh checkout. Add --videos after rendering the two prints."""

import argparse
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
sys.path.insert(0, str(ROOT))
import render


def check(ok, why):
    if not ok:
        raise RuntimeError(why)


def check_layers():
    import mix
    import numpy as np
    import soundtrack
    from breath_rig import close
    from scipy.io import wavfile

    x = np.array([float(close(f)) for f in range(840, 881)])
    check(x.min() >= 0 and x.max() <= 1 and x.max() > 0.99, "Bad eyelid curve")
    check(x[0] == 0 and x[-1] == 0, "Resting blink does not reopen")
    with tempfile.TemporaryDirectory(dir=ROOT / "build") as folder:
        dst = Path(folder) / "test.wav"
        audio = []
        # The no-music render must work even when the score is not available.
        with patch.object(mix, "music", side_effect=AssertionError("Unexpected score input")):
            soundtrack.render_audio(False, dst)
            audio.append(wavfile.read(dst))
        soundtrack.render_audio(True, dst)
        audio.append(wavfile.read(dst))
        for rate, data in audio:
            check(rate == 48000 and data.shape == (944 * 800, 2), "Wrong audio format or duration")
            check(np.isfinite(data).all() and np.abs(data).max() < 1, "Clipping or invalid PCM")
            # Finished prints must retain the opening clicks and the spoken greeting.
            check(np.max(np.abs(data[36000:55000])) > 0.005, "No opening click")
            check(np.max(np.abs(data[504000:563000])) > 0.06, "Missing voice or wrong sync")
        off, on = (x[1] for x in audio)
        check(not np.array_equal(off, on), "The mixes are identical")
        check(np.array_equal(off[:72000], on[:72000]), "The music entered before the window opened")
    print("OK: two 48 kHz stereo mixes, independent effects, secondary blink")


def packets(path):
    from imageio_ffmpeg import get_ffmpeg_exe

    command = [
        get_ffmpeg_exe(),
        "-v",
        "error",
        "-nostdin",
        "-i",
        str(path),
        "-map",
        "0:v:0",
        "-map",
        "0:a:0",
        "-c",
        "copy",
        "-f",
        "framehash",
        "-hash",
        "sha256",
        "pipe:1",
    ]
    lines = subprocess.check_output(command).decode("ascii").splitlines()
    check(any("#dimensions 0: 2560x1440" in line for line in lines), "Expected 1440p")
    check(any("#sample_rate 1: 48000" in line for line in lines), "Expected 48 kHz")
    return [[line for line in lines if line.startswith(str(k) + ",")] for k in [0, 1]]


def check_prints():
    videos = []
    sound = []
    for title in render.TITLES.values():
        p = ROOT / "out" / (title + ".mp4")
        check(p.is_file(), f"Render both editions first. Missing {p.name}")
        video, audio = packets(p)
        check(len(video) == 944 and len(audio) > 0, "Missing frames")
        pts = sorted(int(row.split(",")[2]) for row in video)
        check(pts == list(range(0, 944 * 1500, 1500)), "Unexpected timestamps")
        videos.append(video)
        sound.append(audio)
    check(videos[0] == videos[1], "The two prints do not share a picture master")
    check(sound[0] != sound[1], "Duplicate soundtrack")
    print("OK: all 944 compressed video frames and their timestamps agree. Audio differs.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--videos", action="store_true")
    args = parser.parse_args()
    render.verify()
    (ROOT / "build").mkdir(exist_ok=True)
    check_layers()
    if args.videos:
        check_prints()
