# Validation: export diagnostics

2026-12-06, local Windows verification.

Full pytest: **515 passed, 10 skipped**. Nine skipped PostgreSQL tests need a
disposable integration DSN; one symlink test is unavailable on this host. Installed
MuJoCo tests passed. Ruff lint and formatting passed. Wheel and source
distribution builds passed. After preserving diagnostic whitespace, all 14
targeted diagnostic/HTML tests passed. An existing Starlette/httpx deprecation
warning remains.

Static and dated strict governance (`--as-of 2026-12-06 --strict`) passed.
The project-specific checker is used because the plugin checker validates the
OpenSteward repository identity. Public diff, file scope and whitespace were
reviewed. No live service, deployment, release or merge was performed. Hosted CI
results belong to the draft PR and are not asserted by these local results.

The evidence review covers current index/reference integrity, this implementation
and its documented semantics. Historical runtime reports retain their original
scope and dates; this review is not dependency or runtime recertification.
