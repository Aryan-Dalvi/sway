"""1920 × 1080 design coordinates. Paths are shaped before any camera transforms."""

import math
import os
from contextlib import contextmanager
from functools import lru_cache
from pathlib import Path

import numpy as np
import skia as sk
import uharfbuzz as hb

ROOT = Path(__file__).resolve().parents[2]
MEDIA = Path(os.environ.get("SWAY_MEDIA", "build"))
BRAND = Path(os.environ.get("SWAY_GEORGIA", "/System/Library/Fonts/Supplemental/Georgia.ttf"))
PAPER, WHITE, INK, MUTED = 0xFDFCF9, 0xFFFFFF, 0x20251F, 0x646F64
SAGE, LIGHT, FOG, FOREST, DARK = 0x6F8066, 0xE4EADF, 0xF1F4EE, 0x435744, 0x23382A
LINE, CORAL, BLUE = 0xD4DAD0, 0xF16553, 0x315F86
PI = math.pi
CENTER = (960, 540)
W, H = 1920, 1080


def clamp(t):
    return max(0.0, min(t, 1.0))


def ramp(f, a, b):
    return clamp((f - a) / (b - a))


def ease(f, a=0, b=1):
    t = ramp(f, a, b)
    return t * t * t * (10 + t * (-15 + t * 6))


def out(f, a, b):
    return 1 - (1 - ramp(f, a, b)) ** 3.5


def pop(f, a, b, d=0.6):
    t = ramp(f, a, b)
    return 1 - (1 - t) ** 3 * math.cos(t * PI * (1 + d))


def mix(a, b, t):
    return a + (b - a) * t


def lerp(a, b, t):
    return tuple(mix(x, y, t) for x, y in zip(a, b))


def color(a, b, t):
    return sum(round(mix((a >> i) & 255, (b >> i) & 255, clamp(t))) << i for i in (16, 8, 0))


def rgba(rgb, a=1):
    return rgb | (round(255 * clamp(a)) << 24)


def brush(rgb=0, a=1, stroke=0, blur=0):
    p = sk.Paint(Color=rgba(rgb, a), AntiAlias=True)
    if stroke:
        p.setStyle(sk.Paint.kStroke_Style)
        p.setStrokeWidth(stroke)
        p.setStrokeCap(sk.Paint.kRound_Cap)
        p.setStrokeJoin(sk.Paint.kRound_Join)
    if blur > 0.25:
        p.setMaskFilter(sk.MaskFilter.MakeBlur(sk.BlurStyle.kNormal_BlurStyle, blur))
    return p


def box(x, y, w, h):
    return sk.Rect.MakeXYWH(x - w / 2, y - h / 2, w, h)


def shape(x, y, w, h, r, tail=0):
    rr = sk.RRect()
    rr.setRectRadii(
        box(x, y, w, h),
        [(v, v) for v in (r, r, r * (1 - 0.78 * max(0, tail)), r * (1 + 0.78 * min(0, tail)))],
    )
    return rr


def roundbox(c, x, y, w, h, r, fill, a=1, edge=0, tail=0, blur=0):
    if w > 0 and h > 0 and a > 0.001:
        c.drawRRect(shape(x, y, w, h, r, tail), brush(fill, a, edge, blur))


def circle(c, x, y, r, fill, a=1, edge=0, blur=0):
    if r > 0.001 and a > 0.001:
        c.drawCircle(x, y, r, brush(fill, a, edge, blur))


def line(c, x, y, X, Y, width, rgb, a=1):
    c.drawLine(x, y, X, Y, brush(rgb, a, width))


def path(c, points, rgb, a=1, edge=0):
    p = sk.Path().moveTo(*points[0])
    for v in points[1:]:
        if len(v) == 2:
            p.lineTo(*v)
        elif len(v) == 4:
            p.quadTo(*v)
        else:
            p.cubicTo(*v)
    if not edge:
        p.close()
    c.drawPath(p, brush(rgb, a, edge))


