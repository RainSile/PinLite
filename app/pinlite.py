#!/usr/bin/python3
"""One bounded input stream, one Wayland toplevel."""
import sys
import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Gdk", "4.0")
from gi.repository import Gdk, Gio, GLib, GObject, Gtk

from core import decode, dimensions, opacity, zoom


class Pin(Gtk.ApplicationWindow):
    def __init__(self, app, texture, bounds):
        super().__init__(application=app, title="PinLite", decorated=False)
        self.texture = texture
        self.original = (texture.get_width(), texture.get_height())
        self.picture = Gtk.Picture.new_for_paintable(texture)
        self.picture.set_can_shrink(True)
        self.picture.set_content_fit(Gtk.ContentFit.CONTAIN)
        self.set_child(self.picture)
        self.add_css_class("pinlite")
        self.resize_picture(min(1., *(b * .85 / s for b, s in zip(bounds, self.original))))

        self.popup = Gtk.Popover()
        self.popup.set_parent(self.picture)
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        self.popup.set_child(box)
        for label, action in [
            ("复制图片", self.copy_image),
            ("保存为 PNG…", self.save),
            ("恢复原始尺寸", lambda: self.resize_picture(1.)),
            ("重置透明度", lambda: self.picture.set_opacity(1.)),
            ("关闭贴图", self.close),
        ]:
            button = Gtk.Button(label=label, has_frame=False)
            button.connect("clicked", self.choose, action)
            box.append(button)
        self.connect("close-request", self.cleanup)

        click = Gtk.GestureClick(button=0)
        click.connect("pressed", self.press)
        self.picture.add_controller(click)
        drag = Gtk.GestureDrag(button=1)
        drag.connect("drag-update", self.move)
        self.picture.add_controller(drag)
        scroll = Gtk.EventControllerScroll(flags=Gtk.EventControllerScrollFlags.VERTICAL)
        scroll.connect("scroll", self.scroll)
        self.picture.add_controller(scroll)

    def cleanup(self, *_):
        if self.popup.get_parent():
            self.popup.unparent()
        return False

    def choose(self, button, action):
        self.popup.popdown()
        action()

    def copy_image(self):
        self.get_clipboard().set(GObject.Value(Gdk.Texture, self.texture))

    def save(self):
        dialog = Gtk.FileDialog(title="保存贴图", initial_name="PinLite.png")
        dialog.save(self, None, self.save_to)

    def save_to(self, dialog, result):
        try:
            target = dialog.save_finish(result)
        except GLib.Error as error:
            if not error.matches(Gtk.DialogError.quark(), Gtk.DialogError.DISMISSED):
                Gtk.AlertDialog(message="无法选择文件").show(self)
            return
        try:
            if not target.get_path() or not self.texture.save_to_png(target.get_path()):
                raise ValueError()
        except (ValueError, GLib.Error):
            Gtk.AlertDialog(message="保存失败，请选择可写的本地路径").show(self)

    def press(self, gesture, count, x, y):
        if gesture.get_current_button() == 3:
            rect = Gdk.Rectangle()
            rect.x, rect.y, rect.width, rect.height = int(x), int(y), 1, 1
            self.popup.set_pointing_to(rect)
            self.popup.popup()
        elif gesture.get_current_button() == 1 and count == 2:
            self.close()

    def move(self, gesture, dx, dy):
        ok, x, y = gesture.get_start_point()
        if ok and self.drag_check_threshold(int(x), int(y), int(x+dx), int(y+dy)):
            self.get_surface().begin_move(gesture.get_current_event_device(), 1,
                                          x + dx, y + dy, gesture.get_current_event_time())
            gesture.reset()

    def resize_picture(self, scale):
        self.scale = scale
        self.set_default_size(*dimensions(self.original, scale))

    def scroll(self, controller, dx, dy):
        if controller.get_current_event_state() & Gdk.ModifierType.CONTROL_MASK:
            self.picture.set_opacity(opacity(self.picture.get_opacity(), -dy))
        else:
            self.resize_picture(zoom(self.original, self.scale, -dy))
        return True


def activate(app, texture, bounds):
    css = Gtk.CssProvider()
    css.load_from_string("window.pinlite { background: transparent; box-shadow: none; }")
    Gtk.StyleContext.add_provider_for_display(Gdk.Display.get_default(), css, 800)
    Pin(app, texture, bounds).present()
    app.pin_created = True


def main():
    try:
        mime, width, height = sys.argv[1:]
        image = decode(sys.stdin.buffer, mime)
        texture = Gdk.MemoryTexture.new(image.width, image.height, Gdk.MemoryFormat.R8G8B8A8,
                                        GLib.Bytes.new(image.tobytes()), image.width * 4)
        del image
    except Exception:
        return 2
    app = Gtk.Application(application_id="io.github.pinlite.PinLite",
                          flags=Gio.ApplicationFlags.NON_UNIQUE)
    app.connect("activate", activate, texture, (int(width), int(height)))
    status = app.run([])
    return status if getattr(app, "pin_created", False) else 3


if __name__ == "__main__":
    sys.exit(main())
