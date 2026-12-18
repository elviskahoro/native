# Bombadil

[Bombadil](https://github.com/antithesishq/bombadil) explores the `/bombadil`
fixtures page and checks the properties in `specification.ts`. Native is a
static export (`enable_state=False`), so the fixtures are plain DOM driven by
one script in `native/pages/bombadil.py`; no backend runs.

## What the spec checks

Invariants (`counterInRange`, `maxNotifications`), a guarantee
(`errorClearsOnSuccess`), liveness (`loadingEnds`, `dataAppearsAfterLoading`)
and the `noResourceLeak` DOM-growth extra. `noUncaughtExceptions` /
`noConsoleErrors` ignore only Reflex's known SSR hydration noise.

`?bug=counter|notifications|form|leak` breaks one fixture. CI requires
Bombadil to catch every one (up to `ATTEMPTS`, default 3, fresh random
explorations), so a spec that loses its teeth fails. With `SHRINK=1` the
caught trace is replayed and shrunk (capped by `SHRINK_TIMEOUT`, never fails
the job).

The real index page is not explored: its links leave the origin, which leaves
Bombadil with no actions.

## Run

```bash
rwx sandbox exec -- bombadil/local.sh [healthy|counter|notifications|form|leak]
rwx run .rwx/bombadil.yml --wait        # all scenarios in parallel
```

Chrome is a pinned Chrome for Testing build (version and sha256 in
`.rwx/bombadil.yml`). The pipeline is manual and PR-triggered but is not a
required status check.
