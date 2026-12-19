"""Frame renderer. Run from the film folder with the media prepared and ffmpeg on PATH."""

import argparse
import subprocess
import time

import numpy as np
import scenes
import skia as sk
from studio import MEDIA

FPS, END = 60, 1600
FILTER = (
    "scale=in_range=full:out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1,"
    "setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709"
)
TAGS = [
    "-color_primaries",
    "bt709",
    "-color_trc",
    "bt709",
    "-colorspace",
    "bt709",
    "-color_range",
    "tv",
]
COLOR = sk.ColorType.kBGRA_8888_ColorType
AA = sk.AlphaType.kPremul_AlphaType


def frames(w, h, lo, hi, quality):
    buf = np.zeros((h, w, 4), np.uint8)
    surf = sk.Surface.MakeRasterDirect(sk.ImageInfo.Make(w, h, COLOR, AA), buf, buf.strides[0])
    c = surf.getCanvas()
    c.scale(w / 1920, w / 1920)
    tmp = np.zeros_like(buf, dtype=np.uint16)
    for i in range(lo, hi):
        ns = scenes.exposures(i) if quality else 1
        for j in range(ns):
            ft = max(0, i + ((j + 0.5) / ns - 0.5) * 0.36)
            scenes.frame(c, ft, i)
            if ns > 1:
                if not j:
                    np.copyto(tmp, buf)
                else:
                    tmp += buf
        if ns > 1:
            tmp += ns // 2
            np.floor_divide(tmp, ns, out=buf, casting="unsafe")
        yield buf


def render(opt):
    w, h = opt.width, opt.width * 9 // 16
    if w % 32:
        raise ValueError("Width must be a multiple of 32")
    if opt.stills:
        for i in opt.stills:
            data = next(frames(w, h, i, i + 1, False))
            image = sk.Image.fromarray(data, COLOR)
            image.save(str(MEDIA / (opt.name + str(i) + ".png")), sk.kPNG)
        return
    duration = (opt.stop - opt.start) / FPS
    output = MEDIA / (opt.name + ".mp4")
    cmd = [
        "ffmpeg",
        "-hide_banner",
        "-loglevel",
        "error",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "bgra",
        "-video_size",
        f"{w}x{h}",
        "-framerate",
        "60",
        "-i",
        "pipe:0",
        "-ss",
        str(opt.start / FPS),
        "-t",
        str(duration),
        "-i",
        str(MEDIA / (opt.sound + ".wav")),
        "-map",
        "0:v",
        "-map",
        "1:a",
        "-vf",
        FILTER,
        *TAGS,
        "-threads",
        "4",
        "-c:v",
        "libx264",
        "-crf",
        "15" if opt.final else "18",
        "-preset",
        "fast" if opt.final else "veryfast",
        "-g",
        "120",
        "-af",
        f"volume={opt.gain}dB",
        "-c:a",
        "aac",
        "-b:a",
        "256k",
        "-ar",
        "48000",
        "-movflags",
        "+faststart",
        "-metadata",
        "title=Sway | One chat",
        "-metadata",
        "comment=Simulated checkout. Music - Make Funk, HoliznaCC0, CC0 1.0 (edited).",
        "-y",
        str(output),
    ]
    then = time.monotonic()
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as encoder:
        for i, buf in enumerate(frames(w, h, opt.start, opt.stop, opt.final)):
            encoder.stdin.write(buf)
            if i % 120 == 119:
                print(f"{i + 1} frames, {time.monotonic() - then:.1f}s", flush=True)
    if encoder.returncode:
        raise RuntimeError("FFmpeg encode failed")
    print(output, round(time.monotonic() - then, 1), "seconds")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--name", default="cut")
    p.add_argument("--start", type=int, default=0)
    p.add_argument("--stop", type=int, default=END)
    p.add_argument("--width", type=int, default=1920)
    p.add_argument("--stills", nargs="+", type=int)
    p.add_argument("--gain", type=float, default=-1.2)
    p.add_argument("--sound", default="mix")
    p.add_argument("--final", action="store_true")
    p.add_argument("--direct", action="store_true")
    opts = p.parse_args()
    scenes.DIRECT = opts.direct
    render(opts)
