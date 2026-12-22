"""Bounded, offline clipboard decoding and logical sizing."""
from io import BytesIO
from pathlib import Path
import stat
from urllib.parse import urlsplit, unquote

from PIL import Image, ImageOps

MAX_BYTES = 32 * 1024 * 1024
MAX_PIXELS = 16_777_216
MAX_SIDE = 16384


def read_bytes(stream, limit=MAX_BYTES):
    data = stream.read(limit + 1)
    if not data or len(data) > limit:
        raise ValueError("Empty or oversized input")
    return data


def decode(stream, mime):
    if mime in ("text/uri-list", "x-special/gnome-copied-files"):
        lines = read_bytes(stream, 65536).decode().splitlines()
        if mime.startswith("x-special"):
            lines = lines[1:]
        uri, = [s for s in lines if s and not s.startswith("#")]
        url = urlsplit(uri)
        if url.scheme != "file" or url.netloc or not url.path.startswith("/"):
            raise ValueError("Expected one local file")
        path = Path(unquote(url.path, errors="strict"))
        if not stat.S_ISREG(path.lstat().st_mode):
            raise ValueError("Expected regular file")
        with path.open("rb") as file:
            data = read_bytes(file)
    else:
        data = read_bytes(stream)
    with Image.open(BytesIO(data), formats=["PNG", "JPEG", "WEBP"]) as source:
        if max(source.size) > MAX_SIDE or source.width * source.height > MAX_PIXELS:
            raise ValueError("Too many pixels")
        source.load()
        ImageOps.exif_transpose(source, in_place=True)
        return source.convert("RGBA")


def dimensions(size, scale):
    return tuple(max(1, round(side * scale)) for side in size)


def zoom(size, scale, steps):
    low = min(1, max(.05, 32 / max(size)))
    high = min(8, MAX_SIDE / max(size))
    return min(high, max(low, scale * 1.12 ** max(-20, min(20, steps))))


def opacity(current, steps):
    return min(1., max(.15, current + steps * .05))
