"""One Chat • choreography in absolute 60 Hz frames."""

import json
import math
from pathlib import Path

from studio import (
    BLUE,
    CENTER,
    CORAL,
    DARK,
    FOG,
    FOREST,
    INK,
    LIGHT,
    LINE,
    MUTED,
    PAPER,
    PI,
    SAGE,
    WHITE,
    avatar,
    bag,
    bottle,
    bubble,
    button,
    check,
    circle,
    clamp,
    clip,
    color,
    dots,
    ease,
    ground,
    lerp,
    line,
    lock,
    mix,
    move,
    out,
    path,
    plane,
    pop,
    ramp,
    rgba,
    roundbox,
    shade,
    signature,
    step,
    title,
    touch,
    txt,
    width,
)

DIRECT = False
QUESTION = "A cleanser for dry skin?"
FOLLOW = "Which one foams?"
CHOICE = "Gentle Cloud Cleanser"
OTHER = "Barrier Milk Wash"
AMOUNT = "S$34.00"
LINES = {
    b["frame"]: b["line"]
    for b in json.loads(Path(__file__).with_name("edit.json").read_text())
    if "line" in b
}


def exposures(i):
    for start, end in [
        (54, 81),
        (118, 158),
        (238, 294),
        (346, 397),
        (448, 482),
        (565, 602),
        (669, 700),
        (790, 817),
        (875, 908),
        (994, 1021),
        (1122, 1180),
        (1280, 1310),
        (1406, 1463),
    ]:
        if start <= i < end:
            return 4
    return 1


def typein(c, f, phrase, starts, sz, x, y, alpha=1):
    done = len(phrase) - len(starts) + sum(k <= f for k in starts)
    part = phrase[:done]
    txt(c, part, x, y, sz, INK, 465, alpha, align=0, base=True)
    space = sz * 0.24 if part.endswith(" ") else 0
    stick = x + width(part, sz, 465) + space + 7
    roundbox(c, stick, y - 0.36 * sz, 0.049 * sz, sz * 0.98, 0.02 * sz, SAGE, alpha)


def open_chat(c, f):
    ground(c)
    sent = ease(f, 53, 83)
    gone = ease(f, 115, 142)
    if f < 146:
        # Oversized rims of the same chat silhouettes skim the outer edge.
        for j in range(3):
            d = (170 + 160 * j) + 77 * math.cos(f / 66 + 1.23 * j)
            x = 1200 + 2.6 * d
            y = -120 + 17 * j - 1.1 * d
            roundbox(c, x, y, 1450, 1020, 455, WHITE, 0.33 * (1 - sent), 2, 1)
            roundbox(c, 1920 - x, 1080 - y, 1450, 1020, 455, WHITE, 0.49 * (1 - sent), 2, -1)
        signature(c, 960, 267 - 122 * sent, 118 - 25 * sent, DARK, 1 - gone)
        x, y = lerp((960, 557), (1200, 365), sent)
        size = mix(84, 66, sent)
        w = mix(1420, width(QUESTION, 66) + 132, sent)
        h = mix(244, 166, sent)
        rad = mix(74, 62, sent)
        y -= 112 * gone
        shade(c, x, y, w, h, rad, 1 - gone, sent)
        roundbox(
            c, x, y, w + 22, h + 22, rad + 11, FOREST, 0.095 * (1 - sent) * (1 - gone), tail=sent
        )
        roundbox(c, x, y, w, h, rad, color(WHITE, FOREST, sent), 1 - gone, tail=sent)
        roundbox(c, x, y, w, h, rad, FOREST, 0.72 * (1 - gone), 2, tail=sent)
        xi = x - w / 2 + mix(78, 66, sent)
        if f < 55:
            typein(c, f, QUESTION, [1, 3, 6, 10, 16, 19, 23, 27, 31], size, xi, y + size * 0.316)
        else:
            txt(
                c,
                QUESTION,
                xi,
                y + size * 0.316,
                size,
                INK if sent < 0.58 else WHITE,
                465,
                1 - gone,
                0,
                base=True,
            )
        sep = out(f, 54, 67)
        plane(c, x + w / 2 - 125 + 72 * sep, y - 91 * sep, 91 * (1 - 0.14 * step(f, 54)), 1 - sep)
        if f < 66:
            touch(c, f, 54, 1557, 565, 24, 0)
        rise = pop(f, 72, 101, 0.32)
        if rise > 0:
            a = (1 - ease(f, 109, 130)) * clamp(rise * 1.3)
            avatar(c, 367, 637, 80 * rise, a)
            roundbox(c, 630, 637, 332 * rise, 185 * rise, 79 * rise, WHITE, a, tail=-1)
    for i in (0, 2, 1):
        k = i - 1
        seed = 94 + 7 * i
        pulse = math.sin(PI * ramp(f, seed - 2, seed + 19))
        fan = ease(f, 111 + 2 * i, 147 + 2 * i)
        x = mix(630 + k * 65, 960 + k * 710, fan)
        y = mix(637 - pulse * 30, 540, fan) + math.sin(fan * PI) * k * 117
        radius = (17 + 3 * pulse) * out(f, 80 + 3 * i, 90 + 3 * i)
        if i == 1:
            t = ease(f, 121, 150)
            circle(c, x, y, mix(radius, 1150, t), FOREST)
            if f > 122:
                with clip(c, x, y, 2 * mix(radius, 1150, t), 2 * mix(radius, 1150, t), 1150):
                    ground(c, "leaf", t)
        elif f < 130:
            circle(c, x, y, mix(radius, 35, fan), SAGE)
    if f >= 130:
        windows(c, f)


