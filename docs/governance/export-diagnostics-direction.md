# DirectionBriefV1: export diagnostics

- schema_version: 1
- baseline_commit: cf6a7f4fb69fef4d0a02d972501dc4c70cb5c2e1
- scanned_at: 2026-12-06
- coverage: focused primary specification scan, merged PR handoff, architecture,
  roadmap, accepted decisions, relevant source/tests and evidence index.
- findings:
  - finding: JSON Schema object properties are optional and additional properties are allowed unless explicitly constrained. [Primary specification](https://json-schema.org/understanding-json-schema/reference/object)
  - source_event_date: living specification; no new release date asserted.
  - confidence: high for documented semantics.
  - relevance: preserve bounded local evidence semantics and explicit wire contracts.
  - direction_alignment: supports the existing offline architecture.
  - opportunity_or_risk: avoid confusing retained claims with executed evidence;
    avoid introducing metadata into reduced outputs.
  - engineering_cost: bounded local implementation and synthetic regression tests.
  - disposition: adopt
  - roadmap_delta: implement the approved slice described in `docs/architecture/decisions/0037-export-diagnostics.md`.
  - verification_needed: negative type/claim cases, CLI parity, existing suite and strict governance.
- overall_recommendation: deliver this scoped change and record the next five tasks.
- evidence_gaps: no broad ecosystem scan, live-service interoperability or runtime
  recertification; the review does not retroactively renew historical validation.
