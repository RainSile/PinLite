# 可行性与架构决策 · 2026-12-23

目标为 [Debian 13 的 Shell 48](https://packages.debian.org/trixie/gnome-shell)，锁定 48 系列。判定为可实施，实际快捷键、窗口策略与桌面组合须在目标机器验收。

## 截图与复制

[GNOME 帮助](https://help.gnome.org/gnome-help/screen-shot-record.html)描述默认同时保存和复制。
[48.7 源码](https://github.com/GNOME/gnome-shell/blob/48.7/js/ui/screenshot.js) 的 _storeScreenshot 先将 image/png 写入 CLIPBOARD，再处理文件，保存失败仍可能有剪贴板图片。两个结果应独立检查。不能由文件存在推断当前剪贴板，其他程序可覆盖它。缺图时打开截图文件，在支持复制像素的查看器里按 Ctrl+C，或在浏览器右键复制图片。文件管理器 Ctrl+C 可能只给出文件 URI。

## 为什么由 Shell 接收

[GDK 异步读取](https://docs.gtk.org/gdk4/method.Clipboard.read_texture_async.html)可通过 display.get_clipboard()、read_texture_async 和 read_texture_finish 解码，但 [Wayland wl_data_device.selection](https://wayland.freedesktop.org/docs/html/apa.html#protocol-spec-wl_data_device) 的分发依赖键盘焦点。后台新进程可能一开始看不到内容。普通 GTK4 顶层也无法保证任意全局键和跨应用置顶。故采用以下单向流程。

1. Shell 在 NORMAL 模式用 Main.wm.addKeybinding 绑定 GSettings 键。只在触发时读取普通选择区 MIME。
2. [Mutter Selection](https://github.com/GNOME/mutter/blob/48.7/src/core/meta-selection.c) transfer_async 以 -1 走异步 splice，自动关闭目标。匿名管道交给 Gio.Subprocess，避免大块数据经 JS 或会话总线复制。接收端限长并限制解码像素，Shell 设传输超时。无常驻 D-Bus 服务。
3. 每张图一个短生命周期 Python 进程。Pillow 提供一致的 WebP/JPEG/PNG 解码及尺寸检查，GTK4/GDK 负责纹理、原生拖动、复制和保存。好处是解码故障隔离、关闭即释放，代价是每张图有 GTK 运行时开销。依赖见打包脚本。
4. Shell 在 map 时仅管理本扩展启动的普通窗口，使用 [make_above](https://mutter.gnome.org/meta/method.Window.make_above.html)、stick 和显示器工作区。普通窗口层之上不涵盖锁屏、系统界面、其他置顶窗口或独占全屏。Shell API 跨版本有变化，升级前需复测。多屏坐标和缩放采用逻辑单位，实际布局由 Mutter 裁决。

无 X11 依赖。扩展有桌面权限，应审阅来源。任何已装扩展和同用户进程均不视为安全隔离边界。真实验收见 testing.md。