def small_card(c, i, x, y, s, a):
    if s <= 0 or a < 0.001:
        return
    with move(c, x, y, s):
        shade(c, 0, 0, 636, 640, 48, 0.56 * a)
        roundbox(c, 0, 0, 636, 640, 48, WHITE, a)
        with clip(c, 0, 0, 636, 640, 48):
            roundbox(c, 0, -133, 636, 374, 0, FOG, a)
        roundbox(c, 0, 0, 636, 640, 48, LINE, a, 1.8)
        txt(c, [CHOICE, OTHER][i], 0, 132, 49, INK, 550, a)
        txt(c, [AMOUNT, "S$36.00"][i], 0, 237, 45, FOREST, 600, a)


def windows(c, f):
    # The side dots unfurl into moving apertures. The center dot becomes the field.
    if f >= 150:
        ground(c, "leaf")
    expand = ease(f, 239, 284)
    if expand:
        ground(c, "cloud", expand)
    if f < 268:
        title(c, f, 133, LINES[132], 539 - 182 * expand, 98, WHITE, 4, 239)
    for i in range(2):
        sign = 2 * i - 1
        opening = ease(f, 132 + i * 5, 162 + i * 5)
        t = ease(f, 243 + 5 * i, 283 + 5 * i)
        x = mix(mix(960 + sign * 709, 960 + sign * 805, opening), 960 + sign * 349, t)
        y = mix(540, 611, t)
        h = mix(mix(70, 1470, opening), 640, t)
        w = mix(mix(70, 536, opening), 636, t)
        r = mix(w * 0.5, 48, t)
        if f < 151:
            fan = ease(f, 111 + 4 * i, 147 + 4 * i)
            x = mix(630 + sign * 65, x, fan)
            y = mix(637, 540, fan) + math.sin(fan * PI) * sign * 117
        shade(c, x, y, w, h, r, 0.56 * t)
        with clip(c, x, y, w, h, r):
            roundbox(c, x, y, w, h, 0, color([0xDBE7D0, 0xF6EAD9][i], FOG, t))
            rot = sign * mix(24, 11, ease(f, 161, 241))
            distance = sign * (1 - ease(f, 168 + 6 * i, 218 + 7 * i)) * 1280
            if f < 230:
                bottle(c, 2 + i, x, y + distance - sign * 1280, 1030, -rot)
            bottle(c, i, x, y + distance - 133 * t, mix(1040, 358, t), rot * (1 - t))
            up = ease(f, 261 + i * 5, 283 + i * 5)
            if up:
                roundbox(c, x, y + 187 + (1 - up) * 460, 636, 266, 0, WHITE)
                txt(c, [CHOICE, OTHER][i], x, y + 132 + (1 - up) * 460, 49, INK, 550)
                txt(c, [AMOUNT, "S$36.00"][i], x, y + 237 + (1 - up) * 460, 45, FOREST, 600)
        roundbox(c, x, y, w, h, r, LINE, t, 1.8)
    if f >= 246:
        b = out(f, 266, 286)
        bubble(c, "I found two for dry skin.", 993, 164 + 30 * (1 - b), 60, False, b)


