# 0.1.0 测试记录 · 2026-12-23

## 云端已执行

Debian 13 amd64 隔离环境，额外在临时目录解包 Debian 的 GTK 4.18.6、GJS 1.82.3、Mutter 48.7 等依赖。没有接触用户桌面或剪贴板。

| 类型 | 结果 | 范围 |
| --- | --- | --- |
| Python 自动化 | 11/11 通过 | 三格式、空和损坏输入、编码长度、像素与边长、URI、缩放、透明度、默认键 |
| 静态检查 | 通过 | Python 编译、JS 模块语法、schema 严格编译、Shell 脚本语法 |
| Mutter/Gio 集成 | 通过 | 实际内存选择区协商 MIME，异步管道传输测试字节并由 cmp 校验 EOF 和内容 |
| GDK 集成 | 通过 | 5 轮 2560×1440 合成图解码、纹理、GValue、PNG 回读和像素检查。一次运行的进程峰值约 115 MiB，未测 GPU 或多窗长期占用 |
| Shell 模拟 | 通过 | 替换 Shell 环境与渲染器，实际执行扩展逻辑。检查空剪贴板提示、连续两次触发、拒绝无关 PID、调用置顶和跨屏方法、设置切换及进程回收。模拟窗口无法验证实际层级 |
| 打包 | 通过 | dpkg-deb 构建和解包，内存后端读取已打包默认值，解包后空输入退出码 2 |
| Wayland 桌面 | **未运行** | 无 GNOME 会话，云端拒绝创建 Unix socket，Weston 无法启动。未在真实系统安装或卸载 |

在已安装运行依赖的 Debian 13 上，从源码目录复现。测试附加依赖为 gjs、gir1.2-mutter-16、nodejs、libglib2.0-bin、diffutils、dpkg。若 Meta 不可见，请根据系统多架构目录设置路径。

```sh
export GI_TYPELIB_PATH=/usr/lib/x86_64-linux-gnu/mutter-16${GI_TYPELIB_PATH:+:$GI_TYPELIB_PATH}
export LD_LIBRARY_PATH=/usr/lib/x86_64-linux-gnu/mutter-16${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}
/usr/bin/python3 -m unittest discover -s tests -v
/usr/bin/python3 -m compileall -q app tests
node --input-type=module --check < extension/extension.js
glib-compile-schemas --strict --dry-run extension/schemas
sh -n build.sh
sh -n tests/shell-simulation.sh
gjs -m tests/selection.js
tests/shell-simulation.sh
/usr/bin/python3 tests/texture.py
./build.sh
dpkg-deb -c dist/*.deb
```

## Debian 13 GNOME 48 Wayland 实机验收 · 全部待测

记录 GNOME 版本、显示器布局和缩放值。安装前记下原生截图按键与保存目录。使用无隐私的测试图。

- [ ] 01 安装启用后，区域、窗口和全屏截图界面仍可用。
- [ ] 02 Print Screen 仍打开原生界面，F3 不触发截图。
- [ ] 03 三种截图都检查原生文件是否写入、能否打开。
- [ ] 04 截图后直接 F3，再手动复制图片并 F3。比较两次结果。
- [ ] 05 浏览器复制图片、文件管理器复制单个 PNG/JPEG/WebP，各按 F3。另测只复制网址应提示。
- [ ] 06 连按三次 F3 得到三张独立图，随后粘贴确认剪贴板未变。
- [ ] 07 左键拖过其他窗口，无跳动或误关。
- [ ] 08 滚轮双向到边界，右键恢复原尺寸，比例正确。
- [ ] 09 Ctrl+滚轮只影响当前图，菜单重置后完全不透明。
- [ ] 10 反复切回浏览器，两张图保持在上方。切换工作区后检查默认可见，关闭该选项后复查。
- [ ] 11 双击关闭单张。逐项验证右键复制、另存、取消保存、重置和关闭，其他图保持不变。
- [ ] 12 在 2560×1440 和 100%、125%、150%、200% 可用档位下比对边缘、文字、指针和菜单位置。
- [ ] 13 两个不同缩放的屏幕分别触发 F3，跨屏拖动，拔掉副屏再检查可达性。
- [ ] 14 空剪贴板、纯文本和损坏图片应有提示，下一次正常复制仍可贴图。
- [ ] 15 用系统监视器观察连续打开关闭 10 次 4K 图后进程退出和内存回落，超限图片应拒绝。
- [ ] 16 改快捷键，注销重登，确认仍可使用，无历史贴图自动恢复。
- [ ] 17 按 README 禁用和卸载，注销重登，检查快捷键释放、截图内容与保存位置同安装前。
