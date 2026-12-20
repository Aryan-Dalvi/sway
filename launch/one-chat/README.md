# Sway · One Chat

A shopper asks “A cleanser for dry skin?” and follows up with “Which one foams?” The answer becomes a product card. The shopper approves S$34.00 and sees the order confirmation in the same conversation.

This 26.67-second launch film uses animated reconstructions of Sway’s demo. It condenses the conversation and enlarges the product and payment controls for readability. The shopper already has a payment method and delivery details. Mysa Skin, the shopper, the bank challenge and the order are fictional. The authorization and receipt are labeled as simulations. No real purchase, account data, live model call or payment service was involved.

## Rebuild

Use Python 3.12, curl and FFmpeg with libx264 and AAC. On macOS the wordmark uses the system copy of Georgia Regular. Elsewhere set `SWAY_GEORGIA` to the path of a licensed Georgia Regular TTF. From the repository root or extracted source folder run

```sh
cd launch/one-chat
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python prepare.py
.venv/bin/python score.py
.venv/bin/python render.py --final --name Sway-One-Chat
ffmpeg -v error -ss 22.733333 -i build/Sway-One-Chat.mp4 -frames:v 1 -pix_fmt rgb24 -y build/Sway-One-Chat.png
```

The render folder is `build/`. The delivered local copies of the MP4 and thumbnail are in `outputs/one-chat/` at the repository root. The film sources are independent of the website build. Raw font and music files stay local. `prepare.py` downloads and verifies each public input by SHA-256, reusing previously verified files. Set `SWAY_MEDIA` consistently across the Python commands to use another folder.

To reproduce the smaller MP4 for the repository, run the following from this folder after the final render. It preserves the original 60 fps timing and stereo track.

```sh
ffmpeg -i build/Sway-One-Chat.mp4 -map 0:v:0 -map 0:a:0 -c:v libx264 -preset medium -crf 20 -pix_fmt yuv420p -threads 4 -g 120 -c:a copy -movflags +faststart build/sway-web.mp4
```

## Edit

- [edit.json](edit.json) contains the headline copy, story beats and reading windows in 60 fps frames. Its start frames also identify the headlines in [scenes.py](scenes.py), where you can change the chat, product, UI states and motion.
- [studio.py](studio.py) draws the lettering, cards, effects, icons and product cutouts. [render.py](render.py) controls framing, exposure samples and encoding. Its stop frame is exclusive and it replaces any existing render with the same name.
- [score.py](score.py) writes `mix.wav`, `effects.wav` and `song.wav`. The confirmation chime begins at frame 1164. Use `--sound effects` to review just the sound design.

For a small preview, a short scored proof and selected stills, run these from the film folder after preparing the score.

```sh
.venv/bin/python render.py --width 960 --name preview
.venv/bin/python render.py --start 1090 --stop 1240 --name approval
.venv/bin/python render.py --stills 304 523 935 1364 --name frame-
```

## Picture and sound

The three typing dots open into the catalog. The chosen bottle moves into the cart, then the camera follows the price onto Checkout. Keeping the price visible makes the brief “You decide when to pay” line easier to follow on mute. The six verification digits turn into dots and converge on a checkmark. That motion connects approval to the receipt more clearly than the straight cut tested with `--direct`. The closing pause gives the shopper’s first question and receipt time to read together.

- Sway’s demo assets come from [the Mysa catalog](../../seed/mysa_catalog.json) and [product cutouts](../../web/public/products/) for Gentle Cloud, Barrier Milk, Calm Gel and Daily Veil SPF. The visual references in the full repository are `web/src/features/shopper/`, `web/src/styles.css` and `web/src/features/landing/landing.css`. The film contains no customer screenshots.
- [“Make Funk” by HoliznaCC0](https://freemusicarchive.org/music/holiznacc0/bassic/make-funk/) from *BASSIC* was released under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). Credit is voluntary. The 99 BPM arrangement cuts and crossfades the recording, dips under the taps and brings the groove back on confirmation. The keyboard, swishes and confirmation tones were synthesized for this film.
- Inter by Rasmus Andersson and the Inter Project is available under the [SIL Open Font License 1.1](https://github.com/google/fonts/blob/main/ofl/inter/OFL.txt). Georgia appears only in Sway’s wordmark and assistant initial. No font files are distributed with the source.

The reviewed master contains 1,600 progressive H.264 frames at 1920 × 1080, 60 fps, limited-range Rec. 709, with 48 kHz stereo AAC. Cinetic’s export review reported −14.6 LUFS integrated, −4.9 dBTP and zero audio start offset. The opening, transitions, receipt and stationary end mark were checked on decoded frames, including reduced-width views.