def choices(c, f):
    if f < 150:
        open_chat(c, f)
    elif f < 289:
        windows(c, f)
    else:
        ground(c, "cloud")
        question(c, f)


def question(c, f):
    t = ease(f, 346, 389)
    u = ease(f, 444, 486)
    leave = ease(f, 558, 597)
    x, y = lerp((993, 164), (684, -134), t)
    bubble(c, "I found two for dry skin.", x, y, 60, False, 1 - t)
    for i in [1, 0]:
        m = ease(f, 346 + 3 * i, 389 + 3 * i)
        x, y = lerp((611 + i * 698, 611), (427 + i * 452, 259), m)
        s = mix(1, 0.65, m)
        if i == 0:
            x, y = lerp((x, y), (1430, 541), u)
            x, y = lerp((x, y), (595, 540), leave)
        else:
            x -= 170 * u
            y -= 593 * u
        a = 1 - ease(f, 442, 466)
        # When the question is sent, the unchosen card moves off. Keep the pump visible.
        if a > 0.001:
            if i == 0:
                small_card(c, i, 427 if f > 442 else x, 259 if f > 442 else y, s, a)
            else:
                small_card(c, i, x, y, s, a)
        if not i:
            continue
        bottle(c, i, x, y - 133 * s, 358 * s, 0, a)
    send = ease(f, 406, 431)
    if 366 < f < 589:
        a = out(f, 374, 390) * (1 - ease(f, 556, 582))
        px, py = lerp((1115, 757), (1280, 655), send)
        px = mix(px, 638, ease(f, 435, 460))
        py = mix(py, 296, ease(f, 458, 476))
        py -= 270 * leave
        w = mix(1040, width(FOLLOW, 68, 465) + 138, send)
        size = 68
        shade(c, px, py, w, 185, 63, 0.8 * a, send)
        roundbox(c, px, py, w, 185, 63, color(WHITE, FOREST, send), a, tail=send)
        roundbox(c, px, py, w, 185, 63, FOREST, 0.7 * a, 2, send)
        if f < 408:
            typein(
                c,
                f,
                FOLLOW,
                [371, 374, 379, 381, 386, 389, 392, 396, 400],
                size,
                px - w / 2 + 69,
                py + 0.32 * size,
                a,
            )
        else:
            txt(
                c,
                FOLLOW,
                px - w / 2 + 69,
                py + 0.32 * size,
                size,
                INK if send < 0.58 else WHITE,
                465,
                a,
                0,
                base=True,
            )
        plane(c, px + w / 2 - 99, py, 70 * (1 - 0.17 * step(f, 407)), a * (1 - out(f, 406, 417)))
        if f < 420:
            touch(c, f, 407, 1542, 757, 382, 0)
    if 419 < f < 588:
        a = out(f, 420, 436) * (1 - ease(f, 551, 579))
        grow = ease(f, 451, 472)
        xx = 369 + grow * 237
        yy = 899 - 282 * ease(f, 463, 484) - 195 * leave
        avatar(c, 181, yy, 68, a)
        roundbox(c, xx + 53, yy, 238 + 575 * grow, 144 + 90 * grow, 60, WHITE, a, tail=-1)
        dots(c, f, 429, 424, yy, 45, 13, a * (1 - ease(f, 447, 458)))
        r = out(f, 469, 483)
        txt(c, CHOICE, 322, yy - 42 + 14 * (1 - r), 61, DARK, 630, r * a, 0)
        txt(c, "has a creamy foam.", 322, yy + 45 + 14 * (1 - r), 61, INK, 460, r * a, 0)
    if f > 453:
        xx, yy = lerp((1430, 541), (595, 540), leave)
        halo = out(f, 469, 495) * (1 - leave)
        for j in range(3):
            v = out(f, 451 + 5 * j, 501 + 5 * j)
            circle(c, xx, yy, (172 + v * 175 + j * 31) * (1 - 0.1 * leave), WHITE, 0.72 * halo, 2.4)
        circle(c, xx, yy, (172 + halo * 175), 0xD4E1CB, 0.7 * halo)
        for j, (dx, dy, r) in enumerate(
            [
                (-221, -216, 38),
                (184, 262, 65),
                (273, 168, 29),
                (-171, 340, 16),
                (-249, -126, 18),
                (195, -254, 26),
            ]
        ):
            grow = pop(f, 474 + 5 * j, 511 + 5 * j)
            cx = xx + dx
            cy = yy + dy + 37 * math.sin(f * 0.035 + j)
            circle(c, cx, cy, r * grow, WHITE, 0.52 * halo)
            circle(c, cx, cy, r * grow, WHITE, 0.93 * halo, 2)
    x, y = lerp((611 - 184 * t, 478 - 305 * t), (1430, 541), u)
    # Move above the question before descending onto the lit product field.
    if f > 442:
        y = 173 + 368 * ease(f, 465, 487) - math.sin(PI * u) * 19
    x, y = lerp((x, y), (595, 540), leave)
    size = mix(358 - 125.3 * t, 802, ease(f, 461, 495))
    size += 40 * ease(f, 497, 552)
    size = mix(size, 720, leave)
    r = 8 * math.sin(PI * u) - 10 * u + math.sin(f * 0.035) * u
    if f > 562:
        purchase(c, f, x, y, size, mix(r, 0, leave))
    else:
        bottle(c, 0, x, y, size, r, 1, u)


