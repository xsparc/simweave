# Design history

## 2026-12-09: Reconcile saved-response review

Draft #50 now shares the existing diagnostic model, schema and command
registration. [Validation and limits](saved-review-reconciliation.md).

2026-10-19, SW015: the next-milestone request continues delegated scope selection.
ADR 0013 selects the earlier statistical calibration recommendation. The existing
classifier now has a bounded offline experiment with explicit observed rates,
coverage and interpretation limits. See calibration-validation.md.

2026-10-18, SW014: delegated next-scope research selects guided baseline review.
ADR 0012 reuses existing catalog role and generation contracts, adds explicit
browser confirmation and readable recorded decisions, and preserves immutable
approval history. See guided-review-validation.md for executed checks and limits.

2026-10-13: established a standalone SimWeave repository and MIT license. Scoped
the first delivery to three stacked PRs with contracts/core, execution/API, then
dashboard/operations. ADR 0001 records the architectural tradeoffs. The roadmap
records acceptance criteria and deferred capabilities.

The evidence registry is a derived navigation and verification index. It does
not grant new authority. Preserve the distinction between local tests, CI results,
real simulator execution, and contract tests using fake transports.

SW001 established contracts, the reference engine, and offline replay. SW002
added real MuJoCo, ROS lifecycle control, and the authenticated durable service.
SW003 added the dashboard, one-command demo, frozen dependency exports,
container operations, cross-platform CI, package checks, and stewardship policy.
The MVP's actual validation scope and gaps are recorded in `mvp-validation.md`.

SW004: the maintainer approved the ROS/Gazebo cart integration and draft delivery.
ADR 0002 records dedicated worlds, standard lifecycle services, acknowledged
forces, native joint observations, and explicit clock verification. Live testing
exposed the private-context/global-executor mismatch in the generic ROS bridge;
both transports now own matching executors. Verification distinguishes seeded
repeatability from tolerance-based cross-engine agreement. The delivery includes
PR3's existing changes as a separate prerequisite because its squash merge did
not target main. New work targets main directly.

SW005: after PR4 was squash-merged to main, the maintainer approved regression
suites and the comparison dashboard. ADR 0003 keeps bounded local execution and
pure comparison logic separate from the service. JSON/JUnit reports retain full
recordings while the browser uses bounded previews. Native positive/negative
matrices, API isolation, report validation, and the browser inspection/export
workflow were exercised. The two-minute usability target remains a documented
follow-up because file-dialog automation delayed the timed check; see the
regression validation record.

2026-10-14, SW006: after PR10's squash merge, the maintainer approved reproducible
failure bundles and offline reports. ADR 0004 separates data validation, local
runtime capture, offline rendering, and explicitly selected container execution.
Fresh-container checks reproduced all six reference/MuJoCo/Gazebo recordings and
their intended gate failures. Full telemetry/previews, bounded ZIP input, hostile
HTML text, and export content were verified. Direct file-open and the two-minute
end-to-end save target remain documented browser-tool limitations; the evidence
index retains in-progress status rather than declaring those criteria verified.

2026-10-14, SW007: the maintainer approved statistical regression summaries and
baseline history after PR11's squash merge. ADR 0005 preserves existing suite
contracts and adds a pure bounded paired analysis with explicit practical
tolerances. A separate local catalog imports verified evidence and records
immutable builds, policies, approval generations and rollback events. Cross-build
decisions pin approved evidence rather than the candidate suite's internal
baseline. Actual checks and limits are recorded in `decisions-validation.md`.

2026-10-14, SW008: the maintainer approved portable catalog archives and tenant
baseline permissions after PR12's squash merge. ADR 0006 adds data-only bounded
recovery with atomic fresh publication, and server-selected catalogs with separate
reader/importer/approver roles. Existing run credentials gain no catalog access.
Verification is recorded in `team-evidence-validation.md`.

2026-10-14, SW009: after PR13's squash merge, the maintainer approved OIDC-backed
catalog identity and signed evidence provenance. ADR 0007 defines a pinned access
token profile, server-bound subjects and role scopes, bounded JWKS refresh, and
policy-constrained GitHub attestation verification. Restore consumes the exact
verified snapshot. Synthetic CI signing tests provenance without publishing a
release. Evidence is recorded in `trusted-evidence-validation.md`.

2026-10-21: SW018 adds deterministic scenario sweep planning under delegated next-scope selection.
The bounded contract is in docs/architecture/decisions/0016-scenario-sweeps.md; executed checks and limits are in
docs/governance/scenario-sweeps-validation.md.

2026-10-22: SW019 adds parameter-linked sweep result review under delegated scope selection.
See docs/architecture/decisions/0017-sweep-result-review.md for acceptance and
docs/governance/sweep-review-validation.md for actual checks and limits.

## 2026-10-23: SW020

Offline HTML sweep reports extends the merged evidence workflow. See the accepted decision at
`docs/architecture/decisions/0018-offline-sweep-report.md` and validation at `docs/governance/offline-sweep-report-validation.md`.

## 2026-10-25: SW021

CSV sweep export: accepted decision `docs/architecture/decisions/0019-sweep-csv-export.md`;
verification record `docs/governance/sweep-csv-validation.md`.

## 2026-10-26: SW022

Sweep workload preview: decision `docs/architecture/decisions/0020-sweep-workload-preview.md`;
verification `docs/governance/sweep-workload-validation.md`.

## 2026-10-27: SW023

Sweep capacity report: decision `docs/architecture/decisions/0021-sweep-capacity-report.md`; validation `docs/governance/sweep-capacity-validation.md`.