def shade(c, x, y, w, h, r, alpha=1, tail=0):
    roundbox(c, x, y + 23, w - 6, h - 3, r, 0x263D2D, 0.108 * alpha, tail=tail, blur=29)
    roundbox(c, x, y + 5, w - 2, h, r, 0x37462C, 0.055 * alpha, tail=tail, blur=6)


@contextmanager
def move(c, x=0, y=0, scale=1, angle=0, origin=(0, 0)):
    c.save()
    c.translate(x, y)
    if angle:
        c.rotate(angle)
    c.scale(scale, scale)
    c.translate(-origin[0], -origin[1])
    yield
    c.restore()


@contextmanager
def clip(c, x, y, w, h, r, tail=0):
    c.save()
    c.clipRRect(shape(x, y, w, h, r, tail), doAntiAlias=True)
    yield
    c.restore()


@lru_cache(None)
def face(weight):
    file = BRAND if weight == 0 else MEDIA / "Inter.ttf"
    data = file.read_bytes()
    h = hb.Font(hb.Face(data))
    tf = sk.Typeface.MakeFromData(sk.Data.MakeWithCopy(data))
    if weight:
        axes = {"opsz": 22.0, "wght": weight}
        h.set_variations(axes)
        vp = sk.FontArguments.VariationPosition
        coords = vp.Coordinates(
            [vp.Coordinate(int.from_bytes(k.encode(), "big"), v) for k, v in axes.items()]
        )
        pos = vp(coords)
        tf = tf.makeClone(sk.FontArguments().setVariationDesignPosition(pos))
    return h, sk.Font(tf, h.face.upem), h.face.upem


@lru_cache(1024)
def run(text, weight=480, spacing=-0.024):
    font, pen, em = face(weight)
    b = hb.Buffer()
    b.add_str(text)
    b.guess_segment_properties()
    hb.shape(font, b)
    surface, advance = sk.Path(), 0
    for info, point in zip(b.glyph_infos, b.glyph_positions):
        assert info.codepoint, text
        # Some builds of getPaths omit the spaces and offset the remaining letters.
        glyph = pen.getPath(info.codepoint)
        if glyph is not None:
            surface.addPath(glyph, advance + point.x_offset, -point.y_offset)
        advance += point.x_advance + spacing * em
    bounds = surface.computeTightBounds()
    return surface, bounds, em


def width(msg, sz, wt=480, spacing=-0.024):
    _, r, em = run(msg, wt, spacing)
    return sz * r.width() / em


def txt(c, msg, x, y, sz, rgb=INK, wt=480, a=1, align=0.5, spacing=-0.024, base=False, blur=0):
    if a <= 0.001 or sz < 0.01 or not msg.strip():
        return
    glyphs, r, em = run(msg, wt, spacing)
    with move(c, x, y, sz / em, origin=(r.left() + align * r.width(), 0 if base else r.centerY())):
        c.drawPath(glyphs, brush(rgb, a, blur=blur * em / sz))


def signature(c, x, y, size, rgb=INK, a=1):
    txt(c, "Sway", x, y, size, rgb, 0, a, spacing=-0.025)


def avatar(c, x, y, r, a=1):
    circle(c, x, y, r, LIGHT, a)
    txt(c, "S", x, y, 1.04 * r, FOREST, 0, a)


def title(c, f, start, msg, y, sz, rgb, delay=5, end=None, *, underline_last=None):
    # Baseline kept across the line, including through the accented word.
    stop = 1 if end is None else 1 - ease(f, end, end + 10)
    if f < start or stop < 0.001:
        return
    wt = 500
    parts = msg.split()
    spans = [width(s, sz, wt) for s in parts]
    space = 0.267 * sz
    xpos = 960 - (sum(spans) + space * (len(parts) - 1)) / 2
    _, bounds, em = run(msg, wt)
    for i, (part, w) in enumerate(zip(parts, spans)):
        t = out(f, start + i * delay, start + i * delay + 16)
        left = xpos + (1 - t) * 26
        baseline = y - bounds.centerY() * sz / em + 18 * (1 - t)
        txt(
            c,
            part,
            left,
            baseline,
            sz,
            rgb,
            wt,
            a=t * stop,
            align=0,
            base=True,
            blur=6 * (1 - t),
        )
        if underline_last and i == len(parts) - 1:
            ink, progress = underline_last
            if progress > 0:
                # Grow symmetrically about the rendered ink, allowing for the round caps.
                cx = left + w / 2
                cy = baseline + 0.55 * sz
                stroke = 0.09 * sz
                half = (w - stroke) * clamp(progress) / 2
                line(c, cx - half, cy, cx + half, cy, stroke, ink, t * stop)
        xpos += w + space


