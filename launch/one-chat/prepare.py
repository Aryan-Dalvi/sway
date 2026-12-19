"""Fetch the two public inputs into the local render folder and check their hashes."""

import hashlib
import os
import subprocess
from pathlib import Path

MEDIA = Path(os.environ.get("SWAY_MEDIA", "build"))
SOURCES = {
    "Inter.ttf": (
        "https://raw.githubusercontent.com/google/fonts/main/ofl/inter/Inter%5Bopsz%2Cwght%5D.ttf",
        "29160a80ff49ddcab2c97711247e08b1fab27a484a329ce8b813d820dc559031",
    ),
    "funk.mp3": (
        (
            "https://files.freemusicarchive.org/storage-freemusicarchive-org/tracks/"
            "gvipQswrNI4uF5PNymw5d1cWq9gqqdTIsgHDMKCJ.mp3"
        ),
        "4631f55b7fc2a021f24b22f60ec87735cf9163638b3a79ac1719ea3515949f9c",
    ),
}


def prepare():
    MEDIA.mkdir(parents=True, exist_ok=True)
    for name, (url, expected) in SOURCES.items():
        target = MEDIA / name
        cached = target.is_file()
        if cached:
            data = target.read_bytes()
        else:
            data = subprocess.check_output(
                ["curl", "-fsSL", "--retry", "2", "--max-time", "60", url]
            )
        if hashlib.sha256(data).hexdigest() != expected:
            raise ValueError(f"Checksum mismatch for {name}. Check its source before rendering.")
        if not cached:
            target.write_bytes(data)
        print(f"Verified {name}")


if __name__ == "__main__":
    prepare()
