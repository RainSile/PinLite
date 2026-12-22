// Real Mutter selection and Gio pipe, without a running Shell or user clipboard.
import Meta from 'gi://Meta';
import Gio from 'gi://Gio';
import GLib from 'gi://GLib';

const loop = GLib.MainLoop.new(null, false);
const type = Meta.SelectionType.SELECTION_CLIPBOARD;
const selection = new Meta.Selection();
const data = new GLib.Bytes(new TextEncoder().encode('PinLite'));
const owner = Meta.SelectionSourceMemory.new('image/png', data);
selection.set_owner(type, owner);
if (!selection.get_mimetypes(type).includes('image/png'))
    throw Error('MIME negotiation failed');
const child = Gio.Subprocess.new(['/usr/bin/cmp', '-', 'tests/fixture.txt'],
    Gio.SubprocessFlags.STDIN_PIPE);
let ok = false;
selection.transfer_async(type, 'image/png', -1, child.get_stdin_pipe(),
    new Gio.Cancellable(), (source, result) => {
        source.transfer_finish(result);
        child.wait_check_async(null, (proc, status) => {
            ok = proc.wait_check_finish(status);
            loop.quit();
        });
    });
GLib.timeout_add_seconds(GLib.PRIORITY_DEFAULT, 5, () => {
    loop.quit();
    return GLib.SOURCE_REMOVE;
});
loop.run();
if (!ok)
    throw Error('Selection transfer failed');
print('Mutter pipe OK');
