#!/bin/sh
# Replace only desktop dependencies and the renderer, retain real Mutter and Gio.
set -eu
cd "$(dirname "$0")/.."
module=$(mktemp --suffix=.js)
trap 'rm -f "$module"' EXIT
sed -e '/^import Shell /d' -e '/^import .*resource:/d' \
    -e "s|'/usr/lib/pinlite/pinlite.py'|'-c', 'import sys,time; assert sys.stdin.buffer.read()==bytes([1,2,3]); time.sleep(.1)'|" \
    extension/extension.js >"$module"
cat >>"$module" <<'JS'
const Shell = {ActionMode: {NORMAL: 1}};
const callbacks = {};
const selection = new Meta.Selection();
const settings = {
    connect: (_, cb) => { callbacks.changed = cb; },
    disconnect() {},
    get_boolean: () => sticky,
};
let sticky = true;
function check(value) {
    if (!value)
        throw Error('Simulation assertion failed');
}
const Main = {
    notify: (_, message) => notices.push(message),
    wm: {
        addKeybinding: (key, s, f, mode, cb) => {
            check(key === 'pinlite-pin');
            callbacks.pin = cb;
            return 1;
        },
        removeKeybinding: () => { delete callbacks.pin; },
    },
    layoutManager: {getWorkAreaForMonitor: () => ({width: 2560, height: 1440})},
};
const global = {
    display: {
        get_selection: () => selection,
        get_current_monitor: () => 1,
        get_n_monitors: () => 2,
    },
    window_manager: {
        connect: (_, cb) => { callbacks.map = cb; },
        disconnect() {},
    },
};
const notices = [];
const ext = new PinLite();
ext.getSettings = () => settings;
ext.enable();
callbacks.pin();
check(notices.length === 1);
const owner = Meta.SelectionSourceMemory.new('image/png', new GLib.Bytes(Uint8Array.of(1,2,3)));
selection.set_owner(Meta.SelectionType.SELECTION_CLIPBOARD, owner);
callbacks.pin();
callbacks.pin();
check(ext._jobs.size === 2);
function simulate(pid) {
    const win = {
        get_pid: () => pid, get_title: () => 'PinLite',
        get_window_type: () => Meta.WindowType.NORMAL,
        connect() {}, get_monitor: () => 0,
        move_to_monitor(i) { this.monitor = i; },
        make_above() { this.above = true; },
        stick() { this.sticky = true; },
        unstick() { this.sticky = false; },
    };
    callbacks.map(null, {meta_window: win});
    return win;
}
check(!simulate(-1).above);
const wins = [...ext._jobs.keys()].map(simulate);
check(wins.every(w => w.above && w.sticky && w.monitor === 1));
sticky = false;
callbacks.changed();
check(wins.every(w => !w.sticky));
const loop = GLib.MainLoop.new(null, false);
GLib.timeout_add(GLib.PRIORITY_DEFAULT, 50, () => {
    if (ext._jobs.size)
        return GLib.SOURCE_CONTINUE;
    loop.quit();
    return GLib.SOURCE_REMOVE;
});
loop.run();
check(notices.length === 1);
ext.disable();
check(!callbacks.pin);
print('Shell simulation OK');
JS
sed -i 's/extends Extension/extends Object/' "$module"
timeout 8 gjs -m "$module"