BOTTLES = ["gentle-cloud", "barrier-milk", "calm-gel", "daily-veil-spf", "niacinamide-serum"]
LINEAR = sk.SamplingOptions(sk.FilterMode.kLinear)
CUBIC = sk.SamplingOptions(sk.CubicResampler.Mitchell())


@lru_cache(32)
def photo(i, level):
    if level == 0:
        im = sk.Image.open(str(ROOT / ("web/public/products/" + BOTTLES[i] + ".png")))
        return im.makeRasterImage()
    im = photo(i, level - 1)
    return im.resize(im.width() // 2, im.height() // 2, CUBIC)


def bottle(c, i, x, y, h, angle=0, a=1, shadow=0):
    if h < 1 or a < 0.01:
        return
    m = c.getTotalMatrix().getScaleX()
    lvl = int(max(0, min(4, math.log2(1536 / max(1, h * abs(m))))))
    img = photo(i, lvl)
    p = brush(a=a)
    if shadow:
        p.setImageFilter(
            sk.ImageFilters.DropShadow(
                h * 0.028, h * 0.043, h * 0.035, h * 0.035, rgba(DARK, 0.23 * shadow)
            )
        )
    with move(c, x, y, 1, angle):
        c.drawImageRect(img, box(0, 0, h * 2 / 3, h), LINEAR, p)


@lru_cache(18)
def ground_image(style, dim):
    """Soft studio light baked in screen space. Keep the paper still on the closing mark."""
    w, h = dim
    a, b, tint = {
        "day": (0xFFFEF9, 0xDCE7D9, 0xF2DDC6),
        "cloud": (0xFFFFFF, 0xE8EEE5, 0xF3E9DA),
        "leaf": (0x46624F, 0x172F25, 0x748565),
        "skin": (0xFFFAEB, 0xE8D4BD, 0xF8AD95),
        "blue": (0x406282, 0x162F46, 0x7096AC),
        "soft": (0xF8F7EB, 0xB7C9AC, 0xFFF7DC),
    }[style]
    X = np.linspace(-1, 1, w, dtype=np.float32)[None, :]
    Y = np.linspace(-1, 1, h, dtype=np.float32)[:, None]
    base = np.clip(0.078 + 0.68 * (X - 0.06) ** 2 + 0.35 * (Y + 0.16) ** 2, 0, 1)
    rim = np.exp(-3.5 * (X + 0.91) ** 2 - 1.8 * (Y + 0.78) ** 2) * 0.52
    dither = np.random.default_rng(12).normal(0, 1.45, (h, w)).astype(np.float32)
    buf = np.full((h, w, 4), 255, dtype=np.uint8)
    for j, bit in enumerate((16, 8, 0)):
        A, B, C = [(k >> bit) & 255 for k in (a, b, tint)]
        buf[:, :, j] = np.clip((A + (B - A) * base) * (1 - rim) + rim * C + dither, 0, 255)
    return sk.Image.fromarray(buf, sk.ColorType.kRGBA_8888_ColorType)


def ground(c, style="day", a=1):
    if a > 0.001:
        dim = tuple(c.getBaseLayerSize())
        c.drawImageRect(ground_image(style, dim), box(960, 540, 1920, 1080), LINEAR, brush(a=a))


def cursor(c, x, y, t=1, tap=0):
    if t < 0.001:
        return
    with move(c, x, y, (1 - 0.17 * math.sin(PI * tap)) * t, -9):
        pts = [(0, 0), (4, 68), (20, 54), (32, 79), (46, 72), (33, 48), (54, 47), (0, 0)]
        path(c, pts, WHITE, 1, 9)
        path(c, pts, INK)
        path(c, pts, INK, 1, 2)


def touch(c, f, when, x, y, start=None, hold=10):
    start = when - 35 if start is None else start
    t = out(f, start, when)
    leave = ease(f, when + hold, when + hold + 15)
    press = ease(f, when - 5, when + 7)
    cursor(
        c,
        x + 177 * (1 - t) + 116 * leave,
        y + 210 * (1 - t) ** 1.45 + 95 * leave,
        out(f, start, start + 12) * (1 - leave),
        press,
    )
    return math.sin(press * PI)


def check(c, x, y, r, t=1, rgb=WHITE, a=1):
    t1, t2 = ramp(t, 0, 0.36), ramp(t, 0.36, 1)
    with move(c, x, y, r / 50):
        line(c, -24, 0, -24 + t1 * 16, 16 * t1, 6, rgb, a)
        if t2:
            line(c, -8, 16, -8 + t2 * 33, 16 - t2 * 34, 6, rgb, a)


def bag(c, x, y, sz, rgb=INK, a=1):
    with move(c, x, y, sz / 24):
        path(
            c,
            [
                (-9, -5),
                (-6, -9),
                (6, -9),
                (9, -5),
                (9, 7),
                (9, 10, 6, 10),
                (-6, 10),
                (-9, 10, -9, 7),
                (-9, -5),
                (9, -5),
            ],
            rgb,
            a,
            1.8,
        )
        path(c, [(-4, -1), (-4, 5, 4, 5, 4, -1)], rgb, a, 1.8)


def lock(c, x, y, sz, rgb, a=1):
    with move(c, x, y, sz / 24):
        roundbox(c, 0, 4, 17, 12, 2.4, rgb, a, 1.8)
        path(c, [(-5, -2), (-5, -6), (-5, -12, 5, -12, 5, -6), (5, -2)], rgb, a, 1.8)
        line(c, 0, 3, 0, 5, 2.3, rgb, a)


def plane(c, x, y, r, a=1):
    circle(c, x, y, r, FOREST, a)
    with move(c, x, y, r / 46):
        path(c, [(-22, -4), (21, -21), (5, 22), (-3, 4), (-22, -4)], WHITE, a, 3.4)
        line(c, -3, 4, 20, -20, 3.4, WHITE, a)


def step(f, hit, d=6):
    return math.sin(PI * ease(f, hit - d, hit + d))


def bubble(c, msg, x, y, sz, shopper=True, a=1, show=1):
    w = width(msg, sz) + 1.95 * sz
    h = 2.45 * sz
    tail = 1 if shopper else -1
    shade(c, x, y, w, h, sz * 0.93, a * 0.48, tail)
    roundbox(c, x, y, w, h, sz * 0.93, FOREST if shopper else WHITE, a, tail=tail)
    if not shopper:
        avatar(c, x - w / 2 - 1.75 * sz, y, 1.16 * sz, a)
    txt(c, msg, x, y, sz, WHITE if shopper else INK, 480, a * show)
    return w


def dots(c, f, at, x, y, sep, r, alpha=1):
    for i in range(3):
        t = ramp(f, at + 7 * i, at + 7 * i + 21)
        v = math.sin(PI * t)
        circle(
            c,
            x + sep * (i - 1),
            y - v * r * 1.34,
            r * (1 + 0.11 * v),
            FOREST,
            alpha * (0.58 + 0.42 * v),
        )


def button(c, label, x, y, w, h, sz, bg=CORAL, ink=WHITE, a=1, icon=None, edge=None):
    roundbox(c, x, y, w, h, 0.244 * h, bg, a)
    if edge is not None:
        roundbox(c, x, y, w, h, 0.244 * h, edge, a, 1.9)
    offset = sz * 0.83 if icon else 0
    if icon:
        icon(c, x - width(label, sz, 630) / 2 - sz * 0.3, y, sz * 1.2, ink, a)
    txt(c, label, x + offset, y, sz, ink, 630, a)
