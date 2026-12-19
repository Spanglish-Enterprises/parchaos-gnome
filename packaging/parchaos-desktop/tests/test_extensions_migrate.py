# SPDX-License-Identifier: GPL-3.0-or-later
# Tests for parchaos-extensions-migrate's state file (ticket #204). Run:
#   python3 packaging/parchaos-desktop/tests/test_extensions_migrate.py
import importlib.machinery
import importlib.util
import io
import os
import sys
import tempfile
from contextlib import redirect_stderr

HERE = os.path.dirname(os.path.abspath(__file__))
loader = importlib.machinery.SourceFileLoader('extensions_migrate', os.path.join(HERE, '..', 'files', 'parchaos-extensions-migrate'))
spec = importlib.util.spec_from_loader('extensions_migrate', loader)
try:
    mig = importlib.util.module_from_spec(spec)
    loader.exec_module(mig)
except (ImportError, ValueError) as err:
    print(f'extensions-migrate: skipped (GLib bindings unavailable: {err})')
    sys.exit(0)

failures = 0


def check(ok, what):
    global failures
    if not ok:
        failures += 1
        print(f'FAIL {what}')


def read(path):
    with open(path, 'rb') as f:
        return f.read()


with tempfile.TemporaryDirectory() as d:
    path = os.path.join(d, 'extensions-offered')

    # A normal write is sorted, one per line, and leaves no temp file.
    mig.write_state(path, {'b@x', 'a@x', 'c@x'})
    check(read(path) == b'a@x\nb@x\nc@x\n', 'normal write is sorted')
    check(os.listdir(d) == ['extensions-offered'], 'no temp file after a normal write')

    # A failing fsync or replace leaves the old file intact and no temp file.
    old = read(path)
    real_fsync, real_replace = os.fsync, os.replace
    for name in ('fsync', 'replace'):
        def boom(*args):
            raise OSError(28, 'No space left on device')
        setattr(os, name, boom)
        try:
            mig.write_state(path, {'new@x'})
            check(False, f'{name} failure raises OSError')
        except OSError:
            pass
        finally:
            os.fsync, os.replace = real_fsync, real_replace
        check(read(path) == old, f'old file intact after {name} failure')
        check(os.listdir(d) == ['extensions-offered'], f'no temp file after {name} failure')

    # main() reports a failed save on stderr and doesn't raise.
    class FakeSettings:
        def get_boolean(self, key):
            return False

        def get_default_value(self, key):
            class V:
                def unpack(self):
                    return ['new@x']
            return V()

        def get_user_value(self, key):
            return None

    real_new = mig.Gio.Settings.new
    mig.Gio.Settings.new = staticmethod(lambda schema: FakeSettings())
    mig.STATE_DIR, mig.STATE_FILE = d, path

    def failing(*args):
        raise OSError(28, 'No space left on device')
    mig.write_state_real, mig.write_state = mig.write_state, failing
    err = io.StringIO()
    try:
        with redirect_stderr(err):
            mig.main()
        raised = False
    except OSError:
        raised = True
    finally:
        mig.write_state = mig.write_state_real
        mig.Gio.Settings.new = real_new
    check(not raised, 'main() does not raise on a failed save')
    check('could not save extensions-offered' in err.getvalue() and 'will retry at next login' in err.getvalue(), 'failed save is reported')
    check(read(path) == old, 'old file intact after a failed save in main()')

    # An unreadable state file (here a directory) makes main() skip quietly:
    # no raise, a message on stderr, nothing written.
    bad = os.path.join(d, 'unreadable')
    os.mkdir(bad)
    mig.STATE_FILE = bad
    calls = []
    mig.write_state = lambda *args: calls.append(args)
    mig.Gio.Settings.new = staticmethod(lambda schema: FakeSettings())
    err = io.StringIO()
    try:
        with redirect_stderr(err):
            mig.main()
        raised = False
    except OSError:
        raised = True
    finally:
        mig.write_state = mig.write_state_real
        mig.Gio.Settings.new = real_new
    check(not raised, 'main() does not raise on an unreadable state file')
    check('could not read extensions-offered' in err.getvalue(), 'failed read is reported')
    check(not calls, 'nothing written after a failed read')

print('extensions-migrate: all checks passed' if failures == 0 else f'extensions-migrate: {failures} check(s) failed')
sys.exit(0 if failures == 0 else 1)