def stars(c, x, y, r):
    for j in range(5):
        pts = []
        for i in range(10):
            t = PI * i / 5 - PI * 0.5
            rad = r if i % 2 == 0 else 0.48 * r
            pts.append((x + j * r * 2.12 + rad * math.cos(t), y + rad * math.sin(t)))
        path(c, pts, FOREST)


def purchase(c, f, x=595, y=540, size=720, angle=0):
    t = ease(f, 562, 599)
    cart = ease(f, 670, 703)
    a = ease(f, 577, 603) * (1 - ease(f, 669, 680))
    xx, yy = lerp((x, y), (537, 460), cart)
    tilew = mix(mix(68, 1410, t), 1230, cart)
    tileh = mix(mix(68, 818, t), 816, cart)
    tilex = mix(x, 960, t)
    shade(c, tilex, 540, tilew, tileh, 55, t)
    roundbox(c, tilex, 540, tilew, tileh, 55, WHITE, t)
    with clip(c, tilex, 540, tilew, tileh, 55):
        w, h = lerp((571, 818), (243, 252), cart)
        roundbox(c, xx - mix(59, 0, cart), yy, w, h, 36, FOG, t)
        if a > 0.001:
            with move(c, 894 + (1 - a) * 73, 275, 1):
                txt(c, "CLEANSER", 0, 0, 31, MUTED, 580, a, 0, 0.115)
                txt(c, CHOICE, 0, 98, 63, INK, 560, a, 0)
                txt(c, AMOUNT, 0, 223, 65, DARK, 580, a, 0)
                if a > 0.5:
                    stars(c, 18, 320, 20)
                txt(c, "4.8 (128)", 238, 322, 37, MUTED, 480, a, 0)
                line(c, 0, 400, 694, 400, 2, LINE, a)
                filled = ease(f, 664, 673)
                txt(c, "Compare", 115, 515, 37, FOREST, 550, a)
                with move(c, 477, 515, 1 - 0.055 * step(f, 665, 6)):
                    button(
                        c,
                        "Add to cart" if filled < 0.37 else "In cart · 1",
                        0,
                        0,
                        425,
                        118,
                        43,
                        color(WHITE, LIGHT, filled),
                        DARK,
                        a,
                        bag,
                        color(SAGE, FOREST, filled),
                    )
    if cart:
        basket(c, f, ease(f, 680, 702))
    bottle(c, 0, xx - 51 * t * (1 - cart), yy, mix(size, 239, cart), angle, 1, 1 - cart)
    if 606 < f < 677:
        touch(c, f, 665, 1432, 804, 610, 1)
    if 733 < f < 802:
        touch(c, f, 788, 1278, 816, 744, 0)


