# Validate saved export diagnostics

Status: accepted
Date: 2026-12-08

## Scope and acceptance

Add `sweep-bundle-diagnostic-check PATH` over the existing closed diagnostic reader. Admit at most 4096 bytes from a stable regular file, reject final symlinks and special files, and return fixed validity-only JSON. Preserve all five stage values and existing export commands.

All five stages round-trip; oversized, duplicate, unknown, unsupported, malformed and nonregular inputs fail without input echo. Input bytes remain unchanged. The command never invokes bundle readers or verification.

## Rationale and alternative

Detect malformed saved export diagnostics without reopening bundles or simulation inputs. The alternative is manual JSON inspection/extraction, which leaves format mistakes undetected. This bounded extension follows the existing offline workflow without changing runtime, service or storage behavior.

See [the direction brief](../../governance/saved-export-diagnostics-direction.json) for current primary-source review. The maintainer requested milestone selection, implementation and a draft PR; merge and release remain separate decisions.

## Limits

A valid record does not establish that the recorded failure occurred. No source, identity, export or simulator verification occurs. The checker uses available no-follow/nonblocking flags and checks the opened file; parent-directory replacement and hostile concurrent mutation are outside the stable operator-controlled-directory boundary.
