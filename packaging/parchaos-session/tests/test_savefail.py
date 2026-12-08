#!/usr/bin/env python3
"""Back-off and log-once rules for failed saves (ticket #205): runs files/savefail.js under node
with a fake failing write. Skips itself where node is missing."""
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, '..', 'files', 'savefail.js')

SCRIPT = r'''
import assert from 'node:assert/strict';
import {SaveGuard, FIRST_DELAY_MS, MAX_DELAY_MS} from './savefail.mjs';

const full = {expected: true};
const g = new SaveGuard(e => e.expected === true);
let now = 1000;

assert.ok(g.due(now), 'first save is always due');
assert.equal(g.succeeded(), false, 'a good save with no failures is not a recovery');

// First failure is reported (short line for I/O errors, stack for others), later ones are not.
assert.equal(g.failed(full, now), 'expected');
assert.equal(g.failed(full, now), null);
assert.equal(g.failed(new Error('x'), now), null, 'one report per streak, whatever the error');
g.succeeded();
assert.equal(g.failed(new Error('x'), now), 'unexpected', 'a new streak reports again');
g.succeeded();

// Back-off: 1 min, doubling, capped at 10 min; no tries before the wait is over.
const waits = [];
for (let i = 0; i < 8; i++) {
    g.failed(full, now);
    waits.push(g.delay());
    assert.equal(g.due(now + g.delay() - 1), false);
    assert.equal(g.due(now + g.delay()), true);
    now += g.delay();
}
assert.deepEqual(waits.slice(0, 5), [60e3, 120e3, 240e3, 480e3, 600e3]);
assert.ok(waits.every(w => w <= MAX_DELAY_MS) && waits[0] === FIRST_DELAY_MS);

// Recovery: reported once, and the state is reset (first failure afterwards waits 1 minute again).
assert.equal(g.succeeded(), true);
assert.equal(g.succeeded(), false);
assert.ok(g.due(now));
g.failed(full, now);
assert.equal(g.delay(), FIRST_DELAY_MS);
console.log('ok');
'''


def main():
    node = shutil.which('node')
    if not node:
        print('skipped (needs node)')
        return 0
    with tempfile.TemporaryDirectory() as tmp:
        shutil.copy(SOURCE, os.path.join(tmp, 'savefail.mjs'))
        test = os.path.join(tmp, 'test.mjs')
        with open(test, 'w') as f:
            f.write(SCRIPT)
        r = subprocess.run([node, test], capture_output=True, text=True)
    sys.stdout.write(r.stdout)
    sys.stderr.write(r.stderr)
    return r.returncode


if __name__ == '__main__':
    sys.exit(main())
