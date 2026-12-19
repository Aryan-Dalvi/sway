"""One Chat. Original foley and a frame-locked cut of HoliznaCC0's Make Funk."""

import os
import subprocess
import wave
from pathlib import Path

import numpy as np
from scipy import signal

MEDIA = Path(os.environ.get("SWAY_MEDIA", "build"))
RATE = 48000
SPF = RATE // 60
N = 1600 * SPF
rng = np.random.default_rng(3400)


def track(name):
    raw = subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            str(MEDIA / name),
            "-vn",
            "-ac",
            "2",
            "-ar",
            str(RATE),
            "-f",
            "f32le",
            "-",
        ]
    )
    return np.frombuffer(raw, "<f4").reshape(-1, 2)


def write(name, data):
    with wave.open(str(MEDIA / (name + ".wav")), "wb") as out:
        out.setparams((2, 2, RATE, N, "NONE", "PCM"))
        out.writeframes((np.clip(data, -1, 1) * 32767).astype("<i2").tobytes())


def arrange():
    music = np.zeros((N, 2))
    # Each cut lands on a quarter note. Blend *before* the new downbeat.
    song = track("funk.mp3")
    bpm, section = 99, [(0, 0), (4, 36), (20, 20), (28, 0), (32, 252)]
    beat = 60 / bpm
    for dest, src in section:
        d, s = round(dest * beat * RATE), round(src * beat * RATE)
        cross = min(s, d, 1900)
        count = min(len(song) - s, N - d)
        if cross:
            k = np.linspace(0, 1, cross)[:, None]
            music[d - cross : d] = music[d - cross : d] * (1 - k) + song[s - cross : s] * k
        music[d : d + count] = song[s : s + count]
    # Save room for the exact-consent tap, six keys and a two-note response.
    frames = np.arange(N) / SPF
    curve = [
        0,
        1,
        46,
        55,
        66,
        130,
        153,
        447,
        472,
        545,
        650,
        666,
        688,
        781,
        810,
        957,
        984,
        1016,
        1094,
        1148,
        1165,
        1183,
        1360,
        1432,
        1455,
        1500,
        1575,
        1599,
    ]
    db = [
        -65,
        -4,
        -4,
        -8,
        -4,
        -4,
        0,
        0,
        -3,
        -1,
        -1,
        -6,
        -1,
        -3,
        0,
        0,
        -9,
        -4,
        -5,
        -13,
        -4,
        -1,
        0,
        -2,
        -1,
        -3,
        -8,
        -80,
    ]
    music *= 10 ** (np.interp(frames, curve, db)[:, None] / 20)
    return music * (0.22 / np.sqrt(np.mean(music**2)))


def space(duration):
    return np.arange(round(duration * RATE)) / RATE


def band(t, lo, hi):
    filt = signal.butter(2, [lo, hi], btype="bandpass", fs=RATE, output="sos")
    n = signal.sosfilt(filt, rng.normal(size=len(t)))
    return n / max(0.01, np.max(np.abs(n)))


foley = np.zeros((N, 2))


def place(frame, sound, gain, pan=0):
    start = round(frame * SPF)
    n = min(len(sound), N - start)
    a = np.linspace(*pan, n) if isinstance(pan, tuple) else np.full(n, pan)
    data = sound[:n, None] * np.sqrt(np.array([1 - a, 1 + a]).T * 0.5)
    foley[start : start + n] += gain * data


def click(f, freq, amp, pan=0):
    t = space(0.092)
    sand = band(t, 1400, 6900)
    dry = 1.15 * sand * np.exp(-t * 290) + 0.42 * np.sin(6.283 * t * freq) * np.exp(-t * 121)
    dry += 0.19 * np.sin(6.283 * t * freq * 0.49) * np.exp(-t * 66)
    place(f, dry * (1 - np.exp(-2700 * t)), amp, pan)


def ping(f, freq, amp=0.19, pan=0, decay=0.15, bend=0.19):
    t = space(7 * decay)
    phase = 2 * np.pi * freq * (t - bend * 0.023 * (1 - np.exp(-t / 0.023)))
    tone = (
        np.sin(phase)
        + 0.29 * np.sin(2 * phase + 0.12) * np.exp(-12 * t)
        + 0.13 * np.sin(3.01 * phase)
    )
    place(f, tone * np.exp(-t / decay) * (1 - np.exp(-550 * t)), amp, pan)


