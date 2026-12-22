import io
import sys
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "app"))
import core


def sample(fmt="PNG", size=(120, 80)):
    stream = io.BytesIO()
    Image.new("RGB", size, "red").save(stream, fmt)
    stream.seek(0)
    return stream


class Tests(unittest.TestCase):
    def test_formats(self):
        for fmt in ("PNG", "JPEG", "WEBP"):
            with self.subTest(fmt=fmt):
                image = core.decode(sample(fmt), "image/" + fmt.lower())
                self.assertEqual(image.size, (120, 80))
                self.assertEqual(image.mode, "RGBA")

    def test_empty_and_invalid(self):
        for data in (b"", b"invalid", sample().read(40)):
            with self.assertRaises((ValueError, OSError)):
                core.decode(io.BytesIO(data), "image/png")

    def test_payload_limit(self):
        with self.assertRaises(ValueError):
            core.read_bytes(io.BytesIO(b"12345"), 4)

    def test_side_limit(self):
        with self.assertRaises(ValueError):
            core.decode(sample(size=(16385, 1)), "image/png")

    def test_pixel_limit(self):
        with self.assertRaises(ValueError):
            core.decode(sample(size=(4097, 4096)), "image/png")

    def test_local_uri(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "图 片.png"
            path.write_bytes(sample().read())
            for prefix, mime in [("", "text/uri-list"), ("copy\n", "x-special/gnome-copied-files")]:
                payload = (prefix + path.as_uri() + "\r\n").encode()
                self.assertEqual(core.decode(io.BytesIO(payload), mime).size, (120, 80))

    def test_bad_uris(self):
        for data in (b"https://example.org", b"file://host/a", b"file:///dev/null",
                     b"file:///a\nfile:///b"):
            with self.assertRaises(ValueError):
                core.decode(io.BytesIO(data), "text/uri-list")

    def test_scale(self):
        for factor in (1, 1.25, 1.5, 2):
            w, h = core.dimensions((2560, 1440), 1/factor)
            self.assertAlmostEqual(w/h, 16/9, places=2)

    def test_zoom_limits(self):
        self.assertEqual(core.zoom((800, 600), 8, 1), 8)
        self.assertEqual(core.zoom((800, 600), .05, -1), .05)
        self.assertAlmostEqual(core.zoom((800, 600), 1.12, -1), 1)

    def test_opacity(self):
        self.assertEqual(core.opacity(1, 10), 1)
        self.assertEqual(core.opacity(.15, -1), .15)
        self.assertAlmostEqual(core.opacity(1, -1), .95)

    def test_default_bindings(self):
        schema, = (ROOT / "extension/schemas").glob("*.xml")
        defaults = {k.get("name"): k.findtext("default")
                    for k in ElementTree.parse(schema).iter("key")}
        self.assertEqual(defaults, {"pinlite-pin": "['F3']", "all-workspaces": "true"})
        js = (ROOT / "extension/extension.js").read_text()
        self.assertNotIn("Print", js)
        self.assertNotIn("org.gnome.Shell.Screenshot", js)