def basket(c, f, a):
    xoff = (1 - a) * 134
    with move(c, xoff, 0):
        bag(c, 454, 243, 61, FOREST, a)
        txt(c, "Your Cart", 530, 243, 58, INK, 580, a, 0)
        circle(c, 850, 244, 32 * pop(f, 687, 711), FOREST, a)
        txt(c, "1", 850, 244, 36, WHITE, 620, a)
        line(c, 408, 310, 1512, 310, 2, LINE, a)
        txt(c, CHOICE, 708, 389, 49, INK, 550, a, 0)
        txt(c, AMOUNT, 1512, 389, 46, DARK, 560, a, 1)
        roundbox(c, 839, 499, 258, 83, 40, LINE, a, 2)
        for j, s in enumerate(["−", "1", "+"]):
            txt(c, s, 757 + j * 82, 499, 44, FOREST, 520, a)
        line(c, 408, 611, 1512, 611, 2, LINE, a)
        txt(c, "Total", 410, 679, 45, MUTED, 480, a, 0)
        txt(c, AMOUNT, 1512, 679, 57, DARK, 600, a, 1)
        active = out(f, 696, 721)
        with move(c, 960, 810 + 74 * (1 - active), 1 - 0.033 * step(f, 788)):
            button(
                c,
                "Checkout · " + AMOUNT,
                0,
                0,
                1103,
                135,
                53,
                color(CORAL, 0xD54D3C, ease(f, 759, 777)),
                WHITE,
                a * active,
                bag,
            )


def cart_camera(c, f):
    # Cut tightly onto the same price as it arrives on the payment control.
    t = ease(f, 718, 751)
    with move(c, 960, 540 - 225 * t, 1 + 0.42 * t, origin=CENTER):
        purchase(c, f)


def interlude(c, f):
    if f < 815:
        ground(c, "cloud")
        cart_camera(c, f)
    if f >= 790:
        # The coral checkout fills the view, opening the upper edge of a consent sheet.
        t = ease(f, 790, 814)
        q = ease(f, 875, 901)
        x, y = lerp((960, 698), (960, 540), t)
        w, h = lerp((1558, 191), (2540, 1500), t)
        if t < 1:
            roundbox(c, x, y, w, h, 37 + 110 * t, CORAL, ease(f, 790, 797))
        else:
            c.clear(rgba(CORAL))
        if t > 0.55:
            with clip(c, x, y, w, h, 37 + 110 * t):
                ground(c, "skin", ease(f, 802, 816))
                title(c, f, 801, LINES[790], 525 - q * 284, 99, DARK, 3, 874)
                if 837 < f < 890:
                    span = width("pay", 99, 500)
                    z = out(f, 836, 855)
                    x0 = 960 + width(LINES[790], 99, 500) / 2 - span + 25
                    line(c, x0, 604, x0 + span * z, 604, 9, CORAL, 1 - q)
        if q > 0:
            approval(c, f)