## 2026-10-27: SW024

Capacity export contracts: decision `docs/architecture/decisions/0022-capacity-export-contracts.md`; validation `docs/governance/capacity-export-validation.md`.

## 2026-10-28: SW025

Directional sweep plan comparison: decision `docs/architecture/decisions/0023-sweep-plan-diff.md`; validation `docs/governance/sweep-plan-diff-validation.md`.

## 2026-10-29: SW026

Adapter deltas and source-bound plan review: decision docs/architecture/decisions/0024-plan-review-exports.md; validation docs/governance/plan-review-exports-validation.md.

## 2026-10-31: SW027

Portable plan review: decision `docs/architecture/decisions/0025-portable-plan-review.md`; verification `docs/governance/portable-plan-review-validation.md`.

## 2026-11-04: merged SW028 verification

PR #33 completed the saved three tasks. Reverified against merged main; see
`docs/governance/milestone-2026-11-04-validation.md`. Updated the shared handoff
without duplicating implementation or changing runtime authority.

## SW029: Bundle source verification (2026-11-05)

Completed the saved milestone with bounded, non-executing retained-evidence checks.
See `docs/architecture/decisions/0027-bundle-source-verification.md`, `docs/bundle-source-verification.md` and `docs/governance/bundle-source-verification-validation.md`.
The next five tasks in `docs/next-milestone.md` are planned only.

## SW030: Bundle identities (2026-11-07)

Implemented the saved retained-evidence tasks. Decision: `docs/architecture/decisions/0028-bundle-identities.md`.
Workflow and limits: `docs/bundle-identities.md`. Verification: `docs/governance/bundle-identities-validation.md`.
The shared next-five project tracker is `docs/next-milestone.md`; its tasks remain planned.

## SW031: Retained bundle identities (2026-11-09)

Implemented the saved review tasks. Decision: `docs/architecture/decisions/0029-retained-bundle-identities.md`.
Workflow: `docs/retained-bundle-identities.md`. Verification and limits: `docs/governance/retained-bundle-identities-validation.md`.
The shared next-five project tracker is `docs/next-milestone.md`; those tasks remain planned.

## SW032: Source checked bundle rendering (2026-11-10)

Implemented the saved portable review tasks. Decision: `docs/architecture/decisions/0030-source-checked-bundle-rendering.md`.
Workflow: `docs/source-checked-bundle-rendering.md`. Verification and limits: `docs/governance/source-checked-bundle-rendering-validation.md`.
The next-five project tracker is `docs/next-milestone.md`; those tasks remain planned.

## SW033: Bundle html verification (2026-11-11)

Implemented the saved handoff. Decision: `docs/architecture/decisions/0031-bundle-html-verification.md`.
Workflow and limitations: `docs/bundle-html-verification.md`. Verification: `docs/governance/bundle-html-verification-validation.md`.
The next five planned tasks are tracked in `docs/next-milestone.md`.

## SW034: Source checked csv (2026-11-12)

Implemented the saved handoff. Decision: `docs/architecture/decisions/0032-source-checked-csv.md`.
Workflow and limitations: `docs/source-checked-csv.md`. Verification: `docs/governance/source-checked-csv-validation.md`.
The next five planned tasks are tracked in `docs/next-milestone.md`.

## SW035: Independent review example (2026-11-13)

Implemented the saved handoff. Decision: `docs/architecture/decisions/0033-independent-review-example.md`.
Workflow and limitations: `docs/independent-review-example.md`. Verification: `docs/governance/independent-review-example-validation.md`.
The next five planned tasks are tracked in `docs/next-milestone.md`.

## SW036: Identity file export (2026-11-15)

Implemented the accepted decision in `docs/architecture/decisions/0034-identity-file-export.md`. Evidence: `docs/governance/identity-file-export-validation.md`.
The next five tasks are tracked in `docs/next-milestone.md`.

## SW037: Identity record check (2026-11-15)

Implemented `docs/architecture/decisions/0035-identity-record-check.md`. Workflow: `docs/identity-record-check.md`.
Verification: `docs/governance/identity-record-check-validation.md`. Next five tasks: `docs/next-milestone.md`.

## SW038: Verification scope (2026-11-18)

Implemented `docs/architecture/decisions/0036-verification-scope.md`. Workflow: `docs/verification-scope.md`.
Evidence: `docs/governance/verification-scope-validation.md`. Next five tasks: `docs/next-milestone.md`.

## Evidence review renewal (2026-11-18)

Reviewed the authority order, current architecture boundaries, roadmap/work-item
coverage and registry links during SW038. Static traceability validation and the
full local suite passed. Renewed the review date through 2026-12-16. Historical
live ROS/container/S3/PostgreSQL evidence was not rerun or recertified; optional
local skips remain explicit and existing historical evidence retains its dates.

## SW-EXPORT-DIAGNOSTICS: Export diagnostics (2026-12-06)

Decision: `docs/architecture/decisions/0037-export-diagnostics.md`. Usage and limitations: `docs/export-diagnostics.md`.
Evidence: `docs/governance/export-diagnostics-validation.md`. Next five planned tasks: `docs/next-milestone.md`.

## 2026-12-08: Validate saved export diagnostics

SW-SAVED-DIAGNOSTICS extends the offline workflow. Design: `docs/architecture/decisions/0038-saved-export-diagnostics.md`.
Observed checks and limits: `docs/governance/saved-export-diagnostics-validation.md`.
Draft review remains pending; historical evidence is unchanged.
