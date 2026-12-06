# ADR 0037: Export diagnostics

Status: accepted
Date: 2026-12-06

## Decision and acceptance


`simweave sweep-bundle-diagnostic-schema` prints the closed v1 failure schema.
Use `--diagnostics` on sweep-bundle-verify-html, sweep-bundle-verify-csv or
sweep-bundle-verify-exports to receive it on stderr with exit 2 and empty stdout.
The default generic error and successful verification response are unchanged.

Stages identify the first failed operation in execution order:

| Stage | Operation |
| --- | --- |
| bundle | Read and validate the retained bundle |
| identity | Match an optional digest or retained identity |
| sources | Require and compare an optional pair of source plans |
| html | Match the supplied HTML export |
| csv | Match the supplied CSV export |

Single-export checks omit the other format's stage. The closed Python reader
`read_verification_diagnostic` limits input to 4096 bytes and rejects unknown,
duplicate, missing or mistyped fields. It validates format only. No paths, input
values, exception chains, authorship or attestation are included. A diagnostic
does not establish the independent provenance of any earlier check.

Acceptance: the contract and negative cases in `tests/test_verification_diagnostic.py` pass,
existing tests and required lint/build checks pass, and strict governance passes.
Scope excludes live services, releases and changing retained encodings.

Research: `docs/governance/export-diagnostics-direction.md`. Verification: `docs/governance/export-diagnostics-validation.md`.