def frame(c, f, i):
    if i < 597:
        choices(c, f)
    elif i < 790:
        ground(c, "cloud")
        cart_camera(c, f)
    elif i < 902:
        interlude(c, f)
    elif i < 1120:
        approval(c, f)
    else:
        finish(c, f, i)


def approval(c, f):
    start = ease(f, 875, 902)
    bank = ease(f, 993, 1022)
    x = 960
    y = 540 + (1 - start) * 1050
    if f >= 902:
        ground(c, "skin")
    if bank:
        ground(c, "blue", bank)
    w = mix(1392, 1260, bank)
    h = mix(914, 862, bank)
    if f >= 1120:
        w, h = 1260, 862
    if f < 1120:
        shade(c, x, y, w, h, 54)
        roundbox(c, x, y, w, h, 54, WHITE)
    if f < 1010:
        a = 1 - ease(f, 993, 1007)
        with move(c, 960 - 50 * (1 - a), y):
            txt(c, "Confirm this exact purchase", 0, -331, 73, INK, 535, a)
            line(c, -609, -236, 609, -236, 2, LINE, a)
            rows = [
                ("Merchant", "Mysa Skin"),
                (CHOICE + " × 1", AMOUNT),
                ("Card", "Visa •••• 1111"),
            ]
            for j, (key, val) in enumerate(rows):
                b = out(f, 884 + 7 * j, 906 + 7 * j)
                y1 = -157 + 93 * j + 35 * (1 - b)
                txt(c, key, -603, y1, 47, MUTED, 460, b * a, 0)
                txt(c, val, 603, y1, 47, INK, 570, b * a, 1)
            line(c, -608, 99, 608, 99, 3, FOREST, a)
            b = out(f, 904, 923)
            txt(c, "Total", -603, 178, 56, DARK, 600, a * b, 0)
            txt(c, AMOUNT, 603, 178, 61, DARK, 610, a * b, 1)
            lock(c, -583, 333, 41, MUTED, a)
            txt(c, "Simulated payment", -538, 333, 37, MUTED, 500, a, 0)
            lift = out(f, 910, 935)
            with move(c, 262, 330 + 22 * (1 - lift), 1 - step(f, 987) * 0.048):
                button(
                    c,
                    "Confirm & pay " + AMOUNT,
                    0,
                    0,
                    702,
                    133,
                    51,
                    color(CORAL, 0xD54D3C, ease(f, 968, 983)),
                    WHITE,
                    a * lift,
                )
        if f < 1006:
            touch(c, f, 987, 1497, 893, 946, 0)
    if 997 < f < 1120:
        verify(c, f)


def verify(c, f):
    t = out(f, 1001, 1028)
    a = ease(f, 1001, 1014) * (1 - ease(f, 1119, 1130))
    yshift = 90 * (1 - t)
    with move(c, 960, yshift + 540):
        txt(c, "◆", -269, -329, 32, BLUE, 600, a)
        txt(c, "Meridian Bank  ·  Simulation", 31, -329, 43, BLUE, 580, a)
        line(c, -533, -258, 533, -258, 2, 0xD7E2EB, a)
        txt(c, "Approve " + AMOUNT + " at Mysa Skin", 0, -157, 65, INK, 560, a)
        txt(c, "Verification code", 0, -38, 40, MUTED, 470, a)
        roundbox(c, 0, 94, 1030, 177, 36, BLUE, a * 0.15, 12)
        roundbox(c, 0, 94, 1030, 177, 36, BLUE, a, 2.5)
        with move(c, 0, 290, 1 - 0.043 * step(f, 1114)):
            button(
                c,
                "Verify and continue",
                0,
                0,
                1030,
                134,
                52,
                color(0x9CB1C4, BLUE, ease(f, 1068, 1079)),
                WHITE,
                a,
            )
        for i, at in enumerate([1036, 1043, 1049, 1058, 1064, 1070]):
            pos = code_x(i)
            g = out(f, at, at + 8)
            txt(
                c,
                "492118"[i] if g else "0",
                pos,
                95 + 12 * (1 - g if g else 0),
                98,
                BLUE if g else 0xCDD7DF,
                520,
                a,
            )
        if f < 1120:
            touch(c, f, 1114, 174, 293, 1082, 0)


