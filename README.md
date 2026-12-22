# PinLite

[English](README.en.md) · [技术调研与架构](docs/architecture.md) · [测试记录与验收清单](docs/testing.md)

Debian 13 · GNOME Shell 48 · Wayland · GPL-3.0-or-later

**GNOME 负责截图，PinLite 负责贴图。** 0.1.0 是首个待桌面实测的预览版。保留原生 Print Screen、录屏、截图位置和通知，不安装自启动项。

## 安装

在下载目录打开终端。安装的扩展对全机可用，启用和配置按用户分开。

```sh
gnome-shell --version
echo "$XDG_SESSION_TYPE"
sudo apt install ./pinlite_0.1.0-1_all.deb
```

确认版本是 48.x，当前会话是 wayland。**安装后注销并重新登录**，随后以普通用户运行以下命令。

```sh
gnome-extensions enable pinlite@pinlite.local
gnome-extensions info pinlite@pinlite.local
```

请检查状态为 ACTIVE。若桌面禁用了扩展，请在“扩展”应用中打开总开关。无需手动运行 Python。安装依赖可能需要网络，贴图过程只处理本机数据。运行依赖为 gnome-shell、python3、python3-gi、python3-pil、gir1.2-gtk-4.0，由 APT 处理。

## 使用

按 Print Screen，选区域、窗口或屏幕，按 Enter。默认流程通常已复制。若没有，打开截图后用支持复制图像的查看器按 Ctrl+C。也可在浏览器右键选“复制图片”。F3 读取当前剪贴板，不读取截图目录。

| 操作 | 结果 |
| --- | --- |
| F3 | 每次新建一张，鼠标所在屏幕优先 |
| 左键拖动 | 由合成器移动窗口 |
| 滚轮 | 等比缩放，每格约 12% |
| Ctrl + 滚轮 | 透明度 15%–100%，每格 5 个百分点 |
| 左键双击 | 关闭这一张 |
| 右键 | 复制原图像素、保存 PNG、恢复原始尺寸、重置透明度、关闭 |

初次显示尽量不超过工作区宽高的 85%。原始尺寸指一个源像素对应一个 GTK 逻辑单位，分数缩放下可能与截图选区大小不同。恢复和放大受合成器尺寸约束。保存时请选本地路径并使用 .png 后缀。只有显式复制才写剪贴板。关闭图片后能否继续粘贴由桌面剪贴板管理器决定。

## 修改快捷键和工作区

默认 F3 会占用浏览器等软件的“查找下一个”。以下示例改为 Super+Shift+V，并关闭所有工作区显示。可分开执行。不要把快捷键改成 Print。

```sh
schema=/usr/share/gnome-shell/extensions/pinlite@pinlite.local/schemas
gsettings --schemadir "$schema" set org.gnome.shell.extensions.pinlite pinlite-pin "['<Super><Shift>v']"
gsettings --schemadir "$schema" set org.gnome.shell.extensions.pinlite all-workspaces false
```

恢复默认值可执行下方卸载段落的 reset-recursively 命令。若按键无效，先查 GNOME 设置和其他扩展的快捷键冲突，再查日志。

```sh
journalctl --user -b | grep -iE 'pinlite|gnome-shell'
```

## 限制

- 读取 PNG、JPEG、WebP，动画仅首帧。支持单个本地普通文件 URI，不接受网址、文件列表或末级符号链接。挂载盘可能触发系统 I/O，请使用本地磁盘。图片元数据和色彩配置可能丢失。
- 每张编码输入上限 32 MiB、16,777,216 像素、单边 16,384 像素。剪贴板传输超时约 12 秒。缩放通常在 5%–800% 之间，另有边长限制。多图内存随总像素及进程数增加。
- 置顶仅针对普通窗口。屏幕锁定、全屏、概览和其他置顶窗口可能遮挡。禁用扩展、注销或 Shell 卸载扩展会关闭全部贴图，锁屏也可能触发此行为。没有历史记录。重要图片请先保存。
- 暂无旋转、穿透、分组、同步、编辑或标注。只声明支持 Shell 48。多屏、真机拖动及置顶等待验收。

## 卸载

请先保存需要保留的贴图。第二条命令可选，用于删除本用户的 PinLite 设置。其他使用者各自禁用后再移除包。最后注销重登，原生截图设置全程保持原样。

```sh
gnome-extensions disable pinlite@pinlite.local
gsettings --schemadir /usr/share/gnome-shell/extensions/pinlite@pinlite.local/schemas reset-recursively org.gnome.shell.extensions.pinlite
sudo apt remove pinlite
```

## 从源码构建

```sh
sudo apt install dpkg libglib2.0-bin python3-pil
/usr/bin/python3 -m unittest discover -s tests
./build.sh
sudo apt install ./dist/pinlite_0.1.0-1_all.deb
```

随后按上文注销重登并启用。构建不需要 root。版本升级前请禁用扩展。发布物为本地构建的未签名 deb，建议审阅源码后自行构建。