def air(f, frames, amp, pan, low=160, high=3200):
    t = space(frames / 60)
    swish = band(t, low, high)
    shape = np.maximum(0, np.sin(np.pi * t / t[-1])) ** 2.8
    place(f - frames / 2, swish * shape, amp, pan)
    place(
        f - frames / 2, np.sin(2 * np.pi * (118 * t - 49 * t * t / t[-1])) * shape, amp * 0.32, pan
    )


def effects():
    for start, seq in [
        (0, [1, 6, 10, 16, 19, 23, 27, 31]),
        (365, [6, 9, 14, 16, 21, 24, 27, 31, 35]),
    ]:
        for i, n in enumerate(seq):
            click(start + n, rng.uniform(430, 900), rng.uniform(0.12, 0.29), 0.035 * i)
    for fr in [54, 407]:
        click(fr, 490, 0.36, 0.38)
        ping(fr + 1, 604, 0.22, 0.39, 0.075, 0.62)
        ping(fr + 5, 907, 0.15, 0.27, 0.09, 0.44)
        air(fr + 8, 14, 0.14, (0.4, -0.18))
    for f in (94, 429):
        for i in range(3):
            ping(f + i * 7, [294, 370, 440][i], 0.125, -0.34 + i * 0.1, 0.08, 0.55)
    for f, d, g, p in [
        (136, 32, 0.38, (-0.16, 0.1)),
        (153, 23, 0.14, (0.0, 0.65)),
        (255, 29, 0.22, (0.36, -0.1)),
        (379, 24, 0.18, (0.0, -0.26)),
        (462, 28, 0.26, (-0.4, 0.2)),
        (583, 19, 0.23, (0.2, -0.1)),
        (680, 27, 0.29, (0.08, -0.32)),
        (806, 25, 0.33, (0.35, -0.2)),
        (892, 20, 0.19, (0, 0.17)),
        (1004, 19, 0.19, (0.3, 0.0)),
        (1146, 32, 0.28, (-0.44, 0.35)),
        (1189, 22, 0.16, (0, -0.36)),
        (1299, 28, 0.2, (-0.3, 0.22)),
        (1432, 30, 0.26, (-0.27, 0)),
    ]:
        air(f, d, g, p)
    for f, p in [(283, -0.24), (289, 0.24), (475, -0.22), (599, -0.15), (696, -0.23), (910, 0.15)]:
        ping(f, 330, 0.13, p, 0.084, -0.22)
    for f, p in [(665, 0.28), (788, 0.04), (987, 0.28), (1114, 0.0)]:
        click(f, 741, 0.56, p)
        click(f + 2, 479, 0.28, p)
        ping(f + 1, 220, 0.22, p, 0.078, -0.7)
    ping(669, 659, 0.16, 0.28, 0.12)
    for i, f in enumerate([1036, 1043, 1049, 1058, 1064, 1070]):
        pan = (i - 2.5) * 0.095
        click(f, 847, 0.37, pan)
        ping(f, 440 * 2 ** ([0, 2, 5, 7, 9, 12][i] / 12), 0.113, pan, 0.064)
    for i, f in enumerate([1164, 1171, 1177]):
        ping(f, [587, 880, 1175][i], 0.27 - 0.057 * i, 0.16 * i - 0.17, 0.32 + i * 0.09, 0.04)
    ping(1454, 294, 0.16, 0.0, 0.26, 0.47)
    ping(1460, 587, 0.12, -0.04, 0.34, 0.11)


if __name__ == "__main__":
    music = arrange()
    effects()
    premix = music + foley
    assert np.isfinite(premix).all()
    # Link the two channels to preserve the stereo image during the loudest hits.
    gain = 0.91 * np.tanh(np.maximum(1e-6, np.abs(premix))) / np.maximum(1e-6, np.abs(premix))
    gain = np.min(gain, axis=1, keepdims=True)
    for label, data in [("mix", premix), ("effects", foley), ("song", music)]:
        write(label, data * gain)
