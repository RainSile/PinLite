"""Exercise GDK without mapping a window or touching the system clipboard."""
from io import BytesIO
from pathlib import Path
from resource import getrusage, RUSAGE_SELF
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))
from pinlite import Gdk, GLib, GObject, decode
from PIL import Image

for i in range(5):
    stream = BytesIO()
    Image.new("RGB", (2560, 1440), "red").save(stream, "PNG")
    stream.seek(0)
    image = decode(stream, "image/png")
    texture = Gdk.MemoryTexture.new(image.width, image.height, Gdk.MemoryFormat.R8G8B8A8,
                                    GLib.Bytes.new(image.tobytes()), image.width * 4)
    del image
    value = GObject.Value(Gdk.Texture, texture)
    png = value.get_value().save_to_png_bytes().get_data()
    with Image.open(BytesIO(png)) as check:
        assert check.size == (2560, 1440)
        assert check.getpixel((0, 0))[:3] == (255, 0, 0)
    del value, texture
    print("Peak KiB", getrusage(RUSAGE_SELF).ru_maxrss)
