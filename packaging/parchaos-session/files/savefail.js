// SPDX-License-Identifier: GPL-3.0-or-later
// What to do when saving to disk fails (ticket #205): report it once per streak of failures, wait
// longer between tries (1 minute, doubling up to 10) so a full disk is not hammered, and say once
// when saving works again. No imports, so a plain node test can run it.
//
// Original code for ParchaOS, GPL-3.0-or-later.

export const FIRST_DELAY_MS = 60 * 1000;
export const MAX_DELAY_MS = 10 * 60 * 1000;

export class SaveGuard {
    // isExpected(error): true for I/O errors that need no stack trace (disk full, read-only...).
    constructor(isExpected = () => false) {
        this._isExpected = isExpected;
        this._failures = 0;
        this._retryAt = 0;
    }

    /** False while waiting out the back-off after a failure. `now` is in milliseconds. */
    due(now) {
        return this._failures === 0 || now >= this._retryAt;
    }

    /**
     * Records a failed save. Returns 'expected' or 'unexpected' for the first failure of a streak
     * (the caller logs it), null for the ones after it (already logged).
     */
    failed(error, now) {
        const first = this._failures === 0;
        this._failures++;
        this._retryAt = now + this.delay();
        if (!first)
            return null;
        return this._isExpected(error) ? 'expected' : 'unexpected';
    }

    /** Milliseconds to wait after the failures so far. */
    delay() {
        return Math.min(FIRST_DELAY_MS * 2 ** Math.max(this._failures - 1, 0), MAX_DELAY_MS);
    }

    /** Records a good save. True if it ended a streak of failures (the caller logs that). */
    succeeded() {
        const recovered = this._failures > 0;
        this._failures = 0;
        this._retryAt = 0;
        return recovered;
    }
}