def code_x(i):
    return (i - 2.5) * 118 + (-32 if i < 3 else 32)


def transform(c, f, idx):
    # six dots glide on two interlaced arcs, compressed into a single verified status
    # The last frame of verification remains at full scale for the handoff.
    ground(c, "blue")
    if DIRECT:
        if idx < 1164:
            roundbox(c, 960, 540, 1260, 862, 54, WHITE)
            verify(c, 1119)
        else:
            ground(c, "cloud")
            circle(c, 960, 540, 162, FOREST)
            check(c, 960, 540, 162, out(f, 1164, 1182))
        return
    q = ease(f, 1124, 1148)
    if q < 1:
        x, y = lerp((960, 540), (960, 635), q)
        w, h = lerp((1260, 862), (937, 162), q)
        roundbox(c, x, y, w, h, mix(54, 81, q), WHITE, 1 - ease(f, 1134, 1148))
        verify(c, f)
    for i in range(6):
        x = code_x(i)
        twist = ease(f, 1125 + i * 0.7, 1164)
        v = math.sin(PI * twist)
        side = -1 if i < 3 else 1
        x0 = x * (1 - twist)
        radius = 109 + abs(x) * 0.70
        theta = -2.55 * twist
        dx = math.cos(theta) * x0 - math.sin(theta) * side * radius * v
        dy = math.sin(theta) * x0 + math.cos(theta) * side * radius * v
        X = 960 + dx
        Y = mix(635, 540, twist) + dy
        z = ease(f, 1122 + i, 1135 + i)
        if f > 1129:
            for trail in range(1, 4):
                tt = 0.05 * trail
                circle(c, X + dy * tt, Y - dx * tt, 22 * v, FOG, 0.09 * v)
        r = (24 + v * (18 + (i % 3) * 9)) * z
        circle(c, X, Y, r, color(BLUE, [0x96BCB0, 0xF8DCC3, 0xF1F4EE][i % 3], q))
    s = out(f, 1157, 1172)
    if s:
        circle(c, 960, 540, 1154 * ease(f, 1158, 1186), LIGHT)
        circle(c, 960, 540, 1110 * ease(f, 1161, 1188), PAPER)


def stamp(c, f, x, y, r):
    v = out(f, 1161, 1188)
    circle(c, x, y, r, FOREST)
    check(c, x, y, r, ease(f, 1163, 1178))
    if 0 < v < 1:
        for i in range(12):
            angle = PI * i / 6
            d = v * r * 0.98 + r * 1.04
            dx, dy = math.cos(angle), math.sin(angle)
            length = math.sin(PI * v) * 57
            line(
                c,
                x + d * dx,
                y + d * dy,
                x + (d + length) * dx,
                y + (d + length) * dy,
                8,
                [0xE88873, 0x9FC0A4, 0xCFAB76][i % 3],
                1 - v * v,
            )


