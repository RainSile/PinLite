import Gio from 'gi://Gio';
import GLib from 'gi://GLib';
import Meta from 'gi://Meta';
import Shell from 'gi://Shell';
import {Extension} from 'resource:///org/gnome/shell/extensions/extension.js';
import * as Main from 'resource:///org/gnome/shell/ui/main.js';

const KEY = 'pinlite-pin';
const FORMATS = ['image/png', 'image/jpeg', 'image/webp', 'image/jpg',
    'text/uri-list', 'x-special/gnome-copied-files'];

export default class PinLite extends Extension {
    enable() {
        this._jobs = new Map();
        this._settings = this.getSettings();
        this._changed = this._settings.connect('changed::all-workspaces', () => {
            for (const {window} of this._jobs.values()) {
                if (window)
                    this._workspace(window);
            }
        });
        this._map = global.window_manager.connect('map', (_, actor) => {
            const win = actor.meta_window;
            if (!win || win.get_window_type() !== Meta.WindowType.NORMAL)
                return;
            const job = this._jobs.get(win.get_pid());
            if (!job || job.window || win.get_title() !== 'PinLite')
                return;
            job.window = win;
            win.connect('unmanaged', () => { job.window = null; });
            if (job.monitor < global.display.get_n_monitors() &&
                job.monitor !== win.get_monitor())
                win.move_to_monitor(job.monitor);
            win.make_above();
            this._workspace(win);
        });
        this._binding = Main.wm.addKeybinding(KEY, this._settings,
            Meta.KeyBindingFlags.IGNORE_AUTOREPEAT, Shell.ActionMode.NORMAL, () => {
                try {
                    this._pin();
                } catch (error) {
                    console.error(error);
                    Main.notify('PinLite', '无法启动贴图，请检查安装和依赖');
                }
            });
        if (this._binding === Meta.KeyBindingAction.NONE)
            Main.notify('PinLite', '快捷键注册失败，请检查快捷键设置');
    }

    _workspace(win) {
        if (this._settings.get_boolean('all-workspaces'))
            win.stick();
        else
            win.unstick();
    }

    _pin() {
        const selection = global.display.get_selection();
        const type = Meta.SelectionType.SELECTION_CLIPBOARD;
        const offered = selection.get_mimetypes(type) ?? [];
        const mime = FORMATS.find(format => offered.includes(format));
        if (!mime) {
            Main.notify('PinLite', '剪贴板中没有支持的图片');
            return;
        }
        const monitor = global.display.get_current_monitor();
        const area = Main.layoutManager.getWorkAreaForMonitor(monitor);
        const child = Gio.Subprocess.new(['/usr/bin/python3', '-Es',
            '/usr/lib/pinlite/pinlite.py', mime, String(area.width), String(area.height)],
        Gio.SubprocessFlags.STDIN_PIPE);
        const pid = Number(child.get_identifier());
        const jobs = this._jobs;
        const job = {child, monitor, cancel: new Gio.Cancellable()};
        jobs.set(pid, job);
        job.timer = GLib.timeout_add_seconds(GLib.PRIORITY_DEFAULT, 12, () => {
            job.timer = 0;
            job.cancel.cancel();
            return GLib.SOURCE_REMOVE;
        });
        child.wait_check_async(null, (proc, result) => {
            try {
                proc.wait_check_finish(result);
            } catch {
                if (this._jobs === jobs && !job.failed)
                    Main.notify('PinLite', '无法显示图片，请检查格式、大小和依赖');
            }
            jobs.delete(pid);
            job.cancel.cancel();
        });
        const pipe = child.get_stdin_pipe();
        selection.transfer_async(type, mime, -1, pipe, job.cancel, (source, result) => {
            if (job.timer)
                GLib.Source.remove(job.timer);
            job.timer = 0;
            try {
                source.transfer_finish(result);
            } catch {
                job.failed = true;
                if (!pipe.is_closed())
                    pipe.close_async(GLib.PRIORITY_DEFAULT, null, null);
                if (this._jobs === jobs && jobs.has(pid))
                    Main.notify('PinLite', '剪贴板读取失败或超时');
            }
        });
    }

    disable() {
        if (this._binding !== Meta.KeyBindingAction.NONE)
            Main.wm.removeKeybinding(KEY);
        global.window_manager.disconnect(this._map);
        this._settings.disconnect(this._changed);
        this._settings = null;
        for (const job of this._jobs.values()) {
            if (job.timer)
                GLib.Source.remove(job.timer);
            job.timer = 0;
            job.cancel.cancel();
            job.child.force_exit();
        }
        this._jobs = null;
    }
}
