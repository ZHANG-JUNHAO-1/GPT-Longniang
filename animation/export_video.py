"""Single visual master, separate AAC mixes. No download or distribution MP4 is used."""

import subprocess
from pathlib import Path

from imageio_ffmpeg import get_ffmpeg_exe

FF = get_ffmpeg_exe()
OUT = Path("out")
BUILD = Path("build")
FRAMES = 944
FPS = 60
SIZE = (2560, 1440)
MASTER = BUILD / "picture.mp4"
BASE = [FF, "-hide_banner", "-nostdin", "-v", "error", "-y"]
RAW = ["-f", "rawvideo", "-s:v", "2560x1440", "-pix_fmt", "rgba", "-framerate", "60", "-i", "pipe:0"]
REC709 = (
    "scale=2560:1440:flags=lanczos+accurate_rnd+full_chroma_int:"
    "in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p,setsar=1,"
    "setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709"
)


def encode(items):
    """Commit a new picture master only after all frames have reached the encoder."""
    working = BUILD / "picture.partial.mp4"
    tuning = "aq-mode=3:aq-strength=0.74:psy-rd=0.78,0.11:deblock=0,0:rc-lookahead=48:bframes=4"
    cmd = [
        *BASE,
        *RAW,
        "-an",
        "-vf",
        REC709,
        "-c:v",
        "libx264",
        "-threads",
        "12",
        "-preset",
        "slow",
        "-crf",
        "14.25",
        "-profile:v",
        "high",
        "-g",
        "120",
        "-keyint_min",
        "18",
        "-x264-params",
        tuning,
        "-force_key_frames",
        "expr:eq(n,182)+eq(n,361)+eq(n,468)+eq(n,618)+eq(n,738)",
        "-color_range",
        "tv",
        "-colorspace",
        "bt709",
        "-color_trc",
        "bt709",
        "-color_primaries",
        "bt709",
        "-movflags",
        "+faststart",
        "-video_track_timescale",
        "90000",
        str(working),
    ]
    count = 0
    with subprocess.Popen(cmd, stdin=subprocess.PIPE, bufsize=24 * 1024**2) as p:
        for frame in items:
            if len(frame) != SIZE[0] * SIZE[1] * 4:
                raise ValueError("Unexpected RGBA frame size")
            p.stdin.write(frame)
            count += 1
    if p.returncode != 0 or count != FRAMES:
        raise RuntimeError(f"Video render incomplete ({count} of {FRAMES})")
    working.replace(MASTER)


def still(rgba, number):
    target = OUT / f"frame-{number:03d}.png"
    subprocess.run(
        [*BASE, *RAW, "-frames:v", "1", "-vf", "format=rgb24", str(target)], input=rgba, check=True
    )
    print("Saved", target)


def mux(track, title, scored):
    target = OUT / (title + ".mp4")
    working = BUILD / "print.partial.mp4"
    args = [
        *BASE,
        "-i",
        str(MASTER),
        "-i",
        str(track),
        "-map",
        "0:v:0",
        "-map",
        "1:a:0",
        "-c:v",
        "copy",
        "-c:a",
        "aac",
        "-b:a",
        "320k",
        "-ar",
        "48000",
        "-ac",
        "2",
    ]
    if not scored:
        args.extend(["-aac_pns", "0"])
    args.extend(
        [
            "-map_metadata",
            "-1",
            "-metadata",
            "title=" + title,
            "-metadata:s:a:0",
            "language=eng",
            "-video_track_timescale",
            "90000",
            "-movflags",
            "+faststart",
            str(working),
        ]
    )
    subprocess.run(args, check=True)
    working.replace(target)
    print("Saved", target, flush=True)
