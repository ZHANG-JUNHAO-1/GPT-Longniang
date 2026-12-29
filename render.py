"""Build only the two GPT Longniang opening sequences."""

import argparse
import hashlib
import math
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "animation"))
TITLES = {"music": "GPT龙娘-启动动画-有配乐版", "no-music": "GPT龙娘-启动动画-无配乐版"}


def verify():
    failures = []
    entries = (ROOT / "assets.sha256").read_text(encoding="utf-8").splitlines()
    for entry in entries:
        expected, rel = entry.split("  ", 1)
        p = ROOT / rel
        if not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest() != expected:
            failures.append(rel)
    if failures:
        raise SystemExit("Missing or modified inputs:\n" + "\n".join(failures))
    print(f"All {len(entries)} source assets verified.")


def options():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "edition", nargs="?", default="both", choices=["music", "no-music", "both", "verify"]
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--frame", type=int, help="Preview one frame (0 through 943) as a PNG.")
    mode.add_argument(
        "--audio-only", action="store_true", help="Mix the requested WAV tracks without OpenGL."
    )
    mode.add_argument(
        "--remix", action="store_true", help="Reuse build/picture.mp4 after audio-only edits."
    )
    parser.add_argument(
        "--opacity", type=float, default=None, help="Opacity of the final portrait, default 0.60."
    )
    parser.add_argument("--music-db", type=float, default=0)
    parser.add_argument("--voice-db", type=float, default=0)
    parser.add_argument("--effects-db", type=float, default=0)
    args = parser.parse_args()
    if args.frame is not None and not 0 <= args.frame < 944:
        parser.error("--frame must be in 0..943.")
    if args.opacity is not None:
        if not 0 <= args.opacity <= 1:
            parser.error("--opacity must be in 0..1.")
        if args.audio_only or args.remix:
            parser.error("--opacity requires a new picture render.")
    for gain in (args.music_db, args.voice_db, args.effects_db):
        if not math.isfinite(gain) or gain < -120 or gain > 12:
            parser.error("Use gains between -120 and +12 dB.")
    return args


def main():
    args = options()
    os.chdir(ROOT)
    if args.edition == "verify":
        verify()
        return
    from export_video import BUILD, MASTER, OUT, encode, mux, still

    BUILD.mkdir(exist_ok=True)
    OUT.mkdir(exist_ok=True)
    if args.remix and not MASTER.is_file():
        raise SystemExit("Render the picture once without --remix first.")
    if not args.audio_only and not args.remix:
        from timeline import frames

        images = frames(0.60 if args.opacity is None else args.opacity, args.frame)
        try:
            if args.frame is not None:
                still(next(images), args.frame)
                return
            encode(images)
        finally:
            images.close()
    from soundtrack import render_audio

    for name, title in TITLES.items():
        if args.edition not in ("both", name):
            continue
        music = name == "music"
        path = (OUT if args.audio_only else BUILD) / (name + ".wav")
        render_audio(music, path, args.music_db, args.effects_db, args.voice_db)
        if args.audio_only:
            print("Saved", path)
        else:
            mux(path, title, music)


if __name__ == "__main__":
    main()