def end_chat(c, f):
    expand = ease(f, 1173, 1212)
    overview = ease(f, 1281, 1316)
    away = ease(f, 1401, 1440)
    if f >= 1188:
        ground(c, "cloud", ease(f, 1188, 1212))
    if f >= 1281:
        title(c, f, 1286, LINES[1286], 167 - 192 * away, 93, DARK, 4, 1401)
    if overview:
        y = 542 - 194 * overview - 558 * away
        bubble(c, QUESTION, 1238, y, 54, True, overview * (1 - away))
    x = 960
    y = 540 + 112 * overview + 614 * away
    z = 1 - 0.236 * overview
    with move(c, x, y, z):
        if expand:
            w, h = lerp((352, 352), (1476, 526), expand)
            shade(c, 0, 0, w, h, mix(176, 56, expand), expand * 0.66)
            roundbox(c, 0, 0, w, h, mix(176, 56, expand), FOG, expand)
            roundbox(c, 0, 0, w, h, mix(176, 56, expand), 0xA9B9A3, expand, 2.4)
        xcheck = -553 * ease(f, 1173, 1206)
        ycheck = -56 * expand
        size = mix(162 * pop(f, 1159, 1185, 0.28), 96, expand)
        if size > 0:
            stamp(c, f, xcheck, ycheck, size)
        if f >= 1190:
            with clip(c, 0, 0, w - 8, h - 8, 52):
                b = out(f, 1200, 1217)
                txt(c, "Order confirmed", -396, -134 + 28 * (1 - b), 85, DARK, 570, b, 0)
                t = out(f, 1207, 1227)
                txt(
                    c,
                    AMOUNT + " paid to Mysa Skin",
                    -394,
                    -17 + 26 * (1 - t),
                    59,
                    FOREST,
                    510,
                    t,
                    0,
                )
                v = out(f, 1222, 1245)
                txt(
                    c, CHOICE + "  ·  Visa •••• 1111", -394, 81 + 26 * (1 - v), 41, MUTED, 440, v, 0
                )
                line(c, -641, 151, mix(-641, 641, out(f, 1190, 1230)), 151, 1.8, 0xB9C9B3, b)
                lock(c, -372, 203, 36, MUTED, b)
                txt(
                    c, "Simulated authorization  ·  No real charge", -333, 203, 35, MUTED, 470, b, 0
                )
    if overview:
        # Re-establish the chat composer under the receipt.
        a = overview * (1 - away)
        y = 947 + 138 * (1 - overview) + 415 * away
        roundbox(c, 939, y, 1371, 126, 42, WHITE, a)
        roundbox(c, 939, y, 1371, 126, 42, LINE, a, 2)
        txt(c, "Ask about products or routines", 300, y, 42, MUTED, 440, a, 0)
        plane(c, 1560, y, 49, 0.57 * a)


def brand(c, f):
    t = ease(f, 1405, 1452)
    x = mix(245, 960, t)
    y = mix(539, 488, t) - 74 * math.sin(PI * t)
    r = 59 + 73 * t
    ground(c, "day", ease(f, 1407, 1449))
    spread = ease(f, 1445, 1472)
    circle(c, x, y, r * (1 + 1.75 * spread), LIGHT, 1 - spread)
    # The assistant’s S becomes the first glyph of the actual wordmark.
    glyph_x = 960 - width("Sway", 273, 0, -0.025) / 2 + width("S", 273, 0) / 2
    glyph_y = 477 + (-711 + 503.5) * 273 / 2048
    lift = ease(f, 1434, 1461)
    if lift < 1:
        txt(
            c,
            "S",
            mix(x, glyph_x, lift),
            mix(y, glyph_y, lift),
            mix(r * 1.06, 273, lift),
            color(FOREST, DARK, lift),
            0,
        )
        gap = 960 + width("Sway", 273, 0, -0.025) / 2 - width("way", 273, 0, -0.025)
        travel = (55 + max(0, x - glyph_x)) * (1 - lift)
        txt(
            c,
            "way",
            gap + travel,
            477 + 218.5 * 273 / 2048,
            273,
            DARK,
            0,
            ease(f, 1447, 1461),
            0,
            -0.025,
        )
    else:
        signature(c, 960, 477, 273, DARK)
    if f >= 1466:
        title(c, f, 1466, LINES[1412], 695, 56, FOREST, 3)


def finish(c, f, i):
    if i < 1188:
        transform(c, f, i)
    else:
        c.clear(rgba(PAPER))
    if f >= 1159 and f < 1443 and not (DIRECT and f < 1188):
        end_chat(c, f)
    if 1281 < f < 1405:
        avatar(c, 245, 539, 59 * pop(f, 1290, 1324, 0.11), out(f, 1290, 1310))
    if f >= 1405:
        brand(c, f)
